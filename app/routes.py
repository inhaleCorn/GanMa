"""Starlette application factory and API routes for GanMa."""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import time
from datetime import date
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from app.assistant import (
    SAMPLE_LETTERS,
    TranscriptionNotConfiguredError,
    analyze_letter,
    answer_question,
    detect_text_language,
    localize_letter_record,
    parse_todo_text,
    transcribe_audio,
    translate_letter_payload,
    translate_texts_batch,
    translate_todos_payload,
)
from app.auth import (
    OIDC_TX_COOKIE_NAME,
    SESSION_COOKIE_NAME,
    SingpassOIDCClient,
    get_auth_config,
    is_demo_mode,
    sign_token,
    verify_token,
)
from app.benefits import evaluate_benefits
from app.hotline_hours import annotate_hotlines
from app.i18n import localize_hotlines, localize_sample_list, normalize_lang
from app.push import dispatch_due_reminders, get_vapid_keys, push_enabled, reminder_loop, send_test_push
from app.storage import Store, todo_visible, visible_todos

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


def _parse_remind_ts(value: Any) -> float | None:
    """Accept a reminder time in seconds or milliseconds since epoch (UTC)."""
    try:
        ts = float(value)
    except (TypeError, ValueError):
        return None
    if ts > 1e12:  # milliseconds from JavaScript Date.now()
        ts /= 1000.0
    now = time.time()
    if ts < now - 24 * 3600 or ts > now + 400 * 24 * 3600:
        return None
    return ts


def create_app(store_path: Path | str | None = None, database_url: str | None = None) -> Starlette:
    """Create and configure the Starlette ASGI app."""
    store = Store(path=store_path, database_url=database_url)

    def _current_user_id(request: Request) -> str:
        session_claims = verify_token(request.cookies.get(SESSION_COOKIE_NAME))
        if session_claims and isinstance(session_claims.get("uid"), str) and session_claims["uid"].strip():
            return session_claims["uid"].strip()
        return "default"

    def _client_todos(state: dict[str, Any]) -> list[dict[str, Any]]:
        """To-dos to send to the app: hides recurring ones not due within a month, then translates."""
        return translate_todos_payload(visible_todos(state.get("todos", [])), language=state.get("language", "en"))

    def _safe_page_context(value: Any) -> dict[str, Any] | None:
        if not isinstance(value, dict):
            return None
        allowed_routes = {"home", "todos", "others", "benefits", "profile", "ask", "scan", "letter-result", "hotlines"}
        route = value.get("route")
        if not isinstance(route, str) or route not in allowed_routes:
            return None

        def clean_item(item: Any) -> dict[str, str] | None:
            if not isinstance(item, dict):
                return None
            allowed_fields = ("title", "category", "amount", "date", "where", "summary", "status")
            return {
                key: field[:240]
                for key in allowed_fields
                if isinstance((field := item.get(key)), str) and field.strip()
            }

        context: dict[str, Any] = {"route": route}
        text_size = value.get("text_size")
        if isinstance(text_size, str) and text_size in {"normal", "large", "extraLarge"}:
            context["text_size"] = text_size
        if isinstance(value.get("filter"), str):
            context["filter"] = value["filter"][:32]
        if isinstance(value.get("summary"), str):
            context["summary"] = value["summary"][:600]
        selected_item = clean_item(value.get("selected_item"))
        if selected_item:
            context["selected_item"] = selected_item
        if isinstance(value.get("items"), list):
            items = [clean for item in value["items"][:6] if (clean := clean_item(item))]
            if items:
                context["items"] = items
        return context

    def _safe_letter_context(value: Any) -> dict[str, Any] | None:
        if not isinstance(value, dict):
            return None
        allowed_fields = ("sender", "dated", "letter_type", "in_short", "steps", "important", "scam_check", "key_info", "suggested_todo")
        context = {key: value[key] for key in allowed_fields if key in value}
        if isinstance(context.get("steps"), list):
            context["steps"] = [step[:300] for step in context["steps"][:6] if isinstance(step, str)]
        if isinstance(context.get("key_info"), list):
            context["key_info"] = [
                {"label": item["label"][:100], "value": item["value"][:200]}
                for item in context["key_info"][:6]
                if isinstance(item, dict) and isinstance(item.get("label"), str) and isinstance(item.get("value"), str)
            ]
        if isinstance(context.get("scam_check"), dict):
            context["scam_check"] = {
                key: context["scam_check"][key][:300]
                for key in ("status", "label", "note")
                if isinstance(context["scam_check"].get(key), str)
            }
        if isinstance(context.get("suggested_todo"), dict):
            suggestion = context["suggested_todo"]
            clean_suggestion = {
                key: suggestion[key][:160 if key == "title" else 120]
                for key in ("title", "due_date", "where", "frequency")
                if isinstance(suggestion.get(key), str)
            }
            tags = suggestion.get("tags")
            if isinstance(tags, list):
                clean_suggestion["tags"] = [tag[:40] for tag in tags[:8] if isinstance(tag, str)]
            context["suggested_todo"] = clean_suggestion
        for key in ("sender", "dated", "letter_type", "in_short", "important"):
            if isinstance(context.get(key), str):
                context[key] = context[key][:600]
        return context

    def _safe_history(value: Any) -> list[dict[str, str]] | None:
        if not isinstance(value, list):
            return None
        cleaned: list[dict[str, str]] = []
        for turn in value[-6:]:
            if not isinstance(turn, dict):
                continue
            q = turn.get("question")
            if not isinstance(q, str) or not q.strip():
                continue
            entry: dict[str, str] = {"question": q.strip()[:200]}
            heading = turn.get("heading")
            if isinstance(heading, str) and heading.strip():
                entry["heading"] = heading.strip()[:160]
            summary = turn.get("summary")
            if isinstance(summary, str) and summary.strip():
                entry["summary"] = summary.strip()[:300]
            cleaned.append(entry)
        return cleaned or None

    def _localized_state(state: dict[str, Any]) -> dict[str, Any]:
        lang = state.get("language", "en")
        state["evaluated_benefits"] = evaluate_benefits(state.get("profile", {}), language=lang)
        state["hotlines"] = annotate_hotlines(localize_hotlines(state.get("hotlines", {}), language=lang), language=lang)
        state["sample_letters"] = localize_sample_list(SAMPLE_LETTERS, language=lang)
        state["todos"] = _client_todos(state)
        norm_lang = normalize_lang(lang)
        state["scanned_history"] = [
            localize_letter_record(entry, norm_lang) if isinstance(entry, dict) else entry
            for entry in (state.get("scanned_history") or [])
        ]
        state["voice_auto_detect"] = bool(os.getenv("GEMINI_API_KEY", "").strip())
        state["auth_config"] = get_auth_config()
        return state

    async def index(request: Request):
        user_id = _current_user_id(request)
        state = _localized_state(store.get_state(user_id=user_id))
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
        return JSONResponse(_localized_state(store.get_state(user_id=_current_user_id(request))))

    async def auth_config(request: Request) -> JSONResponse:
        return JSONResponse(get_auth_config())

    async def singpass_oidc_login(request: Request):
        oidc = SingpassOIDCClient()
        if not oidc.config.is_configured:
            return JSONResponse(
                {"error": "Singpass OIDC is not configured on this server.", "demo_mode": is_demo_mode()},
                status_code=501,
            )
        state_val = os.urandom(16).hex()
        nonce_val = os.urandom(16).hex()
        verifier, challenge = oidc.generate_pkce_pair()
        authorize_url = oidc.build_authorize_url(state_val, nonce_val, challenge)
        tx_token = sign_token({"state": state_val, "nonce": nonce_val, "verifier": verifier}, max_age_seconds=600)
        if request.query_params.get("format") == "json":
            resp: JSONResponse | RedirectResponse = JSONResponse({"authorize_url": authorize_url, "state": state_val})
        else:
            resp = RedirectResponse(url=authorize_url, status_code=302)
        resp.set_cookie(OIDC_TX_COOKIE_NAME, tx_token, httponly=True, samesite="lax", max_age=600, path="/")
        return resp

    async def singpass_oidc_callback(request: Request):
        err = request.query_params.get("error")
        if err:
            return JSONResponse({"error": f"Singpass authentication error: {err}"}, status_code=400)
        code = (request.query_params.get("code") or "").strip()
        state_param = (request.query_params.get("state") or "").strip()
        tx_claims = verify_token(request.cookies.get(OIDC_TX_COOKIE_NAME))
        if not code or not state_param or not tx_claims or tx_claims.get("state") != state_param:
            return JSONResponse({"error": "Invalid or expired Singpass login state."}, status_code=400)

        oidc = SingpassOIDCClient()
        if not oidc.config.is_configured:
            return JSONResponse({"error": "Singpass OIDC is not configured."}, status_code=501)
        try:
            user_id, profile_data, nric_masked = oidc.complete_login(code, str(tx_claims.get("verifier") or ""))
        except Exception:
            logger.exception("Singpass OIDC token/MyInfo exchange failed.")
            return JSONResponse({"error": "Could not verify Singpass identity."}, status_code=502)

        localized = _localized_state(
            store.singpass_oidc_login(profile_data=profile_data, nric_masked=nric_masked, user_id=user_id)
        )
        session_token = sign_token({"uid": user_id})
        if request.query_params.get("format") == "json":
            resp: JSONResponse | RedirectResponse = JSONResponse(localized)
        else:
            resp = RedirectResponse(url="/#home", status_code=302)
        resp.delete_cookie(OIDC_TX_COOKIE_NAME, path="/")
        resp.set_cookie(SESSION_COOKIE_NAME, session_token, httponly=True, samesite="lax", max_age=86400 * 7, path="/")
        return resp

    async def singpass_login(request: Request) -> JSONResponse:
        if not is_demo_mode():
            return JSONResponse({"error": "Demo persona login is disabled; use Singpass OIDC login."}, status_code=403)
        body = await _read_json(request)
        persona_id = str(body.get("persona_id", "teo"))
        user_id = _current_user_id(request)
        state = _localized_state(store.singpass_login(persona_id=persona_id, user_id=user_id))
        resp = JSONResponse(state)
        resp.set_cookie(SESSION_COOKIE_NAME, sign_token({"uid": user_id}), httponly=True, samesite="lax", max_age=86400 * 7, path="/")
        return resp

    async def singpass_logout(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        state = _localized_state(store.logout(user_id=user_id))
        resp = JSONResponse(state)
        resp.delete_cookie(SESSION_COOKIE_NAME, path="/")
        return resp

    async def get_benefits(request: Request) -> JSONResponse:
        state = store.get_state(user_id=_current_user_id(request))
        lang = request.query_params.get("language") or state.get("language", "en")
        return JSONResponse(evaluate_benefits(state.get("profile", {}), language=lang))

    async def set_language(request: Request) -> JSONResponse:
        body = await _read_json(request)
        lang = str(body.get("language", "en"))
        data = store.set_language(lang, user_id=_current_user_id(request))
        localized = _localized_state(data)
        return JSONResponse(
            {
                "language": localized["language"],
                "evaluated_benefits": localized["evaluated_benefits"],
                "hotlines": localized["hotlines"],
                "sample_letters": localized["sample_letters"],
                "todos": localized["todos"],
                "scanned_history": localized["scanned_history"],
            }
        )

    async def update_profile(request: Request) -> JSONResponse:
        body = await _read_json(request)
        user_id = _current_user_id(request)
        updated = store.update_profile(body, user_id=user_id)
        lang = store.get_state(user_id=user_id).get("language", "en")
        return JSONResponse({"profile": updated, "evaluated_benefits": evaluate_benefits(updated, language=lang)})

    async def parse_todo(request: Request) -> JSONResponse:
        body = await _read_json(request)
        raw_text = str(body.get("text") or "").strip()
        if not raw_text or len(raw_text) > 500:
            return JSONResponse({"error": "Enter a to-do in 1 to 500 characters."}, status_code=400)

        user_id = _current_user_id(request)
        state = store.get_state(user_id=user_id)
        language = normalize_lang(str(body.get("language") or state.get("language") or "en"))
        raw_today = str(body.get("today") or "").strip()
        try:
            reference_date = date.fromisoformat(raw_today) if raw_today else date.today()
        except ValueError:
            return JSONResponse({"error": "Use a local date in YYYY-MM-DD format."}, status_code=400)

        parsed = parse_todo_text(raw_text, language=language, reference_date=reference_date)
        unspecified_due_dates = {"Soon", "近期", "Tidak lama lagi", "விரைவில்", "जल्द ही", "Not specified", "Unstated", "N/A", "TBD"}
        unspecified_locations = {"To confirm", "待确认", "Untuk disahkan", "உறுதிப்படுத்த வேண்டும்", "पुष्टि करनी है", "Not specified", "Unstated", "N/A", "TBD"}
        parsed_due = str(parsed.get("due_date") or "").strip()
        parsed_where = str(parsed.get("where") or "").strip()
        if parsed_due in unspecified_due_dates or parsed_due.lower() in {"soon", "not specified", "unstated", "n/a", "tbd"}:
            parsed_due = ""
        if parsed_where in unspecified_locations or parsed_where.lower() in {"to confirm", "not specified", "unstated", "n/a", "tbd"}:
            parsed_where = ""
        if parsed_where == "The Polyclinic":
            parsed_where = "Polyclinic"

        return JSONResponse({
            "todo": {
                "title": str(parsed.get("title") or "").strip(),
                "due_date": parsed_due,
                "where": parsed_where,
                "frequency": str(parsed.get("frequency") or "One-time"),
                "tags": parsed.get("tags") if isinstance(parsed.get("tags"), list) else [],
            }
        })

    async def add_todo(request: Request) -> JSONResponse:
        body = await _read_json(request)
        raw_title = str(body.get("title", ""))
        due_date = str(body.get("due_date", "Soon"))
        where = str(body.get("where", "To confirm"))
        frequency = str(body.get("frequency", "One-time"))
        tags = body.get("tags") if isinstance(body.get("tags"), list) else []

        user_id = _current_user_id(request)
        if body.get("smart_parse") and raw_title.strip():
            lang = str(body.get("language") or store.get_state(user_id=user_id).get("language", "en"))
            from app.assistant import _is_unclear_prompt
            if _is_unclear_prompt(raw_title):
                return JSONResponse({"error": "Sorry, can you repeat that? I didn't catch what task to add."}, status_code=400)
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
                user_id=user_id,
            )
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        state = store.get_state(user_id=user_id)
        todos_localized = _client_todos(state)
        state_lang = normalize_lang(state.get("language", "en"))
        need_resp_loc = state_lang != "en" or detect_text_language(item.get("title", ""), fallback=state_lang) != state_lang
        localized_item = (
            next((t for t in todos_localized if t.get("id") == item.get("id")), None)
            or translate_todos_payload([item], language=state_lang)[0]
        ) if need_resp_loc else item
        return JSONResponse({"todo": localized_item, "todos": todos_localized}, status_code=201)

    async def toggle_todo_done(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        todo_id = request.path_params["todo_id"]
        item = store.toggle_todo_done(todo_id, user_id=user_id)
        if item is None:
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        next_todo = item.pop("next_todo", None)
        state = store.get_state(user_id=user_id)
        language = state.get("language", "en")
        if next_todo:
            show_from = next_todo.get("show_from")
            hidden = not todo_visible(next_todo)
            next_todo = translate_todos_payload([next_todo], language=language)[0]
            # Tell the app when the hidden next occurrence will reappear.
            next_todo["hidden"] = hidden
            if show_from:
                start = date.fromisoformat(show_from)
                next_todo["show_from_label"] = f"{start.day} {start:%b %Y}"
        return JSONResponse({
            "todo": item,
            "next_todo": next_todo,
            "todos": _client_todos(state),
        })

    async def toggle_todo_remind(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        todo_id = request.path_params["todo_id"]
        body = await _read_json(request)
        remind_at = body.get("remind_at") if isinstance(body.get("remind_at"), str) else None
        remind_at_ts = _parse_remind_ts(body.get("remind_at_ts"))
        item = store.toggle_todo_remind(todo_id, remind_at=remind_at, user_id=user_id, remind_at_ts=remind_at_ts)
        if item is None:
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        state = store.get_state(user_id=user_id)
        return JSONResponse({"todo": item, "todos": _client_todos(state)})

    # ------------------------------------------------------------------
    # Background Web Push reminders (Milestone 3.2)
    # ------------------------------------------------------------------

    async def push_public_key(request: Request) -> JSONResponse:
        keys = get_vapid_keys() if push_enabled() else None
        return JSONResponse({"enabled": bool(keys), "public_key": keys["public_key"] if keys else None})

    async def push_subscribe(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        body = await _read_json(request)
        subscription = body.get("subscription") if isinstance(body.get("subscription"), dict) else body
        try:
            store.save_push_subscription(subscription, user_id=user_id)
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        return JSONResponse({"ok": True}, status_code=201)

    async def push_unsubscribe(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        body = await _read_json(request)
        endpoint = str(body.get("endpoint") or "")
        removed = store.remove_push_subscription(endpoint, user_id=user_id) if endpoint else False
        return JSONResponse({"ok": True, "removed": removed})

    async def push_test(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        if not push_enabled():
            return JSONResponse({"error": "Push is not set up on the server."}, status_code=503)
        summary = await asyncio.to_thread(send_test_push, store, user_id)
        return JSONResponse(summary)

    async def push_dispatch(request: Request) -> JSONResponse:
        """Send all due reminders. Call this from a cron job every minute in production."""
        secret = (os.getenv("CRON_SECRET") or "").strip()
        if secret:
            given = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
            given = given or request.query_params.get("key", "")
            if given != secret:
                return JSONResponse({"error": "Unauthorized"}, status_code=401)
        elif os.getenv("VERCEL"):
            return JSONResponse({"error": "Set CRON_SECRET to enable dispatch."}, status_code=401)
        if not push_enabled():
            return JSONResponse({"error": "Push is not set up on the server."}, status_code=503)
        summary = await asyncio.to_thread(dispatch_due_reminders, store)
        return JSONResponse(summary)

    async def delete_todo(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        todo_id = request.path_params["todo_id"]
        if not store.delete_todo(todo_id, user_id=user_id):
            return JSONResponse({"error": "To-do not found"}, status_code=404)
        state = store.get_state(user_id=user_id)
        return JSONResponse({"todos": _client_todos(state)})

    async def ask(request: Request) -> JSONResponse:
        body = await _read_json(request)
        user_id = _current_user_id(request)
        state = store.get_state(user_id=user_id)
        question = str(body.get("question", "")).strip()
        language = str(body.get("language") or state.get("language", "en"))
        letter_context = _safe_letter_context(body.get("letter_context"))
        page_context = _safe_page_context(body.get("page_context"))
        history = _safe_history(body.get("history"))
        force_language = bool(body.get("force_language"))
        localized_todos = translate_todos_payload(state["todos"], language=language)
        result = answer_question(
            question=question,
            profile=state["profile"],
            benefits=state["benefits"],
            todos=localized_todos,
            language=language,
            letter_context=letter_context,
            page_context=page_context,
            history=history,
            force_language=force_language,
        )
        action = result.get("action")
        if body.get("defer_actions") is not True and isinstance(action, dict) and action.get("type") == "add_todo":
            todo_spec = action.get("todo") or {}
            title = str(todo_spec.get("title", "")).strip()
            if title:
                item = store.add_todo(
                    title=title,
                    due_date=str(todo_spec.get("due_date") or "Soon"),
                    where=str(todo_spec.get("where") or "To confirm"),
                    frequency=str(todo_spec.get("frequency") or "One-time"),
                    tags=todo_spec.get("tags") if isinstance(todo_spec.get("tags"), list) else [],
                    user_id=user_id,
                )
                action["todo"] = item
                result["todo"] = item
                latest = store.get_state(user_id=user_id)
                result["todos"] = _client_todos(latest)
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
        raw_ui_lang = str(form.get("ui_language") or "").strip().lower()
        ui_language = normalize_lang(raw_ui_lang) if raw_ui_lang else None
        try:
            transcript = transcribe_audio(audio_bytes, mime_type, language, ui_language=ui_language)
        except TranscriptionNotConfiguredError as exc:
            return JSONResponse({"error": str(exc)}, status_code=503)
        except Exception:
            logger.exception("Gemini voice transcription failed.")
            return JSONResponse({"error": "Speech transcription failed."}, status_code=502)

        if not transcript:
            return JSONResponse({"error": "No speech was detected."}, status_code=422)
        return JSONResponse({"text": transcript})

    async def scan_letter(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        state = store.get_state(user_id=user_id)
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
                upload_name = getattr(upload, "filename", "letter.jpg")
                try:
                    result = analyze_letter(
                        file_bytes=file_bytes,
                        filename=upload_name,
                        content_type=getattr(upload, "content_type", "image/jpeg"),
                        language=language,
                    )
                except ValueError as exc:
                    return JSONResponse({"error": str(exc)}, status_code=400)
                result["source_language"] = normalize_lang(language)
                record, updated_history = store.add_scan_history(result, filename=upload_name, user_id=user_id)
                result["scan_history_id"] = record["id"]
                result["scanned_history"] = updated_history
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
        user_id = _current_user_id(request)
        state = store.get_state(user_id=user_id)
        lang = str(body.get("language") or state.get("language", "en"))
        # Scanned uploads are stored in their original language: always translate from that,
        # whatever version the app sent, so switching languages never stacks translations.
        scan_id = str(letter.get("scan_history_id") or "")
        if not scan_id and str(letter.get("id") or "").startswith("scan-"):
            scan_id = str(letter["id"])
        original = store.get_scan_history_item(scan_id, user_id=user_id) if scan_id else None
        return JSONResponse(translate_letter_payload(letter, language=lang, original=original))

    async def translate_texts(request: Request) -> JSONResponse:
        body = await _read_json(request)
        texts = body.get("texts")
        if not isinstance(texts, list):
            return JSONResponse({"error": "Missing texts list."}, status_code=400)
        state = store.get_state(user_id=_current_user_id(request))
        lang = str(body.get("language") or state.get("language", "en"))
        return JSONResponse({"translations": translate_texts_batch(texts, language=lang)})

    async def delete_scan_history_item(request: Request) -> JSONResponse:
        user_id = _current_user_id(request)
        scan_id = request.path_params["scan_id"]
        updated = store.delete_scan_history(scan_id, user_id=user_id)
        if updated is None:
            return JSONResponse({"error": "Scan record not found"}, status_code=404)
        return JSONResponse({"scanned_history": updated})

    routes = [
        Route("/", index, methods=["GET"]),
        Route("/sw.js", service_worker, methods=["GET"]),
        Route("/api/state", get_state, methods=["GET"]),
        Route("/api/auth/config", auth_config, methods=["GET"]),
        Route("/api/auth/singpass", singpass_login, methods=["POST"]),
        Route("/api/auth/singpass/login", singpass_oidc_login, methods=["GET"]),
        Route("/api/auth/singpass/callback", singpass_oidc_callback, methods=["GET"]),
        Route("/api/auth/logout", singpass_logout, methods=["POST"]),
        Route("/api/benefits", get_benefits, methods=["GET"]),
        Route("/api/language", set_language, methods=["POST"]),
        Route("/api/profile", update_profile, methods=["PUT"]),
        Route("/api/todos/parse", parse_todo, methods=["POST"]),
        Route("/api/extract-todo", parse_todo, methods=["POST"]),
        Route("/api/todos", add_todo, methods=["POST"]),
        Route("/api/todos/{todo_id}/done", toggle_todo_done, methods=["POST"]),
        Route("/api/todos/{todo_id}/remind", toggle_todo_remind, methods=["POST"]),
        Route("/api/todos/{todo_id}", delete_todo, methods=["DELETE"]),
        Route("/api/push/public-key", push_public_key, methods=["GET"]),
        Route("/api/push/subscribe", push_subscribe, methods=["POST"]),
        Route("/api/push/unsubscribe", push_unsubscribe, methods=["POST"]),
        Route("/api/push/test", push_test, methods=["POST"]),
        Route("/api/push/dispatch", push_dispatch, methods=["GET", "POST"]),
        Route("/api/ask", ask, methods=["POST"]),
        Route("/api/transcribe-voice", transcribe_voice, methods=["POST"]),
        Route("/api/scan-letter", scan_letter, methods=["POST"]),
        Route("/api/scan-history/{scan_id}", delete_scan_history_item, methods=["DELETE"]),
        Route("/api/translate-letter", translate_letter, methods=["POST"]),
        Route("/api/translate-texts", translate_texts, methods=["POST"]),
        Mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static"),
    ]
    @contextlib.asynccontextmanager
    async def lifespan(app: Starlette):
        # Local background scheduler for push reminders. On Vercel (serverless),
        # nothing runs between requests, so use a cron job on /api/push/dispatch instead.
        task = None
        if not os.getenv("VERCEL") and os.getenv("GANMA_PUSH_SCHEDULER", "1") != "0" and push_enabled():
            interval = float(os.getenv("GANMA_PUSH_INTERVAL", "15") or 15)
            task = asyncio.create_task(reminder_loop(store, interval=interval))
            logger.info("Push reminder scheduler running every %ss", interval)
        try:
            yield
        finally:
            if task:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task

    return Starlette(routes=routes, lifespan=lifespan)


async def _read_json(request: Request) -> dict[str, Any]:
    try:
        data = await request.json()
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}