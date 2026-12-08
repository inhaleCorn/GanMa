"""Integration tests for the GanMa Starlette app and APIs."""

from __future__ import annotations

from pathlib import Path

from starlette.testclient import TestClient

from app.routes import create_app


def _client(tmp_path: Path) -> TestClient:
    app = create_app(store_path=tmp_path / "store.json")
    return TestClient(app)


def test_index_renders(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.get("/")
    assert res.status_code == 200
    assert "GanMa" in res.text
    assert "Teo En Ming" in res.text


def test_state_and_language_switch(tmp_path: Path) -> None:
    client = _client(tmp_path)
    state_res = client.get("/api/state")
    assert state_res.status_code == 200
    assert state_res.json()["profile"]["greeting_name"] == "Uncle Teo"

    lang_res = client.post("/api/language", json={"language": "zh"})
    assert lang_res.status_code == 200
    assert lang_res.json()["language"] == "zh"
    assert client.get("/api/state").json()["language"] == "zh"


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
