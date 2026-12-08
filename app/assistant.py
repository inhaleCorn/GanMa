"""AI Q&A and Letter Scanning services for GanMa (with Gemini + offline fallback)."""

from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta
import base64
import io
import json
import os
import re
from typing import Any

from PIL import Image, ImageOps, UnidentifiedImageError
from pypdf import PdfReader

from app.benefits import evaluate_benefits
from app.i18n import localize_sample_letter, normalize_lang, tr_phrase

LANGUAGE_NAMES = {
    "en": "warm, simple Singapore English (clear and friendly for a 77-year-old senior)",
    "zh": "warm, simple Simplified Chinese (华语，亲切易懂，适合77岁长辈)",
    "ms": "warm, simple Bahasa Melayu (mesra dan mudah difahami untuk warga emas)",
    "ta": "warm, simple Tamil (தமிழ், மூத்த குடிமக்களுக்கு எளிமையாகவும் அன்பாகவும்)",
}

SAMPLE_LETTERS: dict[str, dict[str, Any]] = {
    "polyclinic": {
        "id": "polyclinic",
        "label": "Polyclinic Check-up Letter",
        "sender": "Toa Payoh Polyclinic (NHG)",
        "dated": "18 Dec 2026",
        "letter_type": "Appointment notice",
        "in_short": "Your 6-month check-up for high cholesterol, blood pressure, and diabetes is booked for 15 Jan 2027 at 9:30 AM at Toa Payoh Polyclinic.",
        "steps": [
            "Fast (no food or sweet drinks, plain water only) from 10:00 PM the night before for your blood test.",
            "Bring your NRIC, Pioneer Generation / CHAS card, and current medicine bottles on 15 Jan 2027.",
            "Call 6355 3000 if you need to change the date or time.",
        ],
        "important": "Arrive 15 minutes early at Level 2 Lab Counter. Fasting starts at 10:00 PM on 14 Jan 2027.",
        "scam_check": {
            "status": "safe",
            "label": "Verified Official Letter",
            "note": "Official NHG Polyclinic appointment notice. No suspicious links or bank password requests.",
        },
        "key_info": [
            {"label": "When", "value": "15 Jan 2027, 9:30 AM"},
            {"label": "Where", "value": "Toa Payoh Polyclinic, Level 2 Lab"},
            {"label": "Contact", "value": "6355 3000"},
        ],
        "suggested_todo": {
            "title": "Fasting blood test & 3 highs check-up",
            "due_date": "15 Jan 2027, 9:30 AM",
            "where": "Toa Payoh Polyclinic",
            "frequency": "Every 6 months",
            "tags": ["High cholesterol", "High blood pressure", "Diabetes"],
        },
        "preview_text": (
            "NATIONAL HEALTHCARE GROUP\n"
            "TOA PAYOH POLYCLINIC\n"
            "2003 Lorong 8 Toa Payoh, Singapore 319260\n\n"
            "Date: 18 Dec 2026\n"
            "Dear Mr Teo En Ming,\n\n"
            "NOTICE OF CHRONIC CARE APPOINTMENT\n"
            "Appointment Date: 15 Jan 2027\n"
            "Time: 9:30 AM (Please arrive 15 mins early at Level 2 Lab)\n"
            "Care Team: Team B — 3 Highs Chronic Review\n\n"
            "Please fast after 10:00 PM on 14 Jan 2027 (plain water is allowed).\n"
            "Bring your NRIC, Pioneer Generation Card, and current medication.\n"
            "To reschedule, call 6355 3000."
        ),
    },
    "bill": {
        "id": "bill",
        "label": "Hospital Clinic Bill",
        "sender": "Tan Tock Seng Hospital",
        "dated": "20 Dec 2026",
        "letter_type": "Medical bill",
        "in_short": "You have an outpatient clinic bill of $18.50 after your Pioneer Generation subsidy.",
        "steps": [
            "Check that your Pioneer Generation subsidy has already been deducted (original bill $74.00, you pay $18.50).",
            "You can pay at AXS machines, via PayNow QR on the bill, or at the clinic counter.",
            "If you have trouble paying, call TTSH Medical Social Workers at 6357 8222.",
        ],
        "important": "Amount to pay: $18.50. Please pay by 10 Jan 2027.",
        "scam_check": {
            "status": "safe",
            "label": "Verified Hospital Bill",
            "note": "Shows your NRIC last 4 characters and Pioneer Generation subsidy deduction.",
        },
        "key_info": [
            {"label": "Amount Due", "value": "$18.50"},
            {"label": "Due Date", "value": "10 Jan 2027"},
            {"label": "Contact", "value": "6357 8222"},
        ],
        "suggested_todo": {
            "title": "Pay Tan Tock Seng Hospital bill ($18.50)",
            "due_date": "10 Jan 2027",
            "where": "AXS / PayNow / TTSH Counter",
            "frequency": "One-time",
            "tags": ["Bill"],
        },
        "preview_text": (
            "TAN TOCK SENG HOSPITAL\n"
            "11 Jalan Tan Tock Seng, Singapore 308433\n\n"
            "Bill Date: 20 Dec 2026\n"
            "Patient: Teo En Ming (SXXXX771A)\n"
            "Total Charges: $74.00\n"
            "Pioneer Generation & Gov Subsidy: -$55.50\n"
            "NET AMOUNT PAYABLE: $18.50\n"
            "Payment Due Date: 10 Jan 2027\n"
            "Enquiries: 6357 8222"
        ),
    },
    "benefit": {
        "id": "benefit",
        "label": "CDC Vouchers Notice",
        "sender": "People's Association / GovBenefits",
        "dated": "2 Jan 2027",
        "letter_type": "Benefit notice",
        "in_short": "Your household can claim $300 in CDC Vouchers starting 3 Jan 2027 for heartland shops, hawkers, and supermarkets.",
        "steps": [
            "Claim digitally at go.gov.sg/cdcv with Singpass, or ask a family member to help.",
            "Prefer paper vouchers? Bring your NRIC to Toa Payoh Central Community Club for help.",
            "Never click SMS links asking for your bank PIN or OTP — real CDC messages never ask for bank passwords.",
        ],
        "important": "Claim from 3 Jan 2027. Do not share Singpass or bank OTP with callers.",
        "scam_check": {
            "status": "safe",
            "label": "Verified GovBenefits Notice",
            "note": "Uses official go.gov.sg/cdcv domain and Singpass login. Never asks for bank PINs.",
        },
        "key_info": [
            {"label": "Amount", "value": "$300 CDC Vouchers"},
            {"label": "Claim From", "value": "3 Jan 2027"},
            {"label": "Where", "value": "go.gov.sg/cdcv or CC"},
        ],
        "suggested_todo": {
            "title": "Claim $300 CDC Vouchers at CC or online",
            "due_date": "From 3 Jan 2027",
            "where": "Toa Payoh Central CC / go.gov.sg/cdcv",
            "frequency": "One-time",
            "tags": ["Benefits"],
        },
        "preview_text": (
            "PEOPLE'S ASSOCIATION & CDC\n"
            "NOTIFICATION OF CDC VOUCHERS 2027\n\n"
            "Dated: 2 Jan 2027\n"
            "Dear Resident (Teo En Ming),\n"
            "Your household is eligible for $300 CDC Vouchers from 3 Jan 2027.\n"
            "Use $150 at heartland merchants & hawkers and $150 at supermarkets.\n"
            "Claim at go.gov.sg/cdcv with Singpass or bring your NRIC to your nearest Community Club."
        ),
    },
    "scam": {
        "id": "scam",
        "label": "Suspicious SMS Screenshot",
        "sender": "Unknown (+65 8XXX 9120)",
        "dated": "Today",
        "letter_type": "Potential Scam Warning",
        "in_short": "STOP — this message looks like a scam pretending to be from MOM / CPF asking you to click an unverified link and key in your bank OTP.",
        "steps": [
            "Do NOT tap the link or download any app from this message.",
            "Delete the message and block the sender.",
            "Call ScamShield Helpline 1799 if you already clicked the link.",
        ],
        "important": "WARNING: Real Singapore government agencies NEVER use non-.gov.sg links or ask for bank PINs/OTPs.",
        "scam_check": {
            "status": "warning",
            "label": "High Scam Risk — Do Not Click",
            "note": "Uses fake urgent deadline + non-gov.sg URL (sg-claim-payout-now.com) + asks for bank verification.",
        },
        "key_info": [
            {"label": "Risk Level", "value": "HIGH — Likely Scam"},
            {"label": "Red Flag", "value": "Fake non-gov.sg link"},
            {"label": "Call Instead", "value": "ScamShield 1799"},
        ],
        "suggested_todo": {
            "title": "Call ScamShield 1799 if unsure about suspicious SMS",
            "due_date": "Today",
            "where": "Call 1799",
            "frequency": "One-time",
            "tags": ["Scam Shield"],
        },
        "preview_text": (
            "SMS from +65 8XXX 9120:\n"
            "[URGENT GOV PAYOUT] Your $500 Senior Bonus will EXPIRE in 2 hours! "
            "Verify your bank account & OTP now at http://sg-claim-payout-now.com/cpf"
        ),
    },
}


GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"


def _get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai

        return genai.Client(api_key=api_key)
    except Exception:
        return None


class TranscriptionNotConfiguredError(Exception):
    """Raised when the optional Gemini service is unavailable."""


def detect_text_language(text: str, fallback: str = "en") -> str:
    """Detect zh/ta/ms from user text so Chinese/Malay/Tamil prompts work even on English UI."""
    sample = (text or "").strip()
    if not sample:
        return normalize_lang(fallback)
    if re.search(r"[\u4e00-\u9fff]", sample):
        return "zh"
    if re.search(r"[\u0b80-\u0bff]", sample):
        return "ta"
    lower = sample.lower()
    if re.search(
        r"\b(saya|anda|boleh|untuk|dengan|di\s+mana|siapa|apakah|adakah|bila|temujanji|janji\s+temu|"
        r"senarai\s+tugas|imbas|surat|manfaat|penipuan|terima\s+kasih|selamat|esok|besok|lusa|"
        r"jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|klinik|poliklinik|ubat|tolong|ingatkan|pukul)\b",
        lower,
    ):
        return "ms"
    return normalize_lang(fallback)


def transcribe_audio(audio_bytes: bytes, mime_type: str, language: str = "auto") -> str:
    """Transcribe a short user recording with Gemini, auto-detecting Singapore languages."""
    client = _get_gemini_client()
    if client is None:
        raise TranscriptionNotConfiguredError("Online speech transcription is not configured.")

    from google.genai import types

    normalized_mime = {
        "audio/x-m4a": "audio/mp4",
        "video/mp4": "audio/mp4",
        "audio/x-wav": "audio/wav",
        "audio/mp3": "audio/mpeg",
    }.get((mime_type or "").split(";", 1)[0].strip().lower(), (mime_type or "audio/webm").split(";", 1)[0].strip().lower())

    raw_lang = (language or "auto").strip().lower()
    hint = ""
    if raw_lang in LANGUAGE_NAMES and raw_lang != "en":
        hint = f" Expected primary language hint: {LANGUAGE_NAMES[raw_lang]} (still transcribe in the exact language spoken if different)."

    prompt = (
        "Transcribe all spoken words in this short Singapore senior voice recording accurately. "
        "The speaker may speak English/Singlish, Mandarin Chinese (or Chinese dialect), Bahasa Melayu, or Tamil, "
        "or mix languages. Always transcribe in the actual language(s) spoken — use Simplified Chinese characters for Chinese, "
        "Malay script for Bahasa Melayu, Tamil script for Tamil, and standard English for English. "
        "Do NOT translate into English unless English was spoken."
        f"{hint} Return ONLY the transcript text with no explanation or answer. Only return an empty string if there is no speech at all."
    )
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[prompt, types.Part.from_bytes(data=audio_bytes, mime_type=normalized_mime)],
    )
    text = ""
    try:
        text = (response.text or "").strip()
    except Exception:
        text = ""
    if not text and getattr(response, "candidates", None):
        for cand in response.candidates:
            content = getattr(cand, "content", None)
            parts = getattr(content, "parts", None) or []
            joined = " ".join(str(getattr(p, "text", "") or "") for p in parts).strip()
            if joined:
                text = joined
                break
    return text


def _clean_json_block(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    return stripped.strip()


def _localized_nav_payload(question: str, route: str, language: str = "en") -> dict[str, Any]:
    labels_by_lang = {
        "en": {
            "scan": "Scan a letter",
            "todos": "To-Do List",
            "benefits": "My Benefits",
            "profile": "My Profile",
            "hotlines": "Get Help by Phone",
            "others": "Others menu",
            "home": "Home",
        },
        "zh": {
            "scan": "扫描信件",
            "todos": "待办清单",
            "benefits": "我的福利",
            "profile": "我的资料",
            "hotlines": "电话求助",
            "others": "更多功能",
            "home": "主页",
        },
        "ms": {
            "scan": "Imbas surat",
            "todos": "Senarai Tugas",
            "benefits": "Manfaat Saya",
            "profile": "Profil Saya",
            "hotlines": "Bantuan Telefon",
            "others": "Lain-lain",
            "home": "Utama",
        },
        "ta": {
            "scan": "கடிதம் ஸ்கேன்",
            "todos": "செய்ய வேண்டியவை",
            "benefits": "என் சலுகைகள்",
            "profile": "என் சுயவிவரம்",
            "hotlines": "தொலைபேசி உதவி",
            "others": "மற்றவை",
            "home": "முகப்பு",
        },
    }
    lang = normalize_lang(language)
    label = labels_by_lang[lang].get(route, labels_by_lang[lang]["home"])
    if lang == "zh":
        heading, lead, text, link_label, spoken = (
            f"正在打开{label}",
            "跳转页面",
            f"正在带您前往{label}。",
            f"前往{label}",
            f"正在打开{label}。",
        )
    elif lang == "ms":
        heading, lead, text, link_label, spoken = (
            f"Membuka {label}",
            "Navigasi",
            f"Membawa anda ke {label} sekarang.",
            f"Pergi ke {label}",
            f"Membuka {label}.",
        )
    elif lang == "ta":
        heading, lead, text, link_label, spoken = (
            f"{label} திறக்கப்படுகிறது",
            "வழிகாட்டல்",
            f"உங்களை {label} பக்கத்திற்கு அழைத்துச் செல்கிறேன்.",
            f"{label} செல்",
            f"{label} திறக்கப்படுகிறது.",
        )
    else:
        heading, lead, text, link_label, spoken = (
            f"Opening {label}",
            "Navigating",
            f"Taking you to {label} now.",
            f"Go to {label}",
            f"Opening {label}.",
        )
    return {
        "question": question,
        "action": {"type": "navigate", "route": route, "label": label},
        "heading": heading,
        "items": [{"lead": lead, "text": text, "link_label": link_label, "link_route": route}],
        "spoken_summary": spoken,
        "source": "router",
    }


WEEKDAY_MAP: dict[str, int] = {
    "monday": 0, "mon": 0, "星期一": 0, "周一": 0, "礼拜一": 0, "isnin": 0, "திங்கள்கிழமை": 0, "திங்கட்கிழமை": 0, "திங்கள்": 0,
    "tuesday": 1, "tue": 1, "tues": 1, "星期二": 1, "周二": 1, "礼拜二": 1, "selasa": 1, "செவ்வாய்க்கிழமை": 1, "செவ்வாய்": 1,
    "wednesday": 2, "wed": 2, "星期三": 2, "周三": 2, "礼拜三": 2, "rabu": 2, "புதன்கிழமை": 2, "புதன்": 2,
    "thursday": 3, "thu": 3, "thur": 3, "thurs": 3, "星期四": 3, "周四": 3, "礼拜四": 3, "khamis": 3, "வியாழக்கிழமை": 3, "வியாழன்": 3,
    "friday": 4, "fri": 4, "星期五": 4, "周五": 4, "礼拜五": 4, "jumaat": 4, "வெள்ளிக்கிழமை": 4, "வெள்ளி": 4,
    "saturday": 5, "sat": 5, "星期六": 5, "周六": 5, "礼拜六": 5, "sabtu": 5, "சனிக்கிழமை": 5, "சனி": 5,
    "sunday": 6, "sun": 6, "星期日": 6, "星期天": 6, "周日": 6, "周天": 6, "礼拜日": 6, "礼拜天": 6, "ahad": 6, "ஞாயிற்றுக்கிழமை": 6, "ஞாயிறு": 6,
}


MONTH_MAP: dict[str, int] = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

ORDINAL_MAP: dict[str, int] = {
    "first": 1, "1st": 1,
    "second": 2, "2nd": 2,
    "third": 3, "3rd": 3,
    "fourth": 4, "4th": 4,
    "fifth": 5, "5th": 5,
    "last": -1,
}


def _nth_weekday_of_month(year: int, month: int, target_wd: int, ordinal: int) -> date:
    days_in_month = calendar.monthrange(year, month)[1]
    if ordinal == -1:
        last_day = date(year, month, days_in_month)
        offset = (last_day.weekday() - target_wd) % 7
        return date(year, month, days_in_month - offset)
    first_day = date(year, month, 1)
    first_occ = 1 + (target_wd - first_day.weekday()) % 7
    day_num = first_occ + 7 * (max(1, ordinal) - 1)
    if day_num > days_in_month:
        day_num -= 7
    return date(year, month, day_num)


def _format_due_date_value(target_date: date | None, time_str: str = "") -> str:
    date_part = target_date.strftime("%d %b %Y").lstrip("0") if target_date else ""
    if date_part and time_str:
        return f"{date_part}, {time_str}"
    return date_part or time_str


def _extract_clock_time(text: str) -> str:
    m = re.search(r"\b(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", text, flags=re.IGNORECASE)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2) or "0")
        meridiem = m.group(3).upper()
        if 1 <= hour <= 12 and 0 <= minute < 60:
            return f"{hour}:{minute:02d} {meridiem}"

    # Chinese clock time: 上午9点, 下午3点半, 晚上8点30分
    zh_m = re.search(r"(上午|早上|中午|下午|晚上)?\s*(\d{1,2})\s*[点點](?:\s*(半)|(\d{1,2})\s*[分]?)?", text)
    if zh_m:
        period = zh_m.group(1) or ""
        hour = int(zh_m.group(2))
        minute = 30 if zh_m.group(3) else int(zh_m.group(4) or "0")
        if 0 <= hour <= 23 and 0 <= minute < 60:
            if period in ("下午", "晚上") and hour < 12:
                meridiem = "PM"
            elif period in ("上午", "早上") and hour <= 12:
                meridiem = "AM"
            elif period == "中午" and hour == 12:
                meridiem = "PM"
            elif hour >= 12:
                meridiem = "PM"
                if hour > 12:
                    hour -= 12
            else:
                meridiem = "AM"
            if hour == 0:
                hour = 12
            return f"{hour}:{minute:02d} {meridiem}"

    # Malay clock time: pukul 3 petang, jam 9:30 pagi
    ms_m = re.search(
        r"\b(?:pukul|jam)\s*(\d{1,2})(?:[:.](\d{2}))?(?:\s*(pagi|tengahari|tengah\s+hari|petang|malam))?\b",
        text,
        flags=re.IGNORECASE,
    )
    if ms_m:
        hour = int(ms_m.group(1))
        minute = int(ms_m.group(2) or "0")
        period = (ms_m.group(3) or "").lower()
        if 1 <= hour <= 12 and 0 <= minute < 60:
            meridiem = "PM" if period in ("petang", "malam", "tengahari", "tengah hari") else "AM"
            return f"{hour}:{minute:02d} {meridiem}"

    # Tamil clock time: காலை 9 மணி, மாலை 3:30 மணிக்கு
    ta_m = re.search(
        r"(?:(காலை|மதியம்|மாலை|இரவு)\s*)?(\d{1,2})(?::(\d{2}))?\s*மணி(?:க்கு)?",
        text,
    )
    if ta_m:
        period = ta_m.group(1) or ""
        hour = int(ta_m.group(2))
        minute = int(ta_m.group(3) or "0")
        if 1 <= hour <= 12 and 0 <= minute < 60:
            meridiem = "PM" if period in ("மதியம்", "மாலை", "இரவு") else ("AM" if period == "காலை" else "AM")
            return f"{hour}:{minute:02d} {meridiem}"

    return ""


def _resolve_relative_due_date(expr: str, ref_date: date | None = None) -> str:
    """Resolve relative date/time phrases (e.g. 'this coming Friday', 'next month january second week friday') to 'D MMM YYYY[, H:MM AM/PM]'."""
    raw = (expr or "").strip()
    if not raw:
        return ""

    today = ref_date or datetime.now().date()
    lower = raw.lower()
    time_str = _extract_clock_time(raw)

    # Explicit calendar date like "15 Jan 2027" or "15th January"
    explicit = re.search(
        r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)(?:\s+(\d{4}))?\b",
        lower,
    )
    if explicit:
        day_num = int(explicit.group(1))
        month_num = MONTH_MAP[explicit.group(2)]
        year_num = int(explicit.group(3) or today.year)
        try:
            parsed_date = date(year_num, month_num, day_num)
            if not explicit.group(3) and parsed_date < today:
                parsed_date = date(year_num + 1, month_num, day_num)
            return _format_due_date_value(parsed_date, time_str)
        except ValueError:
            pass

    if any(k in lower for k in ("day after tomorrow", "后天", "lusa", "நாளை மறுநாள்")):
        return _format_due_date_value(today + timedelta(days=2), time_str)
    if any(k in lower for k in ("tomorrow", "tmr", "明天", "明早", "esok", "besok", "நாளை")):
        return _format_due_date_value(today + timedelta(days=1), time_str)
    if any(k in lower for k in ("today", "tonight", "今天", "今晚", "hari ini", "malam ini", "இன்று")):
        return _format_due_date_value(today, time_str)

    # Detect month name + optional year + optional ordinal week + optional weekday
    month_match = re.search(
        r"\b(jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)\b",
        lower,
    )
    year_match = re.search(r"\b(20\d{2})\b", lower)
    ordinal_match = re.search(r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last)\b", lower)

    matched_wd: int | None = None
    for token, target_wd in WEEKDAY_MAP.items():
        if (token.isascii() and re.search(rf"\b{re.escape(token)}\b", lower)) or (not token.isascii() and token in raw):
            matched_wd = target_wd
            break

    if month_match or "next month" in lower:
        if month_match:
            target_month = MONTH_MAP[month_match.group(1)]
            if year_match:
                target_year = int(year_match.group(1))
            elif "next year" in lower or target_month < today.month:
                target_year = today.year + 1
            else:
                target_year = today.year
        else:
            target_month = 1 if today.month == 12 else today.month + 1
            target_year = today.year + 1 if today.month == 12 else today.year

        if matched_wd is not None:
            ordinal_num = ORDINAL_MAP[ordinal_match.group(1)] if ordinal_match else 1
            return _format_due_date_value(
                _nth_weekday_of_month(target_year, target_month, matched_wd, ordinal_num),
                time_str,
            )
        if ordinal_match:
            ordinal_num = ORDINAL_MAP[ordinal_match.group(1)]
            days_in_month = calendar.monthrange(target_year, target_month)[1]
            day_num = days_in_month - 6 if ordinal_num == -1 else min(days_in_month, 1 + 7 * (ordinal_num - 1))
            return _format_due_date_value(date(target_year, target_month, day_num), time_str)
        return _format_due_date_value(date(target_year, target_month, 1), time_str)

    # Weekday without explicit month ("this coming Friday", "next week Friday", etc.)
    if matched_wd is not None:
        if any(k in lower for k in ("next week", "下周", "下个星期", "下礼拜", "minggu depan", "அடுத்த வாரம்")):
            days_ahead = (7 - today.weekday()) + matched_wd
        else:
            days_ahead = (matched_wd - today.weekday()) % 7
            if days_ahead == 0 and any(k in lower for k in ("coming", "next", "depan", "下", "அடுத்த")):
                days_ahead = 7
        return _format_due_date_value(today + timedelta(days=days_ahead), time_str)

    if any(k in lower for k in ("next week", "下周", "下个星期", "minggu depan", "அடுத்த வாரம்")):
        return _format_due_date_value(today + timedelta(days=7), time_str)
    if any(k in lower for k in ("this weekend", "周末", "hujung minggu", "வார இறுதி")):
        days_to_sat = (5 - today.weekday()) % 7
        return _format_due_date_value(today + timedelta(days=days_to_sat), time_str)

    if time_str:
        return _format_due_date_value(today, time_str)
    return raw


def _normalize_place_name(place: str) -> str:
    clean = re.sub(r"\s{2,}", " ", (place or "").strip(" ,."))
    if not clean:
        return ""
    clean = re.sub(r"\btoah\s+payoh\b", "Toa Payoh", clean, flags=re.IGNORECASE)
    acronyms = {"NHG", "TTSH", "SGH", "NUH", "KKH", "CGH", "KTPH", "SKH", "NTFGH", "CC", "GP", "AXS", "AIC", "CHAS"}
    words = []
    for w in clean.split():
        upper = w.upper()
        if upper in acronyms:
            words.append(upper)
        elif w.islower():
            words.append(w.capitalize())
        else:
            words.append(w)
    return " ".join(words)


def _extract_frequency(text: str) -> str:
    lower = (text or "").lower()
    if any(k in lower for k in ("every 6 months", "half-yearly", "half yearly", "每6个月")):
        return "Every 6 months"
    if any(k in lower for k in ("every 3 months", "quarterly", "每3个月")):
        return "Every 3 months"
    if any(k in lower for k in ("every 2 weeks", "fortnightly", "每两周")):
        return "Every 2 weeks"
    if any(k in lower for k in ("daily", "every day", "everyday", "每天", "setiap hari")):
        return "Daily"
    if any(k in lower for k in ("weekly", "every week", "每周", "setiap minggu")):
        return "Weekly"
    if any(k in lower for k in ("monthly", "every month", "每月", "setiap bulan")):
        return "Monthly"
    if any(k in lower for k in ("yearly", "annually", "every year", "每年", "setiap tahun")):
        return "Every year"
    return "One-time"


def _extract_todo_fields(question: str, language: str = "en", ref_date: date | None = None) -> dict[str, Any]:
    """Extract clean title, due_date, where, frequency, and tags from a spoken/typed todo request."""
    raw = re.sub(r"[?!.。？！]+$", "", (question or "").strip())
    lang = normalize_lang(language)

    due_date = ""
    where = ""
    working = raw
    frequency = _extract_frequency(raw)

    # Remove embedded/trailing conversational "can you add (it) to my (to) do list" clauses first (en, zh, ms, ta)
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?\b(?:please\s+|kindly\s+)?(?:(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?)?"
        r"(?:add|put|save|include)\s+(?:(?:it|this|that)\s+)?(?:(?:to|into|on|in)\s+)?(?:(?:my|the)\s+)?(?:(?:to[\s-]?)?do\s+list|to[\s-]?do|todo|reminders?|tasks?)\b[?!.]*",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?\b(?:please\s+|kindly\s+)?(?:(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?)?"
        r"(?:add|put|save|include)\s+(?:it|this|that)\b[?!.]*",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    # Chinese/Malay/Tamil embedded "add to todo" suffixes & clauses
    working = re.sub(
        r"(?:[，,。.?!]+\s*)?(?:请|麻烦)?(?:帮我|请帮我|替我)?(?:添加|加入|加到|放到|写进|新增|记下)?(?:到|进)?(?:我的)?待办(?:清单|事项)?[。？！?!]*",
        " ",
        working,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?\b(?:boleh\s+|tolong\s+|sila\s+)?(?:tambah(?:kan)?|masukkan)(?:\s+(?:ini|itu))?(?:\s+(?:ke|dalam)\s+senarai\s+tugas)?\b[?!.]*",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?(?:செய்ய\s+வேண்டிய\s+(?:பட்டியலில்|பட்டியல்)\s*)?(?:சேர்க்கவும்|சேர்|நினைவூட்டு|நினைவூட்டவும்)[.?!]*",
        " ",
        working,
    ).strip()

    # Extract explicit location: English "at <place>", Malay "di <place>", Chinese "在/去/到<place>", Tamil "<place> + clinic/polyclinic/hospital"
    where_match = re.search(
        r"\bat\s+(?!\d{1,2}(?::\d{2})?\s*(?:am|pm)\b)([A-Za-z0-9\s'&-]{2,45}?)(?=\s+(?:this|next|coming|tomorrow|today|tonight|on|to\s+my|in\s+my|$)|$)",
        working,
        flags=re.IGNORECASE,
    )
    if where_match:
        candidate = where_match.group(1).strip(" ,.")
        if candidate and candidate.lower() not in {"my todo", "my to-do", "todo", "to-do", "home"}:
            where = _normalize_place_name(candidate)
            working = (working[:where_match.start()] + " " + working[where_match.end():]).strip()

    if not where:
        ms_where = re.search(
            r"\bdi\s+([A-Za-z0-9\s'&-]{2,45}?)(?=\s+(?:untuk|pada|esok|besok|hari|jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|minggu|boleh|tambah|$)|[.,?!]|$)",
            working,
            flags=re.IGNORECASE,
        )
        if ms_where:
            candidate = ms_where.group(1).strip(" ,.")
            if candidate:
                where = _normalize_place_name(candidate)
                working = (working[:ms_where.start()] + " " + working[ms_where.end():]).strip()

    if not where:
        zh_where = re.search(
            r"(?:在|去|到)([^\s，。？！,?!]{2,18}(?:综合诊疗所|诊疗所|牙科诊所|诊所|医院|药房|中心|联络所|俱乐部))",
            working,
        )
        if zh_where:
            where = zh_where.group(1).strip()
            working = (working[:zh_where.start()] + " " + working[zh_where.end():]).strip()

    if not where:
        ta_where = re.search(
            r"(?:^|(?<=\s))((?!(?:இந்த|அடுத்த|திங்க|செவ்வா|புதன்|வியாழ|வெள்ளி|சனி|ஞாயி))[^\s,.?!]+(?:\s+[^\s,.?!]+)?\s+(?:பாலிகிளினிக்|மருத்துவமனை|கிளினிக்|மருந்தகம்|மையம்)(?:கில்|ில்|ல்)?)",
            working,
        )
        if ta_where:
            candidate = re.sub(r"(?:கில்|ில்|ல்)$", "", ta_where.group(1).strip())
            if candidate.endswith("பாலிகிளினிக்க"):
                candidate = candidate[:-1] + "்"
            where = candidate
            working = (working[:ta_where.start()] + " " + working[ta_where.end():]).strip()

    # Extract date/time expressions (complex month + ordinal week + weekday first, then shorter phrases & times)
    month_words = r"(?:jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
    weekday_words = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)"
    ordinal_words = r"(?:first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last)"
    date_patterns = [
        rf"\b((?:on\s+)?\d{{1,2}}(?:st|nd|rd|th)?\s+{month_words}(?:\s+\d{{4}})?(?:\s+(?:at\s+)?\d{{1,2}}(?::\d{{2}})?\s*(?:am|pm))?)\b",
        rf"\b((?:(?:coming|upcoming)\s+)?(?:next\s+month(?:\s+(?:of\s+)?{month_words})?|{month_words}(?:\s+\d{{4}})?)(?:\s+(?:on\s+)?(?:the\s+)?{ordinal_words}\s+(?:week\s+)?)?(?:\s+(?:of\s+)?{month_words})?(?:\s+{weekday_words})?(?:\s+(?:morning|afternoon|evening|night))?(?:\s+(?:at\s+)?\d{{1,2}}(?::\d{{2}})?\s*(?:am|pm))?)\b",
        rf"\b((?:(?:on\s+)?(?:the\s+)?{ordinal_words}\s+(?:week\s+)?(?:of\s+)?{month_words}?\s*{weekday_words})(?:\s+(?:at\s+)?\d{{1,2}}(?::\d{{2}})?\s*(?:am|pm))?)\b",
        rf"\b((?:this\s+coming|coming|this|next(?:\s+week)?)\s+{weekday_words}(?:\s+(?:morning|afternoon|evening|night))?(?:\s+(?:at\s+)?\d{{1,2}}(?::\d{{2}})?\s*(?:am|pm))?)\b",
        rf"\b((?:on\s+)?{weekday_words}(?:\s+(?:morning|afternoon|evening|night))?(?:\s+(?:at\s+)?\d{{1,2}}(?::\d{{2}})?\s*(?:am|pm))?)\b",
        r"\b((?:day\s+after\s+tomorrow|today|tonight|tomorrow|tmr|next\s+week|this\s+week|this\s+weekend)(?:\s+(?:morning|afternoon|evening|night))?(?:\s+(?:at\s+)?\d{1,2}(?::\d{2})?\s*(?:am|pm))?)\b",
        r"\b((?:at\s+)?\d{1,2}(?::\d{2})?\s*(?:am|pm))\b",
        r"((?:今天|今晚|明天|明早|后天|下个?星期[一二三四五六日天]|这?个?星期[一二三四五六日天]|下周[一二三四五六日天]|本周[一二三四五六日天]|下个?礼拜[一二三四五六日天]|这?个?礼拜[一二三四五六日天])(?:\s*(?:上午|早上|中午|下午|晚上)?\s*\d{1,2}\s*[点點](?:\s*半|\d{1,2}\s*分?)?)?)",
        r"((?:上午|早上|中午|下午|晚上)\s*\d{1,2}\s*[点點](?:\s*(?:半|\d{1,2}\s*分?))?)",
        r"\b((?:esok|besok|hari\s+ini|malam\s+ini|lusa|minggu\s+depan|(?:isnin|selasa|rabu|khamis|jumaat|sabtu|ahad)(?:\s+(?:ini|depan))?)(?:\s+(?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s*(?:pagi|tengahari|tengah\s+hari|petang|malam))?)?)\b",
        r"\b((?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s*(?:pagi|tengahari|tengah\s+hari|petang|malam))?)\b",
        r"((?:(?:இந்த|அடுத்த)\s*)?(?:இன்று|நாளை\s+மறுநாள்|நாளை|அடுத்த\s+வாரம்|திங்கட்கிழமை|திங்கள்கிழமை|திங்கள்|செவ்வாய்க்கிழமை|செவ்வாய்|புதன்கிழமை|புதன்|வியாழக்கிழமை|வியாழன்|வெள்ளிக்கிழமை|வெள்ளி|சனிக்கிழமை|சனி|ஞாயிற்றுக்கிழமை|ஞாயிறு)(?:\s*(?:காலை|மதியம்|மாலை|இரவு)?\s*\d{1,2}(?::\d{2})?\s*மணி(?:க்கு)?)?)",
        r"((?:காலை|மதியம்|மாலை|இரவு)?\s*\d{1,2}(?::\d{2})?\s*மணி(?:க்கு)?)",
    ]
    extracted_parts: list[str] = []
    for pat in date_patterns:
        m = re.search(pat, working, flags=re.IGNORECASE)
        if m:
            matched_date = m.group(1).strip()
            # Avoid matching bare "may" as a month when used as modal verb ("may need...")
            if matched_date.lower() == "may" and not re.search(r"\b(?:in|on|next|this)\s+may\b", working, flags=re.IGNORECASE):
                continue
            matched_date = re.sub(r"^on\s+", "", matched_date, flags=re.IGNORECASE)
            if matched_date:
                extracted_parts.append(matched_date)
                working = (working[:m.start()] + " " + working[m.end():]).strip()
                if re.search(r"\b(?:am|pm)\b", matched_date, flags=re.IGNORECASE):
                    break
    if extracted_parts:
        due_date = _resolve_relative_due_date(" ".join(extracted_parts), ref_date=ref_date)

    # Remove command / filler wrappers and speech-to-text self-repairs
    strip_prefixes = [
        r"^(?:please\s+|kindly\s+)?(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?",
        r"^(?:i\s+(?:want|need)\s+to\s+|help\s+me\s+|please\s+)",
        r"^(?:remind\s+me\s+to|set\s+(?:a\s+)?reminder\s+(?:to|for)|add\s+(?:a\s+)?(?:reminder|task|to[\s-]?do)\s+(?:to|for)?)\s+",
        r"^(?:add|put|create|schedule|book)\s+(?:a\s+|an\s+|my\s+)?",
        r"^(?:请|麻烦)?(?:帮我|请帮我|替我)?(?:添加|加入|加一个|新增|记下|提醒我)\s*",
        r"^(?:我\s*)?(?:要去|要|需要|准备|打算|去)\s*",
        r"^(?:tolong\s+|sila\s+)?(?:tambah(?:kan)?|ingatkan\s+saya\s+(?:untuk)?|masukkan|saya\s+(?:ada|perlu|mahu|hendak))\s+",
        r"^(?:எனக்கு|தயவுசெய்து|இந்த|அடுத்த)\s*",
    ]
    for pat in strip_prefixes:
        working = re.sub(pat, "", working, flags=re.IGNORECASE).strip()
    working = re.sub(r"^(?:我\s*)?(?:要去|要|需要|准备|打算|去)\s*", "", working).strip()

    # Collapse repeated "I have a ..." / "AI have a ..." speech stutters by keeping the final clear clause
    stutter_match = re.match(
        r"^(?:.*\b)?(?:i|ai|i've)\s+(?:have|got)\s+(?:a|an)\s+(.+)$",
        working,
        flags=re.IGNORECASE,
    )
    if stutter_match and stutter_match.group(1).strip():
        working = stutter_match.group(1).strip()

    strip_suffixes = [
        r"\s+(?:coming\s+up|coming|upcoming)$",
        r"\s+(?:to|into|on|in)\s+(?:(?:my|the)\s+)?(?:(?:to[\s-]?)?do\s+list|to[\s-]?do|todo|reminders?|tasks?)$",
        r"\s+(?:for\s+me|please)$",
        r"\s+(?:on|at|in|for|to)$",
        r"(?:的?待办(?:清单|事项)?|到待办(?:清单)?)$",
        r"\s*(?:ke|dalam)\s+senarai\s+tugas$",
        r"\s*(?:உள்ளது|என்று\s+உள்ளது)$",
    ]
    for pat in strip_suffixes:
        working = re.sub(pat, "", working, flags=re.IGNORECASE).strip()

    working = re.sub(r"\s+(?:on|at|in|for|to)$", "", working, flags=re.IGNORECASE).strip()

    working = re.sub(r"\bcheck\s+up\b", "check-up", working, flags=re.IGNORECASE)
    working = re.sub(r"\s{2,}", " ", working).strip(" ,.-:?!")
    if not working:
        working = raw

    title = working[0].upper() + working[1:] if working and working[0].isascii() else working

    ql = raw.lower()
    if not where:
        if any(k in ql for k in ("dental", "dentist", "tooth", "teeth", "牙", "gigi", "பல்")):
            where = {"zh": "牙科诊所", "ms": "Klinik pergigian", "ta": "பல் மருத்துவமனை"}.get(lang, "Dental clinic")
        elif any(k in ql for k in ("polyclinic", "综合诊疗所", "poliklinik")):
            where = {"zh": "综合诊疗所", "ms": "Poliklinik", "ta": "பாலிகிளினிக்"}.get(lang, "Polyclinic")
        elif any(k in ql for k in ("hospital", "医院")):
            where = {"zh": "医院", "ms": "Hospital", "ta": "மருத்துவமனை"}.get(lang, "Hospital")
        elif any(k in ql for k in ("clinic", "doctor", "诊所", "看病", "klinik")):
            where = {"zh": "诊所", "ms": "Klinik", "ta": "கிளினிக்"}.get(lang, "Clinic")
        else:
            where = {"zh": "待确认", "ms": "Untuk disahkan", "ta": "உறுதிப்படுத்த வேண்டும்"}.get(lang, "To confirm")

    if not due_date:
        due_date = {"zh": "近期", "ms": "Tidak lama lagi", "ta": "விரைவில்"}.get(lang, "Soon")

    tags: list[str] = []
    if any(k in ql for k in ("dental", "dentist", "tooth", "teeth", "牙", "gigi", "பல்")):
        tags = ["Dental"]
    elif any(k in ql for k in ("check-up", "check up", "checkup", "体检", "pemeriksaan", "பரிசோதனை")):
        tags = ["Health", "Check-up"]
    elif any(k in ql for k in ("doctor", "clinic", "polyclinic", "medicine", "appointment", "看病", "诊所", "拿药", "ubat", "klinik", "doktor", "மருத்துவ", "மருந்து")):
        tags = ["Health"]
    elif any(k in ql for k in ("bill", "pay", "fee", "账单", "水电", "bil", "பில்")):
        tags = ["Bill"]

    return {
        "title": title,
        "due_date": due_date,
        "where": where,
        "frequency": frequency,
        "tags": tags,
    }


def parse_todo_text(raw_text: str, language: str = "en") -> dict[str, Any]:
    """Public wrapper to extract structured todo fields from spoken or typed text."""
    return _extract_todo_fields(raw_text, language)


def detect_todo_intent(
    question: str,
    language: str = "en",
    profile: dict[str, Any] | None = None,
    letter_context: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Detect voice/text requests to add a task, reminder, or appointment to the To-Do List."""
    q = (question or "").strip()
    if not q:
        return None
    ql = q.lower()
    lang = normalize_lang(language)
    greeting_name = (profile or {}).get("greeting_name", "Uncle Teo")

    # Avoid misclassifying questions about existing tasks or how-to instructions
    if re.match(r"^(?:what|when|where|which|who|why|how|do|does|did|is|are|am)\b", ql):
        return None

    add_patterns = (
        r"\b(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?(?:add|put|create|set|schedule|save)\b",
        r"^(?:please\s+)?(?:add|put|create|schedule|save)\b",
        r"\b(?:please\s+)?(?:add|put|save)\s+(?:it|this|that)\b",
        r"\bremind\s+me\s+to\b",
        r"\bset\s+(?:a\s+)?reminder\b",
        r"\b(?:add|put|save)\b.+\b(?:(?:to[\s-]?)?do\s+list|to[\s-]?do|todo|reminder)\b",
        r"^(?:i\s+have|i've\s+got|i\s+got)\s+(?:a|an)\s+.*\b(?:appointment|check[\s-]?up|checkup|dental|clinic|doctor|blood\s+test|x-?ray|vaccination|review|visit|meeting)\b",
        r"(?:帮我|请帮我|替我)?(?:添加|加入|加到|放到|写进|加一个|新增|记下|提醒我)",
        r"^我.*(?:有|要去).*(?:预约|复诊|看牙医|看医生|体检)",
        r"\b(?:tambah(?:kan)?|ingatkan\s+saya|masukkan)\b",
        r"^saya\s+(?:ada|perlu)\s+.*\b(?:temujanji|janji\s+temu|doktor|klinik|poliklinik|pemeriksaan|ubat)\b",
        r"(?:சேர்|சேர்க்கவும்|சேர்த்து|நினைவூட்டு|நினைவூட்டவும்)",
        r"(?:சந்திப்பு|பரிசோதனை|மருத்துவமனை|பல்\s+மருத்துவ).*உள்ளது",
    )
    if not any(re.search(pat, ql) for pat in add_patterns):
        return None

    if letter_context and any(k in ql for k in ("this letter", "this", "letter", "这封信", "surat ini")) and letter_context.get("suggested_todo"):
        st = letter_context["suggested_todo"]
        todo_fields = {
            "title": str(st.get("title") or "Follow up on letter"),
            "due_date": str(st.get("due_date") or "Soon"),
            "where": str(st.get("where") or "To confirm"),
            "frequency": str(st.get("frequency") or "One-time"),
            "tags": list(st.get("tags") or []),
        }
    else:
        todo_fields = _extract_todo_fields(q, lang)

    summary_line = f"{todo_fields['title']} ({todo_fields['due_date']}, {todo_fields['where']})"
    if lang == "zh":
        heading = f"{greeting_name}，已加入您的待办清单"
        lead = "已添加待办"
        link_label = "查看待办清单"
        spoken = f"好的，已把{todo_fields['title']}加入您的待办清单，时间是{todo_fields['due_date']}。"
    elif lang == "ms":
        heading = f"Ditambah ke Senarai Tugas, {greeting_name}"
        lead = "Tugas ditambah"
        link_label = "Lihat Senarai Tugas"
        spoken = f"Baik, {todo_fields['title']} pada {todo_fields['due_date']} telah ditambah ke Senarai Tugas anda."
    elif lang == "ta":
        heading = f"செய்ய வேண்டிய பட்டியலில் சேர்க்கப்பட்டது, {greeting_name}"
        lead = "சேர்க்கப்பட்டது"
        link_label = "செய்ய வேண்டியவற்றைப் பார்"
        spoken = f"{todo_fields['title']} ({todo_fields['due_date']}) உங்கள் செய்ய வேண்டிய பட்டியலில் சேர்க்கப்பட்டது."
    else:
        heading = f"Added to your To-Do List, {greeting_name}"
        lead = "Added to To-Do List"
        link_label = "See To-Do List"
        spoken = f"Added {todo_fields['title']} for {todo_fields['due_date']} to your To-Do List."

    return {
        "question": question,
        "action": {
            "type": "add_todo",
            "route": "todos",
            "label": {"en": "To-Do List", "zh": "待办清单", "ms": "Senarai Tugas", "ta": "செய்ய வேண்டியவை"}[lang],
            "todo": todo_fields,
        },
        "heading": heading,
        "items": [{"lead": lead, "text": summary_line, "link_label": link_label, "link_route": "todos"}],
        "spoken_summary": spoken,
        "source": "assistant",
    }


def detect_voice_intent(question: str, language: str = "en") -> dict[str, Any] | None:
    """Detect direct or natural-language navigation commands spoken to the GanMa mic."""
    q = (question or "").strip().lower()
    if not q:
        return None

    # Keep informational benefit/health/scam queries on the Q&A screen.
    if any(k in q for k in ("rank ", "eligible", "what benefits", "which benefits", "how much", "scam", "诈骗", "penipuan", "மோசடி")):
        if not any(t in q for t in ("open ", "go to ", "take me to ", "打开", "buka ")):
            return None

    # Direct natural-language action/destination triggers ("Where can I go and scan...", "I want to scan...", etc.)
    if any(k in q for k in ("scan", "scanner", "take photo", "take a photo", "upload letter", "扫描", "拍信", "imbas", "ஸ்கேன்")):
        return _localized_nav_payload(question, "scan", language)

    if any(k in q for k in (
        "where can i", "where do i", "where to", "where is", "who can i", "who do i", "who to call",
        "i want to", "i need to", "help me", "go and", "go to", "open", "show", "take me to", "navigate", "switch to", "view",
        "打开", "去", "查看", "带我去", "哪里可以", "去哪里", "怎么去", "我要", "我想", "打给谁", "找谁",
        "buka", "pergi", "tunjuk", "di mana", "mana boleh", "siapa", "nak ", "mahu ",
        "திற", "பார்", "எங்கே", "எங்கு", "யாரை", "வேண்டும்",
    )):
        natural_routes = [
            ("scan", ("letter", "bill", "document", "camera", "photo", "fees", "信", "surat", "கடிதம்")),
            ("todos", ("to-do", "todo", "to do", "reminder", "task", "待办", "提醒", "senarai", "செய்ய")),
            ("hotlines", ("hotline", "helpline", "call someone", "who can i call", "talk to a person", "talk to someone", "phone number", "emergency", "电话", "热线", "打给谁", "求助", "talian", "telefon", "hubungi", "bantuan", "உதவி எண்", "அழை", "தொலைபேசி")),
            ("profile", ("profile", "my detail", "my info", "update my", "particulars", "singpass", "资料", "profil", "சுயவிவரம்")),
            ("benefits", ("my benefits", "benefits page", "benefit page", "chas card", "我的福利", "manfaat saya", "என் சலுகைகள்")),
            ("others", ("other", "menu", "more options", "更多", "lain", "மற்றவை")),
            ("home", ("home", "main page", "start", "主页", "首页", "laman utama", "முகப்பு")),
        ]
        for route, keywords in natural_routes:
            if any(k in q for k in keywords):
                return _localized_nav_payload(question, route, language)

    # Pure short navigation commands (1-3 words or explicit nav verbs)
    nav_triggers = (
        "open", "go to", "show", "take me to", "navigate", "switch to", "view",
        "打开", "去", "查看", "带我去", "buka", "pergi", "tunjuk", "திற", "பார்",
    )
    is_question_word = any(
        w in q for w in ("what", "which", "how", "when", "why", "rank", "who", "is this", "什么", "多少", "怎么", "apa", "siapa", "என்ன")
    )
    if is_question_word and not any(t in q for t in ("open ", "go to ", "take me to ", "打开", "buka ")):
        return None

    route_rules = [
        ("scan", ("scan", "letter", "camera", "photo", "扫描", "拍信", "imbas", "surat", "ஸ்கேன்")),
        ("todos", ("to-do", "todo", "to do", "reminder", "task", "待办", "提醒", "senarai", "செய்ய")),
        ("benefits", ("benefit", "chas", "govbenefit", "medihealth", "voucher", "payout", "福利", "购物券", "manfaat", "சலுகை")),
        ("profile", ("profile", "my detail", "my info", "singpass", "资料", "profil", "சுயவிவரம்")),
        ("hotlines", ("hotline", "helpline", "call someone", "talk to a person", "emergency", "电话", "热线", "talian", "உதவி எண்")),
        ("others", ("other", "menu", "more", "更多", "lain", "மற்றவை")),
        ("home", ("home", "main page", "start", "主页", "首页", "laman utama", "முகப்பு")),
    ]
    has_nav_verb = any(t in q for t in nav_triggers) or len(q.split()) <= 3
    if not has_nav_verb:
        return None

    for route, keywords in route_rules:
        if any(k in q for k in keywords):
            return _localized_nav_payload(question, route, language)
    return None


def _default_contacts(q: str, language: str = "en") -> list[dict[str, str]]:
    ql = q.lower()
    lang = normalize_lang(language)
    if any(k in ql for k in ("scam", "sms", "fake", "otp", "bank", "police", "诈骗", "骗", "假", "penipuan", "palsu", "மோசடி", "போலி", "வங்கி")):
        base = [
            {"name": "ScamShield Helpline", "number": "1799", "note": "Check suspicious calls or links"},
            {"name": "Police Emergency", "number": "999", "note": "If money was already transferred"},
        ]
        notes = {
            "zh": [("反诈骗热线（ScamShield）", "核实可疑来电或链接"), ("警察紧急热线", "如果已经转账请立即拨打")],
            "ms": [("Talian ScamShield", "Semak panggilan atau pautan mencurigakan"), ("Kecemasan Polis", "Jika wang sudah dipindahkan")],
            "ta": [("ScamShield உதவி எண்", "சந்தேக அழைப்பு அல்லது இணைப்பைச் சரிபார்க்க"), ("காவல்துறை அவசரம்", "ஏற்கனவே பணம் அனுப்பியிருந்தால்")],
        }
    elif any(k in ql for k in ("doctor", "clinic", "polyclinic", "health", "medi", "check", "看病", "体检", "医生", "诊所", "吃药", "拿药", "klinik", "doktor", "ubat", "kesihatan", "மருத்துவ", "மருந்து", "பரிசோதனை")):
        base = [
            {"name": "AIC & Silver Generation Office", "number": "1800 650 6060", "note": "Care & Healthier SG support"},
            {"name": "CHAS Helpline", "number": "1800 275 2427", "note": "Clinic & dental subsidies"},
        ]
        notes = {
            "zh": [("护联中心（AIC）与银发族办事处", "护理及健康SG支援"), ("CHAS 热线", "诊所与牙科津贴")],
            "ms": [("AIC & Pejabat Generasi Perak", "Sokongan penjagaan & SG Lebih Sihat"), ("Talian CHAS", "Subsidi klinik & pergigian")],
            "ta": [("AIC & மூத்தோர் தலைமுறை அலுவலகம்", "பராமரிப்பு & Healthier SG உதவி"), ("CHAS உதவி எண்", "கிளினிக் & பல் மானியம்")],
        }
    else:
        base = [
            {"name": "GovBenefits Hotline", "number": "1800 2222 888", "note": "GST Voucher, Pioneer & Assurance Package"},
            {"name": "CHAS Helpline", "number": "1800 275 2427", "note": "CHAS card & clinic subsidies"},
            {"name": "CPF Board", "number": "1800 227 1188", "note": "CPF LIFE & MediSave"},
        ]
        notes = {
            "zh": [
                ("政府补助热线（GovBenefits）", "消费税补助券、建国一代及定心配套"),
                ("CHAS 热线", "CHAS卡与诊所津贴"),
                ("公积金局（CPF）", "CPF LIFE 与保健储蓄"),
            ],
            "ms": [
                ("Talian GovBenefits", "Baucar GST, Generasi Perintis & Pakej Jaminan"),
                ("Talian CHAS", "Kad CHAS & subsidi klinik"),
                ("Lembaga CPF", "CPF LIFE & MediSave"),
            ],
            "ta": [
                ("GovBenefits உதவி எண்", "GST வவுச்சர், முன்னோடி & உறுதித் தொகுப்பு"),
                ("CHAS உதவி எண்", "CHAS அட்டை & கிளினிக் மானியம்"),
                ("CPF வாரியம்", "CPF LIFE & MediSave"),
            ],
        }
    if lang != "en" and lang in notes:
        for idx, (name, note) in enumerate(notes[lang]):
            if idx < len(base):
                base[idx]["name"] = name
                base[idx]["note"] = note
    return base


def answer_question(
    question: str,
    profile: dict[str, Any],
    benefits: dict[str, Any],
    todos: list[dict[str, Any]],
    language: str = "en",
    letter_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Answer a senior's question in warm plain language with ranked benefits & contacts."""
    clean_q = (question or "").strip() or "What benefits can I get?"
    effective_lang = detect_text_language(clean_q, fallback=language)
    greeting_name = profile.get("greeting_name", "Uncle Teo")

    todo_intent = detect_todo_intent(clean_q, language=effective_lang, profile=profile, letter_context=letter_context)
    if todo_intent is not None:
        todo_intent["detected_language"] = effective_lang
        return todo_intent

    nav_intent = None if letter_context else detect_voice_intent(clean_q, effective_lang)
    if nav_intent is not None:
        nav_intent["detected_language"] = effective_lang
        return nav_intent

    evaluated = evaluate_benefits(profile, language=effective_lang)
    ranked_top = [
        {
            "title": b["title"],
            "category": b["category"],
            "status_badge": b["status_badge"],
            "amount": b["amount"],
            "hotline": b.get("hotline", ""),
        }
        for b in evaluated["ranked"][:4]
    ]
    contacts = _default_contacts(clean_q, language=effective_lang)

    client = _get_gemini_client()
    if client is not None:
        try:
            lang_desc = LANGUAGE_NAMES.get(effective_lang, LANGUAGE_NAMES["en"])
            prompt = (
                "You are GanMa, a warm, respectful Singapore eldercare assistant talking to "
                f"{greeting_name} ({profile.get('name')}, age {profile.get('age')}, {profile.get('tier')}, "
                f"living in a {profile.get('home')}, health conditions: {', '.join(profile.get('health', []))}).\n"
                f"Respond strictly in {lang_desc}.\n"
                f"User's question: {clean_q}\n"
                f"Evaluated benefits summary & ranked schemes JSON: {json.dumps(evaluated, ensure_ascii=False)}\n"
                f"User's active todos JSON: {json.dumps([t for t in todos if not t.get('done')], ensure_ascii=False)}\n"
                + (
                    f"Scanned letter context JSON: {json.dumps(letter_context, ensure_ascii=False)}\n"
                    if letter_context
                    else ""
                )
                + "Return ONLY valid JSON with keys:\n"
                '  "heading": short warm heading (e.g. "Here\'s what you can get, Uncle Teo"),\n'
                '  "items": array of 2 to 4 objects, each with "lead" (bold short phrase), "text" (simple 1-sentence explanation), and optional "link_label" + "link_route" (one of "benefits", "todos", "hotlines", "profile", "scan", or null),\n'
                '  "spoken_summary": 2-3 clear sentences suitable for reading aloud via text-to-speech,\n'
                '  "action": optional null, OR {"type": "navigate", "route": "scan"|"todos"|"benefits"|"profile"|"hotlines"|"others"|"home"} ONLY when user clearly asks where to go/open a screen, OR {"type": "add_todo", "route": "todos", "todo": {"title": string, "due_date": string, "where": string, "frequency": "One-time", "tags": []}} ONLY when user asks to add a reminder/task/appointment. Do NOT set action for informational questions like "What benefits can I get?" or "Rank my eligible benefits".\n'
            )
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )
            parsed = json.loads(_clean_json_block(response.text or ""))
            if isinstance(parsed, dict) and parsed.get("items"):
                payload: dict[str, Any] = {
                    "question": clean_q,
                    "heading": parsed.get("heading", f"Here’s what I found, {greeting_name}"),
                    "items": parsed["items"],
                    "ranked_benefits": ranked_top,
                    "contacts": contacts,
                    "spoken_summary": parsed.get("spoken_summary", ""),
                    "detected_language": effective_lang,
                    "source": "gemini",
                }
                raw_action = parsed.get("action")
                if isinstance(raw_action, dict):
                    act_type = raw_action.get("type")
                    allowed_routes = {"home", "todos", "others", "benefits", "profile", "scan", "hotlines"}
                    if act_type == "navigate" and raw_action.get("route") in allowed_routes:
                        payload["action"] = {"type": "navigate", "route": raw_action["route"]}
                    elif act_type == "add_todo" and isinstance(raw_action.get("todo"), dict) and str(raw_action["todo"].get("title", "")).strip():
                        todo_obj = raw_action["todo"]
                        raw_due = str(todo_obj.get("due_date") or "Soon").strip()
                        resolved_due = _resolve_relative_due_date(raw_due) or raw_due
                        payload["action"] = {
                            "type": "add_todo",
                            "route": "todos",
                            "todo": {
                                "title": str(todo_obj.get("title", "")).strip(),
                                "due_date": resolved_due,
                                "where": str(todo_obj.get("where") or "To confirm").strip(),
                                "frequency": str(todo_obj.get("frequency") or "One-time").strip(),
                                "tags": todo_obj.get("tags") if isinstance(todo_obj.get("tags"), list) else [],
                            },
                        }
                return payload
        except Exception:
            pass

    result = _offline_answer(clean_q, profile, benefits, todos, effective_lang, letter_context)
    result["ranked_benefits"] = ranked_top
    result["contacts"] = contacts
    result["detected_language"] = effective_lang
    return result


def _offline_answer(
    question: str,
    profile: dict[str, Any],
    benefits: dict[str, Any],
    todos: list[dict[str, Any]],
    language: str,
    letter_context: dict[str, Any] | None,
) -> dict[str, Any]:
    q = question.lower()
    greeting_name = profile.get("greeting_name", "Uncle Teo")

    if letter_context and any(k in q for k in ("letter", "this", "pay", "appointment", "clinic", "bill", "bring", "fast", "信", "surat", "கடிதம்")):
        steps = letter_context.get("steps") or []
        lang = normalize_lang(language)
        in_short_lbl = {"en": "In short", "zh": "简短说明", "ms": "Ringkasnya", "ta": "சுருக்கமாக"}[lang]
        step_lbl = {"en": "Step", "zh": "步骤", "ms": "Langkah", "ta": "படி"}[lang]
        imp_lbl = {"en": "Important", "zh": "重要提示", "ms": "Penting", "ta": "முக்கியம்"}[lang]
        todo_lbl = {"en": "Add to To-Do", "zh": "加入待办", "ms": "Tambah ke Tugas", "ta": "செய்ய வேண்டியதில் சேர்"}[lang]
        heading = {
            "en": f"About your letter, {greeting_name}",
            "zh": f"{greeting_name}，关于这封信",
            "ms": f"Tentang surat anda, {greeting_name}",
            "ta": f"{greeting_name}, உங்கள் கடிதம் பற்றி",
        }[lang]
        items = [{"lead": in_short_lbl, "text": letter_context.get("in_short", "")}]
        for idx, step in enumerate(steps[:2], start=1):
            items.append({"lead": f"{step_lbl} {idx}", "text": step})
        if letter_context.get("important"):
            items.append({
                "lead": imp_lbl,
                "text": letter_context["important"],
                "link_label": todo_lbl,
                "link_route": "todos",
            })
        return {
            "question": question,
            "heading": heading,
            "items": items,
            "spoken_summary": f"{letter_context.get('in_short', '')} {letter_context.get('important', '')}".strip(),
            "source": "assistant",
        }

    if any(k in q for k in ("scam", "call", "sms", "otp", "bank", "police", "fake", "诈骗", "骗", "假", "penipuan", "palsu", "மோசடி", "போலி", "வங்கி")):
        if language == "zh":
            return {
                "question": question,
                "heading": f"{greeting_name}，防诈骗提醒",
                "items": [
                    {"lead": "不要透露密码或OTP", "text": "政府官员、银行和警察绝不会在电话里要您的Singpass或银行密码。"},
                    {"lead": "先挂断再核实", "text": "如果有怀疑，先挂断电话，拨打反诈骗热线 1799 确认。", "link_label": "查看求助电话", "link_route": "hotlines"},
                    {"lead": "找家人商量", "text": "转账前先问问家人或联络所工作人员。"},
                ],
                "spoken_summary": "政府和银行不会在电话里要您的密码。有怀疑请先挂断，再打1799防诈骗热线。",
                "source": "assistant",
            }
        if language == "ms":
            return {
                "question": question,
                "heading": f"Berwaspada daripada penipuan, {greeting_name}",
                "items": [
                    {"lead": "Jangan kongsi OTP atau Singpass", "text": "Pegawai kerajaan, CPF dan bank tidak akan meminta PIN bank, kata laluan atau OTP melalui telefon."},
                    {"lead": "Letak telefon dan semak", "text": "Jika panggilan terdengar mendesak atau menakutkan, letak telefon dan hubungi ScamShield 1799.", "link_label": "Lihat talian bantuan", "link_route": "hotlines"},
                    {"lead": "Tanya orang yang dipercayai", "text": "Berbincang dengan ahli keluarga atau staf Kelab Masyarakat sebelum memindahkan wang."},
                ],
                "spoken_summary": f"Jaga keselamatan, {greeting_name}. Jangan kongsi PIN bank atau OTP anda. Hubungi ScamShield di 1799 jika ragu-ragu.",
                "source": "assistant",
            }
        if language == "ta":
            return {
                "question": question,
                "heading": f"மோசடிகளிலிருந்து பாதுகாப்பாக இருங்கள், {greeting_name}",
                "items": [
                    {"lead": "OTP அல்லது Singpass-ஐப் பகிராதீர்கள்", "text": "அரசு அதிகாரிகள், CPF அல்லது வங்கிகள் தொலைபேசியில் PIN, கடவுச்சொல் அல்லது OTP கேட்க மாட்டார்கள்."},
                    {"lead": "தொலைபேசியை வைத்து சரிபார்க்கவும்", "text": "அவசரமாகவோ பயமுறுத்துவதாகவோ பேசினால் உடனே துண்டித்து ScamShield 1799-ஐ அழைக்கவும்.", "link_label": "உதவி எண்களைப் பார்", "link_route": "hotlines"},
                    {"lead": "நம்பிக்கையானவர்களிடம் கேளுங்கள்", "text": "பணம் அனுப்பும் முன் குடும்பத்தினர் அல்லது சமூக மன்ற ஊழியரிடம் கேளுங்கள்."},
                ],
                "spoken_summary": f"கவனமாக இருங்கள், {greeting_name}. வங்கி PIN அல்லது OTP பகிராதீர்கள். சந்தேகம் இருந்தால் 1799 அழைக்கவும்.",
                "source": "assistant",
            }
        return {
            "question": question,
            "heading": f"Stay safe from scams, {greeting_name}",
            "items": [
                {"lead": "Never share OTP or Singpass", "text": "Government officers, CPF, and banks will never ask for your bank PIN, password, or OTP over the phone."},
                {"lead": "Hang up and check", "text": "If a call sounds urgent or scary, hang up right away and call ScamShield Helpline 1799.", "link_label": "See hotlines", "link_route": "hotlines"},
                {"lead": "Ask someone you trust", "text": "Talk to a family member or Community Centre staff before sending any money."},
            ],
            "spoken_summary": f"Stay safe, {greeting_name}. Never share your bank PIN or OTP. If unsure, hang up and call ScamShield at 1799.",
            "source": "assistant",
        }

    if any(k in q for k in ("doctor", "clinic", "polyclinic", "check", "health", "medicine", "appointment", "todo", "to-do", "看病", "体检", "医生", "诊所", "吃药", "拿药", "klinik", "doktor", "ubat", "kesihatan", "temujanji", "மருத்துவ", "மருந்து", "பரிசோதனை", "சந்திப்பு")):
        active_todos = [t for t in todos if not t.get("done")]
        next_todo = active_todos[0] if active_todos else None
        if language == "zh":
            due_txt = f"{tr_phrase(next_todo['title'], 'zh')}（{next_todo.get('due_date', '近期')}，地点：{tr_phrase(next_todo.get('where', '综合诊疗所'), 'zh')}）" if next_todo else "目前没有待办体检"
            return {
                "question": question,
                "heading": f"{greeting_name}，您的健康与待办事项",
                "items": [
                    {"lead": "下一次安排", "text": due_txt, "link_label": "查看待办清单", "link_route": "todos"},
                    {"lead": "建国一代优惠", "text": "看诊时请出示您的社保援助计划（CHAS）建国一代卡，诊费更便宜。"},
                    {"lead": "需要帮忙", "text": "如需上门护理或长者服务，可致电 AIC 热线 1800 650 6060。", "link_label": "查看电话", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}，您接下来的安排是{due_txt}。看诊记得带上建国一代卡。",
                "source": "assistant",
            }
        if language == "ms":
            due_txt = f"{next_todo['title']} pada {next_todo.get('due_date', 'tidak lama lagi')} di {tr_phrase(next_todo.get('where', 'poliklinik anda'), 'ms')}." if next_todo else "Tiada janji temu tertunggak buat masa ini."
            return {
                "question": question,
                "heading": f"Kesihatan & janji temu anda, {greeting_name}",
                "items": [
                    {"lead": "Seterusnya", "text": due_txt, "link_label": "Lihat Senarai Tugas", "link_route": "todos"},
                    {"lead": "Lawatan klinik lebih murah", "text": "Tunjukkan kad CHAS Generasi Perintis anda di klinik GP, pergigian dan poliklinik untuk subsidi tambahan."},
                    {"lead": "Perlukan bantuan penjagaan?", "text": "Hubungi AIC & Pejabat Generasi Perak di 1800 650 6060 untuk sokongan warga emas.", "link_label": "Bantuan telefon", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}, seterusnya: {due_txt} Ingat bawa kad CHAS anda.",
                "source": "assistant",
            }
        if language == "ta":
            due_txt = f"{next_todo['title']} ({next_todo.get('due_date', 'விரைவில்')}, இடம்: {tr_phrase(next_todo.get('where', 'பாலிகிளினிக்'), 'ta')})." if next_todo else "தற்போது நிலுவையில் உள்ள சந்திப்புகள் எதுவுமில்லை."
            return {
                "question": question,
                "heading": f"உங்கள் உடல்நலம் & சந்திப்புகள், {greeting_name}",
                "items": [
                    {"lead": "அடுத்து வருவது", "text": due_txt, "link_label": "செய்ய வேண்டியவற்றைப் பார்", "link_route": "todos"},
                    {"lead": "குறைந்த கட்டண கிளினிக் வருகை", "text": "கூடுதல் மானியத்திற்கு CHAS GP, பல் கிளினிக் மற்றும் பாலிகிளினிக்குகளில் CHAS அட்டையைக் காட்டுங்கள்."},
                    {"lead": "பராமரிப்பு உதவி தேவையா?", "text": "மூத்தோர் பராமரிப்பு உதவிக்கு AIC-ஐ 1800 650 6060-ல் அழைக்கவும்.", "link_label": "தொலைபேசி உதவி", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}, அடுத்து வருவது: {due_txt} உங்கள் CHAS அட்டையை எடுத்துச் செல்ல மறக்காதீர்கள்.",
                "source": "assistant",
            }
        due_txt = (
            f"{next_todo['title']} on {next_todo.get('due_date', 'soon')} at {next_todo.get('where', 'your polyclinic')}."
            if next_todo
            else "You have no pending appointments right now."
        )
        return {
            "question": question,
            "heading": f"Your health & appointments, {greeting_name}",
            "items": [
                {"lead": "Coming up next", "text": due_txt, "link_label": "See To-Do List", "link_route": "todos"},
                {"lead": "Cheaper clinic visits", "text": "Show your CHAS Pioneer Generation card at GP clinics, dental clinics, and polyclinics for extra subsidies."},
                {"lead": "Need care help?", "text": "Call AIC & Silver Generation Office at 1800 650 6060 for home care or senior support.", "link_label": "Get help by phone", "link_route": "hotlines"},
            ],
            "spoken_summary": f"{greeting_name}, coming up next: {due_txt} Remember to bring your Pioneer Generation CHAS card.",
            "source": "assistant",
        }

    # Default & benefits answer (matches Page 6 wireframe closely!)
    if language == "zh":
        return {
            "question": question,
            "heading": f"{greeting_name}，您可以享有的福利",
            "items": [
                {"lead": "CHAS 建国一代卡", "text": "到CHAS家庭诊所和牙科看诊享有更高津贴。"},
                {"lead": "CPF LIFE 终身入息", "text": "每月自动发放 $500 到您的银行账户。"},
                {"lead": "即将发放", "text": "邻里购物券 CDC Vouchers（$300）和消费税补助券现金（$450）。", "link_label": "查看我的福利", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}，您享有CHAS建国一代卡、每月500元的CPF LIFE入息，还有即将发放的CDC购物券和消费税补助券。",
            "source": "assistant",
        }
    if language == "ms":
        return {
            "question": question,
            "heading": f"Ini bantuan untuk anda, {greeting_name}",
            "items": [
                {"lead": "Kad CHAS (Generasi Perintis)", "text": "Lawatan lebih murah di klinik GP dan pergigian CHAS."},
                {"lead": "CPF LIFE", "text": "$500 dibayar kepada anda setiap bulan seumur hidup."},
                {"lead": "Akan datang", "text": "Baucar CDC ($300) dan wang tunai GST Voucher ($450).", "link_label": "Lihat manfaat saya", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}, anda mempunyai Kad CHAS Generasi Perintis, bayaran CPF LIFE 500 dolar setiap bulan, serta Baucar CDC dan GST Voucher yang akan datang.",
            "source": "assistant",
        }
    if language == "ta":
        return {
            "question": question,
            "heading": f"{greeting_name}, உங்களுக்கு கிடைக்கும் சலுகைகள்",
            "items": [
                {"lead": "CHAS அட்டை (முன்னோடி தலைமுறை)", "text": "CHAS மருத்துவ மற்றும் பல் மருத்துவமனைகளில் குறைந்த கட்டணம்."},
                {"lead": "CPF LIFE", "text": "ஒவ்வொரு மாதமும் $500 உங்கள் வங்கிக் கணக்கில் செலுத்தப்படும்."},
                {"lead": "விரைவில்", "text": "CDC வவுச்சர்கள் ($300) மற்றும் GST வவுச்சர் பணம் ($450).", "link_label": "என் சலுகைகளைப் பார்க்க", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}, உங்களுக்கு CHAS முன்னோடி தலைமுறை அட்டை, மாதம் 500 டாலர் CPF LIFE, மற்றும் விரைவில் CDC வவுச்சர்கள் கிடைக்கும்.",
            "source": "assistant",
        }

    return {
        "question": question,
        "heading": f"Here’s what you can get, {greeting_name}",
        "items": [
            {"lead": "CHAS card (Pioneer)", "text": "cheaper visits at CHAS GP and dental clinics."},
            {"lead": "CPF LIFE", "text": "$500 paid to you every month."},
            {"lead": "Coming up", "text": "CDC vouchers and GST Voucher cash.", "link_label": "See my benefits", "link_route": "benefits"},
        ],
        "spoken_summary": (
            f"Here is what you can get, {greeting_name}. One: CHAS Pioneer card for cheaper clinic and dental visits. "
            "Two: CPF LIFE pays you 500 dollars every month. Three: CDC vouchers and GST Voucher cash are coming up."
        ),
        "source": "assistant",
    }


def _prepare_uploaded_image(file_bytes: bytes) -> tuple[bytes, str, dict[str, Any]]:
    """Validate, EXIF-orient, and normalize an uploaded image into JPEG bytes + preview data URL."""
    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            orig_format = (img.format or "IMAGE").upper()
            transposed = ImageOps.exif_transpose(img)
            width, height = transposed.size

            if transposed.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", transposed.size, (255, 255, 255))
                alpha_src = transposed.convert("RGBA")
                bg.paste(alpha_src, mask=alpha_src.split()[-1])
                rgb = bg
            elif transposed.mode != "RGB":
                rgb = transposed.convert("RGB")
            else:
                rgb = transposed.copy()

            max_dim = 1600
            if max(rgb.size) > max_dim:
                rgb.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

            norm_buf = io.BytesIO()
            rgb.save(norm_buf, format="JPEG", quality=88, optimize=True)
            norm_bytes = norm_buf.getvalue()

            thumb = rgb.copy()
            thumb.thumbnail((480, 480), Image.Resampling.LANCZOS)
            thumb_buf = io.BytesIO()
            thumb.save(thumb_buf, format="JPEG", quality=78, optimize=True)
            b64 = base64.b64encode(thumb_buf.getvalue()).decode("ascii")
            preview_data_url = f"data:image/jpeg;base64,{b64}"

            return norm_bytes, preview_data_url, {
                "width": width,
                "height": height,
                "format": orig_format,
            }
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Please upload a valid image file (JPG, PNG, WEBP) or PDF.") from exc


def analyze_letter(
    file_bytes: bytes | None = None,
    filename: str | None = None,
    content_type: str | None = None,
    sample_id: str | None = None,
    language: str = "en",
) -> dict[str, Any]:
    """Analyze a scanned letter photo/PDF or sample letter into plain-language steps."""
    lang = normalize_lang(language)
    if sample_id and sample_id in SAMPLE_LETTERS:
        return localize_sample_letter(SAMPLE_LETTERS[sample_id], lang)

    if file_bytes is not None and len(file_bytes) == 0:
        raise ValueError("Uploaded file is empty.")

    is_pdf = bool(
        (filename and filename.lower().endswith(".pdf"))
        or (content_type and "pdf" in content_type.lower())
    )

    extracted_text = ""
    norm_image_bytes: bytes | None = None
    preview_data_url: str | None = None
    image_meta: dict[str, Any] | None = None

    if file_bytes and is_pdf:
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception as exc:
            raise ValueError("Could not read PDF file. Please upload a valid PDF or image.") from exc
    elif file_bytes:
        norm_image_bytes, preview_data_url, image_meta = _prepare_uploaded_image(file_bytes)

    client = _get_gemini_client()
    if client is not None and file_bytes:
        try:
            from google.genai import types

            lang_desc = LANGUAGE_NAMES.get(language, LANGUAGE_NAMES["en"])
            prompt = (
                f"Read this official letter or screenshot for an elderly Singaporean and explain it in {lang_desc}.\n"
                "Also check carefully for scam signs (suspicious non-.gov.sg links, urgent threats, requests for bank PIN/OTP/Singpass).\n"
                "Return ONLY valid JSON with keys:\n"
                '  "sender": string,\n'
                '  "dated": string,\n'
                '  "letter_type": one of "Appointment notice", "Bill", "Benefit notice", "Potential Scam Warning", or short type,\n'
                '  "in_short": 1 to 2 plain sentences,\n'
                '  "steps": array of 1 to 3 clear action steps,\n'
                '  "important": short warning/deadline/amount string,\n'
                '  "scam_check": {"status": "safe"|"caution"|"warning", "label": string, "note": string},\n'
                '  "key_info": array of 2 to 4 {"label": string, "value": string} pairs,\n'
                '  "suggested_todo": {"title": string, "due_date": string, "where": string, "frequency": "One-time", "tags": []}.\n'
            )
            contents: list[Any] = [prompt]
            if extracted_text:
                contents.append(extracted_text[:6000])
            else:
                img_payload = norm_image_bytes or file_bytes
                contents.append(types.Part.from_bytes(data=img_payload, mime_type="image/jpeg"))

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=contents,
            )
            parsed = json.loads(_clean_json_block(response.text or ""))
            if isinstance(parsed, dict) and parsed.get("in_short"):
                parsed.setdefault("sender", "Official Letter")
                parsed.setdefault("dated", "Recent")
                parsed.setdefault("letter_type", "Notice")
                parsed.setdefault("steps", ["Keep this letter in a safe folder.", "Ask a family member or call the helpline if unsure."])
                parsed.setdefault("important", "Check the date or payment deadline on the letter.")
                parsed.setdefault("scam_check", {"status": "caution", "label": "Verify Before Acting", "note": "Double-check phone numbers and official .gov.sg websites."})
                parsed.setdefault("key_info", [{"label": "From", "value": parsed["sender"]}, {"label": "Dated", "value": parsed["dated"]}])
                if preview_data_url:
                    parsed["preview_data_url"] = preview_data_url
                if image_meta:
                    parsed["image_meta"] = image_meta
                return parsed
        except Exception:
            pass

    if extracted_text:
        return _parse_text_letter(extracted_text, filename or "Uploaded PDF", lang)

    size_label = (
        f"{image_meta['width']} × {image_meta['height']} px · {image_meta['format']}"
        if image_meta
        else None
    )

    # Offline fallback for uploaded image without Gemini API key
    offline_fallbacks = {
        "zh": {
            "dated": "今天",
            "letter_type": "已上传照片（离线预览）",
            "in_short": "您的信件照片已安全保存并处理。如需自动识别照片文字，请在 .env 中添加 GEMINI_API_KEY——或尝试下方的示例信件。",
            "steps": [
                "点击下方的“查看信件照片”可放大查看您上传的信件。",
                "拨打信件上的热线电话，或点击“询问这封信”了解下一步该怎么做。",
                "将提醒加入待办清单，以免错过重要日期。",
            ],
            "important": "在核实寄件人身份前，切勿转账或透露您的 Singpass 验证码（OTP）。",
            "scam_check": {
                "status": "caution",
                "label": "建议人工核实",
                "note": "离线预览模式——请确认网址是否以 .gov.sg 结尾，如有疑问请致电反诈骗热线 1799。",
            },
            "key_info": [
                {"label": "文件", "value": filename or "照片"},
                {"label": "图片信息", "value": size_label or "离线预览"},
            ],
            "suggested_todo": {
                "title": f"跟进信件（{filename or '照片'}）",
                "due_date": "本周",
                "where": "查看信件联系方式",
                "frequency": "一次性",
                "tags": ["信件"],
            },
        },
        "ms": {
            "dated": "Hari ini",
            "letter_type": "Foto dimuat naik (pratonton luar talian)",
            "in_short": "Foto surat anda disimpan dengan selamat. Untuk membaca teks foto secara automatik, tambah GEMINI_API_KEY dalam .env — atau cuba surat contoh.",
            "steps": [
                "Tekan 'Lihat gambar surat' di bawah untuk melihat foto anda dengan lebih jelas.",
                "Hubungi talian pada surat atau tekan 'Tanya tentang surat ini' untuk semak langkah seterusnya.",
                "Tambah peringatan ke Senarai Tugas supaya tidak terlepas sebarang tarikh.",
            ],
            "important": "Jangan sekali-kali memindahkan wang atau berkongsi OTP Singpass sebelum mengesahkan pengirim.",
            "scam_check": {
                "status": "caution",
                "label": "Pengesahan Manual Disyorkan",
                "note": "Mod pratonton luar talian — pastikan URL berakhir dengan .gov.sg atau hubungi ScamShield 1799.",
            },
            "key_info": [
                {"label": "Fail", "value": filename or "Foto"},
                {"label": "Butiran Imej", "value": size_label or "Pratonton Luar Talian"},
            ],
            "suggested_todo": {
                "title": f"Susulan surat ({filename or 'foto'})",
                "due_date": "Minggu ini",
                "where": "Semak maklumat surat",
                "frequency": "Sekali sahaja",
                "tags": ["Surat"],
            },
        },
        "ta": {
            "dated": "இன்று",
            "letter_type": "பதிவேற்றிய படம் (ஆஃப்லைன் முன்னோட்டம்)",
            "in_short": "உங்கள் கடிதப் படம் பாதுகாப்பாகச் சேமிக்கப்பட்டது. பட எழுத்துக்களைத் தானாகப் படிக்க .env-ல் GEMINI_API_KEY சேர்க்கவும் — அல்லது மாதிரி கடிதங்களை முயற்சிக்கவும்.",
            "steps": [
                "படத்தைத் தெளிவாகப் பார்க்க கீழே உள்ள 'கடிதப் படத்தைப் பார்' என்பதைத் தட்டவும்.",
                "கடிதத்தில் உள்ள எண்ணை அழைக்கவும் அல்லது அடுத்து செய்ய வேண்டியதை அறிய 'இதைப் பற்றி கேள்' என்பதைத் தட்டவும்.",
                "முக்கிய தேதியைத் தவறவிடாமல் இருக்க செய்ய வேண்டிய பட்டியலில் சேர்க்கவும்.",
            ],
            "important": "அனுப்புநரை உறுதிப்படுத்தாமல் பணம் அனுப்பவோ Singpass OTP பகிரவோ வேண்டாம்.",
            "scam_check": {
                "status": "caution",
                "label": "கைமுறை சரிபார்ப்பு பரிந்துரைக்கப்படுகிறது",
                "note": "ஆஃப்லைன் முன்னோட்டம் — .gov.sg முகவரியா எனச் சரிபார்க்கவும் அல்லது ScamShield 1799-ஐ அழைக்கவும்.",
            },
            "key_info": [
                {"label": "கோப்பு", "value": filename or "படம்"},
                {"label": "பட விவரம்", "value": size_label or "ஆஃப்லைன் முன்னோட்டம்"},
            ],
            "suggested_todo": {
                "title": f"கடிதம் தொடர் நடவடிக்கை ({filename or 'படம்'})",
                "due_date": "இந்த வாரம்",
                "where": "கடிதத் தொடர்பைச் சரிபார்",
                "frequency": "ஒரு முறை",
                "tags": ["கடிதம்"],
            },
        },
    }
    if lang in offline_fallbacks:
        fb = offline_fallbacks[lang]
        res = {
            "sender": filename or fb["key_info"][0]["value"],
            **fb,
        }
        if preview_data_url:
            res["preview_data_url"] = preview_data_url
        if image_meta:
            res["image_meta"] = image_meta
        return res

    res = {
        "sender": filename or "Uploaded Letter Photo",
        "dated": "Today",
        "letter_type": "Uploaded photo (offline preview)",
        "in_short": (
            "Your letter photo is saved safely. To read custom letter photos automatically, add your GEMINI_API_KEY in .env — "
            "or try one of the sample letters below to see full AI breakdown."
        ),
        "steps": [
            "Tap 'See the photo of the letter' below to zoom in and view your uploaded photo clearly.",
            "Call the hotline on the letter or tap 'Ask about it' to check what to do next.",
            "Add a reminder to your To-Do List so you don't miss any date.",
        ],
        "important": "Never transfer money or share your Singpass OTP before verifying the sender.",
        "scam_check": {
            "status": "caution",
            "label": "Manual Verification Recommended",
            "note": "Offline preview mode — check that any URL ends in .gov.sg or call ScamShield 1799 if unsure.",
        },
        "key_info": [
            {"label": "File", "value": filename or "Photo"},
            {"label": "Image", "value": size_label or "Offline Preview"},
        ],
        "suggested_todo": {
            "title": f"Follow up on letter ({filename or 'photo'})",
            "due_date": "This week",
            "where": "Check letter contact",
            "frequency": "One-time",
            "tags": ["Letter"],
        },
    }
    if preview_data_url:
        res["preview_data_url"] = preview_data_url
    if image_meta:
        res["image_meta"] = image_meta
    return res


def translate_letter_payload(letter: dict[str, Any], language: str = "en") -> dict[str, Any]:
    """Re-translate an active letter result when the user switches language."""
    lang = normalize_lang(language)
    sample_id = letter.get("id")
    if sample_id and sample_id in SAMPLE_LETTERS:
        return localize_sample_letter(SAMPLE_LETTERS[sample_id], lang)

    client = _get_gemini_client()
    if client is not None:
        try:
            lang_desc = LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES["en"])
            copy_letter = {k: v for k, v in letter.items() if k != "preview_data_url"}
            prompt = (
                f"Translate all user-facing text fields in this scanned letter JSON into {lang_desc}. "
                "Keep numbers, dates, phone numbers, URLs, and 'scam_check.status' unchanged. "
                "Return ONLY valid JSON with the same structure.\n"
                f"Input JSON: {json.dumps(copy_letter, ensure_ascii=False)}"
            )
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )
            parsed = json.loads(_clean_json_block(response.text or ""))
            if isinstance(parsed, dict) and parsed.get("in_short"):
                if letter.get("preview_data_url"):
                    parsed["preview_data_url"] = letter["preview_data_url"]
                if letter.get("image_meta"):
                    parsed["image_meta"] = letter["image_meta"]
                return parsed
        except Exception:
            pass

    if letter.get("letter_type") in (
        "Uploaded photo (offline preview)",
        "已上传照片（离线预览）",
        "Foto dimuat naik (pratonton luar talian)",
        "பதிவேற்றிய படம் (ஆஃப்லைன் முன்னோட்டம்)",
    ):
        translated = analyze_letter(filename=letter.get("sender"), language=lang)
        if letter.get("preview_data_url"):
            translated["preview_data_url"] = letter["preview_data_url"]
        if letter.get("image_meta"):
            translated["image_meta"] = letter["image_meta"]
            meta = letter["image_meta"]
            size_label = f"{meta['width']} × {meta['height']} px · {meta['format']}"
            if isinstance(translated.get("key_info"), list) and len(translated["key_info"]) > 1:
                translated["key_info"][1]["value"] = size_label
        return translated
    return letter


def _parse_text_letter(text: str, filename: str, language: str = "en") -> dict[str, Any]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    sender = lines[0][:60] if lines else filename
    date_match = re.search(r"\b(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})\b", text)
    amount_match = re.search(r"\$\s?\d+(?:,\d{3})*(?:\.\d{2})?", text)
    dated = date_match.group(1) if date_match else "See letter"

    lower = text.lower()
    scam_flags = any(k in lower for k in ("otp", "pin", "expire in", "verify your bank", "http://"))
    if scam_flags:
        letter_type = "Potential Scam Warning"
        scam_check = {
            "status": "warning",
            "label": "High Scam Risk — Do Not Click",
            "note": "Detected urgent verification or unencrypted link / OTP request. Call ScamShield 1799.",
        }
    elif any(k in lower for k in ("appointment", "polyclinic", "hospital", "clinic", "check-up", "fast")):
        letter_type = "Appointment notice"
        scam_check = {"status": "safe", "label": "Looks Like Clinic Notice", "note": "Check clinic phone number before calling."}
    elif any(k in lower for k in ("bill", "payable", "invoice", "amount due", "pay by")):
        letter_type = "Bill"
        scam_check = {"status": "caution", "label": "Verify Billing Party", "note": "Pay only via official AXS, clinic counter, or PayNow UEN."}
    elif any(k in lower for k in ("voucher", "benefit", "payout", "cpf", "chas", "gst")):
        letter_type = "Benefit notice"
        scam_check = {"status": "safe", "label": "Benefit / Voucher Notice", "note": "Official benefits only use .gov.sg and Singpass."}
    else:
        letter_type = "Official letter"
        scam_check = {"status": "caution", "label": "Verify Sender", "note": "Check official contact details before replying."}

    summary_lines = " ".join(lines[1:4])[:220] if len(lines) > 1 else text[:220]
    important_parts = []
    if amount_match:
        important_parts.append(f"Amount mentioned: {amount_match.group(0)}")
    if date_match:
        important_parts.append(f"Key date: {date_match.group(1)}")
    important = ". ".join(important_parts) if important_parts else "Check any deadline or contact number on the letter."

    key_info = [{"label": "From", "value": sender}, {"label": "Dated", "value": dated}]
    if amount_match:
        key_info.append({"label": "Amount", "value": amount_match.group(0)})

    return {
        "sender": sender,
        "dated": dated,
        "letter_type": letter_type,
        "in_short": summary_lines or "We extracted the text from your letter.",
        "steps": [
            "Read the summary carefully and check the date or amount listed.",
            "Bring your NRIC and this letter if you need to visit a counter.",
            "Tap 'Add to To-Do' below if you want a reminder.",
        ],
        "important": important,
        "scam_check": scam_check,
        "key_info": key_info,
        "suggested_todo": {
            "title": f"{letter_type}: {sender[:35]}",
            "due_date": dated,
            "where": sender[:40],
            "frequency": "One-time",
            "tags": [letter_type],
        },
    }
