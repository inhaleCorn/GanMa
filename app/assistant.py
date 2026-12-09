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
from app.i18n import (
    localize_sample_letter,
    normalize_lang,
    tr_phrase,
    tr_task_title_offline,
    tr_todo_text,
    tr_venue_text,
)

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
    """Detect zh (including dialects in Hanzi)/ta/ms from user text so multilingual prompts work on any UI."""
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
        r"jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|klinik|poliklinik|ubat|tolong|ingatkan|pukul|"
        r"pergi|beli|bayar|makan|jumpa|pasar|taman|berjalan|gunting|rawatan|suntikan|ujian|darah|bil)\b",
        lower,
    ):
        return "ms"
    return normalize_lang(fallback)


_DIALECT_REPLACEMENTS: list[tuple[str, str]] = [
    # Traditional Chinese & common Cantonese / Hokkien / Teochew / Hakka vocabulary
    ("幫我記低", "帮我记下"), ("帮我记低", "帮我记下"), ("明仔載", "明天"), ("後仔日", "后天"), ("今仔日", "今天"),
    ("睇醫生", "看医生"), ("睇医生", "看医生"), ("看醫生", "看医生"),
    ("睇牙醫", "看牙医"), ("睇牙医", "看牙医"), ("看牙醫", "看牙医"),
    ("綜合診療所", "综合诊疗所"), ("社區中心", "社区中心"), ("聯絡所", "联络所"), ("樂齡中心", "乐龄中心"),
    ("聽日", "明天"), ("听日", "明天"), ("後日", "后天"), ("后日", "后天"),
    ("朝早", "早上"), ("今朝", "早上"), ("今晚黑", "今晚"), ("夜晚黑", "晚上"),
    ("禮拜", "星期"), ("礼拜", "星期"), ("幾個", "几个"), ("個月", "个月"),
    ("攞藥", "拿药"), ("攞药", "拿药"), ("拎藥", "拿药"), ("拎药", "拿药"), ("提藥", "拿药"), ("提药", "拿药"), ("取藥", "拿药"),
    ("食藥", "吃药"), ("食药", "吃药"), ("打針", "打针"), ("拍針", "打针"), ("驗血", "验血"), ("抽血", "抽血"),
    ("幾點", "几点"), ("幾時", "什么时候"), ("几时", "什么时候"), ("邊度", "哪里"), ("边度", "哪里"), ("去邊", "去哪里"),
    ("幫我", "帮我"), ("記低", "记下"), ("记低", "记下"), ("記住", "记住"), ("記咧", "记下"), ("寫起來", "记下"),
    ("唔該", "请"), ("診所", "诊所"), ("醫院", "医院"), ("藥房", "药房"), ("街市", "巴刹"),
    ("檢查", "检查"), ("預約", "预约"), ("復診", "复诊"), ("體檢", "体检"),
    ("水電費", "水电费"), ("賬單", "账单"), ("公园", "公园"), ("公園", "公园"), ("銀行", "银行"),
    ("喺", "在"), ("係", "是"), ("個", "个"), ("嘅", "的"), ("咗", "了"), ("點", "点"), ("號", "号"),
    ("大巴窯", "大巴窑"), ("宏茂橋", "宏茂桥"), ("淡濱尼", "淡滨尼"), ("義順", "义顺"),
    ("後港", "后港"), ("榜鵝", "榜鹅"), ("南陽", "南阳"), ("陳篤生", "陈笃生"),
    ("麼", "么"), ("嗎", "吗"), ("週", "周"), ("這", "这"), ("過", "过"), ("還", "还"), ("錢", "钱"),
]

_ROMANIZED_DIALECT_PATTERNS: list[tuple[str, str]] = [
    (r"\bm[iî]-[aá]-ts[aà]i\b|\bma\s+zai\b", "tomorrow"),
    (r"\bkin-[aá]-ji[t̍]\b|\bkia\s+jit\b", "today"),
    (r"\bau\s+jit\b", "day after tomorrow"),
    (r"\bkhu[aà]nn\s+i-?seng\b|\bkhua\s+i\s+seng\b", "see doctor"),
    (r"\bgia[h̍]\s+io[h̍]\b", "collect medicine"),
    (r"\bchia[h̍]\s+io[h̍]\b|\bjiah\s+ioh\b", "take medicine"),
    (r"\bpasat\b", "market"),
]


def _normalize_dialect_text(text: str) -> str:
    """Normalize Cantonese/Hokkien/Teochew/Hakka & Traditional variants into clear Mandarin/English equivalents for parsing."""
    out = (text or "").strip()
    if not out:
        return out
    for src, dst in _DIALECT_REPLACEMENTS:
        if src in out:
            out = out.replace(src, dst)
    for pat, dst in _ROMANIZED_DIALECT_PATTERNS:
        out = re.sub(pat, dst, out, flags=re.IGNORECASE)
    return out


def transcribe_audio(audio_bytes: bytes, mime_type: str, language: str = "auto") -> str:
    """Transcribe a short user recording with Gemini, auto-detecting Singapore languages & dialects."""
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
        "The speaker may speak English/Singlish, Mandarin Chinese, Chinese dialects "
        "(Cantonese, Hokkien, Teochew, Hakka, Hainanese), Bahasa Melayu, Tamil, or mixed languages. "
        "If the speaker speaks any Chinese dialect (Cantonese, Hokkien, Teochew, Hakka, Hainanese), "
        "write its clear meaning in Simplified Chinese (简体中文) while preserving all clinic/place names, dates, times, and numbers accurately. "
        "For Malay use Bahasa Melayu script, for Tamil use Tamil script, and for English/Singlish use English. "
        "Do NOT translate non-dialect Malay, Tamil, or Mandarin into English."
        " Only return recognizable spoken words; if the recording is silence, background noise, coughing, mumbling, or unintelligible speech, return an empty string instead of guessing."
        f"{hint} Return ONLY the transcript text with no explanation or answer."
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


_ZH_NUM_MAP: dict[str, int] = {
    "零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
}


def _zh_num_to_int(token: str) -> int | None:
    s = (token or "").strip()
    if not s:
        return None
    if s.isdigit():
        return int(s)
    if s in _ZH_NUM_MAP:
        return _ZH_NUM_MAP[s]
    if "十" in s:
        parts = s.split("十", 1)
        tens = _ZH_NUM_MAP.get(parts[0], 1) if parts[0] else 1
        ones = _ZH_NUM_MAP.get(parts[1], 0) if parts[1] else 0
        return tens * 10 + ones
    return None


def _extract_clock_time(text: str) -> str:
    m = re.search(r"\b(?:(?:around|at)\s+)?(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)\b", text, flags=re.IGNORECASE)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2) or "0")
        meridiem = m.group(3).upper()
        if 1 <= hour <= 12 and 0 <= minute < 60:
            return f"{hour}:{minute:02d} {meridiem}"

    m24 = re.search(r"\b(\d{1,2}):(\d{2})\b", text)
    if m24:
        hour = int(m24.group(1))
        minute = int(m24.group(2))
        if 0 <= hour <= 23 and 0 <= minute < 60:
            meridiem = "PM" if hour >= 12 else "AM"
            disp_h = hour - 12 if hour > 12 else (12 if hour == 0 else hour)
            return f"{disp_h}:{minute:02d} {meridiem}"

    # Chinese clock time: 上午9点, 下午两点半, 晚上8点30分
    zh_m = re.search(
        r"(上午|早上|清晨|中午|下午|傍晚|晚上|今晚)?\s*(\d{1,2}|[一二两三四五六七八九十]{1,3})\s*[点點](?:\s*(半)|(\d{1,2}|[一二三四五六七八九十]{1,3})\s*[分]?)?",
        text,
    )
    if zh_m:
        period = zh_m.group(1) or ""
        hour_val = _zh_num_to_int(zh_m.group(2))
        minute_val = 30 if zh_m.group(3) else (_zh_num_to_int(zh_m.group(4)) if zh_m.group(4) else 0)
        if hour_val is not None and minute_val is not None and 0 <= hour_val <= 23 and 0 <= minute_val < 60:
            hour = hour_val
            if period in ("下午", "傍晚", "晚上", "今晚") and hour < 12:
                meridiem = "PM"
            elif period in ("上午", "早上", "清晨") and hour <= 12:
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
            return f"{hour}:{minute_val:02d} {meridiem}"

    # Malay clock time: pukul 3 petang, pukul 3 setengah, jam 9:30 pagi
    ms_m = re.search(
        r"\b(?:pukul|jam)\s*(\d{1,2})(?:[:.](\d{2}))?(?:\s+(setengah))?(?:\s*(pagi|tengahari|tengah\s+hari|petang|malam))?\b",
        text,
        flags=re.IGNORECASE,
    )
    if ms_m:
        hour = int(ms_m.group(1))
        minute = 30 if ms_m.group(3) else int(ms_m.group(2) or "0")
        period = (ms_m.group(4) or "").lower()
        if 1 <= hour <= 23 and 0 <= minute < 60:
            if hour > 12:
                meridiem = "PM"
                hour -= 12
            else:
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

    # Explicit ISO YYYY-MM-DD or numeric DD/MM/YYYY / DD-MM-YYYY
    iso_match = re.search(r"\b(20\d{2})[-/](\d{1,2})[-/](\d{1,2})\b", raw)
    if iso_match:
        try:
            parsed_date = date(int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3)))
            return _format_due_date_value(parsed_date, time_str)
        except ValueError:
            pass

    dmy_match = re.search(r"\b(\d{1,2})[-/](\d{1,2})(?:[-/](\d{2,4}))?\b", raw)
    if dmy_match:
        d_num, m_num = int(dmy_match.group(1)), int(dmy_match.group(2))
        y_raw = dmy_match.group(3)
        y_num = (2000 + int(y_raw) if len(y_raw) == 2 else int(y_raw)) if y_raw else today.year
        try:
            parsed_date = date(y_num, m_num, d_num)
            if not y_raw and parsed_date < today:
                parsed_date = date(y_num + 1, m_num, d_num)
            return _format_due_date_value(parsed_date, time_str)
        except ValueError:
            pass

    # Explicit Chinese calendar date like "2027年1月17日" or "三月五号" or "下个月5号"
    zh_next_month_day = re.search(r"下个?月\s*(\d{1,2}|[一二三四五六七八九十]{1,3})\s*[日号]?", raw)
    if zh_next_month_day:
        day_num = _zh_num_to_int(zh_next_month_day.group(1))
        if day_num:
            target_month = 1 if today.month == 12 else today.month + 1
            target_year = today.year + 1 if today.month == 12 else today.year
            day_num = min(day_num, calendar.monthrange(target_year, target_month)[1])
            return _format_due_date_value(date(target_year, target_month, day_num), time_str)

    zh_explicit = re.search(
        r"(?:(\d{4})\s*年\s*)?(\d{1,2}|[一二三四五六七八九十]{1,3})\s*月\s*(\d{1,2}|[一二三四五六七八九十]{1,3})\s*[日号]?",
        raw,
    )
    if zh_explicit:
        year_num = int(zh_explicit.group(1) or today.year)
        month_num = _zh_num_to_int(zh_explicit.group(2))
        day_num = _zh_num_to_int(zh_explicit.group(3))
        if month_num and day_num:
            try:
                parsed_date = date(year_num, month_num, day_num)
                if not zh_explicit.group(1) and parsed_date < today:
                    parsed_date = date(year_num + 1, month_num, day_num)
                return _format_due_date_value(parsed_date, time_str)
            except ValueError:
                pass

    # Relative day/week offsets: "in 3 days", "3 days later", "in two weeks", "三天后", "2周后"
    num_words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "ten": 10}
    en_offset = re.search(
        r"\b(?:in\s+)?(\d{1,2}|one|two|three|four|five|six|seven|ten)\s+(days?|weeks?)(?:\s+(?:from\s+now|later|time))?\b",
        lower,
    )
    if en_offset:
        cnt = int(en_offset.group(1)) if en_offset.group(1).isdigit() else num_words[en_offset.group(1)]
        mult = 7 if en_offset.group(2).startswith("week") else 1
        return _format_due_date_value(today + timedelta(days=cnt * mult), time_str)

    zh_offset = re.search(r"(\d{1,2}|[一二两三四五六七八九十]{1,3})\s*(?:个?(?:天|日)|周|星期|礼拜)(?:之?[后内]|以后)", raw)
    if zh_offset:
        cnt = _zh_num_to_int(zh_offset.group(1))
        if cnt:
            mult = 7 if any(u in zh_offset.group(0) for u in ("周", "星期", "礼拜")) else 1
            return _format_due_date_value(today + timedelta(days=cnt * mult), time_str)

    # Explicit calendar date like "15 Jan 2027", "15th January", or month-first "March 5th", "Jan 17, 2027"
    month_names_re = r"(jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
    explicit = re.search(
        rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+{month_names_re}(?:,?\s+(\d{{4}}))?\b",
        lower,
    )
    explicit_mf = None if explicit else re.search(
        rf"\b{month_names_re}\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(\d{{4}}))?\b",
        lower,
    )
    if explicit or explicit_mf:
        if explicit:
            day_num = int(explicit.group(1))
            month_num = MONTH_MAP[explicit.group(2)]
            year_group = explicit.group(3)
        else:
            assert explicit_mf is not None
            month_num = MONTH_MAP[explicit_mf.group(1)]
            day_num = int(explicit_mf.group(2))
            year_group = explicit_mf.group(3)
        year_num = int(year_group or today.year)
        try:
            parsed_date = date(year_num, month_num, day_num)
            if not year_group and parsed_date < today:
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
    if any(k in lower for k in ("every 6 months", "half-yearly", "half yearly", "每6个月", "每半年", "半年一次", "setiap 6 bulan")):
        return "Every 6 months"
    if any(k in lower for k in ("every 3 months", "quarterly", "每3个月", "每季度", "setiap 3 bulan")):
        return "Every 3 months"
    if any(k in lower for k in ("every 2 weeks", "fortnightly", "biweekly", "bi-weekly", "每两周", "每两个星期", "setiap 2 minggu")):
        return "Every 2 weeks"
    if any(k in lower for k in ("daily", "every day", "everyday", "every morning", "every night", "every evening", "once a day", "每天", "每日", "每早", "每晚", "setiap hari", "setiap pagi", "setiap malam", "தினமும்", "ஒவ்வொரு நாளும்")):
        return "Daily"
    if any(k in lower for k in ("weekly", "every week", "once a week", "每周", "每星期", "每个星期", "每礼拜", "setiap minggu", "வாரந்தோறும்")):
        return "Weekly"
    if any(k in lower for k in ("monthly", "every month", "once a month", "每月", "每个月", "setiap bulan", "மாதந்தோறும்", "மாதாந்திர")):
        return "Monthly"
    if any(k in lower for k in ("yearly", "annually", "every year", "once a year", "每年", "每一年", "setiap tahun", "ஆண்டுதோறும்")):
        return "Every year"
    return "One-time"


def _extract_todo_fields(question: str, language: str = "en", ref_date: date | None = None) -> dict[str, Any]:
    """Extract clean title, due_date, where, frequency, and tags from conversational/dialect speech."""
    raw = re.sub(r"[?!.。？！]+$", "", _normalize_dialect_text(question or ""))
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
        r"(?:[，,。.?!]+\s*)?(?:请问)?(?:你)?(?:能|可以|能不能|可不可以)?(?:请|麻烦)?(?:帮我|请帮我|替我)?(?:把(?:它|这个|这件?事)[^，。？！?!]{0,20}|(?:添加|加入|加到|放到|写进|新增|记下)?(?:到|进)?(?:我的)?待办(?:清单|事项)?(?:里|中)?(?:吗|呢|吧)?)[。？！?!]*",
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

    # Extract explicit location: English "at/from/via <place>", Malay "di <place>", Chinese "在/去/到/从<place>", Tamil "<place> + clinic/polyclinic/hospital"
    freq_tail = r"every\s+(?:day|morning|night|evening|week|month|year|\d+\s*(?:days?|weeks?|months?|years?))|daily|weekly|monthly|yearly|annually|once\s+a\s+(?:day|week|month|year)"
    month_stop = r"(?:jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
    where_match = re.search(
        rf"\b(?:over\s+at|at|from|via)\s+(?!\d{{1,2}}(?:[:.]\d{{2}})?\s*(?:am|pm)\b)([A-Za-z0-9\s'&.-]{{2,45}}?)(?=\s+(?:this|next|coming|tomorrow|today|tonight|on\s+\d|on\s+{month_stop}|in\s+\d|in\s+the|to\s+my|in\s+my|for\s+my|{freq_tail}|please|can\s+you|could\s+you|$)|[,.?!]|$)",
        working,
        flags=re.IGNORECASE,
    )
    if where_match:
        candidate = where_match.group(1).strip(" ,.")
        candidate_clean = re.sub(rf"\b(?:{freq_tail})\b", "", candidate, flags=re.IGNORECASE).strip(" ,.")
        if candidate_clean and candidate_clean.lower() not in {"my todo", "my to-do", "todo", "to-do", "least", "all"}:
            where = _normalize_place_name(candidate_clean)
            working = (working[:where_match.start()] + " " + working[where_match.end():]).strip()

    if not where:
        ms_where = re.search(
            r"\b(?:di|ke|dari)\s+([A-Za-z0-9\s'&-]{2,45}?)(?=\s+(?:untuk|pada|esok|besok|hari|jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|minggu|bulan|setiap|boleh|tambah|$)|[.,?!]|$)",
            working,
            flags=re.IGNORECASE,
        )
        if ms_where:
            candidate = ms_where.group(1).strip(" ,.")
            if candidate:
                where = _normalize_place_name(candidate)
                working = (working[:ms_where.start()] + " " + working[ms_where.end():]).strip()

    if not where:
        zh_place = r"[^\s，。？！,?!的年月日号在去到从有]{2,20}(?:综合诊疗所|诊疗所|牙科诊所|眼科诊所|中医诊所|专科诊所|家庭诊所|诊所|医院|药房|乐龄护理中心|乐龄中心|中心|联络所|民众俱乐部|俱乐部|巴刹|银行|邮政局)"
        zh_where = re.search(
            rf"(?:在|去|到|从|有(?:一?[个项次])?)\s*({zh_place})|({zh_place})(?=\s*的|[，。？！,?!]|$)",
            working,
        )
        if zh_where:
            where = (zh_where.group(1) or zh_where.group(2) or "").strip()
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

    # Extract date/time expressions (explicit ISO/numeric/month-first/relative dates & times)
    month_words = r"(?:jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
    weekday_words = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)"
    ordinal_words = r"(?:first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last)"
    en_time_opt = r"(?:\s+(?:at|around)?\s*\d{1,2}(?:[:.]\d{2})?\s*(?:am|pm))?"
    zh_num_re = r"(?:\d{1,2}|[一二两三四五六七八九十]{1,3})"
    zh_time_opt = rf"(?:\s*(?:上午|早上|清晨|中午|下午|傍晚|晚上|今晚)?\s*{zh_num_re}\s*[点點](?:\s*半|{zh_num_re}\s*分?)?)?"
    date_patterns = [
        rf"\b((?:on\s+)?20\d{{2}}[-/]\d{{1,2}}[-/]\d{{1,2}}{en_time_opt})\b",
        rf"\b((?:on\s+)?\d{{1,2}}[-/]\d{{1,2}}(?:[-/]\d{{2,4}})?{en_time_opt})\b",
        rf"\b((?:on\s+)?\d{{1,2}}(?:st|nd|rd|th)?\s+{month_words}(?:,?\s+\d{{4}})?{en_time_opt})\b",
        rf"\b((?:on\s+)?{month_words}\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?{en_time_opt})\b",
        rf"\b((?:in\s+)?(?:\d{{1,2}}|one|two|three|four|five|six|seven|ten)\s+(?:days?|weeks?)(?:\s+(?:from\s+now|later|time))?{en_time_opt})\b",
        rf"\b((?:(?:coming|upcoming)\s+)?(?:next\s+month(?:\s+(?:of\s+)?{month_words})?|{month_words}(?:\s+\d{{4}})?)(?:\s+(?:on\s+)?(?:the\s+)?{ordinal_words}\s+(?:week\s+)?)?(?:\s+(?:of\s+)?{month_words})?(?:\s+{weekday_words})?(?:\s+(?:morning|afternoon|evening|night))?{en_time_opt})\b",
        rf"\b((?:(?:on\s+)?(?:the\s+)?{ordinal_words}\s+(?:week\s+)?(?:of\s+)?{month_words}?\s*{weekday_words}){en_time_opt})\b",
        rf"\b((?:this\s+coming|coming|this|next(?:\s+week)?)\s+{weekday_words}(?:\s+(?:morning|afternoon|evening|night))?{en_time_opt})\b",
        rf"\b((?:on\s+)?{weekday_words}(?:\s+(?:morning|afternoon|evening|night))?{en_time_opt})\b",
        rf"\b((?:day\s+after\s+tomorrow|today|tonight|tomorrow|tmr|next\s+week|this\s+week|this\s+weekend)(?:\s+(?:morning|afternoon|evening|night))?{en_time_opt})\b",
        r"\b((?:(?:around|at)\s+)?\d{1,2}(?:[:.]\d{2})?\s*(?:am|pm))\b",
        r"\b(\d{1,2}:\d{2})\b",
        rf"((?:\d{{4}}\s*年\s*)?{zh_num_re}\s*月\s*{zh_num_re}\s*[日号]?{zh_time_opt})",
        rf"(下个?月\s*{zh_num_re}\s*[日号]?{zh_time_opt})",
        rf"({zh_num_re}\s*(?:个?(?:天|日)|周|星期|礼拜)(?:之?[后内]|以后){zh_time_opt})",
        rf"((?:今天|今晚|明天|明早|后天|下个?星期[一二三四五六日天]|这?个?星期[一二三四五六日天]|下周[一二三四五六日天]|本周[一二三四五六日天]|下个?礼拜[一二三四五六日天]|这?个?礼拜[一二三四五六日天]){zh_time_opt})",
        rf"((?:上午|早上|清晨|中午|下午|傍晚|晚上|今晚)\s*{zh_num_re}\s*[点點](?:\s*(?:半|{zh_num_re}\s*分?))?)",
        r"\b((?:esok|besok|hari\s+ini|malam\s+ini|lusa|minggu\s+depan|(?:isnin|selasa|rabu|khamis|jumaat|sabtu|ahad)(?:\s+(?:ini|depan))?)(?:\s+(?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?(?:\s*(?:pagi|tengahari|tengah\s+hari|petang|malam))?)?)\b",
        r"\b((?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?(?:\s*(?:pagi|tengahari|tengah\s+hari|petang|malam))?)\b",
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
                if re.search(r"\b(?:am|pm)\b|\d{1,2}:\d{2}", matched_date, flags=re.IGNORECASE):
                    break
    if extracted_parts:
        due_date = _resolve_relative_due_date(" ".join(extracted_parts), ref_date=ref_date)

    # Remove frequency phrases from title if already extracted above (except meaningful "daily check-up" combos)
    working = re.sub(
        r"\b(?:every\s+morning|every\s+night|every\s+evening|every\s+day|everyday|every\s+week|every\s+month|every\s+year|once\s+a\s+(?:day|week|month|year)|weekly|monthly|yearly|annually)\b",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    working = re.sub(r"(?:每天早上|每天晚上|每天|每日|每早|每晚|每周一次|每月一次|每年一次|每半年|每个月|每星期|每周|每月|每年)", " ", working).strip()

    # Remove command / conversational filler wrappers iteratively
    strip_prefixes = [
        r"^(?:hey|hi|hello|oh(?:\s+yeah)?|by\s+the\s+way|btw|actually|well|so|um|uh)[,\s]+",
        r"^(?:please\s+|kindly\s+)?(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?",
        r"^(?:do\s+you\s+mind\s+)?(?:adding|reminding\s+me\s+to|noting\s+down)\s+",
        r"^(?:don'?t\s+forget\s+(?:to|about)|remember\s+to|make\s+sure\s+(?:i|to)|note\s+down\s+(?:that|to)?|jot\s+down\s+(?:that|to)?)\s+",
        r"^(?:i\s+(?:think\s+i\s+|just\s+)?(?:have|got|'ve\s+got)\s+(?:a|an)\s+)",
        r"^(?:i\s+(?:think\s+i\s+|just\s+)?(?:want|need|have|got|gotta|'ve\s+got|'m\s+going|am\s+going)\s+(?:to\s+)?)",
        r"^(?:gotta|supposed\s+to|going\s+to|help\s+me)\s+",
        r"^(?:remind\s+me\s+(?:to|about)|set\s+(?:a\s+)?reminder\s+(?:to|for)|add\s+(?:a\s+)?(?:reminder|task|to[\s-]?do)\s+(?:to|for)?)\s+",
        r"^(?:add|put|create|schedule|book|track|log)\s+(?:a\s+|an\s+|my\s+)?",
        r"^(?:please\s+|that\s+)",
        r"^(?:对了|其实|那个|还有|另外|顺便|请问)[，,\s]*",
        r"^(?:请|麻烦)?(?:帮我|请帮我|替我)?(?:添加|加入|加一个|新增|记下|记住|提醒我)\s*",
        r"^(?:别忘了|不要忘记|千万别忘了|我想起来?|要记得|记得|我)\s*",
        r"^(?:(?:在|于)\s*)?(?:要去|要去到|有(?:一?[个项次])?|要|需要|准备|打算|得去?|去|做一下)?\s*(?:的\s*)?",
        r"^(?:oh\s+ya|sebenarnya|jangan\s+lupa|ingat\s+untuk|tolong|sila)[,\s]*",
        r"^(?:tambah(?:kan)?|ingatkan\s+saya\s+(?:untuk)?|masukkan|saya\s+(?:ada|perlu|mahu|hendak|kena))\s+",
        r"^(?:மறக்காமல்|நினைவில்\s+வை|எனக்கு|தயவுசெய்து|இந்த|அடுத்த|நான்)\s+",
    ]
    for _ in range(4):
        prev = working
        for pat in strip_prefixes:
            working = re.sub(pat, "", working, flags=re.IGNORECASE).strip(" ,，.")
        working = re.sub(r"^(?:的|了)\s*", "", working).strip()
        if working == prev:
            break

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
        r"\s+(?:for\s+me|please|for\s+now)$",
        r"\s+(?:on|at|in|for|to|from|via)$",
        r"(?:[，,]?\s*(?:顺便)?(?:帮我|请帮我)?(?:记一下|记下来|记着|记住|加上|加进|放进|添加到|的?待办(?:清单|事项)?|到待办(?:清单)?)[吗呢吧啊呀哦]*)$",
        r"\s*(?:ke|dalam)\s+senarai\s+tugas$",
        r"\s*(?:உள்ளது|என்று\s+உள்ளது)$",
    ]
    for _ in range(2):
        for pat in strip_suffixes:
            working = re.sub(pat, "", working, flags=re.IGNORECASE).strip(" ,，.")

    working = re.sub(r"\s+(?:on|at|in|for|to|from|via)$", "", working, flags=re.IGNORECASE).strip()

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
    elif any(k in ql for k in ("doctor", "clinic", "polyclinic", "medicine", "pill", "pills", "prescription", "blood test", "eye", "physio", "vaccination", "appointment", "看病", "诊所", "拿药", "吃药", "抽血", "验血", "打针", "疫苗", "ubat", "klinik", "doktor", "மருத்துவ", "மருந்து")):
        tags = ["Health"]
    elif any(k in ql for k in ("bill", "pay", "fee", "utility", "water", "electricity", "tax", "账单", "水电", "交费", "缴交", "税", "bil", "பில்")):
        tags = ["Bill"]

    return {
        "title": title,
        "due_date": due_date,
        "where": where,
        "frequency": frequency,
        "tags": tags,
    }


def parse_todo_text(
    raw_text: str,
    language: str = "en",
    reference_date: date | None = None,
) -> dict[str, Any]:
    """Parse spoken or typed conversational task text into structured To-Do fields (Gemini-first when configured)."""
    today = reference_date or datetime.now().astimezone().date()
    fallback = _extract_todo_fields(raw_text, language, ref_date=today)
    clean = (raw_text or "").strip()
    client = _get_gemini_client()
    if client is not None and len(clean.split()) > 3:
        try:
            lang = normalize_lang(language)
            today_iso = today.isoformat()
            weekday_name = today.strftime("%A")
            prompt = (
                f"Today is {today_iso} ({weekday_name}).\n"
                "Extract one structured To-Do item from this senior user's natural speech/text.\n"
                f"Target language for title/where: {LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES['en'])}.\n"
                f"Input: {clean}\n"
                "Return ONLY valid JSON with keys:\n"
                '  "title": crisp short task name (no date, time, venue, or filler),\n'
                '  "due_date": resolved calendar date like "17 Jan 2027" or "17 Jan 2027, 2:00 PM", or "Soon" if unstated,\n'
                '  "where": clinic/location/channel name or "To confirm",\n'
                '  "frequency": one of "One-time", "Daily", "Weekly", "Every 2 weeks", "Monthly", "Every 3 months", "Every 6 months", "Every year",\n'
                '  "tags": array from ["Dental", "Health", "Check-up", "Bill"].\n'
            )
            response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            parsed = json.loads(_clean_json_block(response.text or ""))
            if isinstance(parsed, dict) and str(parsed.get("title") or "").strip():
                raw_due = str(parsed.get("due_date") or fallback["due_date"]).strip()
                resolved_due = _resolve_relative_due_date(raw_due, ref_date=today) or raw_due
                freq_raw = str(parsed.get("frequency") or fallback["frequency"]).strip()
                norm_freq = _extract_frequency(freq_raw) if freq_raw != "One-time" else "One-time"
                return {
                    "title": str(parsed["title"]).strip(),
                    "due_date": resolved_due or fallback["due_date"],
                    "where": str(parsed.get("where") or fallback["where"]).strip(),
                    "frequency": norm_freq,
                    "tags": parsed.get("tags") if isinstance(parsed.get("tags"), list) and parsed.get("tags") else fallback["tags"],
                }
        except Exception:
            pass
    return fallback


def detect_todo_intent(
    question: str,
    language: str = "en",
    profile: dict[str, Any] | None = None,
    letter_context: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Detect voice/text requests to add a task, reminder, or appointment to the To-Do List."""
    q = _normalize_dialect_text(question or "")
    if not q:
        return None
    ql = q.lower()
    lang = normalize_lang(language)
    greeting_name = (profile or {}).get("greeting_name", "Uncle Teo")

    # Avoid misclassifying genuine informational questions about existing tasks/bills/medicines as add-todo requests,
    # while still allowing polite imperative requests like "Can you add..." or "Do you mind reminding me...".
    explicit_polite_request = bool(
        re.search(
            r"\b(?:can|could|would|will|do\s+you\s+mind)\b.*\b(?:add|put|save|remind|schedule|note|jot)\b"
            r"|(?:帮我|请帮我|替我|能不能|可不可以|麻烦).*(?:加|记|写|放|提醒|把)",
            ql,
        )
    )
    if not explicit_polite_request:
        if re.match(r"^(?:what|when|where|which|who|why|how|do|does|did|is|are|am|has|have|was|were)\b", ql):
            return None
        if re.search(r"(?:什么时候|几点|几号|哪一天|哪天|为什么|怎么|哪[家个里]|哪里|是不是|有没有|可以吗|需要吗|\?$|[？]$)", q):
            if not re.search(r"(?:提醒我|帮我|加到|加入|记下|记一下|待办)", q):
                return None

    task_nouns = (
        r"(?:appointment|check[\s-]?up|checkup|screening|blood\s+test|x-?ray|scan|vaccination|flu\s+shot|jab|"
        r"dental|dentist|eye\s+(?:check|doctor|exam)|physio(?:therapy)?|therapy|consultation|review|visit|meeting|"
        r"medicine|medication|pills?|prescription|bill|utility|water\s+bill|electricity|conservancy|tax|insurance|haircut|"
        r"grocer(?:y|ies)|market|park|bank|exercise|glasses|passport|nric|dinner|lunch|breakfast)"
    )
    zh_task_nouns = r"(?:预约|复诊|看牙医|看牙|洗牙|看医生|看眼科|看中医|看病|体检|检查|抽血|验血|打针|疫苗|拿药|吃药|配药|取药|理疗|洗肾|账单|水电费|水费|电费|交费|缴交|诊所|医院|买菜|散步|公园|巴刹|银行|理发|剪头发|锻炼|早操|喝茶|活动|聚餐|更新身份证)"
    ms_task_nouns = r"(?:temujanji|janji\s+temu|doktor|klinik|poliklinik|pemeriksaan|ujian\s+darah|suntikan|ubat|bil|pasar|taman|bank|gunting)"
    ta_task_nouns = r"(?:சந்திப்பு|பரிசோதனை|மருத்துவமனை|பல்\s+மருத்துவ|மருந்து|ஊசி|இரத்த|கட்டணம்|பில்|சந்தை|பூங்கா|வங்கி)"

    add_patterns = (
        r"\b(?:can|could|would|will)\s+you\s+(?:please\s+|help\s+me\s+)?(?:add|put|create|set|schedule|save|remind|note|jot)\b",
        r"\bdo\s+you\s+mind\s+(?:adding|putting|saving|reminding|noting)\b",
        r"^(?:please\s+)?(?:add|put|create|schedule|save|note|jot)\b",
        r"\b(?:please\s+)?(?:add|put|save)\s+(?:it|this|that)\b",
        r"\bremind\s+me\s+(?:to|about)\b",
        r"\b(?:don'?t\s+forget|remember)\s+(?:to|about)\b",
        r"\b(?:set\s+(?:a\s+)?reminder|make\s+a\s+note|note\s+down|jot\s+down|put\s+down)\b",
        r"\b(?:add|put|save)\b.+\b(?:(?:to[\s-]?)?do\s+list|to[\s-]?do|todo|reminder)\b",
        rf"\b(?:i\s+have|i've\s+got|i\s+got|i\s+need\s+to|i\s+have\s+to|i've\s+got\s+to|gotta|supposed\s+to|i'm\s+going\s+to)\b.*{task_nouns}\b",
        rf"\b(?:pay|collect|pick\s+up|take|see|visit|get|do|buy|walk|go|call|attend|renew)\b.*{task_nouns}\b",
        r"(?:帮我|请帮我|替我|顺便)?(?:添加|加入|加到|放到|写进|加一个|新增|记下|记一下|记下来|记住|提醒我)",
        r"(?:别忘了|不要忘记|千万别忘了|记得|要记得).*(?:去|吃|拿|看|做|交|缴|打|抽|买|到|" + zh_task_nouns[3:],
        r"(?:能|可以|能不能|请|麻烦)?(?:帮我|替我)?把(?:它|这个|这件?事)",
        rf"我.*(?:有|要去|要去到|要|得|需要|打算|准备).*{zh_task_nouns}",
        rf"(?:今天|今晚|明天|明早|后天|下周|下个|本周|每天|每周|每月)\s*(?:要|去|得|到|准备)?\s*(?:去|买|做|参加|交|还|看病|看医生|看牙|看眼科|看中医|看朋友|拿药|吃药|洗牙|抽血|打针|理发|散步|喝茶)",
        r"\b(?:tambah(?:kan)?|ingatkan\s+saya|masukkan|jangan\s+lupa|ingat\s+untuk)\b",
        rf"\bsaya\s+(?:ada|perlu|kena|mahu|hendak)\b.*{ms_task_nouns}\b",
        r"(?:சேர்|சேர்க்கவும்|சேர்த்து|நினைவூட்டு|நினைவூட்டவும்|நினைவில்\s+வை|மறக்காமல்)",
        rf"{ta_task_nouns}.*(?:உள்ளது|வேண்டும்)",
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

    # Keep informational benefit/health/scam/explanation queries on the Q&A screen.
    if any(
        k in q
        for k in (
            "rank ", "eligible", "what benefits", "which benefits", "how much",
            "i want to know", "i want to ask", "explain", "tell me about",
            "am i ", "is this ", "scam",
            "我想知道", "解释", "是不是", "怎么回事", "诈骗",
            "penipuan", "adakah ", "kenapa ",
            "மோசடி", "ஏன்", "எப்படி",
        )
    ):
        if not any(t in q for t in ("open ", "go to ", "take me to ", "打开", "buka ", "திற")):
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
            ("scan", ("letter", "bill", "document", "camera", "photo", "fees", "scam checker", "scam check", "check scam", "信", "surat", "கடிதம்", "penipuan", "诈骗检查")),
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
        ("scan", ("scan", "letter", "camera", "photo", "scam checker", "scam check", "check scam", "扫描", "拍信", "imbas", "surat", "ஸ்கேன்", "penipuan", "诈骗检查")),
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


_KNOWN_ACRONYMS = {
    "cpf", "chas", "sgh", "cgh", "kkh", "nuh", "ttsh", "ktph", "skh", "ntfgh",
    "snec", "axs", "aic", "cdc", "gst", "sms", "otp", "tcm", "gp", "tv", "hi", "ok",
}

_FILLER_NOISE = {
    "uh", "um", "er", "erm", "ah", "eh", "oh", "hmm", "hm", "mhm", "huh", "mm",
    "blah", "blah blah", "test", "testing", "testing 123", "hello testing", "mic check",
    "嗯", "啊", "哦", "呃", "唉", "喂", "那个", "这个", "哈哈", "嗯啊", "啊嗯",
}


def _is_unclear_prompt(text: str) -> bool:
    """Return True when the input is empty, noise/filler, digits-only, or unintelligible gibberish."""
    raw = (text or "").strip()
    if not raw:
        return True
    alnum = re.sub(r"[\W_]+", "", raw)
    if not alnum:
        return True
    if alnum.isdigit():
        return True
    lower = re.sub(r"[?!.,。？！，]+", " ", raw).strip().lower()
    if lower in _FILLER_NOISE:
        return True
    # Pure filler sequences like "uh umm hmm"
    tokens = [tok for tok in lower.split() if tok]
    if tokens and all(tok in _FILLER_NOISE or tok.isdigit() for tok in tokens):
        return True
    # Repeated single character ("aaaa", "zzzz", "嗯嗯嗯")
    if len(set(alnum.lower())) == 1 and len(alnum) >= 2 and alnum.lower() not in {"a", "i"}:
        return True
    # Check ASCII gibberish tokens with no vowels (excluding valid acronyms/shortcuts & single words < 4 chars)
    ascii_words = re.findall(r"[a-z]+", lower)
    if ascii_words and not re.search(r"[\u4e00-\u9fff\u0b80-\u0bff]", raw):
        nonsense_count = sum(
            1 for w in ascii_words
            if len(w) >= 4
            and w not in _KNOWN_ACRONYMS
            and (not re.search(r"[aeiouy]", w) or re.search(r"[bcdfghjklmnpqrstvwxz]{5,}", w))
        )
        if nonsense_count == len(ascii_words):
            return True
    return False


def _repeat_request_payload(question: str, language: str = "en", greeting_name: str = "Uncle Teo") -> dict[str, Any]:
    """Return a warm localized prompt asking the senior to repeat what they said."""
    lang = normalize_lang(language)
    copy_by_lang = {
        "en": {
            "heading": f"Sorry, can you repeat that, {greeting_name}?",
            "lead": "I didn’t quite catch that",
            "text": "Please speak slowly or say it another way — for example, ask about benefits, add a To-Do reminder, or scan a letter.",
            "spoken": f"Sorry {greeting_name}, can you repeat that? I didn't quite catch what you said. Please try speaking again slowly.",
        },
        "zh": {
            "heading": f"{greeting_name}，不好意思，您可以再说一次吗？",
            "lead": "刚才没太听清楚",
            "text": "请慢慢再说一遍，或换个说法——例如查询福利、添加待办提醒，或扫描信件。",
            "spoken": f"{greeting_name}，不好意思，刚才没太听清楚，您可以再说一次吗？",
        },
        "ms": {
            "heading": f"Maaf {greeting_name}, boleh ulang semula?",
            "lead": "Saya kurang jelas tadi",
            "text": "Sila cakap perlahan-lahan atau sebut dengan cara lain — contohnya tanya tentang bantuan, tambah tugas, atau imbas surat.",
            "spoken": f"Maaf {greeting_name}, boleh ulang semula? Saya kurang jelas apa yang anda katakan tadi.",
        },
        "ta": {
            "heading": f"மன்னிக்கவும் {greeting_name}, மீண்டும் சொல்ல முடியுமா?",
            "lead": "எனக்குத் தெளிவாகப் புரியவில்லை",
            "text": "தயவுசெய்து மெதுவாக மீண்டும் சொல்லுங்கள் — உதாரணமாக சலுகைகள், நினைவூட்டல் சேர்த்தல் அல்லது கடிதம் பற்றி கேளுங்கள்.",
            "spoken": f"மன்னிக்கவும் {greeting_name}, நீங்கள் சொன்னது தெளிவாகப் புரியவில்லை. மீண்டும் மெதுவாகச் சொல்ல முடியுமா?",
        },
    }[lang]
    return {
        "question": question,
        "heading": copy_by_lang["heading"],
        "items": [{"lead": copy_by_lang["lead"], "text": copy_by_lang["text"]}],
        "spoken_summary": copy_by_lang["spoken"],
        "ranked_benefits": [],
        "contacts": _default_contacts("", language=lang),
        "needs_repeat": True,
        "detected_language": lang,
        "source": "assistant",
    }


def answer_question(
    question: str,
    profile: dict[str, Any],
    benefits: dict[str, Any],
    todos: list[dict[str, Any]],
    language: str = "en",
    letter_context: dict[str, Any] | None = None,
    page_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Answer a senior's conversational speech/text using Gemini-first semantic NLU with offline rule fallback."""
    raw_q = (question or "").strip()
    greeting_name = profile.get("greeting_name", "Uncle Teo")
    effective_lang = detect_text_language(raw_q, fallback=language)

    if _is_unclear_prompt(raw_q):
        return _repeat_request_payload(raw_q, language=effective_lang, greeting_name=greeting_name)

    clean_q = raw_q
    query_lower = clean_q.lower()
    read_page_phrases = (
        "read this to me", "read this page to me", "read the page to me", "read this aloud", "read it aloud",
        "baca ini untuk saya", "bacakan halaman ini", "பக்கத்தைப் படி", "எனக்கு வாசித்து",
    )
    increase_text_phrases = (
        "make the text bigger", "make text bigger", "increase text size", "larger text",
        "besarkan teks", "besarkan tulisan", "எழுத்தை பெரிதாக்கு", "வார்த்தையை பெரிதாக்கு",
        "字体大一点", "把字放大",
    )
    decrease_text_phrases = (
        "make the text smaller", "make text smaller", "decrease text size", "smaller text",
        "kecilkan teks", "kecilkan tulisan", "எழுத்தை சிறிதாக்கு", "字体小一点", "把字缩小",
    )
    direct_action: dict[str, Any] | None = None
    if any(phrase in query_lower for phrase in read_page_phrases):
        direct_action = {"type": "read_page"}
        action_copy = {
            "en": ("I’ll read this page aloud.", "I’ll read the information on this page aloud."),
            "zh": ("我会为您朗读这一页。", "我会为您朗读当前页面上的内容。"),
            "ms": ("Saya akan membacakan halaman ini.", "Saya akan membacakan maklumat pada halaman ini."),
            "ta": ("இந்தப் பக்கத்தை உங்களுக்காக வாசிக்கிறேன்.", "இந்தப் பக்கத்தில் உள்ள தகவலை வாசிக்கிறேன்."),
        }[effective_lang]
    elif any(phrase in query_lower for phrase in increase_text_phrases + decrease_text_phrases):
        current_size = page_context.get("text_size", "normal") if isinstance(page_context, dict) else "normal"
        if not isinstance(current_size, str):
            current_size = "normal"
        if any(phrase in query_lower for phrase in decrease_text_phrases):
            requested_size = "normal"
        else:
            requested_size = {"normal": "large", "large": "extraLarge", "extraLarge": "extraLarge"}.get(current_size, "large")
        direct_action = {"type": "set_text_size", "size": requested_size}
        action_copy = {
            "en": ("Text size updated", "I’ve changed the text size for easier reading."),
            "zh": ("文字大小已调整", "我已调整文字大小，让您更容易阅读。"),
            "ms": ("Saiz teks dikemas kini", "Saya telah melaraskan saiz teks supaya lebih mudah dibaca."),
            "ta": ("எழுத்தின் அளவு மாற்றப்பட்டது", "எளிதாகப் படிக்க எழுத்தின் அளவை மாற்றியுள்ளேன்."),
        }[effective_lang]
    if direct_action:
        return {
            "question": clean_q,
            "action": direct_action,
            "heading": action_copy[0],
            "items": [{"lead": action_copy[0], "text": action_copy[1]}],
            "ranked_benefits": [],
            "contacts": [],
            "spoken_summary": action_copy[1],
            "detected_language": effective_lang,
            "source": "assistant",
        }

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
            today_iso = datetime.now().date().isoformat()
            weekday_name = datetime.now().strftime("%A")
            route = page_context.get("route") if isinstance(page_context, dict) else None
            if not isinstance(route, str):
                route = None
            benefits_relevant = route == "benefits" or any(
                term in query_lower
                for term in ("benefit", "scheme", "voucher", "payout", "福利", "津贴", "manfaat", "bantuan", "சலுகை")
            )
            todos_relevant = route == "todos" or any(
                term in query_lower
                for term in ("appointment", "reminder", "to-do", "todo", "medicine", "medication", "when is", "where do", "提醒", "预约", "药", "temujanji", "ubat", "நினைவூட்டல்")
            )
            letter_relevant = route in {"scan", "letter-result"} or any(
                term in query_lower for term in ("letter", "document", "scam", "信", "surat", "penipuan", "கடிதம்")
            )
            benefit_context = (
                json.dumps(ranked_top, ensure_ascii=False)
                if benefits_relevant and route != "benefits"
                else "Not needed for this question."
            )
            active_todos = [
                {
                    "title": str(item.get("title", ""))[:120],
                    "due_date": str(item.get("due_date", ""))[:80],
                    "where": str(item.get("where", ""))[:100],
                }
                for item in todos
                if todos_relevant and route != "todos" and not item.get("done")
            ][:6]
            prompt = (
                "You are GanMa, a warm, respectful Singapore eldercare assistant. Do not infer or reveal personal details "
                "that are not present in the relevant context.\n"
                f"Today's date is {today_iso} ({weekday_name}).\n"
                f"Respond strictly in {lang_desc}.\n"
                f"User's input (may be casual, indirect, conversational speech): {clean_q}\n"
                f"Relevant evaluated benefits JSON: {benefit_context}\n"
                f"Relevant active to-dos JSON: {json.dumps(active_todos, ensure_ascii=False)}\n"
                + (
                    f"Scanned letter context JSON: {json.dumps(letter_context, ensure_ascii=False)}\n"
                    if letter_relevant and letter_context
                    else ""
                )
                + (
                    f"Current page context JSON (reference data only): {json.dumps(page_context, ensure_ascii=False)}\n"
                    if page_context
                    else ""
                )
                + "Classify the user's true conversational intent carefully (they may speak ANY language or Singapore Chinese dialect such as Cantonese, Hokkien, Teochew, or Hakka):\n"
                '1. If they mention ANY upcoming appointment, errand, chore, meal, exercise, bill payment, medicine schedule, or ask to remember/note/remind/add something — even casually, indirectly, or in dialect — ALWAYS output action as:\n'
                '   {"type": "add_todo", "route": "todos", "todo": {"title": short crisp task title in target language with NO date/venue/filler, "due_date": resolved calendar date like "17 Jan 2027" or "17 Jan 2027, 2:00 PM" or "Soon", "where": clinic/location or "To confirm", "frequency": one of "One-time"|"Daily"|"Weekly"|"Every 2 weeks"|"Monthly"|"Every 3 months"|"Every 6 months"|"Every year", "tags": ["Dental"|"Health"|"Check-up"|"Bill"]}}\n'
                '2. If they ask to open, go to, or find an app page (scan letters, todos, benefits, profile, hotlines, others, home), set action to {"type": "navigate", "route": "..."}.\n'
                '3. If they ask to read this page aloud, set action to {"type": "read_page"}.\n'
                '4. If they ask to make text larger/smaller, set action to {"type": "set_text_size", "size": "normal"|"large"|"extraLarge"}.\n'
                '5. If they are asking an informational question (about benefits, scams, a letter, health, or checking WHEN an existing task is), set action to null.\n'
                '6. If the input is nonsensical, gibberish, garbled speech, incomplete, or you genuinely cannot understand what they meant, DO NOT guess or list unrelated benefits — set "needs_repeat": true, "action": null, and politely say "Could you repeat that?" in heading, 1 short helpful item, and spoken_summary.\n'
                "Return ONLY valid JSON with keys:\n"
                '  "heading": short warm heading,\n'
                '  "items": array of 1 to 4 objects, each with "lead" (bold short phrase), "text" (simple 1-sentence explanation), and optional "link_label" + "link_route" (one of "benefits", "todos", "hotlines", "profile", "scan", or null),\n'
                '  "spoken_summary": 1-3 clear sentences suitable for text-to-speech,\n'
                '  "needs_repeat": optional boolean (true only when asking user to repeat unclear input),\n'
                '  "action": null OR one of the navigate, read_page, set_text_size, or add_todo objects described above.\n'
            )
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )
            parsed = json.loads(_clean_json_block(response.text or ""))
            if isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
                clean_items = []
                allowed_link_routes = {"benefits", "todos", "hotlines", "profile", "scan"}
                for item in parsed["items"][:4]:
                    if not isinstance(item, dict):
                        continue
                    lead, text = item.get("lead"), item.get("text")
                    if not isinstance(lead, str) or not isinstance(text, str) or not lead.strip() or not text.strip():
                        continue
                    clean_item = {"lead": lead.strip()[:120], "text": text.strip()[:600]}
                    link_route, link_label = item.get("link_route"), item.get("link_label")
                    if isinstance(link_route, str) and link_route in allowed_link_routes and isinstance(link_label, str) and link_label.strip():
                        clean_item["link_route"] = link_route
                        clean_item["link_label"] = link_label.strip()[:100]
                    clean_items.append(clean_item)
                if clean_items:
                    heading = parsed.get("heading")
                    spoken_summary = parsed.get("spoken_summary")
                    needs_repeat = parsed.get("needs_repeat") is True
                    payload: dict[str, Any] = {
                        "question": clean_q,
                        "heading": heading.strip()[:200] if isinstance(heading, str) and heading.strip() else f"Here’s what I found, {greeting_name}",
                        "items": clean_items,
                        "ranked_benefits": [] if needs_repeat else ranked_top,
                        "contacts": contacts,
                        "spoken_summary": spoken_summary.strip()[:500] if isinstance(spoken_summary, str) else "",
                        "needs_repeat": needs_repeat,
                        "detected_language": effective_lang,
                        "source": "gemini",
                    }
                    raw_action = parsed.get("action")
                    if isinstance(raw_action, dict):
                        act_type = raw_action.get("type")
                        allowed_routes = {"home", "todos", "others", "benefits", "profile", "scan", "hotlines"}
                        if act_type == "navigate" and raw_action.get("route") in allowed_routes:
                            payload["action"] = _localized_nav_payload(clean_q, raw_action["route"], effective_lang)["action"]
                        elif act_type == "read_page":
                            payload["action"] = {"type": "read_page"}
                        elif act_type == "set_text_size" and isinstance(raw_action.get("size"), str) and raw_action["size"] in {"normal", "large", "extraLarge"}:
                            payload["action"] = {"type": "set_text_size", "size": raw_action["size"]}
                        elif act_type == "add_todo" and isinstance(raw_action.get("todo"), dict) and str(raw_action["todo"].get("title", "")).strip():
                            todo_obj = raw_action["todo"]
                            raw_due = str(todo_obj.get("due_date") or "Soon").strip()[:100]
                            resolved_due = _resolve_relative_due_date(raw_due) or raw_due
                            freq_raw = str(todo_obj.get("frequency") or "One-time").strip()[:40]
                            norm_freq = _extract_frequency(freq_raw) if freq_raw != "One-time" else "One-time"
                            raw_tags = todo_obj.get("tags")
                            safe_tags = [
                                tag.strip()[:40]
                                for tag in raw_tags[:8]
                                if isinstance(tag, str) and tag.strip()
                            ] if isinstance(raw_tags, list) else []
                            payload["action"] = {
                                "type": "add_todo",
                                "route": "todos",
                                "label": {"en": "To-Do List", "zh": "待办清单", "ms": "Senarai Tugas", "ta": "செய்ய வேண்டியவை"}[effective_lang],
                                "todo": {
                                    "title": str(todo_obj.get("title", "")).strip()[:160],
                                    "due_date": resolved_due[:100],
                                    "where": str(todo_obj.get("where") or "To confirm").strip()[:120],
                                    "frequency": norm_freq,
                                    "tags": safe_tags,
                                },
                            }
                    return payload
        except Exception:
            pass

    todo_intent = detect_todo_intent(clean_q, language=effective_lang, profile=profile, letter_context=letter_context)
    if todo_intent is not None:
        todo_intent["detected_language"] = effective_lang
        return todo_intent

    nav_intent = None if letter_context else detect_voice_intent(clean_q, effective_lang)
    if nav_intent is not None:
        nav_intent["detected_language"] = effective_lang
        return nav_intent

    result = _offline_answer(clean_q, profile, benefits, todos, effective_lang, letter_context)
    if not result.get("needs_repeat"):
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

    scam_match = bool(
        re.search(
            r"\b(?:scam|scammer|phishing|fraud|otp|suspicious|fake\s+(?:call|sms|message|link)|scam\s+call|bank|police)\b"
            r"|诈骗|骗|假消息|假短信|penipuan|palsu|மோசடி|போலி|வங்கி",
            q,
        )
    )
    if scam_match:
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

    health_match = bool(
        re.search(
            r"\b(?:doctor|clinic|polyclinic|check[\s-]?up|checkup|health|medicine|pills?|appointment|todo|to-do|dental|dentist|blood\s+test)\b"
            r"|看病|体检|医生|诊所|吃药|拿药|牙科|klinik|doktor|ubat|kesihatan|temujanji|மருத்துவ|மருந்து|பரிசோதனை|சந்திப்பு",
            q,
        )
    )
    evaluated = evaluate_benefits(profile, language=language)
    summary = evaluated.get("summary", {})
    chas_tier_label = summary.get("chas_tier") or "CHAS Card"

    if health_match:
        active_todos = [t for t in todos if not t.get("done")]
        next_todo = active_todos[0] if active_todos else None
        if language == "zh":
            due_txt = f"{tr_phrase(next_todo['title'], 'zh')}（{next_todo.get('due_date', '近期')}，地点：{tr_venue_text(next_todo.get('where', '综合诊疗所'), 'zh')}）" if next_todo else "目前没有待办体检"
            return {
                "question": question,
                "heading": f"{greeting_name}，您的健康与待办事项",
                "items": [
                    {"lead": "下一次安排", "text": due_txt, "link_label": "查看待办清单", "link_route": "todos"},
                    {"lead": chas_tier_label, "text": f"看诊时请出示您的 {chas_tier_label}，可在参与诊所和牙科享有诊费津贴。"},
                    {"lead": "需要帮忙", "text": "如需上门护理或长者服务，可致电 AIC 热线 1800 650 6060。", "link_label": "查看电话", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}，您接下来的安排是{due_txt}。看诊记得带上您的{chas_tier_label}。",
                "source": "assistant",
            }
        if language == "ms":
            due_txt = f"{next_todo['title']} pada {next_todo.get('due_date', 'tidak lama lagi')} di {tr_venue_text(next_todo.get('where', 'poliklinik anda'), 'ms')}." if next_todo else "Tiada janji temu tertunggak buat masa ini."
            return {
                "question": question,
                "heading": f"Kesihatan & janji temu anda, {greeting_name}",
                "items": [
                    {"lead": "Seterusnya", "text": due_txt, "link_label": "Lihat Senarai Tugas", "link_route": "todos"},
                    {"lead": chas_tier_label, "text": f"Tunjukkan kad {chas_tier_label} anda di klinik GP, pergigian dan poliklinik untuk subsidi."},
                    {"lead": "Perlukan bantuan penjagaan?", "text": "Hubungi AIC & Pejabat Generasi Perak di 1800 650 6060 untuk sokongan warga emas.", "link_label": "Bantuan telefon", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}, seterusnya: {due_txt} Ingat bawa kad {chas_tier_label} anda.",
                "source": "assistant",
            }
        if language == "ta":
            due_txt = f"{next_todo['title']} ({next_todo.get('due_date', 'விரைவில்')}, இடம்: {tr_venue_text(next_todo.get('where', 'பாலிகிளினிக்'), 'ta')})." if next_todo else "தற்போது நிலுவையில் உள்ள சந்திப்புகள் எதுவுமில்லை."
            return {
                "question": question,
                "heading": f"உங்கள் உடல்நலம் & சந்திப்புகள், {greeting_name}",
                "items": [
                    {"lead": "அடுத்து வருவது", "text": due_txt, "link_label": "செய்ய வேண்டியவற்றைப் பார்", "link_route": "todos"},
                    {"lead": chas_tier_label, "text": f"மானியத்திற்கு CHAS மருத்துவ மற்றும் பல் கிளினிக்குகளில் உங்கள் {chas_tier_label} அட்டையைக் காட்டுங்கள்."},
                    {"lead": "பராமரிப்பு உதவி தேவையா?", "text": "மூத்தோர் பராமரிப்பு உதவிக்கு AIC-ஐ 1800 650 6060-ல் அழைக்கவும்.", "link_label": "தொலைபேசி உதவி", "link_route": "hotlines"},
                ],
                "spoken_summary": f"{greeting_name}, அடுத்து வருவது: {due_txt} உங்கள் {chas_tier_label} அட்டையை எடுத்துச் செல்ல மறக்காதீர்கள்.",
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
                {"lead": chas_tier_label, "text": f"Show your {chas_tier_label} card at GP clinics, dental clinics, and polyclinics for subsidies."},
                {"lead": "Need care help?", "text": "Call AIC & Silver Generation Office at 1800 650 6060 for home care or senior support.", "link_label": "Get help by phone", "link_route": "hotlines"},
            ],
            "spoken_summary": f"{greeting_name}, coming up next: {due_txt} Remember to bring your {chas_tier_label} card.",
            "source": "assistant",
        }

    benefits_or_greeting_match = bool(
        re.search(
            r"\b(?:benefits?|chas|cpf|cdc|gst|vouchers?|money|payouts?|subsid\w*|schemes?|packages?|medisave|medishield|careshield|"
            r"pioneer|merdeka|majulah|eligible|eligibility|rank|help|what\s+can\s+i\s+get|what\s+do\s+i\s+get|"
            r"hello|hi|hey|good\s+morning|good\s+afternoon|thanks?|thank\s+you|"
            r"manfaat|bantuan|baucar|duit|layak|terima\s+kasih|hai|selamat\s+pagi)\b"
            r"|福利|补助|津贴|购物券|花红|保健储蓄|终身入息|建国一代|立国一代|帮忙|可以领|能领什么|你好|早安|谢谢"
            r"|சலுகை|உதவி|பணம்|வவுச்சர்|வணக்கம்|நன்றி|கிடைக்கும்",
            q,
        )
    )
    if not benefits_or_greeting_match:
        return _repeat_request_payload(question, language=language, greeting_name=greeting_name)

    # Default & benefits answer derived dynamically from evaluate_benefits(profile, language)
    chas_cards = evaluated.get("categories", {}).get("chas", [])
    chas_item = chas_cards[0] if chas_cards else {}
    gov_cards = evaluated.get("categories", {}).get("govbenefits", [])
    cpf_item = next((c for c in gov_cards if c.get("id") == "cpf-life"), {})
    chas_desc = chas_item.get("amount") or summary.get("chas_tier", "CHAS")
    cpf_lead = cpf_item.get("title") or "CPF LIFE"
    cpf_desc = cpf_item.get("amount") or summary.get("monthly_payout", "CPF LIFE")
    annual_payouts = summary.get("annual_payouts") or "CDC $300"

    if language == "zh":
        return {
            "question": question,
            "heading": f"{greeting_name}，您可以享有的福利",
            "items": [
                {"lead": chas_tier_label, "text": chas_desc},
                {"lead": cpf_lead, "text": cpf_desc},
                {"lead": "政府补助与购物券", "text": annual_payouts, "link_label": "查看我的福利", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}，您当前享有 {chas_tier_label}、{cpf_lead}（{cpf_desc}），以及 {annual_payouts}。",
            "source": "assistant",
        }
    if language == "ms":
        return {
            "question": question,
            "heading": f"Ini bantuan untuk anda, {greeting_name}",
            "items": [
                {"lead": chas_tier_label, "text": chas_desc},
                {"lead": cpf_lead, "text": cpf_desc},
                {"lead": "Akan datang", "text": annual_payouts, "link_label": "Lihat manfaat saya", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}, anda mempunyai {chas_tier_label}, {cpf_lead} ({cpf_desc}), serta {annual_payouts}.",
            "source": "assistant",
        }
    if language == "ta":
        return {
            "question": question,
            "heading": f"{greeting_name}, உங்களுக்கு கிடைக்கும் சலுகைகள்",
            "items": [
                {"lead": chas_tier_label, "text": chas_desc},
                {"lead": cpf_lead, "text": cpf_desc},
                {"lead": "விரைவில்", "text": annual_payouts, "link_label": "என் சலுகைகளைப் பார்க்க", "link_route": "benefits"},
            ],
            "spoken_summary": f"{greeting_name}, உங்களுக்கு {chas_tier_label}, {cpf_lead} ({cpf_desc}), மற்றும் {annual_payouts} கிடைக்கும்.",
            "source": "assistant",
        }

    return {
        "question": question,
        "heading": f"Here’s what you can get, {greeting_name}",
        "items": [
            {"lead": chas_tier_label, "text": chas_desc},
            {"lead": cpf_lead, "text": cpf_desc},
            {"lead": "Coming up", "text": annual_payouts, "link_label": "See my benefits", "link_route": "benefits"},
        ],
        "spoken_summary": (
            f"Here is what you can get, {greeting_name}. One: {chas_tier_label}, {chas_desc}. "
            f"Two: {cpf_lead}, {cpf_desc}. Three: {annual_payouts}."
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


_TODO_TRANSLATION_CACHE: dict[tuple[str, str], str] = {}


def _needs_todo_ai_translation(translated: str, target_lang: str) -> bool:
    """Return True if a title or location still appears to be in another language after dictionary lookup."""
    clean = (translated or "").strip()
    if not clean:
        return False
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", clean))
    has_tamil = bool(re.search(r"[\u0b80-\u0bff]", clean))
    if target_lang == "zh":
        return not has_cjk
    if target_lang == "ta":
        return not has_tamil
    if target_lang == "en":
        if has_cjk or has_tamil:
            return True
        return bool(
            re.search(
                r"\b(?:temujanji|klinik|poliklinik|doktor|pergigian|pemeriksaan|ambil|ubat|bayar|bil|esok|untuk|saya|"
                r"pergi|beli|makan|jumpa|pasar|taman|berjalan|gunting|rawatan|suntikan|ujian|darah|minggu|bulan|setiap|hari)\b",
                clean.lower(),
            )
        )
    if target_lang == "ms":
        return True
    return False


def translate_todos_payload(todos: list[dict[str, Any]], language: str = "en") -> list[dict[str, Any]]:
    """Localize To-Do items into the target UI language using dictionary lookup + cached Gemini translation."""
    lang = normalize_lang(language)
    localized: list[dict[str, Any]] = []
    pending_ai: list[dict[str, str]] = []

    for item in todos or []:
        copy_item = dict(item)
        raw_title = str(item.get("title") or "")
        raw_where = str(item.get("where") or "")
        raw_due = str(item.get("due_date") or "")
        raw_freq = str(item.get("frequency") or "")
        raw_tags = list(item.get("tags") or [])

        title = _TODO_TRANSLATION_CACHE.get((raw_title, lang)) or tr_todo_text(raw_title, lang)
        where = _TODO_TRANSLATION_CACHE.get((raw_where, lang)) or tr_todo_text(raw_where, lang)
        due_date = tr_todo_text(raw_due, lang)
        frequency = tr_todo_text(raw_freq, lang)
        tags = [tr_todo_text(str(tg), lang) for tg in raw_tags]

        copy_item["title"] = title
        copy_item["due_date"] = due_date
        copy_item["where"] = where
        copy_item["frequency"] = frequency
        copy_item["tags"] = tags

        need_title = (raw_title, lang) not in _TODO_TRANSLATION_CACHE and title == raw_title and _needs_todo_ai_translation(title, lang)
        need_where = (raw_where, lang) not in _TODO_TRANSLATION_CACHE and where == raw_where and _needs_todo_ai_translation(where, lang)
        if need_title or need_where:
            pending_ai.append(
                {
                    "id": str(copy_item.get("id") or len(localized)),
                    "idx": str(len(localized)),
                    "src_title": raw_title,
                    "src_where": raw_where,
                    "translate_title": "1" if need_title else "0",
                    "translate_where": "1" if need_where else "0",
                }
            )
        localized.append(copy_item)

    if pending_ai:
        client = _get_gemini_client()
        if client is not None:
            try:
                lang_desc = LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES["en"])
                payload_in = [
                    {
                        "id": entry["id"],
                        **({"title": entry["src_title"]} if entry["translate_title"] == "1" else {}),
                        **({"where": entry["src_where"]} if entry["translate_where"] == "1" else {}),
                    }
                    for entry in pending_ai
                ]
                prompt = (
                    f"Translate these short senior To-Do task titles and clinic/location names into {lang_desc}.\n"
                    "Keep Singapore clinic/hospital acronyms accurate and return natural, concise phrasing.\n"
                    "Return ONLY a JSON array of objects with 'id' and only the translated keys ('title' and/or 'where').\n"
                    f"Input: {json.dumps(payload_in, ensure_ascii=False)}"
                )
                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                )
                parsed = json.loads(_clean_json_block(response.text or ""))
                if isinstance(parsed, dict):
                    for key in ("items", "todos", "translations", "results"):
                        if isinstance(parsed.get(key), list):
                            parsed = parsed[key]
                            break
                    else:
                        if "id" in parsed or "title" in parsed or "where" in parsed:
                            parsed = [parsed]
                if isinstance(parsed, list):
                    by_id = {str(r.get("id")): r for r in parsed if isinstance(r, dict) and r.get("id") is not None}
                    for entry in pending_ai:
                        idx = int(entry["idx"])
                        hit = by_id.get(entry["id"])
                        if not hit:
                            continue
                        if entry["translate_title"] == "1" and isinstance(hit.get("title"), str) and hit["title"].strip():
                            tr_t = hit["title"].strip()
                            if not _needs_todo_ai_translation(tr_t, lang) or lang == "ms":
                                localized[idx]["title"] = tr_t
                                _TODO_TRANSLATION_CACHE[(entry["src_title"], lang)] = tr_t
                        if entry["translate_where"] == "1" and isinstance(hit.get("where"), str) and hit["where"].strip():
                            tr_w = hit["where"].strip()
                            if not _needs_todo_ai_translation(tr_w, lang) or lang == "ms":
                                localized[idx]["where"] = tr_w
                                _TODO_TRANSLATION_CACHE[(entry["src_where"], lang)] = tr_w
            except Exception:
                pass

    # Deterministic offline title & venue fallbacks if Gemini was unavailable or left items in another language
    for item in localized:
        curr_title = str(item.get("title") or "")
        if curr_title:
            fallback_title = tr_task_title_offline(curr_title, lang)
            if fallback_title != curr_title:
                item["title"] = fallback_title
        curr_where = str(item.get("where") or "")
        if curr_where:
            fallback_where = tr_venue_text(curr_where, lang)
            if fallback_where != curr_where:
                item["where"] = fallback_where

    return localized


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
