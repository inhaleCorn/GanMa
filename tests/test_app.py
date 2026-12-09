"""Integration tests for the GanMa Starlette app and APIs."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from app.routes import create_app


@pytest.fixture(autouse=True)
def _isolate_gemini_env():
    """Keep tests deterministic offline even if main.py loads .env during the test run."""
    saved = {k: os.environ.get(k) for k in ("GEMINI_API_KEY", "GEMINI_MODEL")}
    os.environ.pop("GEMINI_API_KEY", None)
    os.environ.pop("GEMINI_MODEL", None)
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _client(tmp_path: Path) -> TestClient:
    app = create_app(store_path=tmp_path / "store.json")
    return TestClient(app)


def test_index_renders(tmp_path: Path) -> None:
    import json
    from html.parser import HTMLParser

    class BootstrapParser(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.attrs: dict[str, str] = {}

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            for k, v in attrs:
                if k in ("data-initial-state", "data-sample-letters") and v is not None:
                    self.attrs[k] = v

    client = _client(tmp_path)
    res = client.get("/")
    assert res.status_code == 200
    assert "GanMa" in res.text
    assert "Teo En Ming" in res.text
    assert "data-initial-state=" in res.text
    assert "data-sample-letters=" in res.text
    assert "window.__INITIAL_STATE__" not in res.text

    parser = BootstrapParser()
    parser.feed(res.text)
    initial_state = json.loads(parser.attrs["data-initial-state"])
    sample_letters = json.loads(parser.attrs["data-sample-letters"])
    assert initial_state["profile"]["greeting_name"] == "Uncle Teo"
    assert len(sample_letters) == 4


def test_state_and_language_switch(tmp_path: Path) -> None:
    client = _client(tmp_path)
    state_res = client.get("/api/state")
    assert state_res.status_code == 200
    assert state_res.json()["profile"]["greeting_name"] == "Uncle Teo"

    lang_res = client.post("/api/language", json={"language": "zh"})
    assert lang_res.status_code == 200
    assert lang_res.json()["language"] == "zh"
    assert client.get("/api/state").json()["language"] == "zh"


def test_voice_add_todo_waits_for_confirmation(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    client = _client(tmp_path)
    before = client.get("/api/state").json()["todos"]

    response = client.post(
        "/api/ask",
        json={"question": "Remind me to take medicine tomorrow at 8 pm", "defer_actions": True},
    )

    assert response.status_code == 200
    assert response.json()["action"]["type"] == "add_todo"
    assert client.get("/api/state").json()["todos"] == before


def test_todo_parse_preview_uses_client_local_date_without_saving(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    client = _client(tmp_path)
    before = client.get("/api/state").json()["todos"]

    response = client.post(
        "/api/todos/parse",
        json={
            "text": "Collect my medicine at the polyclinic tomorrow at 10 am.",
            "language": "en",
            "today": "2026-12-09",
        },
    )

    assert response.status_code == 200
    assert response.json()["todo"] == {
        "title": "Collect my medicine",
        "due_date": "10 Dec 2026, 10:00 AM",
        "where": "Polyclinic",
        "frequency": "One-time",
        "tags": ["Health"],
    }
    assert client.get("/api/state").json()["todos"] == before

    unspecified = client.post(
        "/api/todos/parse",
        json={"text": "Take my medicine", "language": "en", "today": "2026-12-09"},
    )
    assert unspecified.status_code == 200
    assert unspecified.json()["todo"]["due_date"] == ""
    assert unspecified.json()["todo"]["where"] == ""


def test_voice_can_read_page_and_change_text_size_without_ai(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    state = _client(tmp_path).get("/api/state").json()
    common = {
        "profile": state["profile"],
        "benefits": state["benefits"],
        "todos": state["todos"],
        "language": "en",
    }

    read_page = app.assistant.answer_question(
        question="Read this page to me",
        page_context={"route": "benefits"},
        **common,
    )
    larger = app.assistant.answer_question(
        question="Make the text bigger",
        page_context={"route": "home", "text_size": "normal"},
        **common,
    )
    largest = app.assistant.answer_question(
        question="Make the text bigger",
        page_context={"route": "home", "text_size": "large"},
        **common,
    )
    scam_checker = app.assistant.answer_question(
        question="Open the scam checker",
        page_context={"route": "home"},
        **common,
    )

    assert read_page["action"] == {"type": "read_page"}
    assert larger["action"] == {"type": "set_text_size", "size": "large"}
    assert largest["action"] == {"type": "set_text_size", "size": "extraLarge"}
    assert scam_checker["action"]["type"] == "navigate"
    assert scam_checker["action"]["route"] == "scan"


def test_assistant_prompt_includes_only_relevant_user_context(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)
    state = client.get("/api/state").json()
    state["profile"]["name"] = "PRIVATE PERSON"
    state["profile"]["health"] = ["PRIVATE CONDITION"]
    prompts: list[str] = []

    class FakeModels:
        def generate_content(self, *, model: str, contents: str):
            prompts.append(contents)
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "Your next appointment",
                    "items": [{"lead": "Appointment", "text": "Tomorrow at the clinic."}],
                    "spoken_summary": "Your next appointment is tomorrow.",
                    "action": None,
                })
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    app.assistant.answer_question(
        question="What is my next appointment?",
        profile=state["profile"],
        benefits=state["benefits"],
        todos=[
            {"title": "Private appointment", "due_date": "Tomorrow", "where": "Clinic", "done": False},
            {"title": "Completed private task", "due_date": "Yesterday", "where": "Home", "done": True},
        ],
        page_context={"route": "todos", "items": [{"title": "Private appointment", "date": "Tomorrow", "where": "Clinic"}]},
    )

    assert len(prompts) == 1
    prompt = prompts[0]
    assert "PRIVATE PERSON" not in prompt
    assert "PRIVATE CONDITION" not in prompt
    assert "Private appointment" in prompt
    assert "Completed private task" not in prompt
    assert "PRIVATE CONDITION" not in prompt


def test_todo_lifecycle(tmp_path: Path) -> None:
    client = _client(tmp_path)
    create_res = client.post(
        "/api/todos",
        json={"title": "Collect eye drops", "due_date": "Tomorrow", "where": "Guardian"},
    )
    assert create_res.status_code == 201
    todo_id = create_res.json()["todo"]["id"]

    remind_res = client.post(f"/api/todos/{todo_id}/remind")
    assert remind_res.status_code == 200
    assert remind_res.json()["todo"]["reminded"] is True

    done_res = client.post(f"/api/todos/{todo_id}/done")
    assert done_res.status_code == 200
    assert done_res.json()["todo"]["done"] is True

    del_res = client.delete(f"/api/todos/{todo_id}")
    assert del_res.status_code == 200


def test_profile_update(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.put(
        "/api/profile",
        json={"age": 78, "home": "3-room flat", "health": ["High cholesterol", "Diabetes"]},
    )
    assert res.status_code == 200
    profile = res.json()["profile"]
    assert profile["age"] == 78
    assert profile["home"] == "3-room flat"
    assert profile["health"] == ["High cholesterol", "Diabetes"]


def test_ask_and_scan_letter(tmp_path: Path) -> None:
    client = _client(tmp_path)
    ask_res = client.post("/api/ask", json={"question": "What benefits can I get?", "language": "en"})
    assert ask_res.status_code == 200
    body = ask_res.json()
    assert len(body["items"]) >= 2

    scan_res = client.post("/api/scan-letter", json={"sample_id": "polyclinic", "language": "en"})
    assert scan_res.status_code == 200
    letter = scan_res.json()
    assert letter["sender"] == "Toa Payoh Polyclinic (NHG)"
    assert len(letter["steps"]) == 3


def test_pwa_assets_and_sw(tmp_path: Path) -> None:
    client = _client(tmp_path)
    sw_res = client.get("/sw.js")
    assert sw_res.status_code == 200
    assert "notificationclick" in sw_res.text

    manifest_res = client.get("/static/manifest.webmanifest")
    assert manifest_res.status_code == 200
    assert manifest_res.json()["short_name"] == "GanMa?!"


def test_singpass_login_and_benefits_evaluation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    login_res = client.post("/api/auth/singpass", json={"persona_id": "tan"})
    assert login_res.status_code == 200
    data = login_res.json()
    assert data["auth"]["logged_in"] is True
    assert data["profile"]["greeting_name"] == "Auntie Mei Ling"

    benefits_res = client.get("/api/benefits")
    assert benefits_res.status_code == 200
    bdata = benefits_res.json()
    assert "govbenefits" in bdata["categories"]
    assert "medihealth" in bdata["categories"]
    assert "chas" in bdata["categories"]
    assert bdata["summary"]["chas_tier"] == "CHAS Merdeka Generation"
    assert len(bdata["ranked"]) >= 4

    logout_res = client.post("/api/auth/logout")
    assert logout_res.status_code == 200
    assert logout_res.json()["auth"]["logged_in"] is False


def test_singpass_login_uses_writable_vercel_tmp_store(monkeypatch, tmp_path: Path) -> None:
    import app.storage

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.delenv("GANMA_STORE_PATH", raising=False)
    monkeypatch.setattr(app.storage.tempfile, "gettempdir", lambda: str(tmp_path))

    client = TestClient(create_app())
    response = client.post("/api/auth/singpass", json={"persona_id": "tan"})

    assert response.status_code == 200
    assert response.json()["auth"]["logged_in"] is True
    assert response.json()["profile"]["greeting_name"] == "Auntie Mei Ling"
    assert (tmp_path / "ganma" / "store.json").exists()


def test_voice_navigation_and_scam_scan(tmp_path: Path) -> None:
    client = _client(tmp_path)
    nav_res = client.post("/api/ask", json={"question": "Open Scan", "language": "en"})
    assert nav_res.status_code == 200
    assert nav_res.json()["action"]["type"] == "navigate"
    assert nav_res.json()["action"]["route"] == "scan"

    rank_res = client.post("/api/ask", json={"question": "Rank my eligible benefits", "language": "en"})
    assert rank_res.status_code == 200
    rdata = rank_res.json()
    assert len(rdata["ranked_benefits"]) >= 2
    assert len(rdata["contacts"]) >= 2

    scam_res = client.post("/api/scan-letter", json={"sample_id": "scam", "language": "en"})
    assert scam_res.status_code == 200
    assert scam_res.json()["scam_check"]["status"] == "warning"


def test_voice_transcription_endpoint_uses_gemini(tmp_path: Path, monkeypatch) -> None:
    from types import SimpleNamespace

    import app.assistant

    class FakeModels:
        def generate_content(self, *, model: str, contents: list[object]):
            assert model == "gemini-3.5-flash-lite"
            assert len(contents) == 2
            return SimpleNamespace(text="What benefits can I get?")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    client = _client(tmp_path)
    response = client.post(
        "/api/transcribe-voice",
        files={"audio": ("question.webm", b"sample audio bytes", "audio/webm")},
        data={"language": "en"},
    )

    assert response.status_code == 200
    assert response.json() == {"text": "What benefits can I get?"}


def test_voice_transcription_requires_gemini_configuration(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    client = _client(tmp_path)
    response = client.post(
        "/api/transcribe-voice",
        files={"audio": ("question.webm", b"sample audio bytes", "audio/webm")},
        data={"language": "en"},
    )

    assert response.status_code == 503
    assert response.json()["error"] == "Online speech transcription is not configured."


def test_voice_transcription_rejects_unsupported_audio(tmp_path: Path) -> None:
    client = _client(tmp_path)
    response = client.post(
        "/api/transcribe-voice",
        files={"audio": ("voice.txt", b"not audio", "text/plain")},
        data={"language": "en"},
    )

    assert response.status_code == 415
    assert response.json()["error"] == "Unsupported audio format."


def test_voice_transcription_rejects_oversized_audio(tmp_path: Path) -> None:
    client = _client(tmp_path)
    response = client.post(
        "/api/transcribe-voice",
        files={"audio": ("voice.webm", b"x" * (2 * 1024 * 1024 + 1), "audio/webm")},
        data={"language": "en"},
    )

    assert response.status_code == 413
    assert response.json()["error"] == "The audio recording is too large."


def test_multilingual_auto_translation_endpoints(tmp_path: Path) -> None:
    client = _client(tmp_path)

    for lang, expected_tier, expected_sender in [
        ("zh", "CHAS 建国一代卡", "大巴窑综合诊疗所（NHG）"),
        ("ms", "CHAS Generasi Perintis", "Poliklinik Toa Payoh (NHG)"),
        ("ta", "CHAS முன்னோடி தலைமுறை", "தோ பாயோ பாலிகிளினிக் (NHG)"),
    ]:
        lang_res = client.post("/api/language", json={"language": lang})
        assert lang_res.status_code == 200
        payload = lang_res.json()
        assert payload["language"] == lang
        assert payload["evaluated_benefits"]["summary"]["chas_tier"] == expected_tier
        assert len(payload["sample_letters"]) == 4

        en_letter = client.post("/api/scan-letter", json={"sample_id": "polyclinic", "language": "en"}).json()
        tr_res = client.post("/api/translate-letter", json={"letter": en_letter, "language": lang})
        assert tr_res.status_code == 200
        assert tr_res.json()["sender"] == expected_sender

        ask_res = client.post("/api/ask", json={"question": "Is this a scam?", "language": lang})
        assert ask_res.status_code == 200
        assert len(ask_res.json()["items"]) >= 2
        assert ask_res.json()["heading"] != "Stay safe from scams, Uncle Teo"


def test_mic_fab_css_and_no_decorative_borders(tmp_path: Path) -> None:
    client = _client(tmp_path)
    css_res = client.get("/static/css/styles.css")
    assert css_res.status_code == 200
    assert ".nav-tab.active::before" not in css_res.text
    assert ".nav-mic-tab.active::before" not in css_res.text
    assert ".peranakan-ribbon" not in css_res.text
    assert ".login-hero::after" not in css_res.text
    assert "#screenContainer:has(> .benefits-checked-line) > .benefit-action-card" in css_res.text
    assert "--pink: #d83879;" in css_res.text
    assert "--green: #1d6e52;" in css_res.text
    assert "z-index: 2;" in css_res.text

    html_res = client.get("/")
    assert html_res.status_code == 200
    assert "peranakan-ribbon" not in html_res.text
    assert "Plus+Jakarta+Sans" in html_res.text
    assert "Nunito" in html_res.text
    assert "shell-floral-bg" in html_res.text

    js_res = client.get("/static/js/app.js")
    assert js_res.status_code == 200
    assert "aaToggleBtn" not in js_res.text
    assert "data-delete-todo-id" in js_res.text


def test_image_upload_scan_and_validation(tmp_path: Path) -> None:
    import io
    from PIL import Image

    client = _client(tmp_path)

    # Valid RGBA PNG upload should return preview_data_url + dimensions
    buf = io.BytesIO()
    Image.new("RGBA", (320, 200), (216, 56, 121, 180)).save(buf, format="PNG")
    res = client.post(
        "/api/scan-letter",
        files={"file": ("clinic_letter.png", buf.getvalue(), "image/png")},
        data={"language": "en"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["sender"] == "clinic_letter.png"
    assert body["preview_data_url"].startswith("data:image/jpeg;base64,")
    assert body["image_meta"] == {"width": 320, "height": 200, "format": "PNG"}

    # Translating an uploaded photo preserves preview_data_url and image_meta
    tr_res = client.post("/api/translate-letter", json={"letter": body, "language": "zh"})
    assert tr_res.status_code == 200
    tr_body = tr_res.json()
    assert tr_body["preview_data_url"] == body["preview_data_url"]
    assert "320 × 200 px · PNG" in tr_body["key_info"][1]["value"]

    # Invalid file bytes should return 400 instead of silently succeeding
    bad_res = client.post(
        "/api/scan-letter",
        files={"file": ("not_an_image.jpg", b"not-valid-image-bytes", "image/jpeg")},
        data={"language": "en"},
    )
    assert bad_res.status_code == 400

    # Empty upload should return 400
    empty_res = client.post(
        "/api/scan-letter",
        files={"file": ("empty.jpg", b"", "image/jpeg")},
        data={"language": "en"},
    )
    assert empty_res.status_code == 400


def test_voice_natural_navigation_and_add_todo(tmp_path: Path) -> None:
    from datetime import datetime, timedelta

    client = _client(tmp_path)
    today = datetime.now().date()
    expected_friday = (today + timedelta(days=(4 - today.weekday()) % 7)).strftime("%d %b %Y").lstrip("0")

    # Natural-language scan question should route directly to Scan screen
    scan_nav = client.post(
        "/api/ask",
        json={"question": "Where can I go and scan my home fees letter at?", "language": "en"},
    )
    assert scan_nav.status_code == 200
    assert scan_nav.json()["action"]["type"] == "navigate"
    assert scan_nav.json()["action"]["route"] == "scan"

    # Natural-language todo creation should add the task to the store with resolved calendar date
    add_res = client.post(
        "/api/ask",
        json={"question": "Can you add dental appointment this coming Friday?", "language": "en"},
    )
    assert add_res.status_code == 200
    add_body = add_res.json()
    assert add_body["action"]["type"] == "add_todo"
    assert add_body["action"]["route"] == "todos"
    assert add_body["todo"]["title"] == "Dental appointment"
    assert add_body["todo"]["due_date"] == expected_friday
    assert add_body["todo"]["where"] == "Dental clinic"
    assert any(t["id"] == add_body["todo"]["id"] for t in client.get("/api/state").json()["todos"])

    # Natural-language hotlines & todos navigation
    hotline_nav = client.post("/api/ask", json={"question": "Who can I call for help?", "language": "en"})
    assert hotline_nav.status_code == 200
    assert hotline_nav.json()["action"]["route"] == "hotlines"

    todo_nav = client.post("/api/ask", json={"question": "Where is my to-do list?", "language": "en"})
    assert todo_nav.status_code == 200
    assert todo_nav.json()["action"]["route"] == "todos"


def test_voice_transcription_accepts_safari_mp4_mime(tmp_path: Path, monkeypatch) -> None:
    from types import SimpleNamespace

    import app.assistant

    class FakeModels:
        def generate_content(self, *, model: str, contents: list[object]):
            return SimpleNamespace(text="Where can I scan my letter?")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    client = _client(tmp_path)
    response = client.post(
        "/api/transcribe-voice",
        files={"audio": ("voice.mp4", b"sample mp4 audio", "video/mp4")},
        data={"language": "en"},
    )
    assert response.status_code == 200
    assert response.json() == {"text": "Where can I scan my letter?"}


def test_fixed_viewport_no_login_border_and_safari_mic_js(tmp_path: Path) -> None:
    client = _client(tmp_path)
    css_text = client.get("/static/css/styles.css").text
    assert "overscroll-behavior: none;" in css_text
    assert "100dvh" in css_text
    assert "box-shadow: none;" in css_text
    assert "0 0 0 1px var(--border-warm-neutral)" not in css_text

    js_text = client.get("/static/js/app.js").text
    assert "voiceMicBtn" in js_text
    assert 'data.action.type === "add_todo"' in js_text
    assert 'recordedType.startsWith("video/mp4")' in js_text
    assert "confirmDeleteTodoBtn" in js_text
    assert "delete_todo_confirm_title" in js_text


def test_messy_speech_todo_extraction_ask_and_smart_parse(tmp_path: Path) -> None:
    from datetime import date, datetime

    from app.assistant import _resolve_relative_due_date

    client = _client(tmp_path)
    today_str = datetime.now().date().strftime("%d %b %Y").lstrip("0")
    messy_utterance = "I have a dental AI have a dental appointment . Can you add it to my To Do List? 3:00 PM"
    clean_utterance = "I have a dental appointment at 3:00 PM . Can you add it to my To Do List"

    assert _resolve_relative_due_date("This coming Friday", ref_date=date(2026, 12, 8)) == "11 Dec 2026"
    assert _resolve_relative_due_date("This coming Friday at 3:00 PM", ref_date=date(2026, 12, 8)) == "11 Dec 2026, 3:00 PM"

    ask_res = client.post("/api/ask", json={"question": messy_utterance, "language": "en"})
    assert ask_res.status_code == 200
    ask_todo = ask_res.json()["todo"]
    assert ask_todo["title"] == "Dental appointment"
    assert ask_todo["due_date"] == f"{today_str}, 3:00 PM"
    assert ask_todo["where"] == "Dental clinic"

    ask_clean = client.post("/api/ask", json={"question": clean_utterance, "language": "en"})
    assert ask_clean.status_code == 200
    assert ask_clean.json()["todo"]["title"] == "Dental appointment"
    assert ask_clean.json()["todo"]["due_date"] == f"{today_str}, 3:00 PM"

    todo_res = client.post(
        "/api/todos",
        json={
            "title": clean_utterance,
            "due_date": "Tomorrow",
            "where": "Polyclinic",
            "smart_parse": True,
            "due_customized": False,
            "where_customized": False,
            "language": "en",
        },
    )
    assert todo_res.status_code == 201
    created = todo_res.json()["todo"]
    assert created["title"] == "Dental appointment"
    assert created["due_date"] == f"{today_str}, 3:00 PM"
    assert created["where"] == "Dental clinic"

    # Explicit clinic + trailing "coming" / "coming up" and no date
    for clinic_utterance in (
        "I have a dental appointment coming at Nanyang Polyclinic. Can you add it to my To Do List",
        "I have a dental appointment coming up at Nanyang Polyclinic. Can you add it to my To Do List",
        "I have a dental appointment on at Nanyang Polyclinic. Can you add it to my To Do List",
        "I have a dental appointment at Nanyang Polyclinic add to my do list",
    ):
        clinic_res = client.post("/api/ask", json={"question": clinic_utterance, "language": "en"})
        assert clinic_res.status_code == 200
        clinic_todo = clinic_res.json()["todo"]
        assert clinic_todo["title"] == "Dental appointment"
        assert clinic_todo["where"] == "Nanyang Polyclinic"
        assert clinic_todo["frequency"] == "One-time"

        clinic_todo_res = client.post(
            "/api/todos",
            json={
                "title": clinic_utterance,
                "due_date": "Tomorrow",
                "where": "Polyclinic",
                "smart_parse": True,
                "due_customized": False,
                "where_customized": False,
                "language": "en",
            },
        )
        assert clinic_todo_res.status_code == 201
        assert clinic_todo_res.json()["todo"]["title"] == "Dental appointment"
        assert clinic_todo_res.json()["todo"]["where"] == "Nanyang Polyclinic"

    # Natural announcement with frequency, month + ordinal week + weekday, and place normalization
    from app.assistant import _extract_todo_fields

    parsed_checkup = _extract_todo_fields(
        "i have a daily check up coming next month january on the second week friday at toah payoh polyclinic",
        ref_date=date(2026, 12, 8),
    )
    assert parsed_checkup["title"] == "Daily check-up"
    assert parsed_checkup["due_date"] == "8 Jan 2027"
    assert parsed_checkup["where"] == "Toa Payoh Polyclinic"
    assert parsed_checkup["frequency"] == "Daily"
    assert parsed_checkup["tags"] == ["Health", "Check-up"]

    checkup_res = client.post(
        "/api/ask",
        json={
            "question": "i have a daily check up coming next month january on the second week friday at toah payoh polyclinic",
            "language": "en",
        },
    )
    assert checkup_res.status_code == 200
    assert checkup_res.json()["action"]["type"] == "add_todo"
    assert checkup_res.json()["todo"]["title"] == "Daily check-up"
    assert checkup_res.json()["todo"]["where"] == "Toa Payoh Polyclinic"
    assert checkup_res.json()["todo"]["frequency"] == "Daily"


def test_multilingual_voice_todos_and_navigation(tmp_path: Path) -> None:
    from datetime import datetime, timedelta

    client = _client(tmp_path)
    today = datetime.now().date()
    expected_friday = (today + timedelta(days=(4 - today.weekday()) % 7)).strftime("%d %b %Y").lstrip("0")
    expected_tomorrow = (today + timedelta(days=1)).strftime("%d %b %Y").lstrip("0")

    # Chinese: add todo with weekday + clinic, and navigate to hotlines
    zh_add = client.post(
        "/api/ask",
        json={"question": "我这个星期五要去南洋综合诊疗所看牙医，帮我加到待办清单", "language": "zh"},
    )
    assert zh_add.status_code == 200
    assert zh_add.json()["action"]["type"] == "add_todo"
    assert zh_add.json()["todo"]["title"] == "看牙医"
    assert zh_add.json()["todo"]["where"] == "南洋综合诊疗所"
    assert zh_add.json()["todo"]["due_date"] == expected_friday

    zh_nav = client.post("/api/ask", json={"question": "我可以打给谁求助？", "language": "zh"})
    assert zh_nav.status_code == 200
    assert zh_nav.json()["action"]["route"] == "hotlines"

    # Malay: add todo with weekday + clinic + time, and navigate to scan & hotlines
    ms_add = client.post(
        "/api/ask",
        json={"question": "Saya ada temujanji doktor gigi Jumaat ini di Poliklinik Nanyang. Boleh tambah ke senarai tugas", "language": "ms"},
    )
    assert ms_add.status_code == 200
    assert ms_add.json()["action"]["type"] == "add_todo"
    assert ms_add.json()["todo"]["title"] == "Temujanji doktor gigi"
    assert ms_add.json()["todo"]["where"] == "Poliklinik Nanyang"
    assert ms_add.json()["todo"]["due_date"] == expected_friday

    ms_time = client.post(
        "/api/ask",
        json={"question": "Ingatkan saya esok pukul 3 petang untuk ambil ubat", "language": "ms"},
    )
    assert ms_time.status_code == 200
    assert ms_time.json()["todo"]["due_date"] == f"{expected_tomorrow}, 3:00 PM"

    ms_nav = client.post("/api/ask", json={"question": "Siapa saya boleh telefon untuk bantuan?", "language": "ms"})
    assert ms_nav.status_code == 200
    assert ms_nav.json()["action"]["route"] == "hotlines"

    # Tamil: add todo with weekday + clinic, time, and navigate to scan & hotlines
    ta_add = client.post(
        "/api/ask",
        json={"question": "இந்த வெள்ளிக்கிழமை நன்யாங் பாலிகிளினிக்கில் பல் மருத்துவ சந்திப்பு உள்ளது. செய்ய வேண்டிய பட்டியலில் சேர்க்கவும்", "language": "ta"},
    )
    assert ta_add.status_code == 200
    assert ta_add.json()["action"]["type"] == "add_todo"
    assert ta_add.json()["todo"]["title"] == "பல் மருத்துவ சந்திப்பு"
    assert ta_add.json()["todo"]["where"] == "நன்யாங் பாலிகிளினிக்"
    assert ta_add.json()["todo"]["due_date"] == expected_friday

    ta_time = client.post(
        "/api/ask",
        json={"question": "நாளை மாலை 3 மணிக்கு மருந்து எடுக்க நினைவூட்டு", "language": "ta"},
    )
    assert ta_time.status_code == 200
    assert ta_time.json()["todo"]["due_date"] == f"{expected_tomorrow}, 3:00 PM"

    ta_nav = client.post("/api/ask", json={"question": "உதவிக்கு யாரை அழைக்கலாம்?", "language": "ta"})
    assert ta_nav.status_code == 200
    assert ta_nav.json()["action"]["route"] == "hotlines"


def test_auto_detect_zh_ms_ta_from_english_ui_and_audio_auto(tmp_path: Path, monkeypatch) -> None:
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    # Speaking/typing Chinese, Malay, or Tamil while UI language is "en" still responds in the spoken language
    zh_res = client.post("/api/ask", json={"question": "我能领什么福利？", "language": "en"})
    assert zh_res.status_code == 200
    assert zh_res.json()["detected_language"] == "zh"
    assert "您可以享有的福利" in zh_res.json()["heading"]

    ms_res = client.post("/api/ask", json={"question": "Apakah manfaat yang saya boleh dapat?", "language": "en"})
    assert ms_res.status_code == 200
    assert ms_res.json()["detected_language"] == "ms"
    assert "bantuan untuk anda" in ms_res.json()["heading"].lower()

    ta_res = client.post("/api/ask", json={"question": "எனக்கு என்ன சலுகைகள் கிடைக்கும்?", "language": "en"})
    assert ta_res.status_code == 200
    assert ta_res.json()["detected_language"] == "ta"
    assert "சலுகைகள்" in ta_res.json()["heading"]

    # Voice transcription supports language="auto" and multilingual prompt
    seen_prompts: list[str] = []

    class FakeModels:
        def generate_content(self, *, model: str, contents: list[object]):
            seen_prompts.append(str(contents[0]))
            return SimpleNamespace(text="我想扫描信件")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    tr_res = client.post(
        "/api/transcribe-voice",
        files={"audio": ("zh.webm", b"audio bytes", "audio/webm")},
        data={"language": "auto"},
    )
    assert tr_res.status_code == 200
    assert tr_res.json() == {"text": "我想扫描信件"}
    assert "Bahasa Melayu" in seen_prompts[0] and "Tamil" in seen_prompts[0]

    assert client.get("/api/state").json()["voice_auto_detect"] is False
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-for-state")
    assert client.get("/api/state").json()["voice_auto_detect"] is True

    js_text = client.get("/static/js/app.js").text
    assert "data-voice-lang" not in js_text
    assert "startCloudRecording" in js_text
    assert 'formData.append("language", "auto")' in js_text


def test_benefits_grouped_by_kind_with_yearly_cash_total(tmp_path: Path) -> None:
    client = _client(tmp_path)
    data = client.get("/api/benefits").json()
    summary = data["summary"]

    kinds = {item["id"]: item["kind"] for item in data["ranked"]}
    assert kinds["cdc-vouchers"] == "action"
    assert kinds["healthier-sg"] == "action"
    assert kinds["chas-card"] == "card"
    assert kinds["cpf-life"] == "auto"
    assert kinds["gst-voucher"] == "auto"
    assert set(kinds.values()) <= {"action", "card", "auto"}
    assert summary["action_count"] == sum(1 for k in kinds.values() if k == "action")

    # Uncle Teo: CPF LIFE $500 x 12 + CDC $300 + GSTV $450 + Seniors' Bonus $300
    assert summary["yearly_cash"] == 7050
    assert summary["yearly_cash_label"] == "$7,050"
    assert [p["id"] for p in summary["cash_parts"]] == ["cpf-life", "cdc-vouchers", "gst-voucher", "ap-seniors-bonus"]
    assert sum(p["value"] for p in summary["cash_parts"]) == summary["yearly_cash"]


def test_benefits_total_follows_profile_changes(tmp_path: Path) -> None:
    from app.benefits import evaluate_benefits

    younger = evaluate_benefits({"age": 50, "home": "Condo"})
    assert younger["summary"]["yearly_cash"] == 300 + 250
    assert all(p["id"] != "cpf-life" for p in younger["summary"]["cash_parts"])

    merdeka = evaluate_benefits({"age": 70, "tier": "Merdeka", "home": "4-room HDB"}, language="zh")
    pg_mg = next(i for i in merdeka["categories"]["medihealth"] if i["id"] == "pg-mg-package")
    assert pg_mg["kind"] == "card"
    assert merdeka["summary"]["yearly_cash_label"] == "$7,050"


def test_benefit_todo_keeps_english_title_when_translated(tmp_path: Path) -> None:
    from app.benefits import evaluate_benefits

    zh = evaluate_benefits({"age": 77, "tier": "Pioneer", "home": "2-room flat"}, language="zh")
    cdc = next(i for i in zh["categories"]["govbenefits"] if i["id"] == "cdc-vouchers")
    assert cdc["suggested_todo"]["en_title"] == "Claim $300 CDC Vouchers via Singpass or CC"


def test_main_handles_empty_host_and_port_env(monkeypatch) -> None:
    import main

    called: dict[str, object] = {}

    def fake_run(app_str: str, *, host: str, port: int, reload: bool) -> None:
        called.update({"app": app_str, "host": host, "port": port, "reload": reload})

    monkeypatch.setenv("HOST", "")
    monkeypatch.setenv("PORT", "")
    monkeypatch.setattr(main.uvicorn, "run", fake_run)
    main.main()
    assert called == {"app": "main:app", "host": "127.0.0.1", "port": 8000, "reload": False}


def test_sticky_headers_and_senior_friendly_voice_notice(tmp_path: Path) -> None:
    client = _client(tmp_path)
    html_text = client.get("/").text
    css_text = client.get("/static/css/styles.css").text
    js_text = client.get("/static/js/app.js").text

    assert 'id="topUtilityBar"' not in html_text
    assert "position: sticky;" in css_text
    assert "renderBrandBar" in js_text
    assert "renderSubHeader" in js_text
    assert "Google Gemini" not in js_text
    assert "Avoid private details" not in js_text


def test_chinese_explicit_date_clinic_todo_and_language_switch_translation(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    app.assistant._TODO_TRANSLATION_CACHE.clear()
    client = _client(tmp_path)
    client.post("/api/language", json={"language": "zh"})

    utterance = "我在2027年1月17日有一个南阳得名理工诊所的牙科检查，你能把它 里吗"
    ask_res = client.post("/api/ask", json={"question": utterance, "language": "zh"})
    assert ask_res.status_code == 200
    body = ask_res.json()
    assert body["action"]["type"] == "add_todo"
    created = body["todo"]
    assert created["title"] == "牙科检查"
    assert created["due_date"] == "17 Jan 2027"
    assert created["where"] == "南阳得名理工诊所"
    assert created["frequency"] == "One-time"
    assert created["tags"] == ["Dental"]

    # Switching back to English, Malay, or Tamil translates known fields AND venue offline even without Gemini
    en_offline = client.post("/api/language", json={"language": "en"})
    assert en_offline.status_code == 200
    offline_todos = en_offline.json()["todos"]
    matched_offline = next(t for t in offline_todos if t["id"] == created["id"])
    assert matched_offline["title"] == "Dental check-up"
    assert matched_offline["where"] == "Nanyang Deming Polytechnic Clinic"
    assert matched_offline["due_date"] == "17 Jan 2027"
    assert matched_offline["frequency"] == "One-time"
    assert matched_offline["tags"] == ["Dental"]

    ms_offline = client.post("/api/language", json={"language": "ms"})
    assert ms_offline.status_code == 200
    matched_ms = next(t for t in ms_offline.json()["todos"] if t["id"] == created["id"])
    assert matched_ms["title"] == "Pemeriksaan pergigian"
    assert matched_ms["where"] == "Klinik Nanyang Deming Politeknik"

    ta_offline = client.post("/api/language", json={"language": "ta"})
    assert ta_offline.status_code == 200
    matched_ta = next(t for t in ta_offline.json()["todos"] if t["id"] == created["id"])
    assert matched_ta["title"] == "பல் பரிசோதனை"
    assert matched_ta["where"] == "நன்யாங் தெமிங் பாலிடெக்னிக் கிளினிக்"

    # With Gemini available, custom clinic/location names also translate cleanly into English
    app.assistant._TODO_TRANSLATION_CACHE.clear()

    class FakeModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps(
                    [{"id": created["id"], "where": "Nanyang Polytechnic Clinic"}],
                    ensure_ascii=False,
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    en_ai = client.post("/api/language", json={"language": "en"})
    assert en_ai.status_code == 200
    matched_ai = next(t for t in en_ai.json()["todos"] if t["id"] == created["id"])
    assert matched_ai["title"] == "Dental check-up"
    assert matched_ai["where"] == "Nanyang Polytechnic Clinic"

    # Switching back to Chinese preserves the original Chinese wording
    zh_back = client.post("/api/language", json={"language": "zh"})
    assert zh_back.status_code == 200
    matched_zh = next(t for t in zh_back.json()["todos"] if t["id"] == created["id"])
    assert matched_zh["title"] == "牙科检查"
    assert matched_zh["where"] == "南阳得名理工诊所"
    assert matched_zh["frequency"] == "一次性"
    assert matched_zh["tags"] == ["牙科"]


def test_conversational_phrasing_intent_and_gemini_nlu(tmp_path: Path, monkeypatch) -> None:
    import json
    from datetime import date
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    # 1. Offline conversational phrasing with fillers, month-first date, 2.30pm, and "from <hospital>"
    blood_res = client.post(
        "/api/ask",
        json={
            "question": "Oh, by the way I need to get a blood test from Tan Tock Seng Hospital on March 5th 2027 at 2.30pm",
            "language": "en",
        },
    )
    assert blood_res.status_code == 200
    assert blood_res.json()["action"]["type"] == "add_todo"
    blood_todo = blood_res.json()["todo"]
    assert blood_todo["title"] == "Get a blood test"
    assert blood_todo["where"] == "Tan Tock Seng Hospital"
    assert blood_todo["due_date"] == "5 Mar 2027, 2:30 PM"
    assert blood_todo["tags"] == ["Health"]

    # 2. Indirect recurring bill reminder with "via <channel>"
    bill_res = client.post(
        "/api/ask",
        json={"question": "Don't forget to pay my water bill via AXS every month", "language": "en"},
    )
    assert bill_res.status_code == 200
    assert bill_res.json()["action"]["type"] == "add_todo"
    bill_todo = bill_res.json()["todo"]
    assert bill_todo["title"] == "Pay my water bill"
    assert bill_todo["where"] == "AXS"
    assert bill_todo["frequency"] == "Monthly"
    assert bill_todo["tags"] == ["Bill"]

    # 3. Conversational Chinese with filler, Chinese numerals, hospital, and trailing request
    zh_conv = app.assistant._extract_todo_fields(
        "对了，下个月五号我要去陈笃生医院抽血，顺便记一下",
        language="zh",
        ref_date=date(2026, 12, 8),
    )
    assert zh_conv["title"] == "抽血"
    assert zh_conv["where"] == "陈笃生医院"
    assert zh_conv["due_date"] == "5 Jan 2027"
    assert zh_conv["tags"] == ["Health"]

    # 4. Genuine questions about existing appointments MUST stay Q&A (not create a todo)
    for question in ("When is my dental appointment?", "我的牙科检查是什么时候？"):
        qa_res = client.post("/api/ask", json={"question": question})
        assert qa_res.status_code == 200
        assert qa_res.json().get("action") is None

    # 5. When Gemini is configured, answer_question delegates conversational parsing to Gemini FIRST
    class FakeModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "heading": "Added your eye screening, Uncle Teo",
                        "items": [{"lead": "Saved", "text": "Eye scan at SNEC on 14 Feb 2027."}],
                        "spoken_summary": "I've added your eye scan at SNEC for 14 Feb 2027.",
                        "action": {
                            "type": "add_todo",
                            "route": "todos",
                            "todo": {
                                "title": "Eye scan",
                                "due_date": "2027-02-14",
                                "where": "SNEC",
                                "frequency": "One-time",
                                "tags": ["Health"],
                            },
                        },
                    }
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    gemini_res = client.post(
        "/api/ask",
        json={"question": "Actually my daughter wants me to have my eyes checked at SNEC on Valentine's Day 2027"},
    )
    assert gemini_res.status_code == 200
    assert gemini_res.json()["source"] == "gemini"
    assert gemini_res.json()["action"]["type"] == "add_todo"
    assert gemini_res.json()["todo"]["title"] == "Eye scan"
    assert gemini_res.json()["todo"]["due_date"] == "14 Feb 2027"
    assert gemini_res.json()["todo"]["where"] == "SNEC"


def test_dialects_universal_task_adaptation_and_switch_translation(tmp_path: Path, monkeypatch) -> None:
    from datetime import datetime, timedelta
    from types import SimpleNamespace

    import app.assistant

    app.assistant._TODO_TRANSLATION_CACHE.clear()
    client = _client(tmp_path)
    expected_tomorrow = (datetime.now().date() + timedelta(days=1)).strftime("%d %b %Y").lstrip("0")

    # 1. Cantonese & Hokkien dialect inputs adapt offline into clean structured To-Dos
    client.post("/api/language", json={"language": "zh"})
    cantonese_res = client.post(
        "/api/ask",
        json={"question": "幫我記低聽日朝早九點半去大巴窯綜合診療所睇牙醫", "language": "zh"},
    )
    assert cantonese_res.status_code == 200
    assert cantonese_res.json()["action"]["type"] == "add_todo"
    c_todo = cantonese_res.json()["todo"]
    assert c_todo["title"] == "看牙医"
    assert c_todo["where"] == "大巴窑综合诊疗所"
    assert c_todo["due_date"] == f"{expected_tomorrow}, 9:30 AM"

    # Non-medical daily Chinese prompt also adds and translates across en/ms/ta/zh
    walk_res = client.post(
        "/api/ask",
        json={"question": "明天去公园散步，顺便记一下", "language": "zh"},
    )
    assert walk_res.status_code == 200
    assert walk_res.json()["action"]["type"] == "add_todo"
    w_todo = walk_res.json()["todo"]
    assert w_todo["title"] == "公园散步"
    assert w_todo["due_date"] == expected_tomorrow

    # Romanized Hokkien/Singlish phrase adapts offline too
    hokkien_parsed = app.assistant.parse_todo_text("mia zai jiah ioh at Nanyang Polyclinic", language="en")
    assert hokkien_parsed["title"] == "Take medicine" or "medicine" in hokkien_parsed["title"].lower()
    assert hokkien_parsed["where"] == "Nanyang Polyclinic"

    # Switching across English, Malay, Tamil, and back to Chinese translates BOTH tasks cleanly
    en_todos = client.post("/api/language", json={"language": "en"}).json()["todos"]
    assert next(t for t in en_todos if t["id"] == c_todo["id"])["title"] == "Dental appointment"
    assert next(t for t in en_todos if t["id"] == c_todo["id"])["where"] == "Toa Payoh Polyclinic"
    assert next(t for t in en_todos if t["id"] == w_todo["id"])["title"] == "Walk in the park"

    ms_todos = client.post("/api/language", json={"language": "ms"}).json()["todos"]
    assert next(t for t in ms_todos if t["id"] == w_todo["id"])["title"] == "Berjalan di taman"

    ta_todos = client.post("/api/language", json={"language": "ta"}).json()["todos"]
    assert next(t for t in ta_todos if t["id"] == w_todo["id"])["title"] == "பூங்காவில் நடைபயிற்சி"

    zh_todos = client.post("/api/language", json={"language": "zh"}).json()["todos"]
    assert next(t for t in zh_todos if t["id"] == c_todo["id"])["title"] == "看牙医"

    # Offline arbitrary Chinese activity & seeded check-up titles also translate across all 4 languages
    for sample_title in ("编织活动", "陪孙子喝咖啡"):
        add_r = client.post(
            "/api/todos",
            json={"title": sample_title, "due_date": "15 Dec 2026", "where": "社区中心", "language": "zh"},
        )
        assert add_r.status_code == 201
        tid = add_r.json()["todo"]["id"]

        en_list = client.post("/api/language", json={"language": "en"}).json()["todos"]
        ms_list = client.post("/api/language", json={"language": "ms"}).json()["todos"]
        ta_list = client.post("/api/language", json={"language": "ta"}).json()["todos"]

        en_item = next(t for t in en_list if t["id"] == tid)
        ms_item = next(t for t in ms_list if t["id"] == tid)
        ta_item = next(t for t in ta_list if t["id"] == tid)

        # Zero untranslated CJK characters remain in task name or venue when switched to en/ms/ta
        import re as _re
        for loc in (en_item, ms_item, ta_item):
            assert not _re.search(r"[\u4e00-\u9fff]", loc["title"]), f"CJK left in title: {loc['title']}"
            assert not _re.search(r"[\u4e00-\u9fff]", loc["where"]), f"CJK left in where: {loc['where']}"

        assert en_item["where"] == "Community Centre"
        if sample_title == "编织活动":
            assert en_item["title"] == "Knitting activity"
            assert ms_item["title"] == "Aktiviti mengait"
            assert ta_item["title"] == "பின்னல் செயல்பாடு"

        # Seeded/fasting check-up phrase translates into Chinese cleanly too
        assert app.assistant.tr_todo_text("Fasting blood test & 3 highs check-up", "zh") == "空腹抽血与“三高”体检"

    # 2. transcribe_audio prompt explicitly covers Cantonese, Hokkien, Teochew, Hakka dialects
    seen_prompts: list[str] = []

    class FakeModels:
        def generate_content(self, *, model: str, contents: list[object]):
            seen_prompts.append(str(contents[0]))
            return SimpleNamespace(text="明天早上九点半去大巴窑综合诊疗所看医生")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    tr_res = client.post(
        "/api/transcribe-voice",
        files={"audio": ("hokkien.webm", b"audio bytes", "audio/webm")},
        data={"language": "auto"},
    )
    assert tr_res.status_code == 200
    assert "Cantonese" in seen_prompts[0]
    assert "Hokkien" in seen_prompts[0]
    assert "Teochew" in seen_prompts[0]
    assert "Hakka" in seen_prompts[0]


def test_unclear_or_nonsense_prompt_asks_to_repeat(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    for unclear_input in (
        "",
        "   ",
        "...",
        "uh hmm",
        "asdfghjkl",
        "purple elephant microwave toaster",
        "this makes no sense",
        "check the purple shoe",
        "what do you call that thing",
    ):
        res = client.post("/api/ask", json={"question": unclear_input, "language": "en"})
        assert res.status_code == 200
        body = res.json()
        assert body.get("needs_repeat") is True
        assert body.get("action") is None
        assert body.get("ranked_benefits") == []
        assert "repeat" in body["heading"].lower()
        assert "repeat" in body["spoken_summary"].lower()

    # Localized repeat requests across zh, ms, ta
    zh_rep = client.post("/api/ask", json={"question": "嗯嗯啊", "language": "zh"}).json()
    assert zh_rep.get("needs_repeat") is True
    assert "再说一次" in zh_rep["heading"]

    zh_weather_chat = client.post("/api/ask", json={"question": "今天天气看起来怎么样", "language": "zh"}).json()
    assert zh_weather_chat.get("needs_repeat") is True
    assert zh_weather_chat.get("action") is None

    ms_rep = client.post("/api/ask", json={"question": "blah blah", "language": "ms"}).json()
    assert ms_rep.get("needs_repeat") is True
    assert "ulang" in ms_rep["heading"].lower()

    ta_rep = client.post("/api/ask", json={"question": "???", "language": "ta"}).json()
    assert ta_rep.get("needs_repeat") is True
    assert "மீண்டும்" in ta_rep["heading"]

    # Smart-parse todo also rejects noise cleanly instead of adding gibberish as a task
    bad_todo = client.post("/api/todos", json={"title": "asdfghjkl", "smart_parse": True, "language": "en"})
    assert bad_todo.status_code == 400
    assert "repeat" in bad_todo.json()["error"].lower()

    # Gemini returning needs_repeat=true preserves repeat card without unrelated benefits
    class FakeModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "heading": "Sorry, could you repeat that, Uncle Teo?",
                        "items": [{"lead": "Unclear message", "text": "Please say that again slowly."}],
                        "spoken_summary": "Sorry Uncle Teo, could you repeat that?",
                        "needs_repeat": True,
                        "action": None,
                    }
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FakeModels()))
    g_rep = client.post("/api/ask", json={"question": "flibble wibble zorp"})
    assert g_rep.status_code == 200
    assert g_rep.json().get("needs_repeat") is True
    assert g_rep.json().get("ranked_benefits") == []
    assert "repeat" in g_rep.json()["heading"].lower()


def test_milestone_1_client_server_auth_sync_and_error_handling(tmp_path: Path) -> None:
    client = _client(tmp_path)
    js_text = client.get("/static/js/app.js").text
    assert "serverLoggedIn === false" in js_text
    assert "saveLoginState(false)" in js_text
    assert "logout_error_toast" in js_text
    assert "profile_update_error" in js_text

    gitignore_text = (Path(__file__).resolve().parent.parent / ".gitignore").read_text(encoding="utf-8")
    assert "data/store.json" in gitignore_text


def test_milestone_1_dynamic_profile_benefits_and_offline_assistant(tmp_path: Path) -> None:
    from datetime import date

    from app.benefits import evaluate_benefits

    client = _client(tmp_path)

    # Sign in as Auntie Mei Ling (age 68, Merdeka Generation, 3-room flat, Ang Mo Kio Polyclinic)
    login_res = client.post("/api/auth/singpass", json={"persona_id": "tan"})
    assert login_res.status_code == 200
    assert login_res.json()["profile"]["preferred_clinic"] == "Ang Mo Kio Polyclinic"

    qa_ben = client.post("/api/ask", json={"question": "What benefits can I get?", "language": "en"})
    assert qa_ben.status_code == 200
    ben_body = qa_ben.json()
    joined_ben = " ".join(f"{it['lead']} {it['text']}" for it in ben_body["items"])
    assert "Merdeka Generation" in joined_ben
    assert "Pioneer" not in joined_ben

    qa_doc = client.post("/api/ask", json={"question": "When is my doctor appointment?", "language": "en"})
    assert qa_doc.status_code == 200
    doc_text = " ".join(f"{it['lead']} {it['text']}" for it in qa_doc.json()["items"])
    assert "Merdeka Generation" in doc_text
    assert "Pioneer Generation" not in doc_text

    # Update profile to younger senior in private/5-room flat (< 65 yrs -> no $500/mo payout yet, GST $250)
    upd = client.put(
        "/api/profile",
        json={
            "age": 60,
            "tier": "Majulah",
            "home": "5-room flat",
            "preferred_clinic": "Jurong Polyclinic",
        },
    )
    assert upd.status_code == 200
    young_ben = client.post("/api/ask", json={"question": "What benefits can I get?", "language": "en"}).json()
    young_text = " ".join(f"{it['lead']} {it['text']}" for it in young_ben["items"])
    assert "CHAS Green / Orange" in young_text
    assert "Available from age 65" in young_text
    assert "$500" not in young_text
    assert "$250" in young_text

    # Future reference date + custom clinic parameterizes Healthier SG & annual payout dates dynamically
    future_eval = evaluate_benefits(
        {"age": 60, "tier": "Majulah", "home": "5-room flat", "preferred_clinic": "Jurong Polyclinic"},
        ref_date=date(2028, 3, 1),
    )
    healthier = next(c for c in future_eval["categories"]["medihealth"] if c["id"] == "healthier-sg")
    assert healthier["suggested_todo"]["where"] == "Jurong Polyclinic"
    assert "2028" in healthier["suggested_todo"]["due_date"]
    chas_card = future_eval["categories"]["chas"][0]
    assert chas_card["date_value"] == "31 Dec 2029"


def test_milestone_1_repository_isolation_and_singpass_oidc(monkeypatch, tmp_path: Path) -> None:
    import app.auth

    db_file = tmp_path / "ganma_multi.db"
    db_url = f"sqlite:///{db_file.as_posix()}"

    monkeypatch.setenv("SINGPASS_CLIENT_ID", "ganma-test-client")
    monkeypatch.setenv("SINGPASS_REDIRECT_URI", "https://ganma.example.com/api/auth/singpass/callback")
    monkeypatch.setenv("SINGPASS_ISSUER", "https://stg-id.singpass.gov.sg")
    monkeypatch.setenv("SINGPASS_DEMO_MODE", "true")

    app_instance = create_app(database_url=db_url)
    client_a = TestClient(app_instance)
    client_b = TestClient(app_instance)

    # Auth config endpoint reflects configured OIDC + demo mode
    cfg = client_a.get("/api/auth/config").json()
    assert cfg == {"demo_mode": True, "oidc_configured": True}

    # Start OIDC PKCE login for Client A
    start_res = client_a.get("/api/auth/singpass/login?format=json")
    assert start_res.status_code == 200
    auth_url = start_res.json()["authorize_url"]
    state_val = start_res.json()["state"]
    assert "code_challenge=" in auth_url
    assert "code_challenge_method=S256" in auth_url

    def fake_complete_login(self, code: str, code_verifier: str):
        assert code == "auth-code-123"
        assert len(code_verifier) >= 20
        return app.auth.normalize_myinfo_claims(
            {
                "sub": "u-pioneer-888",
                "uinfin": "S1948888Z",
                "name": "LIM AH KOW",
                "dob": "1948-04-12",
                "sex": "M",
                "housingtype": "3-room flat",
            }
        )

    monkeypatch.setattr(app.auth.SingpassOIDCClient, "complete_login", fake_complete_login)
    cb_res = client_a.get(f"/api/auth/singpass/callback?code=auth-code-123&state={state_val}&format=json")
    assert cb_res.status_code == 200
    cb_data = cb_res.json()
    assert cb_data["auth"]["logged_in"] is True
    assert cb_data["auth"]["method"] == "singpass_oidc"
    assert cb_data["auth"]["nric_masked"] == "SXXXX888Z"
    assert cb_data["profile"]["tier"] == "Pioneer Generation"

    # Multi-user isolation: Client A adds a todo; Client B's persistent state in SQLite stays isolated
    client_a.post("/api/todos", json={"title": "Private OIDC User Task"})
    a_titles = [t["title"] for t in client_a.get("/api/state").json()["todos"]]
    b_titles = [t["title"] for t in client_b.get("/api/state").json()["todos"]]
    assert "Private OIDC User Task" in a_titles
    assert "Private OIDC User Task" not in b_titles

    # Disabling SINGPASS_DEMO_MODE locks out demo login endpoint
    monkeypatch.setenv("SINGPASS_DEMO_MODE", "false")
    blocked = client_b.post("/api/auth/singpass", json={"persona_id": "teo"})
    assert blocked.status_code == 403


# ---------------------------------------------------------------------------
# Milestone 3.3: recurring check-ups
# ---------------------------------------------------------------------------


def test_next_due_date_rules() -> None:
    from datetime import datetime

    from app.storage import next_due_date

    done_on = datetime(2026, 12, 8)
    assert next_due_date("15 Jan 2027", "Every 6 months", done_on) == "15 Jul 2027"
    assert next_due_date("Friday, 15 January 2027", "Monthly", done_on) == "15 Feb 2027"
    assert next_due_date("15 Jan 2027, 9:30 AM", "Weekly", done_on) == "22 Jan 2027, 9:30 AM"
    # 31 Jan + 1 month clamps to the end of February
    assert next_due_date("31 Jan 2027", "Monthly", done_on) == "28 Feb 2027"
    assert next_due_date("15 Jan 2027", "Every year", done_on) == "15 Jan 2028"
    # No real date ("Soon") -> count from the day it was done
    assert next_due_date("Soon", "Every 2 weeks", done_on) == "22 Dec 2026"
    # Overdue task never gets a date in the past
    assert next_due_date("1 Jan 2026", "Every 3 months", done_on) == "1 Jan 2027"
    # One-time tasks are left alone
    assert next_due_date("15 Jan 2027", "One-time", done_on) == "15 Jan 2027"


def test_recurring_todo_creates_next_and_undo_removes_it(tmp_path: Path) -> None:
    from datetime import datetime, timedelta

    from app.storage import next_due_date

    client = _client(tmp_path)
    due = datetime.now() + timedelta(days=10)
    due_text = f"{due.day} {due:%b %Y}"
    created = client.post(
        "/api/todos",
        json={"title": "Eye check-up", "due_date": due_text, "where": "Polyclinic", "frequency": "Monthly"},
    )
    assert created.status_code == 201
    todo_id = created.json()["todo"]["id"]

    # Tick done -> next occurrence is created one month later
    done = client.post(f"/api/todos/{todo_id}/done").json()
    assert done["todo"]["done"] is True
    nxt = done["next_todo"]
    assert nxt is not None
    assert nxt["done"] is False
    assert nxt["frequency"] == "Monthly"
    assert nxt["where"] == "Polyclinic"
    assert nxt["due_date"] == next_due_date(due_text, "Monthly")
    # It is due in ~40 days, so it stays hidden until 1 month before then.
    assert nxt["hidden"] is True
    open_copies = [t for t in done["todos"] if t["title"] == "Eye check-up" and not t.get("done")]
    assert len(open_copies) == 0
    assert len(_stored_open_copies(tmp_path, "Eye check-up")) == 1

    # Untick (mistake) -> the auto-created next one is removed again
    undone = client.post(f"/api/todos/{todo_id}/done").json()
    assert undone["todo"]["done"] is False
    assert undone["next_todo"] is None
    assert [t["title"] for t in undone["todos"]].count("Eye check-up") == 1
    assert len(_stored_open_copies(tmp_path, "Eye check-up")) == 1

    # Tick again -> exactly one next occurrence, no duplicates
    client.post(f"/api/todos/{todo_id}/done")
    assert len(_stored_open_copies(tmp_path, "Eye check-up")) == 1


def _stored_open_copies(tmp_path: Path, title: str) -> list[dict]:
    """Not-done to-dos with this title as saved in the store, hidden ones included."""
    import json

    data = json.loads((tmp_path / "store.json").read_text(encoding="utf-8"))
    return [t for t in data["todos"] if t["title"] == title and not t.get("done")]


def test_reappear_date_and_visibility_rules() -> None:
    from datetime import date

    from app.storage import reappear_date, todo_visible, visible_todos

    assert reappear_date("15 Jul 2027") == date(2027, 6, 15)
    assert reappear_date("15 Jul 2027, 9:30 AM") == date(2027, 6, 15)
    assert reappear_date("31 Mar 2027") == date(2027, 2, 28)  # clamped to end of Feb
    assert reappear_date("15 Jan 2027") == date(2026, 12, 15)  # crosses the year
    assert reappear_date("Soon") is None

    hidden = {"id": "a", "show_from": "2027-06-15"}
    assert todo_visible(hidden, date(2027, 6, 14)) is False
    assert todo_visible(hidden, date(2027, 6, 15)) is True
    assert todo_visible({"id": "b"}, date(2027, 1, 1)) is True  # no show_from -> always shown
    assert todo_visible({"id": "c", "show_from": "not a date"}, date(2027, 1, 1)) is True
    assert [t["id"] for t in visible_todos([hidden, {"id": "b"}], date(2027, 1, 1))] == ["b"]


def test_ticked_3highs_checkup_hides_next_until_one_month_before(tmp_path: Path) -> None:
    from datetime import date, datetime

    from app.storage import next_due_date, reappear_date

    client = _client(tmp_path)
    # Seed check-up for 3 highs, every 6 months
    done = client.post("/api/todos/todo-3highs/done")
    assert done.status_code == 200
    body = done.json()
    nxt = body["next_todo"]
    expected_due = next_due_date("15 Jan 2027", "Every 6 months")
    assert nxt["due_date"] == expected_due
    show = reappear_date(expected_due)
    assert nxt["show_from"] == show.isoformat()
    assert nxt["show_from_label"] == f"{show.day} {show:%b %Y}"

    if show > datetime.now().date():
        # Not visible yet: missing from every to-do list the app receives
        assert nxt["hidden"] is True
        assert all(t["id"] != nxt["id"] for t in body["todos"])
        assert all(t["id"] != nxt["id"] for t in client.get("/api/state").json()["todos"])

        # Can't be ticked while hidden, so no chain of future check-ups can be created
        spam = client.post(f"/api/todos/{nxt['id']}/done")
        assert spam.status_code == 404
        assert len(_stored_open_copies(tmp_path, "Health check-up for 3 highs")) == 1


def test_hidden_recurring_todo_reappears_one_month_before(tmp_path: Path) -> None:
    import json
    from datetime import date, timedelta

    client = _client(tmp_path)
    client.get("/api/state")  # creates the store file
    path = tmp_path / "store.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    today = date.today()
    base = {"title": "Eye check-up", "frequency": "Every 6 months", "tags": [], "where": "Polyclinic", "reminded": False, "done": False}
    data["todos"][:0] = [
        {**base, "id": "todo-waiting", "due_date": "Soon", "show_from": (today + timedelta(days=1)).isoformat()},
        {**base, "id": "todo-back", "due_date": "Soon", "show_from": today.isoformat()},
    ]
    path.write_text(json.dumps(data), encoding="utf-8")

    ids = [t["id"] for t in client.get("/api/state").json()["todos"]]
    assert "todo-waiting" not in ids  # reappears tomorrow
    assert "todo-back" in ids  # its 1-month window starts today
    assert client.post("/api/todos/todo-back/done").status_code == 200


def test_one_time_todo_does_not_repeat(tmp_path: Path) -> None:
    client = _client(tmp_path)
    created = client.post("/api/todos", json={"title": "Collect spectacles", "due_date": "Tomorrow"})
    todo_id = created.json()["todo"]["id"]
    done = client.post(f"/api/todos/{todo_id}/done").json()
    assert done["todo"]["done"] is True
    assert done["next_todo"] is None


# ---------------------------------------------------------------------------
# Milestone 3.2: background Web Push reminders
# ---------------------------------------------------------------------------

FAKE_SUB = {
    "endpoint": "https://fcm.googleapis.com/fcm/send/test-device-1",
    "keys": {"p256dh": "BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM", "auth": "tBHItJI5svbpez7KI4CCXg"},
}


def _push_env(monkeypatch) -> None:
    from app.push import generate_vapid_keys

    keys = generate_vapid_keys()
    monkeypatch.setenv("VAPID_PUBLIC_KEY", keys["public_key"])
    monkeypatch.setenv("VAPID_PRIVATE_KEY", keys["private_key"])
    monkeypatch.delenv("CRON_SECRET", raising=False)
    monkeypatch.delenv("VERCEL", raising=False)


def _fake_sender(monkeypatch, result: str = "sent") -> list:
    import app.push as push

    calls: list = []

    def fake(subscription, payload):
        calls.append((subscription, payload))
        return result

    monkeypatch.setattr(push, "send_web_push", fake)
    return calls


def test_vapid_keys_are_valid_for_signing() -> None:
    import base64

    from py_vapid import Vapid

    from app.push import generate_vapid_keys

    keys = generate_vapid_keys()
    public_raw = base64.urlsafe_b64decode(keys["public_key"] + "==")
    assert len(public_raw) == 65 and public_raw[0] == 4  # uncompressed P-256 point
    vapid = Vapid.from_string(keys["private_key"])
    headers = vapid.sign({"sub": "mailto:test@example.com", "aud": "https://fcm.googleapis.com"})
    assert "Authorization" in headers or "authorization" in headers


def test_push_public_key_subscribe_and_unsubscribe(tmp_path: Path, monkeypatch) -> None:
    _push_env(monkeypatch)
    client = _client(tmp_path)

    key = client.get("/api/push/public-key").json()
    assert key["enabled"] is True
    assert key["public_key"]

    bad = client.post("/api/push/subscribe", json={"endpoint": "not-a-url"})
    assert bad.status_code == 400

    ok = client.post("/api/push/subscribe", json=FAKE_SUB)
    assert ok.status_code == 201
    # Subscribing the same device twice doesn't duplicate it
    client.post("/api/push/subscribe", json=FAKE_SUB)
    subs = client.get("/api/state").json().get("push_subscriptions", [])
    assert [s["endpoint"] for s in subs] == [FAKE_SUB["endpoint"]]

    gone = client.post("/api/push/unsubscribe", json={"endpoint": FAKE_SUB["endpoint"]}).json()
    assert gone["removed"] is True
    assert client.get("/api/state").json().get("push_subscriptions", []) == []


def test_due_reminder_is_pushed_once_even_when_app_closed(tmp_path: Path, monkeypatch) -> None:
    import time

    _push_env(monkeypatch)
    calls = _fake_sender(monkeypatch)
    client = _client(tmp_path)
    client.post("/api/push/subscribe", json=FAKE_SUB)

    due_now = client.post("/api/todos", json={"title": "Take medicine", "due_date": "Today", "where": "Home"}).json()["todo"]
    later = client.post("/api/todos", json={"title": "Dental check", "due_date": "Soon"}).json()["todo"]

    # One reminder is already due (JS sends milliseconds), one is in an hour
    r1 = client.post(f"/api/todos/{due_now['id']}/remind", json={"remind_at": "Now", "remind_at_ts": (time.time() - 5) * 1000})
    assert r1.json()["todo"]["remind_at_ts"] > 0
    client.post(f"/api/todos/{later['id']}/remind", json={"remind_at": "Later", "remind_at_ts": (time.time() + 3600) * 1000})

    first = client.post("/api/push/dispatch").json()
    assert first == {"due": 1, "sent": 1, "failed": 0, "removed": 0}
    sub, payload = calls[0]
    assert sub["endpoint"] == FAKE_SUB["endpoint"]
    assert "Take medicine" in payload["body"]
    assert payload["route"] == "todos"
    assert payload["tag"] == f"todo-{due_now['id']}"

    # Running the scheduler again does NOT send it twice, and the future one waits
    second = client.post("/api/push/dispatch").json()
    assert second["due"] == 0
    assert len(calls) == 1


def test_reminder_turned_off_or_done_is_not_pushed(tmp_path: Path, monkeypatch) -> None:
    import time

    _push_env(monkeypatch)
    calls = _fake_sender(monkeypatch)
    client = _client(tmp_path)
    client.post("/api/push/subscribe", json=FAKE_SUB)
    past = (time.time() - 5) * 1000

    off = client.post("/api/todos", json={"title": "Turned off"}).json()["todo"]
    client.post(f"/api/todos/{off['id']}/remind", json={"remind_at": "Now", "remind_at_ts": past})
    client.post(f"/api/todos/{off['id']}/remind")  # toggle off again

    done = client.post("/api/todos", json={"title": "Already done"}).json()["todo"]
    client.post(f"/api/todos/{done['id']}/remind", json={"remind_at": "Now", "remind_at_ts": past})
    client.post(f"/api/todos/{done['id']}/done")

    result = client.post("/api/push/dispatch").json()
    assert result["sent"] == 0
    assert calls == []


def test_expired_subscription_is_removed(tmp_path: Path, monkeypatch) -> None:
    import time

    _push_env(monkeypatch)
    _fake_sender(monkeypatch, result="gone")  # browser unsubscribed -> push service says 410
    client = _client(tmp_path)
    client.post("/api/push/subscribe", json=FAKE_SUB)
    todo = client.post("/api/todos", json={"title": "Collect medicine"}).json()["todo"]
    client.post(f"/api/todos/{todo['id']}/remind", json={"remind_at": "Now", "remind_at_ts": (time.time() - 5) * 1000})

    result = client.post("/api/push/dispatch").json()
    assert result["removed"] == 1
    assert client.get("/api/state").json().get("push_subscriptions", []) == []


def test_dispatch_requires_cron_secret_when_set(tmp_path: Path, monkeypatch) -> None:
    _push_env(monkeypatch)
    _fake_sender(monkeypatch)
    monkeypatch.setenv("CRON_SECRET", "s3cret-value")
    client = _client(tmp_path)
    assert client.post("/api/push/dispatch").status_code == 401
    assert client.post("/api/push/dispatch", headers={"Authorization": "Bearer wrong"}).status_code == 401
    ok = client.get("/api/push/dispatch", headers={"Authorization": "Bearer s3cret-value"})
    assert ok.status_code == 200


def test_push_test_endpoint(tmp_path: Path, monkeypatch) -> None:
    _push_env(monkeypatch)
    calls = _fake_sender(monkeypatch)
    client = _client(tmp_path)
    client.post("/api/push/subscribe", json=FAKE_SUB)
    result = client.post("/api/push/test").json()
    assert result["sent"] == 1 and result["devices"] == 1
    assert "working" in calls[0][1]["body"]


def test_bad_reminder_time_is_ignored(tmp_path: Path) -> None:
    client = _client(tmp_path)
    todo = client.post("/api/todos", json={"title": "Check"}).json()["todo"]
    res = client.post(f"/api/todos/{todo['id']}/remind", json={"remind_at": "Tomorrow 9:00 AM", "remind_at_ts": "nonsense"})
    assert res.status_code == 200
    assert res.json()["todo"]["reminded"] is True
    assert "remind_at_ts" not in res.json()["todo"]

# ---------------------------------------------------------------------------
# Milestone 5: hotline hours, Silver Support, official links, i18n polish
# ---------------------------------------------------------------------------


def test_hotline_status_in_singapore_time() -> None:
    from datetime import datetime, timezone

    from app.hotline_hours import SG_TZ, hotline_status

    monday_10am = datetime(2026, 12, 7, 10, 0, tzinfo=SG_TZ)
    monday_8pm = datetime(2026, 12, 7, 20, 0, tzinfo=SG_TZ)
    saturday_10am = datetime(2026, 12, 12, 10, 0, tzinfo=SG_TZ)
    sunday_10am = datetime(2026, 12, 13, 10, 0, tzinfo=SG_TZ)

    # CPF: Mon-Fri 8.30am-5.30pm
    assert hotline_status("1800 227 1188", monday_10am) == "open"
    assert hotline_status("1800 227 1188", monday_8pm) == "closed"
    assert hotline_status("1800 227 1188", saturday_10am) == "closed"
    # AIC: also Saturday mornings, and weekday evenings until 8.30pm
    assert hotline_status("1800 650 6060", saturday_10am) == "open"
    assert hotline_status("1800 650 6060", monday_8pm) == "open"
    assert hotline_status("1800 650 6060", sunday_10am) == "closed"
    # ComCare: every day 7am to midnight
    assert hotline_status("1800 222 0000", sunday_10am) == "open"
    # 24-hour lines
    for number in ("995", "999", "1799", "1767"):
        assert hotline_status(number, sunday_10am) == "always"
    # Unknown numbers get no badge
    assert hotline_status("6355 3000", monday_10am) is None
    # A UTC time is converted to Singapore time first (02:00 UTC = 10:00 SGT)
    monday_2am_utc = datetime(2026, 12, 7, 2, 0, tzinfo=timezone.utc)
    assert hotline_status("1800 227 1188", monday_2am_utc) == "open"


def test_hotlines_in_state_have_status_and_translated_hours(tmp_path: Path) -> None:
    client = _client(tmp_path)
    state = client.get("/api/state").json()
    hotlines = state["hotlines"]
    cpf = next(h for h in hotlines["my_benefits"] if h["number"] == "1800 227 1188")
    assert cpf["open_status"] in ("open", "closed")
    assert "Mon–Fri" in cpf["hours"]
    assert all(e["open_status"] == "always" for e in hotlines["emergency"])

    res = client.post("/api/language", json={"language": "zh"})
    assert res.status_code == 200
    state_zh = client.get("/api/state").json()
    cpf_zh = next(h for h in state_zh["hotlines"]["my_benefits"] if h["number"] == "1800 227 1188")
    assert "周一至周五" in cpf_zh["hours"]


def test_silver_support_for_hdb_senior() -> None:
    from datetime import date

    from app.benefits import evaluate_benefits

    result = evaluate_benefits({"age": 77, "home": "2-room flat"}, ref_date=date(2026, 12, 8))
    silver = next(b for b in result["categories"]["govbenefits"] if b["id"] == "silver-support")
    assert silver["eligible"] is True
    assert silver["status_badge"] == "May qualify"
    assert silver["amount"] == "$540–$1,080 every 3 months"
    assert silver["link"].startswith("https://www.cpf.gov.sg/")
    assert any(b["id"] == "silver-support" for b in result["ranked"])

    three_room = evaluate_benefits({"age": 68, "home": "3-room flat"}, ref_date=date(2026, 12, 8))
    silver3 = next(b for b in three_room["categories"]["govbenefits"] if b["id"] == "silver-support")
    assert silver3["amount"] == "$430–$860 every 3 months"


def test_silver_support_not_for_young_or_private_home() -> None:
    from datetime import date

    from app.benefits import evaluate_benefits

    for profile in ({"age": 60, "home": "3-room flat"}, {"age": 75, "home": "Private condo"}):
        result = evaluate_benefits(profile, ref_date=date(2026, 12, 8))
        silver = next(b for b in result["categories"]["govbenefits"] if b["id"] == "silver-support")
        assert silver["eligible"] is False
        assert all(b["id"] != "silver-support" for b in result["ranked"])


def test_every_benefit_has_official_link() -> None:
    from datetime import date
    from urllib.parse import urlparse

    from app.benefits import evaluate_benefits

    for profile in ({"age": 77, "home": "2-room flat"}, {"age": 68, "home": "3-room flat"}, {"age": 55, "home": "Private condo"}):
        result = evaluate_benefits(profile, ref_date=date(2026, 12, 8))
        for items in result["categories"].values():
            for item in items:
                host = urlparse(item["link"]).hostname or ""
                assert item["link"].startswith("https://"), item["id"]
                assert host.endswith(".gov.sg") or host.endswith("chas.sg"), item["id"]


def test_silver_support_translated() -> None:
    from datetime import date

    from app.benefits import evaluate_benefits

    for lang, title in (("zh", "乐龄补助计划"), ("ms", "Skim Sokongan Perak"), ("ta", "சில்வர் சப்போர்ட் திட்டம்")):
        result = evaluate_benefits({"age": 77, "home": "2-room flat"}, language=lang, ref_date=date(2026, 12, 8))
        silver = next(b for b in result["categories"]["govbenefits"] if b["id"] == "silver-support")
        assert silver["title"] == title
        assert "every 3 months" not in silver["amount"]
        assert all(step and "CPF checks" not in step for step in silver["how_to_claim"])


def test_sample_letter_todo_dates_have_no_english_words() -> None:
    from app.i18n import SAMPLE_LETTER_TRANSLATIONS
    from app.storage import _parse_due_date

    for letter in SAMPLE_LETTER_TRANSLATIONS.values():
        for lang in ("zh", "ms", "ta"):
            todo = (letter.get(lang) or {}).get("suggested_todo") or {}
            due = todo.get("due_date", "")
            assert " AM" not in due and " PM" not in due and not due.startswith("From"), (lang, due)
            if lang in ("ms", "ta") and ":" in due:
                # Repeating appointments must stay readable by the date parser
                assert _parse_due_date(due) is not None, (lang, due)


def test_push_with_old_key_is_treated_as_gone(monkeypatch) -> None:
    import pywebpush

    from app import push

    class FakeResponse:
        status_code = 401
        text = ""

    def fake_webpush(**kwargs):
        raise pywebpush.WebPushException("Push failed: 401 Unauthorized", response=FakeResponse())

    monkeypatch.setattr(push, "get_vapid_keys", lambda: {"private_key": "x", "public_key": "y"})
    monkeypatch.setattr(pywebpush, "webpush", fake_webpush)
    sub = {"endpoint": "https://example.invalid/push/1", "keys": {"p256dh": "a", "auth": "b"}}
    assert push.send_web_push(sub, {"title": "t"}) == "gone"


def test_english_does_not_drift_to_chinese_and_stt_hint(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    # Minority CJK in an otherwise English sentence must stay English; true Chinese still detects as zh
    assert app.assistant.detect_text_language("Can you remind me to go 大巴窑 clinic tomorrow?", fallback="en") == "en"
    assert app.assistant.detect_text_language("我能领什么福利？", fallback="en") == "zh"
    assert app.assistant.detect_text_language("看牙医", fallback="en") == "zh"

    # Gemini accidentally returning Chinese for an English query is rejected in favor of clean English
    class DriftingModels:
        def generate_content(self, *, model: str, contents: object):
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "您可以享有的福利",
                    "items": [{"lead": "CHAS", "text": "建国一代卡"}],
                    "spoken_summary": "您可以享有建国一代卡。",
                    "action": None,
                }, ensure_ascii=False)
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=DriftingModels()))
    client = _client(tmp_path)
    res = client.post("/api/ask", json={"question": "What benefits can I get?", "language": "en"})
    assert res.status_code == 200
    body = res.json()
    assert body["detected_language"] == "en"
    assert body["source"] == "assistant"
    assert "Here’s what you can get" in body["heading"]

    parsed_en = app.assistant.parse_todo_text("Collect medicine tomorrow at 10am", language="en")
    assert parsed_en["title"] == "Collect medicine"

    # /api/transcribe-voice passes ui_language hint to guard English/Singlish & GanMa from turning into Chinese
    seen_prompts: list[str] = []

    class TranscribeModels:
        def generate_content(self, *, model: str, contents: list[object]):
            seen_prompts.append(str(contents[0]))
            return SimpleNamespace(text="GanMa open scan")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=TranscribeModels()))
    tr = client.post(
        "/api/transcribe-voice",
        files={"audio": ("ask.webm", b"audio bytes", "audio/webm")},
        data={"language": "auto", "ui_language": "en"},
    )
    assert tr.status_code == 200
    assert tr.json() == {"text": "GanMa open scan"}
    assert "app is currently in English" in seen_prompts[0]
    assert "Hindi" in seen_prompts[0]


def test_malay_tamil_hindi_task_format_parity(tmp_path: Path, monkeypatch) -> None:
    from datetime import datetime, timedelta
    from types import SimpleNamespace
    import json

    import app.assistant

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    client = _client(tmp_path)
    today = datetime.now().date()
    expected_tomorrow = (today + timedelta(days=1)).strftime("%d %b %Y").lstrip("0")

    # Malay conversational phrases without "saya ada..." + Malay month/time + frequency
    ms_ask = client.post(
        "/api/ask",
        json={"question": "Esok pukul 3 petang pergi Poliklinik Toa Payoh untuk ambil ubat", "language": "ms"},
    )
    assert ms_ask.status_code == 200
    assert ms_ask.json()["action"]["type"] == "add_todo"
    assert ms_ask.json()["todo"]["due_date"] == f"{expected_tomorrow}, 3:00 PM"
    assert ms_ask.json()["todo"]["where"] == "Poliklinik Toa Payoh"
    assert "Ambil ubat" in ms_ask.json()["todo"]["title"]

    ms_parse = client.post(
        "/api/todos/parse",
        json={"text": "Bayar bil elektrik setiap bulan di AXS", "language": "ms", "today": "2026-12-09"},
    )
    assert ms_parse.status_code == 200
    assert ms_parse.json()["todo"] == {
        "title": "Bayar bil elektrik",
        "due_date": "",
        "where": "AXS",
        "frequency": "Monthly",
        "tags": ["Bill"],
    }

    ms_date = client.post(
        "/api/todos/parse",
        json={"text": "Jumpa doktor gigi 15 Januari 2027 jam 9.30 pagi di Poliklinik Nanyang", "language": "ms", "today": "2026-12-09"},
    )
    assert ms_date.status_code == 200
    assert ms_date.json()["todo"]["title"] == "Jumpa doktor gigi"
    assert ms_date.json()["todo"]["due_date"] == "15 Jan 2027, 9:30 AM"
    assert ms_date.json()["todo"]["where"] == "Poliklinik Nanyang"
    assert ms_date.json()["todo"]["tags"] == ["Dental"]

    # Tamil spoken phrasing, dotted clock time, and case-suffixed locations
    ta_ask = client.post(
        "/api/ask",
        json={"question": "நாளை காலை 9.30 மணிக்கு மருத்துவமனைக்குச் செல்ல வேண்டும்", "language": "ta"},
    )
    assert ta_ask.status_code == 200
    assert ta_ask.json()["action"]["type"] == "add_todo"
    assert ta_ask.json()["todo"]["due_date"] == f"{expected_tomorrow}, 9:30 AM"
    assert ta_ask.json()["todo"]["where"] == "மருத்துவமனை"

    ta_parse = client.post(
        "/api/todos/parse",
        json={"text": "தினமும் காலை 8 மணிக்கு மாத்திரை சாப்பிட வேண்டும்", "language": "ta", "today": "2026-12-09"},
    )
    assert ta_parse.status_code == 200
    assert ta_parse.json()["todo"]["due_date"] == "9 Dec 2026, 8:00 AM"
    assert ta_parse.json()["todo"]["frequency"] == "Daily"
    assert ta_parse.json()["todo"]["tags"] == ["Health"]

    # Hindi conversational voice input produces the exact same structured task format
    hi_ask = client.post(
        "/api/ask",
        json={"question": "कल शाम 3 बजे पॉलीक्लिनिक में दांतों का चेकअप है", "language": "en"},
    )
    assert hi_ask.status_code == 200
    hi_body = hi_ask.json()
    assert hi_body["detected_language"] == "hi"
    assert hi_body["action"]["type"] == "add_todo"
    assert hi_body["todo"]["due_date"] == f"{expected_tomorrow}, 3:00 PM"
    assert hi_body["todo"]["where"] == "पॉलीक्लिनिक"
    assert hi_body["todo"]["tags"] == ["Dental"]

    hi_parse = client.post(
        "/api/todos/parse",
        json={"text": "हर दिन सुबह 8 बजे दवाई लेनी है", "language": "en", "today": "2026-12-09"},
    )
    assert hi_parse.status_code == 200
    assert hi_parse.json()["todo"]["due_date"] == "9 Dec 2026, 8:00 AM"
    assert hi_parse.json()["todo"]["frequency"] == "Daily"

    # parse_todo_text uses Gemini even for short Chinese/Malay inputs (<= 3 space-separated tokens)
    called_inputs: list[str] = []

    class TodoModels:
        def generate_content(self, *, model: str, contents: str):
            called_inputs.append(contents)
            return SimpleNamespace(
                text=json.dumps({
                    "title": "公园散步",
                    "due_date": "10 Dec 2026",
                    "where": "公园",
                    "frequency": "One-time",
                    "tags": [],
                }, ensure_ascii=False)
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=TodoModels()))
    zh_short = app.assistant.parse_todo_text("明天去公园散步", language="zh")
    assert len(called_inputs) == 1
    assert zh_short["title"] == "公园散步"


def test_letter_tts_clarity_and_mic_js_fixes(tmp_path: Path) -> None:
    client = _client(tmp_path)
    js_text = client.get("/static/js/app.js").text
    assert "buildLetterSpeechText" in js_text
    assert "splitSpeechSegments" in js_text
    assert "pickSpeechVoice" in js_text
    assert "letter_speech_main" in js_text
    assert 'formData.append("ui_language", appState.data.language || "en")' in js_text
    assert "speakText(data.spoken_summary, null, data.detected_language" in js_text
    assert "activeRecognition.continuous = Boolean(globalMode && holdToTalk)" in js_text
    assert "voiceRecordProgressWrap" in js_text
    assert "historyPayload" in js_text
    assert "home-quick-actions" not in js_text
    assert 'data-nav="scan"' in js_text
    assert 'data-nav="hotlines"' in js_text


def test_milestone_2_multi_turn_general_info_and_normalization(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    # 1. /api/extract-todo alias works alongside /api/todos/parse
    ex_res = client.post(
        "/api/extract-todo",
        json={"text": "Remind me to see the eye doctor tomorrow at 2pm", "language": "en", "today": "2026-12-09"},
    )
    assert ex_res.status_code == 200
    assert ex_res.json()["todo"]["due_date"] == "10 Dec 2026, 2:00 PM"

    # 2. normalize_lang inside analyze_letter & answer_question handles uppercase/unknown language safely
    seen_letter_prompts: list[str] = []

    class LetterModels:
        def generate_content(self, *, model: str, contents: list[object]):
            seen_letter_prompts.append(str(contents[0]))
            return SimpleNamespace(
                text=json.dumps({
                    "sender": "Toa Payoh Polyclinic",
                    "dated": "18 Dec 2026",
                    "letter_type": "Appointment notice",
                    "in_short": "Check-up on 15 Jan 2027.",
                    "steps": ["Fast after 10pm."],
                    "important": "Arrive 15 mins early.",
                    "scam_check": {"status": "safe", "label": "Verified", "note": "Official."},
                    "key_info": [{"label": "When", "value": "15 Jan 2027"}],
                    "suggested_todo": {"title": "Check-up", "due_date": "15 Jan 2027", "where": "Toa Payoh Polyclinic", "frequency": "One-time", "tags": ["Health"]},
                })
            )

    import io
    from PIL import Image

    img_buf = io.BytesIO()
    Image.new("RGB", (64, 64), (255, 255, 255)).save(img_buf, format="PNG")
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=LetterModels()))
    app.assistant.analyze_letter(file_bytes=img_buf.getvalue(), filename="letter.png", content_type="image/png", language="ZH")
    assert len(seen_letter_prompts) == 1
    assert "Simplified Chinese" in seen_letter_prompts[0]

    # 3. General everyday senior info queries stay Q&A without hijacking into todo or cluttering with benefits
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    for q, expected_kw in (
        ("Where is the nearest polyclinic from my house?", "polyclinic"),
        ("Where to find the TikTok app on my phone?", "tiktok"),
        ("Grocery shopping list for pandan cake?", "pandan"),
    ):
        res = client.post("/api/ask", json={"question": q, "language": "en"})
        assert res.status_code == 200
        body = res.json()
        assert body.get("action") is None
        assert body.get("needs_repeat") is not True
        assert body.get("ranked_benefits") == []
        joined = (body["heading"] + " " + " ".join(i["text"] for i in body["items"])).lower()
        assert expected_kw in joined

    # 4. Multi-turn conversational history resolves follow-up offline and forwards turns to Gemini
    followup_offline = client.post(
        "/api/ask",
        json={
            "question": "What about dental?",
            "language": "en",
            "history": [{"question": "What benefits can I get?", "heading": "Here’s what you can get", "summary": "CHAS and CPF LIFE."}],
        },
    )
    assert followup_offline.status_code == 200
    assert "dental" in followup_offline.json()["heading"].lower()

    captured_prompts: list[str] = []

    class HistoryModels:
        def generate_content(self, *, model: str, contents: str):
            captured_prompts.append(contents)
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "CHAS Dental Subsidy",
                    "items": [{"lead": "Dental", "text": "You get up to $256.50 off dental procedures."}],
                    "spoken_summary": "You get CHAS dental subsidies.",
                    "action": None,
                })
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=HistoryModels()))
    followup_ai = client.post(
        "/api/ask",
        json={
            "question": "What about dental?",
            "language": "en",
            "history": [{"question": "What benefits can I get?", "heading": "Your benefits", "summary": "CHAS Pioneer card."}],
        },
    )
    assert followup_ai.status_code == 200
    assert len(captured_prompts) == 1
    assert "What benefits can I get?" in captured_prompts[0]


def test_natural_appointment_add_todo_fallback_force_language_and_progress_css(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    # 1. Natural appointment announcement falls back to add_todo even when Gemini returns action=None
    class NullActionModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "Dental Appointment Noted",
                    "items": [{"lead": "Appointment", "text": "Dental appointment on 26 Dec 2026 at Nanyang Polyclinic."}],
                    "spoken_summary": "Noted your dental appointment.",
                    "action": None,
                })
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=NullActionModels()))
    appt_res = client.post(
        "/api/ask",
        json={
            "question": "i have a dental appointment on 26 december 2026 at nanyang polyclinc",
            "language": "en",
        },
    )
    assert appt_res.status_code == 200
    appt_data = appt_res.json()
    assert appt_data["action"]["type"] == "add_todo"
    assert appt_data["todo"]["due_date"] == "26 Dec 2026"
    assert "nanyang" in appt_data["todo"]["where"].lower()
    assert "dental" in appt_data["todo"]["title"].lower()

    # 2. force_language=True obeys UI language switch even when previous spoken question is in another language
    class TranslatedReplyModels:
        def generate_content(self, *, model: str, contents: str):
            assert "English" in contents
            assert "switched the app language" in contents.lower()
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "Your Eligible Benefits",
                    "items": [{"lead": "CHAS Pioneer", "text": "Subsidies at CHAS GP and dental clinics."}],
                    "spoken_summary": "You can use CHAS Pioneer subsidies at clinics.",
                    "action": None,
                })
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=TranslatedReplyModels()))
    forced_ai = client.post(
        "/api/ask",
        json={"question": "我能领什么福利？", "language": "en", "force_language": True, "defer_actions": True},
    )
    assert forced_ai.status_code == 200
    forced_ai_data = forced_ai.json()
    assert forced_ai_data["detected_language"] == "en"
    assert "Benefits" in forced_ai_data["heading"]

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    forced_offline = client.post(
        "/api/ask",
        json={"question": "Where is the nearest polyclinic from my house?", "language": "zh", "force_language": True, "defer_actions": True},
    )
    assert forced_offline.status_code == 200
    forced_offline_data = forced_offline.json()
    assert forced_offline_data["detected_language"] == "zh"
    assert any("\u4e00" <= ch <= "\u9fff" for ch in forced_offline_data["heading"])

    # 3. CSS hides #voiceRecordProgressWrap when .hidden is set, and JS passes forceLanguage/deferActions on switch
    css_text = (Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert ".voice-progress-wrap.hidden" in css_text
    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "forceLanguage: true" in js_text
    assert "deferActions: true" in js_text


def test_cantonese_hokkien_teochew_benefit_queries_never_hit_repeat(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace

    import app.assistant

    client = _client(tmp_path)

    # 1. Offline dialect benefit phrases answer directly with benefits instead of "repeat" or bare navigation
    for phrase in ("我有咩福利", "我有乜嘢著數", "我有啥好康", "可以攞咩錢", "wa u sim mi hok li"):
        res = client.post("/api/ask", json={"question": phrase, "language": "en"})
        assert res.status_code == 200
        body = res.json()
        assert body.get("needs_repeat") is not True
        assert body.get("action") is None
        assert len(body.get("ranked_benefits") or []) >= 1

    # 2. Even if Gemini mistakenly marks a dialect question as needs_repeat=True, fallback rescues with benefits
    class FalseRepeatModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps({
                    "heading": "不好意思，可以再说一次吗？",
                    "items": [{"lead": "没听清", "text": "请再说一次。"}],
                    "spoken_summary": "不好意思，请再说一次。",
                    "needs_repeat": True,
                    "action": None,
                }, ensure_ascii=False)
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FalseRepeatModels()))
    rescued = client.post("/api/ask", json={"question": "我有咩著數可以攞", "language": "en"})
    assert rescued.status_code == 200
    rescued_data = rescued.json()
    assert rescued_data.get("needs_repeat") is not True
    assert len(rescued_data.get("ranked_benefits") or []) >= 1
    assert rescued_data["question"] == "我有咩著數可以攞"


def test_scan_letter_photo_gemini_parsing_and_retry_message(tmp_path: Path, monkeypatch) -> None:
    import io
    import json
    from types import SimpleNamespace
    from PIL import Image

    import app.assistant

    client = _client(tmp_path)
    buf = io.BytesIO()
    Image.new("RGB", (200, 140), (240, 240, 240)).save(buf, format="JPEG")
    img_bytes = buf.getvalue()

    # 1. Gemini returning candidates-only parts + prose wrapper + "summary" alias still succeeds cleanly
    class ProseWrappedVisionModels:
        def generate_content(self, *, model: str, contents: list[object]):
            payload = {
                "sender": "National University Polyclinic",
                "dated": "12 Dec 2026",
                "letter_type": "Appointment notice",
                "summary": "Your follow-up eye screening is scheduled at 9:30 AM.",
                "steps": "Bring your NRIC and CHAS card 15 minutes earlier.",
                "scam_check": {"status": "safe", "label": "Verified Clinic Notice", "note": "Matches polyclinic appointment format."},
            }
            return SimpleNamespace(
                text="",
                candidates=[SimpleNamespace(content=SimpleNamespace(parts=[SimpleNamespace(text=f"Here is your breakdown:\n```json\n{json.dumps(payload)}\n```")]))],
            )

    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-flash")
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=ProseWrappedVisionModels()))
    ok_res = client.post(
        "/api/scan-letter",
        files={"file": ("photo_6102545609156924421_y.jpg", img_bytes, "image/jpeg")},
        data={"language": "en"},
    )
    assert ok_res.status_code == 200
    ok_data = ok_res.json()
    assert ok_data["sender"] == "National University Polyclinic"
    assert "eye screening" in ok_data["in_short"].lower()
    assert ok_data["steps"] == ["Bring your NRIC and CHAS card 15 minutes earlier."]
    assert ok_data["preview_data_url"].startswith("data:image/jpeg;base64,")

    # 2. When Gemini client is configured yet vision fails, fallback does NOT falsely ask to add GEMINI_API_KEY
    class FailingVisionModels:
        def generate_content(self, *, model: str, contents: list[object]):
            raise RuntimeError("Transient vision API failure")

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FailingVisionModels()))
    fail_res = client.post(
        "/api/scan-letter",
        files={"file": ("photo_6102545609156924421_y.jpg", img_bytes, "image/jpeg")},
        data={"language": "en"},
    )
    assert fail_res.status_code == 200
    fail_data = fail_res.json()
    assert "GEMINI_API_KEY" not in fail_data["in_short"]
    assert "could not read" in fail_data["in_short"].lower()
    assert fail_data["preview_data_url"].startswith("data:image/jpeg;base64,")


def test_tamil_and_malay_spoken_tasks_extract_cleanly_and_auto_translate(tmp_path: Path) -> None:
    client = _client(tmp_path)

    # 1. Exact long Tamil spoken appointment with Tamil number/month words & ASR clinic spelling
    ta_speech = (
        "எனது ஒழுங்கால் அறுவை சிகிச்சை தொடர்பாக 2000 இருபத்தாறாம் ஆண்டு "
        "டிசம்பர் இருபத்தாறாம் தேதியன்று டொமாசெக் போலி கிளினிக் நான் மருத்துவரைச் சந்திக்க"
    )
    ta_parse = client.post("/api/todos/parse", json={"text": ta_speech, "language": "ta"})
    assert ta_parse.status_code == 200
    ta_todo = ta_parse.json()["todo"]
    assert ta_todo["title"] == "அறுவை சிகிச்சை ஆலோசனை"
    assert ta_todo["due_date"] == "26 Dec 2026"
    assert ta_todo["where"] == "டொமாசெக் பாலிகிளினிக்"
    assert ta_todo["frequency"] == "One-time"

    ta_ask = client.post("/api/ask", json={"question": ta_speech, "language": "en"})
    assert ta_ask.status_code == 200
    assert ta_ask.json()["action"]["type"] == "add_todo"
    added_ta = next(t for t in ta_ask.json()["todos"] if t["due_date"] == "26 Dec 2026")
    assert added_ta["title"] == "Surgery consultation"
    assert added_ta["where"] == "Temasek Polyclinic"

    # Switching language auto-translates the added Tamil task cleanly across zh, ms, ta, en
    zh_todos = client.post("/api/language", json={"language": "zh"}).json()["todos"]
    zh_item = next(t for t in zh_todos if t["id"] == added_ta["id"])
    assert zh_item["title"] == "手术咨询"
    assert zh_item["where"] == "淡马锡综合诊疗所"

    ms_todos = client.post("/api/language", json={"language": "ms"}).json()["todos"]
    ms_item = next(t for t in ms_todos if t["id"] == added_ta["id"])
    assert ms_item["title"] == "Konsultasi pembedahan"
    assert ms_item["where"] == "Poliklinik Temasek"

    # 2. Long conversational Malay spoken appointment extracts crisp fields & translates to en/zh/ta
    ms_speech = (
        "Saya ada temujanji doktor untuk pembedahan pada dua puluh enam Disember "
        "dua ribu dua puluh enam di Poliklinik Temasek"
    )
    ms_parse = client.post("/api/todos/parse", json={"text": ms_speech, "language": "ms"})
    assert ms_parse.status_code == 200
    ms_todo = ms_parse.json()["todo"]
    assert ms_todo["title"] == "Konsultasi pembedahan"
    assert ms_todo["due_date"] == "26 Dec 2026"
    assert ms_todo["where"] == "Poliklinik Temasek"

    ms_ask = client.post("/api/ask", json={"question": ms_speech, "language": "ta"})
    assert ms_ask.status_code == 200
    assert ms_ask.json()["action"]["type"] == "add_todo"
    ta_todos = client.post("/api/language", json={"language": "ta"}).json()["todos"]
    added_ms = next(t for t in ta_todos if t["id"] == ms_ask.json()["todo"]["id"])
    assert added_ms["title"] == "அறுவை சிகிச்சை ஆலோசனை"
    assert added_ms["where"] == "டொமாசெக் பாலிகிளினிக்"


def test_offline_photo_ocr_scan_history_and_clean_todo_deletion(tmp_path: Path, monkeypatch) -> None:
    import io
    from PIL import Image

    import app.assistant

    client = _client(tmp_path)

    # 1. Offline image scan reads extracted OCR text (when OCR returns text) and tracks scan history
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    monkeypatch.setattr(
        app.assistant,
        "_ocr_image_bytes",
        lambda _b: "Toa Payoh Polyclinic\nAppointment Notice\nDate: 28 Dec 2026\nFast for 8 hours before blood test.",
    )
    buf = io.BytesIO()
    Image.new("RGB", (240, 160), (245, 245, 245)).save(buf, format="JPEG")
    scan_res = client.post(
        "/api/scan-letter",
        files={"file": ("photo_6095848943393642776_y.jpg", buf.getvalue(), "image/jpeg")},
        data={"language": "en"},
    )
    assert scan_res.status_code == 200
    scan_body = scan_res.json()
    assert scan_body["sender"] == "Toa Payoh Polyclinic"
    assert scan_body["dated"] == "28 Dec 2026"
    assert ".jpg" not in scan_body["suggested_todo"]["title"].lower()
    assert "photo_6095848943393642776_y" not in scan_body["suggested_todo"]["title"].lower()
    assert "GEMINI_API_KEY" not in scan_body["in_short"]
    assert scan_body["scan_history_id"].startswith("scan-")
    assert len(scan_body["scanned_history"]) == 1

    # Persisted in /api/state and removable via DELETE /api/scan-history/{id}
    state_history = client.get("/api/state").json()["scanned_history"]
    assert len(state_history) == 1
    assert state_history[0]["id"] == scan_body["scan_history_id"]

    del_scan = client.delete(f"/api/scan-history/{scan_body['scan_history_id']}")
    assert del_scan.status_code == 200
    assert del_scan.json()["scanned_history"] == []

    # 2. Blank fallback also avoids filename todo titles and allows task deletion
    monkeypatch.setattr(app.assistant, "_ocr_image_bytes", lambda _b: "")
    blank_res = client.post(
        "/api/scan-letter",
        files={"file": ("photo_6095848943393642776_y.jpg", buf.getvalue(), "image/jpeg")},
        data={"language": "en"},
    )
    assert blank_res.status_code == 200
    blank_data = blank_res.json()
    assert "GEMINI_API_KEY" not in blank_data["in_short"]
    assert ".jpg" not in blank_data["suggested_todo"]["title"].lower()

    added_todo = client.post(
        "/api/todos",
        json={
            "title": blank_data["suggested_todo"]["title"],
            "due_date": blank_data["suggested_todo"]["due_date"],
            "where": blank_data["suggested_todo"]["where"],
        },
    )
    assert added_todo.status_code == 201
    todo_id = added_todo.json()["todo"]["id"]
    deleted_todo = client.delete(f"/api/todos/{todo_id}")
    assert deleted_todo.status_code == 200
    assert all(t["id"] != todo_id for t in deleted_todo.json()["todos"])

    # 3. Scan UI keeps sample letters beside upload controls without rendering recent scans
    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "scan-history-section" not in js_text
    assert "example-thumb-grid" in js_text
    assert 'data-sample-letter="${escapeHtml(sample.id)}"' in js_text
    assert 'document.querySelectorAll("[data-sample-letter]")' in js_text
    assert "todo-title-wrap" in js_text
    css_text = (Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert "overflow-wrap: anywhere" in css_text


def test_ordinal_of_month_appointment_formats_and_letter_auto_translation(tmp_path: Path, monkeypatch) -> None:
    import io
    from PIL import Image
    import app.assistant

    client = _client(tmp_path)

    # 1. "Appointment for knee surgery at Nanyang Polyclinic on the 27th of january" & multilingual equivalents
    en_ask = client.post(
        "/api/ask",
        json={"question": "Appointment for knee surgery at Nanyang Polyclinic on the 27th of january", "language": "en"},
    )
    assert en_ask.status_code == 200
    en_data = en_ask.json()
    assert en_data["action"]["type"] == "add_todo"
    assert en_data["todo"]["title"] == "Knee surgery"
    assert en_data["todo"]["where"] == "Nanyang Polyclinic"
    assert en_data["todo"]["due_date"] == "27 Jan 2027"
    assert "Health" in en_data["todo"]["tags"]

    for q, lang, expected_where in (
        ("预约1月27日在南洋综合诊疗所做膝盖手术", "zh", "南洋综合诊疗所"),
        ("Temujanji pembedahan lutut di Poliklinik Nanyang pada 27 Januari", "ms", "Poliklinik Nanyang"),
        ("ஜனவரி 27 அன்று நன்யாங் பாலிகிளினிக்கில் முழங்கால் அறுவை சிகிச்சை சந்திப்பு", "ta", "நன்யாங் பாலிகிளினிக்"),
    ):
        resp = client.post("/api/ask", json={"question": q, "language": lang})
        assert resp.status_code == 200
        body = resp.json()
        assert body["action"]["type"] == "add_todo"
        assert body["todo"]["due_date"] == "27 Jan 2027"
        assert expected_where in body["todo"]["where"]
        assert "27" not in body["todo"]["title"]

    # 2. Scanned letter OCR + /api/translate-letter translates summary, sender, key_info, important & suggested_todo across zh/ms/ta
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    monkeypatch.setattr(
        app.assistant,
        "_ocr_image_bytes",
        lambda _b: "Nanyang Polyclinic\nAppointment Notice\nDate: 28 Dec 2026\nFast for 8 hours before blood test.",
    )
    buf = io.BytesIO()
    Image.new("RGB", (240, 160), (245, 245, 245)).save(buf, format="JPEG")
    zh_scan = client.post(
        "/api/scan-letter",
        files={"file": ("letter.jpg", buf.getvalue(), "image/jpeg")},
        data={"language": "zh"},
    ).json()
    assert zh_scan["sender"] == "南洋综合诊疗所"
    assert any("\u4e00" <= ch <= "\u9fff" for ch in zh_scan["in_short"])
    assert "重要日期" in zh_scan["important"]
    assert zh_scan["suggested_todo"]["where"] == "南洋综合诊疗所"
    assert zh_scan["suggested_todo"]["tags"] == ["健康"]

    ms_tr = client.post("/api/translate-letter", json={"letter": zh_scan, "language": "ms"}).json()
    assert ms_tr["sender"] == "Poliklinik Nanyang"
    assert ms_tr["letter_type"] == "Notis janji temu"
    assert "Tarikh penting:" in ms_tr["important"]
    assert ms_tr["suggested_todo"]["where"] == "Poliklinik Nanyang"

    ta_tr = client.post("/api/translate-letter", json={"letter": ms_tr, "language": "ta"}).json()
    assert ta_tr["sender"] == "நன்யாங் பாலிகிளினிக்"
    assert "முக்கிய தேதி:" in ta_tr["important"]
    assert ta_tr["suggested_todo"]["where"] == "நன்யாங் பாலிகிளினிக்"

    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "smartParse: true" in js_text


def test_hotlines_talk_to_person_autotranslates_across_all_languages(tmp_path: Path) -> None:
    client = _client(tmp_path)

    zh_h = client.post("/api/language", json={"language": "zh"}).json()["hotlines"]
    assert zh_h["emergency"][0]["name"] == "救护车 / 消防"
    assert "am" not in zh_h["care_for_seniors"]["hours"].lower()
    assert "pm" not in zh_h["care_for_seniors"]["hours"].lower()

    ms_h = client.post("/api/language", json={"language": "ms"}).json()["hotlines"]
    assert ms_h["emergency"][0]["name"] == "Ambulans / Bomba"
    assert ms_h["non_emergency"]["name"] == "Ambulans bukan kecemasan"
    assert "Bahasa Inggeris" in ms_h["care_for_seniors"]["description"]

    ta_h = client.post("/api/language", json={"language": "ta"}).json()["hotlines"]
    assert ta_h["emergency"][0]["name"] == "ஆம்புலன்ஸ் / தீயணைப்பு"
    assert "ஆங்கிலம்" in ta_h["care_for_seniors"]["description"]
    assert "am" not in ta_h["care_for_seniors"]["hours"].lower()
    assert "pm" not in ta_h["care_for_seniors"]["hours"].lower()

    en_h = client.post("/api/language", json={"language": "en"}).json()["hotlines"]
    assert en_h["emergency"][0]["name"] == "Ambulance / Fire"

    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "trData(h.care_for_seniors.description)" in js_text
    assert "trData(h.non_emergency.description)" in js_text
    assert "trData(entry.hours)" in js_text


def test_letter_full_autotranslate_cache_history_and_fixed_header(tmp_path: Path, monkeypatch) -> None:
    import io
    import json
    from types import SimpleNamespace
    from PIL import Image
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()

    # 1. Offline OCR letter scan + /api/language scanned_history localization across zh/ms/ta
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    monkeypatch.setattr(
        app.assistant,
        "_ocr_image_bytes",
        lambda _b: "Toa Payoh Polyclinic\nAppointment Notice\nDate: 28 Dec 2026\nFast for 8 hours before blood test.",
    )
    buf = io.BytesIO()
    Image.new("RGB", (240, 160), (245, 245, 245)).save(buf, format="JPEG")
    zh_scan = client.post(
        "/api/scan-letter",
        files={"file": ("tpy_letter.jpg", buf.getvalue(), "image/jpeg")},
        data={"language": "zh"},
    ).json()
    assert zh_scan["sender"] == "大巴窑综合诊疗所"
    assert "大巴窑综合诊疗所" in zh_scan["in_short"]
    assert "抽血检验" in zh_scan["in_short"]
    assert "仔细阅读" in zh_scan["steps"][0]
    assert [k["label"] for k in zh_scan["key_info"][:2]] == ["来自", "日期"]

    ms_lang = client.post("/api/language", json={"language": "ms"}).json()
    assert ms_lang["scanned_history"][0]["sender"] == "Poliklinik Toa Payoh"
    assert [k["label"] for k in ms_lang["scanned_history"][0]["key_info"][:2]] == ["Daripada", "Tarikh"]

    ta_lang = client.post("/api/language", json={"language": "ta"}).json()
    assert ta_lang["scanned_history"][0]["sender"] == "தோ பாயோ பாலிகிளினிக்"
    assert [k["label"] for k in ta_lang["scanned_history"][0]["key_info"][:2]] == ["அனுப்புநர்", "தேதி"]

    # 2. Offline /api/translate-letter translates arbitrary letter without preview_text across all fields
    arbitrary_letter = {
        "sender": "Toa Payoh Polyclinic",
        "dated": "18 Dec 2026",
        "letter_type": "Appointment notice",
        "in_short": "Blood test check-up at Toa Payoh Polyclinic on 28 Dec 2026.",
        "steps": [
            "Read the summary carefully and check the date or amount listed.",
            "Bring your NRIC and this letter if you need to visit a counter.",
        ],
        "important": "Arrive 15 mins early.",
        "scam_check": {"status": "safe", "label": "Looks Like Clinic Notice", "note": "Verify clinic phone number on HealthHub before calling."},
        "key_info": [
            {"label": "From", "value": "Toa Payoh Polyclinic"},
            {"label": "Image", "value": "320 × 200 px · PNG"},
        ],
        "suggested_todo": {
            "title": "Blood test",
            "due_date": "28 Dec 2026",
            "where": "Toa Payoh Polyclinic",
            "frequency": "One-time",
            "tags": ["Health"],
        },
    }
    zh_arb = client.post("/api/translate-letter", json={"letter": arbitrary_letter, "language": "zh"}).json()
    assert "大巴窑综合诊疗所" in zh_arb["in_short"]
    assert any("\u4e00" <= ch <= "\u9fff" for ch in zh_arb["steps"][0])
    assert "15 分钟" in zh_arb["important"]
    assert zh_arb["key_info"][0]["label"] == "来自"
    assert zh_arb["key_info"][1]["value"] == "320 × 200 px · PNG"

    # 3. Cached Gemini translation makes repeat + reverse toggles instant without extra API calls
    calls = 0

    class MockModels:
        def generate_content(self, *, model: str, contents: str):
            nonlocal calls
            calls += 1
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "sender": "大巴窑综合诊疗所",
                        "dated": "2026年12月18日",
                        "letter_type": "预约通知",
                        "in_short": "您于12月28日在大巴窑综合诊疗所有抽血检验预约。",
                        "steps": ["检查前请空腹8小时。", "请携带身份证前往柜台登记。"],
                        "important": "请提前15分钟到诊所。",
                        "scam_check": {"status": "safe", "label": "看似诊所/医院通知", "note": "请核对官方电话。"},
                        "key_info": [{"label": "来自", "value": "大巴窑综合诊疗所"}, {"label": "日期", "value": "2026年12月18日"}],
                        "suggested_todo": {"title": "抽血检验", "due_date": "2026年12月28日", "where": "大巴窑综合诊疗所", "frequency": "一次性", "tags": ["健康"]},
                    },
                    ensure_ascii=False,
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=MockModels()))
    first_tr = client.post("/api/translate-letter", json={"letter": arbitrary_letter, "language": "zh"}).json()
    assert calls == 1
    assert first_tr["in_short"].startswith("您于12月28日")

    second_tr = client.post("/api/translate-letter", json={"letter": arbitrary_letter, "language": "zh"}).json()
    assert calls == 1
    assert second_tr["in_short"] == first_tr["in_short"]

    back_en = client.post("/api/translate-letter", json={"letter": first_tr, "language": "en"}).json()
    assert calls == 1
    assert back_en["in_short"] == arbitrary_letter["in_short"]

    # 4. Fixed single-row sub-header CSS and parallel frontend language switch
    css_text = (Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css").read_text(encoding="utf-8")
    assert ".sub-header" in css_text
    assert "flex-wrap: nowrap" in css_text
    assert "position: sticky" in css_text
    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "Promise.all([langPromise, letterPromise, askPromise])" in js_text
    assert "letterFieldText(letter.in_short)" in js_text
    assert "letterFieldText(k.label)" in js_text
    assert "translating_letter" in js_text
    assert "letterLangCache" in js_text


def test_utility_bill_letter_no_mixed_languages(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)

    bill_letter = {
        "sender": "EcoCurrent Power",
        "dated": "OCT 12, 2026 - NOV 11, 2026",
        "letter_type": "Electricity Bill",
        "in_short": "Hello uncle/aunty, this is your electricity bill for last month. Your total electricity bill to pay is $72.48.",
        "steps": [
            "Read the summary carefully and check the date or amount listed.",
        ],
        "important": "Amount Due: $72.48",
        "scam_check": {"status": "safe", "label": "Verify Billing Party", "note": "Pay only via official AXS, clinic counter, or verified PayNow UEN."},
        "key_info": [
            {"label": "Account Number", "value": "7492-8831-094"},
            {"label": "Total Amount Due", "value": "$72.48"},
            {"label": "Due Date", "value": "02-12, 2026"},
        ],
    }

    # 1. Offline localization translates utility bill fields cleanly with no "Total 应付金额" or untranslated labels
    zh_bill = client.post("/api/translate-letter", json={"letter": bill_letter, "language": "zh"}).json()
    assert zh_bill["letter_type"] == "电费账单"
    assert zh_bill["dated"] == "2026年10月12日 - 2026年11月11日"
    assert [k["label"] for k in zh_bill["key_info"]] == ["账户号码", "应付总额", "截止付款日期"]
    assert "Total 应付" not in str(zh_bill["key_info"])
    assert "Hello uncle/aunty" not in zh_bill["in_short"]
    assert "电费总额" in zh_bill["in_short"]
    assert "$72.48" in zh_bill["in_short"]

    ms_bill = client.post("/api/translate-letter", json={"letter": bill_letter, "language": "ms"}).json()
    assert ms_bill["letter_type"] == "Bil Elektrik"
    assert [k["label"] for k in ms_bill["key_info"]] == ["Nombor Akaun", "Jumlah Perlu Dibayar", "Tarikh Akhir Bayaran"]
    assert "Hello uncle/aunty" not in ms_bill["in_short"]

    ta_bill = client.post("/api/translate-letter", json={"letter": bill_letter, "language": "ta"}).json()
    assert ta_bill["letter_type"] == "மின்சார கட்டண பில்"
    assert [k["label"] for k in ta_bill["key_info"]] == ["கணக்கு எண்", "செலுத்த வேண்டிய மொத்தத் தொகை", "கடைசி தேதி"]

    # 2. Mixed Gemini output (English in_short + English key_info alongside one Chinese step) is rejected cleanly
    class MixedModels:
        def generate_content(self, *, model: str, contents: str):
            return SimpleNamespace(
                text=json.dumps(
                    {
                        **bill_letter,
                        "steps": ["请尽快缴付电费。"],
                    },
                    ensure_ascii=False,
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=MixedModels()))
    fallback_zh = client.post("/api/translate-letter", json={"letter": bill_letter, "language": "zh"}).json()
    assert "Hello uncle/aunty" not in fallback_zh["in_short"]
    assert fallback_zh["letter_type"] == "电费账单"
    assert [k["label"] for k in fallback_zh["key_info"]] == ["账户号码", "应付总额", "截止付款日期"]

    # 3. Transient 503 UNAVAILABLE on primary model fails over to fallback model cleanly
    seen_models: list[str] = []

    class FailoverModels:
        def generate_content(self, *, model: str, contents: str):
            seen_models.append(model)
            if model == "gemini-3.5-flash-lite":
                raise RuntimeError("503 UNAVAILABLE. This model is currently experiencing high demand.")
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "sender": "EcoCurrent Power",
                        "dated": "2026年10月12日 - 2026年11月11日",
                        "letter_type": "电费账单",
                        "in_short": "这是您上个月的电费账单，共需缴付 $72.48。",
                        "steps": ["请于截止日期前通过 AXS 或 PayNow 缴付电费。"],
                        "important": "应付总额：$72.48，截止日期 2026年12月2日。",
                        "scam_check": {"status": "safe", "label": "核实收款机构", "note": "请仅通过官方渠道付款。"},
                        "key_info": [
                            {"label": "账户号码", "value": "7492-8831-094"},
                            {"label": "应付总额", "value": "$72.48"},
                            {"label": "截止付款日期", "value": "02-12, 2026"},
                        ],
                    },
                    ensure_ascii=False,
                )
            )

    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=FailoverModels()))
    res_failover = client.post("/api/translate-letter", json={"letter": bill_letter, "language": "zh"}).json()
    assert seen_models == ["gemini-3.5-flash-lite", "gemini-3.5-flash"]
    assert res_failover["in_short"] == "这是您上个月的电费账单，共需缴付 $72.48。"
    assert res_failover["letter_type"] == "电费账单"


def test_adaptive_translate_texts_endpoint_and_dom_sweep(tmp_path: Path, monkeypatch) -> None:
    import json
    from types import SimpleNamespace
    import app.assistant

    client = _client(tmp_path)
    app.assistant._ADAPTIVE_TEXT_CACHE.clear()

    # 1. Batch adaptive translation translates arbitrary page snippets (cached forward + reverse)
    calls = 0

    class BatchModels:
        def generate_content(self, *, model: str, contents: str):
            nonlocal calls
            calls += 1
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "0": "电表读数：4,218 千瓦时",
                        "1": "联系大楼管理处办事处",
                    },
                    ensure_ascii=False,
                )
            )

    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: SimpleNamespace(models=BatchModels()))
    payload_texts = [
        "Meter Reading: 4,218 kWh",
        "Contact Building Management Office",
        "$72.48",
        "Account Number",
    ]
    r1 = client.post("/api/translate-texts", json={"texts": payload_texts, "language": "zh"}).json()
    assert calls == 1
    assert r1["translations"]["Meter Reading: 4,218 kWh"] == "电表读数：4,218 千瓦时"
    assert r1["translations"]["Contact Building Management Office"] == "联系大楼管理处办事处"
    assert r1["translations"]["Account Number"] == "账户号码"
    assert r1["translations"]["$72.48"] == "$72.48"

    # Repeat call uses server cache (no second Gemini request)
    r2 = client.post("/api/translate-texts", json={"texts": payload_texts[:2], "language": "zh"}).json()
    assert calls == 1
    assert r2["translations"]["Meter Reading: 4,218 kWh"] == "电表读数：4,218 千瓦时"

    # Reverse switch back to English is also cached instantly
    r_en = client.post("/api/translate-texts", json={"texts": ["电表读数：4,218 千瓦时"], "language": "en"}).json()
    assert calls == 1
    assert r_en["translations"]["电表读数：4,218 千瓦时"] == "Meter Reading: 4,218 kWh"

    # 2. Frontend invokes adaptive DOM auto-translation across rendered screens
    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "/api/translate-texts" in js_text
    assert "scheduleAdaptivePageTranslate(activeLang)" in js_text
    assert "applyCachedAutoTranslationsToDom" in js_text

    # 3. Non-venue Chinese terms never turn into pinyin ("Zheng bill") and Malay connectors like "sampai" clean up in English
    import app.i18n
    assert "Zheng" not in app.i18n.tr_venue_text("正式Bill", "en")
    assert "Zheng" not in app.assistant._translate_letter_snippet_offline("正式账单", "en")
    cleaned = app.assistant.localize_letter_record(
        {
            "sender": "EcoCurrent Power",
            "dated": "12 October 2026 sampai 11 November 2026",
            "letter_type": "电费账单",
            "in_short": "Aunty/Uncle, pay $72.48 by 2 December 2026.",
            "steps": ["Check bill."],
            "important": "$72.48",
        },
        "en",
    )
    assert cleaned["dated"] == "12 October 2026 to 11 November 2026"
    assert cleaned["letter_type"] == "Electricity Bill"
    assert "Zheng" not in cleaned["letter_type"]

    # 4. Partial-mixed letter repair patches leftover mixed fields cleanly via translate_texts_batch
    repaired = app.assistant._repair_mixed_letter_fields(
        {
            "sender": "EcoCurrent Power",
            "dated": "OCT 12, 2026 - NOV 11, 2026",
            "letter_type": "电费账单",
            "in_short": "您需在截止日前缴付 $72.48。",
            "steps": ["请于截止日期前付款。"],
            "important": "$72.48",
            "key_info": [{"label": "Meter Reading: 4,218 kWh", "value": "$72.48"}],
        },
        "zh",
    )
    assert repaired["key_info"][0]["label"] == "电表读数：4,218 千瓦时"
    html_res = client.get("/")
    assert "/static/js/app.js?v=20" in html_res.text

    # 5. Selected non-English UI language governs prompts, feedback, and newly added To-Do tasks
    client.post("/api/language", json={"language": "zh"})
    zh_ask = client.post("/api/ask", json={"question": "Where is the nearest polyclinic?", "language": "zh"}).json()
    assert zh_ask["detected_language"] == "zh"
    assert any("\u4e00" <= ch <= "\u9fff" for ch in zh_ask["spoken_summary"])

    zh_unclear = client.post("/api/ask", json={"question": "purple toaster xyz", "language": "zh"}).json()
    assert zh_unclear["detected_language"] == "zh"
    assert zh_unclear["needs_repeat"] is True
    assert any("\u4e00" <= ch <= "\u9fff" for ch in zh_unclear["heading"])

    zh_parsed = app.assistant.parse_todo_text("Appointment for dental check-up at Nanyang Polyclinic tomorrow", language="zh")
    assert any("\u4e00" <= ch <= "\u9fff" for ch in zh_parsed["title"])
    assert "南洋" in zh_parsed["where"]

    created_res = client.post(
        "/api/todos",
        json={"title": "Buy groceries", "due_date": "Tomorrow", "where": "Toa Payoh Polyclinic", "smart_parse": False},
    ).json()
    assert created_res["todo"]["title"] == "买菜"
    assert created_res["todo"]["where"] == "大巴窑综合诊疗所"

    # Modals & voice confirmation panes also trigger adaptive translation
    assert "scheduleAdaptivePageTranslate(modalLang, content)" in js_text












# ---------------------------------------------------------------------------
# Letter language switching: always from the original, never a mix of languages
# ---------------------------------------------------------------------------

SP_BILL = {
    "sender": "SP Group",
    "dated": "3 Dec 2026",
    "letter_type": "Electricity Bill",
    "in_short": "This is your electricity bill for last month. Please pay $72.48 by 20 Dec 2026 to avoid late charges.",
    "steps": [
        "Pay the bill online through the SP app or at any AXS station.",
        "Keep the receipt after you pay.",
        "Call SP Group if the amount looks wrong.",
    ],
    "important": "Pay before 20 Dec 2026 to avoid a late payment charge.",
    "scam_check": {"status": "safe", "label": "Looks Official", "note": "Only pay through the SP app, AXS or your bank."},
    "key_info": [
        {"label": "Account Number", "value": "8812-3344-55"},
        {"label": "Total Amount Due", "value": "$72.48"},
    ],
    "source_language": "en",
}

_LETTER_TEXT_KEYS = ("letter_type", "in_short", "important", "steps", "scam_check", "key_info")


def _letter_text(letter: dict) -> dict:
    return {k: letter.get(k) for k in _LETTER_TEXT_KEYS}


def _fake_google_client(handler):
    """A fake Gemini client the app treats like the real one (it checks the class's module)."""
    from types import SimpleNamespace

    calls: list[str] = []

    class Models:
        def generate_content(self, *, model, contents, **_kwargs):
            calls.append(model)
            return handler(model, contents)

    class FakeClient:
        models = Models()

    FakeClient.__module__ = "google.genai.client"
    return FakeClient(), calls, SimpleNamespace


def test_offline_language_switches_never_mix_or_stack(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)

    # Exactly what app.js used to do: send back whatever is on screen each time.
    on_screen = SP_BILL
    for lang in ("zh", "ms", "ta", "en"):
        on_screen = client.post("/api/translate-letter", json={"letter": on_screen, "language": lang}).json()
        if on_screen["translation_status"] == "translated":
            assert app.assistant._letter_matches_target_lang(on_screen, lang), lang
        else:
            # Can't translate the whole letter offline: the untouched original, not a mix
            assert on_screen["translation_status"] in ("unavailable", "original"), lang
            assert _letter_text(on_screen) == _letter_text(SP_BILL), lang
        assert "步骤" not in str(on_screen["steps"]) and "Langkah" not in str(on_screen["steps"])

    # Back in the original language: exactly the original
    assert on_screen["translation_status"] == "original"
    assert _letter_text(on_screen) == _letter_text(SP_BILL)


def test_scanned_letter_translations_start_from_stored_original(tmp_path: Path, monkeypatch) -> None:
    import io
    from PIL import Image
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    app.assistant._LETTER_ORIGINALS.clear()
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: None)
    monkeypatch.setattr(
        app.assistant,
        "_ocr_image_bytes",
        lambda _b: "Nanyang Polyclinic\nAppointment Notice\nDate: 28 Dec 2026\nFast for 8 hours before blood test.",
    )
    buf = io.BytesIO()
    Image.new("RGB", (240, 160), (245, 245, 245)).save(buf, format="JPEG")
    scan = client.post(
        "/api/scan-letter", files={"file": ("letter.jpg", buf.getvalue(), "image/jpeg")}, data={"language": "en"}
    ).json()
    assert scan["source_language"] == "en"
    assert client.get("/api/state").json()["scanned_history"][0]["source_language"] == "en"

    zh = client.post("/api/translate-letter", json={"letter": scan, "language": "zh"}).json()
    assert zh["translation_status"] == "translated"
    assert "2026年12月28日" in zh["important"]  # dates written the Chinese way
    # Chained from the Chinese copy (and the server has forgotten its in-memory originals):
    app.assistant._LETTER_ORIGINALS.clear()
    ms = client.post("/api/translate-letter", json={"letter": zh, "language": "ms"}).json()
    assert ms["translation_status"] == "translated"
    assert not any("\u4e00" <= ch <= "\u9fff" for ch in str(_letter_text(ms)))
    back = client.post("/api/translate-letter", json={"letter": ms, "language": "en"}).json()
    assert back["translation_status"] == "original"
    assert _letter_text(back) == _letter_text(scan)


def test_partial_gemini_letter_translation_is_not_shown_or_cached(tmp_path: Path, monkeypatch) -> None:
    import copy
    import json
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    partial = copy.deepcopy(SP_BILL)
    partial.update({
        "letter_type": "电费账单",
        "in_short": "这是您上个月的电费账单。请在2026年12月20日前缴付$72.48，以免产生滞纳金。",
        "important": "请在2026年12月20日前缴付，以免被收取滞纳金。",
        "scam_check": {"status": "safe", "label": "看似正式通知", "note": "只通过SP应用、AXS或银行付款。"},
    })  # steps left in English, as LLMs sometimes do

    def handler(model, contents):
        if "Input JSON" in str(contents):
            from types import SimpleNamespace
            return SimpleNamespace(text=json.dumps(partial, ensure_ascii=False))
        raise RuntimeError("timeout")  # the follow-up repair call fails too

    fake, calls, _ = _fake_google_client(handler)
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: fake)

    first = client.post("/api/translate-letter", json={"letter": SP_BILL, "language": "zh"}).json()
    assert first["translation_status"] == "unavailable"
    assert _letter_text(first) == _letter_text(SP_BILL)  # the clean original, not a mix
    used = len(calls)
    assert used >= 1

    # Not cached: the next switch asks Gemini again instead of replaying the bad result
    client.post("/api/translate-letter", json={"letter": SP_BILL, "language": "zh"})
    assert len(calls) > used


def test_gemini_letter_translation_errors_show_original_quickly(tmp_path: Path, monkeypatch) -> None:
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()

    def handler(model, contents):
        raise RuntimeError("429 RESOURCE_EXHAUSTED: quota exceeded")

    fake, calls, _ = _fake_google_client(handler)
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: fake)
    app.assistant._MODEL_COOLDOWN_UNTIL.clear()

    res = client.post("/api/translate-letter", json={"letter": SP_BILL, "language": "ta"})
    assert res.status_code == 200
    body = res.json()
    assert body["translation_status"] == "unavailable"
    assert _letter_text(body) == _letter_text(SP_BILL)
    assert len(calls) <= 2  # capped, so a switch can't hang for minutes
    app.assistant._MODEL_COOLDOWN_UNTIL.clear()


def test_complete_gemini_letter_translation_is_cached_and_reversible(tmp_path: Path, monkeypatch) -> None:
    import copy
    import json
    import app.assistant

    client = _client(tmp_path)
    app.assistant._LETTER_TRANSLATION_CACHE.clear()
    full = copy.deepcopy(SP_BILL)
    full.update({
        "letter_type": "电费账单",
        "in_short": "这是您上个月的电费账单。请在2026年12月20日前缴付$72.48，以免产生滞纳金。",
        "steps": ["通过SP应用或任何AXS缴费站在线缴付账单。", "付款后请保留收据。", "如果金额有误，请致电SP集团。"],
        "important": "请在2026年12月20日前缴付，以免被收取滞纳金。",
        "scam_check": {"status": "safe", "label": "看似正式通知", "note": "只通过SP应用、AXS或银行付款。"},
        "key_info": [{"label": "账户号码", "value": "8812-3344-55"}, {"label": "应付总额", "value": "$72.48"}],
    })

    def handler(model, contents):
        from types import SimpleNamespace
        return SimpleNamespace(text=json.dumps(full, ensure_ascii=False))

    fake, calls, _ = _fake_google_client(handler)
    monkeypatch.setattr(app.assistant, "_get_gemini_client", lambda: fake)

    zh = client.post("/api/translate-letter", json={"letter": SP_BILL, "language": "zh"}).json()
    assert zh["translation_status"] == "translated"
    assert zh["steps"][1] == "付款后请保留收据。"
    assert zh["scam_check"]["note"] == "只通过SP应用、AXS或银行付款。"  # the letter's own advice kept
    n = len(calls)
    again = client.post("/api/translate-letter", json={"letter": SP_BILL, "language": "zh"}).json()
    assert len(calls) == n and again["in_short"] == zh["in_short"]
    back = client.post("/api/translate-letter", json={"letter": zh, "language": "en"}).json()
    assert len(calls) == n
    assert back["translation_status"] == "original"
    assert _letter_text(back) == _letter_text(SP_BILL)


def test_letter_language_check_details() -> None:
    import app.assistant

    # Malay words ending in -ing ("penting" = important) are not untranslated English
    assert not app.assistant._text_needs_localization("Tarikh penting: 28 Disember 2026.", "ms")
    assert app.assistant._text_needs_localization("Please keep the receipt after paying.", "ms")
    zh = app.assistant._parse_text_letter("Toa Payoh Polyclinic\nAppointment Notice\nDate: 28 Dec 2026", "x.jpg", "zh")
    assert "2026年12月28日" in zh["in_short"]
    assert "28 Dec 2026" not in zh["in_short"]


def test_frontend_letter_switch_uses_original_and_shows_failures() -> None:
    js_text = (Path(__file__).resolve().parent.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "async function translateScannedLetter(language)" in js_text
    assert "appState.letterOriginal || appState.scannedLetter" in js_text
    assert 'next.translation_status === "unavailable"' in js_text
    assert "retryLetterTranslateBtn" in js_text
    assert js_text.count("letter_translate_failed:") == 4  # en, zh, ms, ta
    assert "storeCachedLetterForLang(appState.scannedLetter, prevLang" not in js_text
