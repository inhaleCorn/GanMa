"""Starlette application factory and API routes for GanMa."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from app.assistant import (
    SAMPLE_LETTERS,
    TranscriptionNotConfiguredError,
    analyze_letter,
    answer_question,
    parse_todo_text,
    transcribe_audio,
    translate_letter_payload,
)
from app.benefits import evaluate_benefits
from app.i18n import localize_hotlines, localize_sample_list, normalize_lang
from app.storage import Store

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
logger = logging.getLogger(__name__)
MAX_TRANSCRIPTION_BYTES = 2 * 1024 * 1024
SUPPORTED_AUDIO_MIME_TYPES = {
    "audio/aac",
    "audio/flac",
    "audio/mp3",
    "audio/mp4",
    "audio/mpeg",
    "audio/ogg",
    "audio/wav",
    "audio/webm",
    "audio/x-m4a",
    "audio/x-wav",
}


def create_app(store_path: Path | str | None = None) -> Starlette:
    """Create and configure the Starlette ASGI app."""
    store = Store(path=store_path)

    def _localized_state(state: dict[str, Any]) -> dict[str, Any]:
        lang = state.get("language", "en")
        state["evaluated_benefits"] = evaluate_benefits(state.get("profile", {}), language=lang)
        state["hotlines"] = localize_hotlines(state.get("hotlines", {}), language=lang)
        state["sample_letters"] = localize_sample_list(SAMPLE_LETTERS, language=lang)
        state["voice_auto_detect"] = bool(os.getenv("GEMINI_API_KEY", "").strip())
        return state

    async def index(request: Request):
        state = _localized_state(store.get_state())
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "initial_state": json.dumps(state, ensure_ascii=False),
                "sample_letters": json.dumps(state["sample_letters"], ensure_ascii=False),
            },
        )

    async def service_worker(request: Request) -> FileResponse:
        return FileResponse(
            str(BASE_DIR / "static" / "sw.js"),
            media_type="application/javascript",
            headers={"Cache-Control": "no-cache"},
        )

    async def get_state(request: Request) -> JSONResponse:
        return JSONResponse(_localized_state(store.get_state()))

    async def singpass_login(request: Request) -> JSONResponse:
        body = await _read_json(request)
        persona_id = str(body.get("persona_id", "teo"))
        state = _localized_state(store.singpass_login(persona_id=persona_id))
        return JSONResponse(state)

    async def singpass_logout(request: Request) -> JSONResponse:
        state = _localized_state(store.logout())
        return JSONResponse(state)

    async def get_benefits(request: Request) -> JSONResponse:
        state = store.get_state()
        lang = request.query_params.get("language") or state.get("language", "en")
        return JSONResponse(evaluate_benefits(state.get("profile", {}), language=lang))

    async def set_language(request: Request) -> JSONResponse:
        body = await _read_json(request)
        lang = str(body.get("language", "en"))
        data = store.set_language(lang)
        localized = _localized_state(data)
        return JSONResponse(
            {
                "language": localized["language"],
                "evaluated_benefits": localized["evaluated_benefits"],
                "hotlines": localized["hotlines"],
                "sample_letters": localized["sample_letters"],
            }
        )

    async def update_profile(request: Request) -> JSONResponse:
        body = await _read_json(request)
        updated = store.update_profile(body)
        lang = store.get_state().get("language", "en")
        return JSONResponse({"profile": updated, "evaluated_benefits": evaluate_benefits(updated, language=lang)})

    async def add_todo(request: Request) -> JSONResponse:
        body = await _read_json(request)
        raw_title = str(body.get("title", ""))
        due_date = str(body.get("due_date", "Soon"))
        where = str(body.get("where", "To confirm"))
        frequency = str(body.get("frequency", "One-time"))
        tags = body.get("tags") if isinstance(body.get("tags"), list) else []

        if body.get("smart_parse") and raw_title.strip():
            lang = str(body.get("language") or store.get_state().get("language", "en"))
            parsed = parse_todo_text(raw_title, language=lang)
            raw_title = parsed["title"]
            if not body.get("due_customized") and parsed["due_date"] not in {"Soon", "近期", "Tidak lama lagi", "விரைவில்"}:
                due_date = parsed["due_date"]
            if not body.get("where_customized") and parsed["where"] not in {"To confirm", "待确认", "Untuk disahkan", "உறுதிப்படுத்த வேண்டும்"}:
                where = parsed["where"]
            if not tags and parsed.get("tags"):
                tags = parsed["tags"]
            if frequency == "One-time" and parsed.get("frequency"):
                frequency = parsed["frequency"]

        try:
            item = store.add_todo(
                title=raw_title,
                due_date=due_date,
                where=where,
                frequency=frequency,
                tags=tags,
            )
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        return JSONResponse({"todo": item, "todos": store.get_state()["todos"]}, status_code=201)

    async def toggle_todo_done(request: Request) -> JSONResponse:
        todo_id = request.path_params["todo_id"]
        item = store.toggle_todo_done(todo_id)
        if item is None:
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        return JSONResponse({"todo": item, "todos": store.get_state()["todos"]})

    async def toggle_todo_remind(request: Request) -> JSONResponse:
        todo_id = request.path_params["todo_id"]
        body = await _read_json(request)
        remind_at = body.get("remind_at") if isinstance(body.get("remind_at"), str) else None
        item = store.toggle_todo_remind(todo_id, remind_at=remind_at)
        if item is None:
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        return JSONResponse({"todo": item, "todos": store.get_state()["todos"]})

    async def delete_todo(request: Request) -> JSONResponse:
        todo_id = request.path_params["todo_id"]
        if not store.delete_todo(todo_id):
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        return JSONResponse({"todos": store.get_state()["todos"]})

    async def ask(request: Request) -> JSONResponse:
        body = await _read_json(request)
        state = store.get_state()
        question = str(body.get("question", "")).strip()
        language = str(body.get("language") or state.get("language", "en"))
        letter_context = body.get("letter_context") if isinstance(body.get("letter_context"), dict) else None
        result = answer_question(
            question=question,
            profile=state["profile"],
            benefits=state["benefits"],
            todos=state["todos"],
            language=language,
            letter_context=letter_context,
        )
        action = result.get("action")
        if isinstance(action, dict) and action.get("type") == "add_todo":
            todo_spec = action.get("todo") or {}
            title = str(todo_spec.get("title", "")).strip()
            if title:
                item = store.add_todo(
                    title=title,
                    due_date=str(todo_spec.get("due_date") or "Soon"),
                    where=str(todo_spec.get("where") or "To confirm"),
                    frequency=str(todo_spec.get("frequency") or "One-time"),
                    tags=todo_spec.get("tags") if isinstance(todo_spec.get("tags"), list) else [],
                )
                action["todo"] = item
                result["todo"] = item
                result["todos"] = store.get_state()["todos"]
        return JSONResponse(result)

    async def transcribe_voice(request: Request) -> JSONResponse:
        if "multipart/form-data" not in request.headers.get("content-type", ""):
            return JSONResponse({"error": "Upload a short audio recording."}, status_code=415)

        form = await request.form()
        upload = form.get("audio")
        if upload is None or not hasattr(upload, "read"):
            return JSONResponse({"error": "Missing audio recording."}, status_code=400)

        mime_type = (getattr(upload, "content_type", None) or "").split(";", 1)[0].strip().lower()
        mime_aliases = {
            "video/mp4": "audio/mp4",
            "audio/x-m4a": "audio/mp4",
            "audio/x-wav": "audio/wav",
        }
        mime_type = mime_aliases.get(mime_type, mime_type)
        if mime_type not in SUPPORTED_AUDIO_MIME_TYPES:
            return JSONResponse({"error": "Unsupported audio format."}, status_code=415)

        audio_bytes = await upload.read(MAX_TRANSCRIPTION_BYTES + 1)
        if not audio_bytes:
            return JSONResponse({"error": "The audio recording is empty."}, status_code=400)
        if len(audio_bytes) > MAX_TRANSCRIPTION_BYTES:
            return JSONResponse({"error": "The audio recording is too large."}, status_code=413)

        raw_lang = str(form.get("language") or "auto").strip().lower()
        language = "auto" if raw_lang == "auto" else normalize_lang(raw_lang)
        try:
            transcript = transcribe_audio(audio_bytes, mime_type, language)
        except TranscriptionNotConfiguredError as exc:
            return JSONResponse({"error": str(exc)}, status_code=503)
        except Exception:
            logger.exception("Gemini voice transcription failed.")
            return JSONResponse({"error": "Speech transcription failed."}, status_code=502)

        if not transcript:
            return JSONResponse({"error": "No speech was detected."}, status_code=422)
        return JSONResponse({"text": transcript})

    async def scan_letter(request: Request) -> JSONResponse:
        state = store.get_state()
        language = state.get("language", "en")
        content_type_header = request.headers.get("content-type", "")

        if "multipart/form-data" in content_type_header:
            form = await request.form()
            language = str(form.get("language") or language)
            sample_id = form.get("sample_id")
            upload = form.get("file")
            if sample_id:
                result = analyze_letter(sample_id=str(sample_id), language=language)
                return JSONResponse(result)
            if upload is not None and hasattr(upload, "read"):
                file_bytes = await upload.read()
                try:
                    result = analyze_letter(
                        file_bytes=file_bytes,
                        filename=getattr(upload, "filename", "letter.jpg"),
                        content_type=getattr(upload, "content_type", "image/jpeg"),
                        language=language,
                    )
                except ValueError as exc:
                    return JSONResponse({"error": str(exc)}, status_code=400)
                return JSONResponse(result)
            return JSONResponse({"error": "Please upload a photo/PDF or pick a sample letter."}, status_code=400)

        body = await _read_json(request)
        sample_id = body.get("sample_id")
        language = str(body.get("language") or language)
        if not sample_id:
            return JSONResponse({"error": "Missing sample_id or file."}, status_code=400)
        result = analyze_letter(sample_id=str(sample_id), language=language)
        return JSONResponse(result)

    async def translate_letter(request: Request) -> JSONResponse:
        body = await _read_json(request)
        letter = body.get("letter")
        if not isinstance(letter, dict):
            return JSONResponse({"error": "Missing letter payload."}, status_code=400)
        lang = str(body.get("language") or store.get_state().get("language", "en"))
        return JSONResponse(translate_letter_payload(letter, language=lang))

    routes = [
        Route("/", index, methods=["GET"]),
        Route("/sw.js", service_worker, methods=["GET"]),
        Route("/api/state", get_state, methods=["GET"]),
        Route("/api/auth/singpass", singpass_login, methods=["POST"]),
        Route("/api/auth/logout", singpass_logout, methods=["POST"]),
        Route("/api/benefits", get_benefits, methods=["GET"]),
        Route("/api/language", set_language, methods=["POST"]),
        Route("/api/profile", update_profile, methods=["PUT"]),
        Route("/api/todos", add_todo, methods=["POST"]),
        Route("/api/todos/{todo_id}/done", toggle_todo_done, methods=["POST"]),
        Route("/api/todos/{todo_id}/remind", toggle_todo_remind, methods=["POST"]),
        Route("/api/todos/{todo_id}", delete_todo, methods=["DELETE"]),
        Route("/api/ask", ask, methods=["POST"]),
        Route("/api/transcribe-voice", transcribe_voice, methods=["POST"]),
        Route("/api/scan-letter", scan_letter, methods=["POST"]),
        Route("/api/translate-letter", translate_letter, methods=["POST"]),
        Mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static"),
    ]
    return Starlette(routes=routes)


async def _read_json(request: Request) -> dict[str, Any]:
    try:
        data = await request.json()
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}
