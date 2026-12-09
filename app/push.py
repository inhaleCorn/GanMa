"""Background Web Push reminders (Milestone 3.2).

How it works
------------
1. The browser subscribes to push with our VAPID public key and sends the
   subscription to ``POST /api/push/subscribe`` (saved per user).
2. When a senior sets a reminder, the exact time is saved on the to-do
   (``remind_at_ts``, seconds since epoch, UTC).
3. ``dispatch_due_reminders()`` finds reminders that are due and sends a push
   to every subscribed device, even if the app/tab is closed. It runs:
     * every ``GANMA_PUSH_INTERVAL`` seconds in a background loop when you run
       ``python main.py`` locally, and
     * whenever ``/api/push/dispatch`` is called (use a cron job in production,
       e.g. cron-job.org every minute, with the ``CRON_SECRET`` header).

VAPID keys come from ``VAPID_PUBLIC_KEY`` / ``VAPID_PRIVATE_KEY``. If they are
not set (local development only), a key pair is generated once and saved to
``data/vapid_keys.json`` (git-ignored).
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
from pathlib import Path
from typing import Any, Callable

logger = logging.getLogger("ganma.push")

DEFAULT_KEYS_PATH = Path(__file__).resolve().parent.parent / "data" / "vapid_keys.json"

REMINDER_TITLES = {
    "en": "GanMa?! Reminder",
    "zh": "GanMa?! 提醒",
    "ms": "Peringatan GanMa?!",
    "ta": "GanMa?! நினைவூட்டல்",
}

# Result of sending one push: "sent", "gone" (subscription expired -> remove it) or "failed".
PushSender = Callable[[dict[str, Any], dict[str, Any]], str]

_cached_keys: dict[str, str] | None = None


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def generate_vapid_keys() -> dict[str, str]:
    """Return a fresh {"public_key", "private_key"} pair (both base64url)."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    private = ec.generate_private_key(ec.SECP256R1())
    raw_private = private.private_numbers().private_value.to_bytes(32, "big")
    raw_public = private.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint
    )
    return {"public_key": _b64url(raw_public), "private_key": _b64url(raw_private)}


def get_vapid_keys(keys_path: Path | None = None) -> dict[str, str] | None:
    """VAPID keys from env, else (local dev) from/into data/vapid_keys.json."""
    global _cached_keys
    public = (os.getenv("VAPID_PUBLIC_KEY") or "").strip()
    private = (os.getenv("VAPID_PRIVATE_KEY") or "").strip()
    if public and private:
        return {"public_key": public, "private_key": private}
    if _cached_keys and keys_path is None:
        return _cached_keys
    if os.getenv("VERCEL"):
        # Serverless: the filesystem is temporary, so keys must come from env vars.
        return None
    path = keys_path or Path(os.getenv("GANMA_VAPID_KEYS_PATH") or DEFAULT_KEYS_PATH)
    try:
        if path.exists():
            keys = json.loads(path.read_text(encoding="utf-8"))
        else:
            keys = generate_vapid_keys()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(keys, indent=2), encoding="utf-8")
            logger.info("Generated local VAPID keys at %s", path)
    except Exception as exc:  # pragma: no cover - only on unusual filesystems
        logger.warning("Could not load/generate VAPID keys: %s", exc)
        return None
    if keys_path is None:
        _cached_keys = keys
    return keys


def push_enabled() -> bool:
    try:
        import pywebpush  # noqa: F401
    except ImportError:
        return False
    return get_vapid_keys() is not None


def send_web_push(subscription: dict[str, Any], payload: dict[str, Any]) -> str:
    """Send one push message. Returns "sent", "gone" or "failed"."""
    keys = get_vapid_keys()
    if not keys:
        return "failed"
    try:
        from pywebpush import WebPushException, webpush
    except ImportError:
        logger.warning("pywebpush is not installed; run pip install -r requirements.txt")
        return "failed"
    subject = (os.getenv("VAPID_SUBJECT") or "mailto:ganma-team@example.com").strip()
    try:
        webpush(
            subscription_info=subscription,
            data=json.dumps(payload, ensure_ascii=False),
            vapid_private_key=keys["private_key"],
            vapid_claims={"sub": subject},
            ttl=24 * 60 * 60,
            timeout=10,
        )
        return "sent"
    except WebPushException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status in (404, 410):
            return "gone"
        if status in (401, 403):
            # Subscription was made with a different VAPID key (e.g. the
            # project folder moved and new keys were generated). It can never
            # work again; drop it. The browser re-subscribes on next visit.
            logger.warning(
                "Web push rejected (%s): this browser subscribed with an old push key. "
                "Removed it - reload the app in the browser to subscribe again.",
                status,
            )
            return "gone"
        logger.warning("Web push failed (%s): %s", status, exc)
        return "failed"
    except Exception as exc:  # network errors etc.
        logger.warning("Web push failed: %s", exc)
        return "failed"


def build_reminder_payload(todo: dict[str, Any], language: str = "en") -> dict[str, Any]:
    title = REMINDER_TITLES.get(language, REMINDER_TITLES["en"])
    parts = [str(todo.get("title") or "Reminder")]
    due = str(todo.get("due_date") or "").strip()
    where = str(todo.get("where") or "").strip()
    if due and due.lower() != "soon":
        parts.append(due)
    if where and where.lower() != "to confirm":
        parts.append(where)
    return {
        "title": title,
        "body": " · ".join(parts),
        "route": "todos",
        "tag": f"todo-{todo.get('id', '')}",
    }


def dispatch_due_reminders(store: Any, now: float | None = None, sender: PushSender | None = None) -> dict[str, int]:
    """Send every reminder that is due. Safe to call as often as you like."""
    send = sender or send_web_push
    due_items = store.claim_due_push_reminders(now=now)
    summary = {"due": len(due_items), "sent": 0, "failed": 0, "removed": 0}
    for entry in due_items:
        payload = build_reminder_payload(entry["todo"], entry.get("language", "en"))
        for sub in entry["subscriptions"]:
            result = send(sub, payload)
            if result == "sent":
                summary["sent"] += 1
            elif result == "gone":
                store.remove_push_subscription(sub.get("endpoint", ""), user_id=entry["user_id"])
                summary["removed"] += 1
            else:
                summary["failed"] += 1
    if summary["due"]:
        logger.info("Push dispatch: %s", summary)
    return summary


def send_test_push(store: Any, user_id: str, sender: PushSender | None = None) -> dict[str, int]:
    send = sender or send_web_push
    state = store.get_state(user_id=user_id)
    subs = list(state.get("push_subscriptions") or [])
    payload = {
        "title": REMINDER_TITLES.get(state.get("language", "en"), REMINDER_TITLES["en"]),
        "body": "Test reminder: phone notifications are working.",
        "route": "todos",
        "tag": "ganma-test",
    }
    summary = {"sent": 0, "failed": 0, "removed": 0, "devices": len(subs)}
    for sub in subs:
        result = send(sub, payload)
        if result == "sent":
            summary["sent"] += 1
        elif result == "gone":
            store.remove_push_subscription(sub.get("endpoint", ""), user_id=user_id)
            summary["removed"] += 1
        else:
            summary["failed"] += 1
    return summary


async def reminder_loop(store: Any, interval: float = 15.0) -> None:
    """Local background scheduler: check for due reminders every `interval` seconds."""
    while True:
        try:
            await asyncio.to_thread(dispatch_due_reminders, store)
        except Exception as exc:  # never let the loop die
            logger.warning("Reminder loop error: %s", exc)
        await asyncio.sleep(interval)