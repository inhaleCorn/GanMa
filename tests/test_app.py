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
            assert model == "gemini-2.5-flash"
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
