"""Opening hours for GanMa?! hotlines, and an "open now?" check in Singapore time.

Hours are looked up by phone number, so users whose hotline list was saved
before this file existed still get the status. Sources (checked Dec 2026):
CPF, CHAS, GovBenefits/MOF, PA, MSF, AIC and SPF/ScamShield official pages.
Public holidays are not tracked: the hours text says so instead.
"""

from __future__ import annotations

import copy
from datetime import datetime, time
from typing import Any

try:
    from zoneinfo import ZoneInfo

    SG_TZ = ZoneInfo("Asia/Singapore")
except Exception:  # pragma: no cover - zoneinfo data missing
    from datetime import timedelta, timezone

    SG_TZ = timezone(timedelta(hours=8))

ALWAYS = "always"

WEEKDAYS = (0, 1, 2, 3, 4)
EVERY_DAY = (0, 1, 2, 3, 4, 5, 6)

# number (spaces removed) -> ALWAYS, or list of (days, open, close).
# A close time of 24:00 is written as time(23, 59, 59).
SCHEDULES: dict[str, Any] = {
    "995": ALWAYS,
    "999": ALWAYS,
    "1799": ALWAYS,
    "1767": ALWAYS,
    "18006506060": [(WEEKDAYS, time(8, 30), time(20, 30)), ((5,), time(8, 30), time(16, 0))],
    "18002271188": [(WEEKDAYS, time(8, 30), time(17, 30))],
    "18002752427": [(WEEKDAYS, time(8, 30), time(18, 0))],
    "18002222888": [(WEEKDAYS, time(8, 30), time(17, 30))],
    "18002223399": [(WEEKDAYS, time(8, 30), time(17, 30))],
    "62255322": [(EVERY_DAY, time(8, 0), time(18, 0))],
    "18002220000": [(EVERY_DAY, time(7, 0), time(23, 59, 59))],
}

# Opening hours text per number and language.
HOURS_TEXT: dict[str, dict[str, str]] = {
    "ALWAYS": {
        "en": "24 hours, every day",
        "zh": "每天24小时",
        "ms": "24 jam, setiap hari",
        "ta": "தினமும் 24 மணி நேரம்",
    },
    "18006506060": {
        "en": "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm",
        "zh": "周一至周五 上午8:30–晚上8:30 · 周六 上午8:30–下午4:00",
        "ms": "Isn–Jum 8.30 pagi–8.30 malam · Sab 8.30 pagi–4 petang",
        "ta": "திங்கள்–வெள்ளி காலை 8.30–இரவு 8.30 · சனி காலை 8.30–மாலை 4",
    },
    "WEEKDAY_530": {
        "en": "Mon–Fri 8.30am–5.30pm · Closed on public holidays",
        "zh": "周一至周五 上午8:30–下午5:30 · 公共假期休息",
        "ms": "Isn–Jum 8.30 pagi–5.30 petang · Tutup pada cuti umum",
        "ta": "திங்கள்–வெள்ளி காலை 8.30–மாலை 5.30 · பொது விடுமுறையில் மூடப்படும்",
    },
    "18002752427": {
        "en": "Mon–Fri 8.30am–6pm · Closed on public holidays",
        "zh": "周一至周五 上午8:30–傍晚6:00 · 公共假期休息",
        "ms": "Isn–Jum 8.30 pagi–6 petang · Tutup pada cuti umum",
        "ta": "திங்கள்–வெள்ளி காலை 8.30–மாலை 6 · பொது விடுமுறையில் மூடப்படும்",
    },
    "62255322": {
        "en": "Every day 8am–6pm · Closed on public holidays",
        "zh": "每天 上午8:00–傍晚6:00 · 公共假期休息",
        "ms": "Setiap hari 8 pagi–6 petang · Tutup pada cuti umum",
        "ta": "தினமும் காலை 8–மாலை 6 · பொது விடுமுறையில் மூடப்படும்",
    },
    "18002220000": {
        "en": "Every day 7am–midnight",
        "zh": "每天 上午7:00–午夜12:00",
        "ms": "Setiap hari 7 pagi–12 tengah malam",
        "ta": "தினமும் காலை 7–நள்ளிரவு 12",
    },
}

_TEXT_KEY = {
    "18002271188": "WEEKDAY_530",
    "18002222888": "WEEKDAY_530",
    "18002223399": "WEEKDAY_530",
}


def _key(number: Any) -> str:
    return "".join(ch for ch in str(number or "") if ch.isdigit())


def sg_now() -> datetime:
    return datetime.now(SG_TZ)


def hotline_status(number: Any, now: datetime | None = None) -> str | None:
    """Return 'always', 'open', 'closed', or None if hours are unknown."""
    schedule = SCHEDULES.get(_key(number))
    if schedule is None:
        return None
    if schedule == ALWAYS:
        return ALWAYS
    now = now or sg_now()
    if now.tzinfo is not None:
        now = now.astimezone(SG_TZ)
    current = now.time()
    for days, opens, closes in schedule:
        if now.weekday() in days and opens <= current < closes:
            return "open"
    return "closed"


def hours_text(number: Any, language: str = "en") -> str | None:
    key = _key(number)
    schedule = SCHEDULES.get(key)
    if schedule is None:
        return None
    text_key = "ALWAYS" if schedule == ALWAYS else _TEXT_KEY.get(key, key)
    texts = HOURS_TEXT.get(text_key)
    if not texts:
        return None
    return texts.get(language) or texts["en"]


def annotate_hotlines(hotlines: dict[str, Any], language: str = "en", now: datetime | None = None) -> dict[str, Any]:
    """Add 'open_status' and 'hours' to every hotline whose hours are known."""
    out = copy.deepcopy(hotlines or {})
    now = now or sg_now()

    def _annotate(entry: Any) -> None:
        if not isinstance(entry, dict) or not entry.get("number"):
            return
        status = hotline_status(entry["number"], now)
        if status is None:
            return
        entry["open_status"] = status
        text = hours_text(entry["number"], language)
        if text:
            entry["hours"] = text

    for group in ("emergency", "my_benefits", "other_support"):
        for entry in out.get(group, []) or []:
            _annotate(entry)
    for key in ("non_emergency", "care_for_seniors"):
        _annotate(out.get(key))
    return out