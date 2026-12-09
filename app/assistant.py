"""AI Q&A and Letter Scanning services for GanMa (with Gemini + offline fallback)."""

from __future__ import annotations

import calendar
import copy
from datetime import date, datetime, timedelta
import base64
import hashlib
import io
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import time
from typing import Any

from PIL import Image, ImageOps, UnidentifiedImageError
from pypdf import PdfReader

logger = logging.getLogger(__name__)

from app.benefits import evaluate_benefits
from app.i18n import (
    localize_sample_letter,
    normalize_lang,
    tr_inline_terms,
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
    "hi": "warm, simple Hindi (हिन्दी, वरिष्ठ नागरिकों के लिए सरल, स्पष्ट और स्नेहपूर्ण)",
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
_GEMINI_FALLBACK_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
)
_MODEL_COOLDOWN_SECONDS = 900.0
_MODEL_COOLDOWN_UNTIL: dict[str, float] = {}


def _gemini_model() -> str:
    """Resolve the active Gemini model at call time so .env/env overrides after import take effect."""
    return (os.getenv("GEMINI_MODEL") or "").strip() or GEMINI_MODEL


def _is_transient_gemini_error(exc: Exception) -> bool:
    msg = str(exc or "").lower()
    return any(
        tok in msg
        for tok in (
            "503",
            "429",
            "unavailable",
            "resource_exhausted",
            "high demand",
            "overloaded",
            "not_found",
            "404",
            "timeout",
            "timed out",
            "deadline",
        )
    )


def _generate_content_with_fallback(
    client: Any,
    *,
    contents: Any,
    max_models: int | None = None,
    json_mode: bool = False,
) -> Any:
    """Call primary Gemini model and automatically fail over on transient 503/429/404 spikes.

    max_models caps how many models are tried (each can wait up to the client timeout),
    so a user-facing action can't hang for minutes. json_mode asks a real Gemini
    client for strict JSON output.
    """
    primary = _gemini_model()
    candidates = [primary, *(m for m in _GEMINI_FALLBACK_MODELS if m != primary)]
    is_real_client = str(getattr(type(client), "__module__", "")).startswith("google.")
    if is_real_client:
        now = time.monotonic()
        active = [m for m in candidates if _MODEL_COOLDOWN_UNTIL.get(m, 0.0) <= now]
        if active:
            candidates = active
    if max_models:
        candidates = candidates[:max_models]
    extra: dict[str, Any] = {}
    if json_mode and is_real_client:
        extra["config"] = {"response_mime_type": "application/json"}

    last_exc: Exception | None = None
    for idx, model_name in enumerate(candidates):
        try:
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                **extra,
            )
        except Exception as exc:
            last_exc = exc
            if is_real_client and _is_transient_gemini_error(exc):
                _MODEL_COOLDOWN_UNTIL[model_name] = time.monotonic() + _MODEL_COOLDOWN_SECONDS
            if idx == len(candidates) - 1 or not _is_transient_gemini_error(exc):
                raise
            logger.warning("Gemini model %s unavailable (%s); trying fallback model.", model_name, str(exc)[:140])
    assert last_exc is not None
    raise last_exc


def _get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai

        return genai.Client(api_key=api_key, http_options={"timeout": 30000})
    except Exception:
        return None


class TranscriptionNotConfiguredError(Exception):
    """Raised when the optional Gemini service is unavailable."""


def detect_text_language(text: str, fallback: str = "en") -> str:
    """Detect zh (including dialects in Hanzi)/ta/hi/ms from user text so multilingual prompts work on any UI."""
    sample = (text or "").strip()
    fb = normalize_lang(fallback)
    if not sample:
        return fb

    cjk_count = len(re.findall(r"[\u4e00-\u9fff]", sample))
    ta_count = len(re.findall(r"[\u0b80-\u0bff]", sample))
    hi_count = len(re.findall(r"[\u0900-\u097f]", sample))
    latin_words = re.findall(r"[A-Za-z]{2,}", sample)
    latin_word_count = len(latin_words)

    if cjk_count and (cjk_count >= latin_word_count or latin_word_count < 3):
        return "zh"
    if ta_count and (ta_count >= latin_word_count or latin_word_count < 3):
        return "ta"
    if hi_count and (hi_count >= latin_word_count or latin_word_count < 3):
        return "hi"

    lower = sample.lower()
    if re.search(
        r"\b(saya|anda|awak|boleh|untuk|dengan|di\s+mana|siapa|apakah|adakah|bila|kenapa|mengapa|"
        r"temujanji|janji\s+temu|senarai\s+tugas|imbas|surat|manfaat|bantuan|penipuan|terima\s+kasih|selamat|"
        r"esok|besok|lusa|hari\s+ini|malam\s+ini|minggu\s+depan|minggu\s+ini|bulan\s+depan|hujung\s+minggu|"
        r"jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|klinik|poliklinik|hospital|doktor|ubat|tolong|sila|"
        r"ingatkan|catatkan|tambahkan|masukkan|pukul|jam\s+\d|pagi|petang|malam|tengah\s+hari|tengahari|"
        r"setengah|setiap|pergi|beli|bayar|makan|jumpa|pasar|taman|berjalan|gunting|cuci|rawatan|suntikan|"
        r"ujian|darah|pemeriksaan|kesihatan|gigi|pergigian|bil|nak|mahu|hendak|kena|perlu)\b",
        lower,
    ):
        return "ms"
    if re.search(
        r"\b(mujhe|mujhko|kal|parso|aaj|subah|shaam|raat|dopahar|baje|dawai|dava|aspatal|yaad\s+dila|"
        r"yaad\s+dilana|batao|kya|kaise|kahan|kab|kaun|madad|dhanyavaad|shukriya|daant|jaanch|roz)\b",
        lower,
    ):
        return "hi"
    return fb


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
    ("著數", "优惠福利"), ("着数", "优惠福利"), ("好康", "优惠福利"), ("優惠", "福利"), ("优惠", "福利"),
    ("老人金", "福利补助"), ("養老金", "福利补助"), ("养老金", "福利补助"), ("樂齡金", "福利补助"), ("乐龄金", "福利补助"),
    ("攞錢", "领补助"), ("攞钱", "领补助"), ("拿錢", "领补助"), ("拿钱", "领补助"), ("拎錢", "领补助"), ("拎钱", "领补助"),
    ("領錢", "领补助"), ("领钱", "领补助"), ("派錢", "领补助"), ("派钱", "领补助"), ("分錢", "领补助"), ("分钱", "领补助"),
    ("補貼", "补贴"), ("津貼", "津贴"), ("醫療", "医疗"), ("醫藥", "医药"), ("樂齡", "乐龄"), ("銀髮", "乐龄"),
    ("建國", "建国"), ("立國", "立国"), ("公積金", "公积金"), ("福利金", "福利"),
    ("有咩", "有什么"), ("有乜嘢", "有什么"), ("有乜", "有什么"), ("有啥物", "有什么"), ("有啥米", "有什么"), ("有啥", "有什么"),
    ("有甚麼", "有什么"), ("有甚么", "有什么"), ("乜嘢", "什么"), ("乜野", "什么"), ("啥物", "什么"), ("啥米", "什么"), ("甚麼", "什么"), ("甚么", "什么"),
    ("攞", "拿"), ("點解", "为什么"), ("點樣", "怎么"), ("怎樣", "怎么"), ("怎样", "怎么"),
    ("邊啲", "哪些"), ("边啲", "哪些"), ("邊個", "哪些"), ("边个", "哪些"), ("邊樣", "哪些"),
    ("有冇", "有没有"), ("係咪", "是不是"), ("我嘅", "我的"), ("佢嘅", "他的"), ("啲", "的"),
    ("睇牙", "看牙医"), ("睇病", "看医生"), ("買餸", "买菜"), ("买餸", "买菜"), ("請", "请"),
    ("麼", "么"), ("嗎", "吗"), ("週", "周"), ("這", "这"), ("過", "过"), ("還", "还"), ("錢", "钱"), ("咩", "什么"),
]

_ROMANIZED_DIALECT_PATTERNS: list[tuple[str, str]] = [
    (r"\bm[iî]-[aá]-ts[aà]i\b|\bma\s+zai\b", "tomorrow"),
    (r"\bkin-[aá]-ji[t̍]\b|\bkia\s+jit\b", "today"),
    (r"\bau\s+jit\b", "day after tomorrow"),
    (r"\bkhu[aà]nn\s+i-?seng\b|\bkhua\s+i\s+seng\b", "see doctor"),
    (r"\bgia[h̍]\s+io[h̍]\b", "collect medicine"),
    (r"\bchia[h̍]\s+io[h̍]\b|\bjiah\s+ioh\b", "take medicine"),
    (r"\b(?:fuk\s*lei|hok\s*li|cheok\s*sou|ho\s*kong)\b", "benefits"),
    (r"\b(?:mat\s*ye|sim\s*mi|si\s*mi)\b", "what"),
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


def transcribe_audio(
    audio_bytes: bytes,
    mime_type: str,
    language: str = "auto",
    ui_language: str | None = None,
) -> str:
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
    ui_lang = normalize_lang(ui_language) if ui_language else None
    hint_lang = raw_lang if raw_lang in LANGUAGE_NAMES else ui_lang
    hint = ""
    if hint_lang == "en":
        hint = (
            " The user's app is currently in English. If the speech is English or Singlish "
            "(including the app name 'GanMa' / 'Gan Ma', 'lah', 'leh', 'lor', or Singapore place names), "
            "transcribe it in English — NEVER convert English/Singlish or 'GanMa' into Chinese characters like '干嘛'. "
            "Only use Simplified Chinese if the speaker is clearly speaking Mandarin or a Chinese dialect."
        )
    elif hint_lang in LANGUAGE_NAMES:
        hint = f" Expected primary language hint: {LANGUAGE_NAMES[hint_lang]} (still transcribe in the exact language spoken if different)."

    prompt = (
        "Transcribe all spoken words in this short Singapore senior voice recording accurately. "
        "The speaker may speak English/Singlish (e.g., 'lah', 'leh', 'lor', 'can or not', '3 highs', 'polyclinic', 'CC', 'CHAS', 'Singpass', 'CPF', 'CDC'), "
        "Mandarin Chinese, Chinese dialects (Cantonese, Hokkien, Teochew, Hakka, Hainanese), Bahasa Melayu, Tamil, Hindi, or mixed languages. "
        "If the speaker speaks any Chinese dialect (Cantonese, Hokkien, Teochew, Hakka, Hainanese), "
        "always write its clear meaning in natural Simplified Chinese (简体中文) rather than phonetic or romanized syllables, while preserving all clinic/place names, dates, times, and numbers accurately. "
        "For Malay use Bahasa Melayu, for Tamil use Tamil script, for Hindi use Devanagari Hindi script, and for English/Singlish use English. "
        "Do NOT translate non-dialect Malay, Tamil, Hindi, or Mandarin into English. "
        "Only return recognizable spoken words; if the recording is silence, background noise, coughing, mumbling, or unintelligible speech, return an empty string instead of guessing."
        f"{hint} Return ONLY the transcript text with no explanation, quotes, or answer."
    )
    response = _generate_content_with_fallback(
        client,
        contents=[prompt, types.Part.from_bytes(data=audio_bytes, mime_type=normalized_mime)],
    )
    return _extract_response_text(response).strip('"“”')


def _extract_response_text(response: Any) -> str:
    """Read text from a Gemini response across .text or candidate content parts."""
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
    return text.strip()


def _clean_json_block(text: str) -> str:
    """Strip markdown fences and surrounding prose so JSON payloads parse reliably."""
    stripped = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", stripped)
    if fenced:
        stripped = fenced.group(1).strip()
    elif stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped).strip()
    if stripped and stripped[0] not in "{[":
        obj_start = stripped.find("{")
        arr_start = stripped.find("[")
        starts = [i for i in (obj_start, arr_start) if i != -1]
        if starts:
            start = min(starts)
            end = stripped.rfind("}") if stripped[start] == "{" else stripped.rfind("]")
            if end > start:
                stripped = stripped[start : end + 1]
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
    "monday": 0, "mon": 0, "星期一": 0, "周一": 0, "礼拜一": 0, "isnin": 0, "திங்கள்கிழமை": 0, "திங்கட்கிழமை": 0, "திங்கள்": 0, "सोमवार": 0,
    "tuesday": 1, "tue": 1, "tues": 1, "星期二": 1, "周二": 1, "礼拜二": 1, "selasa": 1, "செவ்வாய்க்கிழமை": 1, "செவ்வாய்": 1, "मंगलवार": 1,
    "wednesday": 2, "wed": 2, "星期三": 2, "周三": 2, "礼拜三": 2, "rabu": 2, "புதன்கிழமை": 2, "புதன்": 2, "बुधवार": 2,
    "thursday": 3, "thu": 3, "thur": 3, "thurs": 3, "星期四": 3, "周四": 3, "礼拜四": 3, "khamis": 3, "வியாழக்கிழமை": 3, "வியாழன்": 3, "गुरुवार": 3, "वीरवार": 3,
    "friday": 4, "fri": 4, "星期五": 4, "周五": 4, "礼拜五": 4, "jumaat": 4, "வெள்ளிக்கிழமை": 4, "வெள்ளி": 4, "शुक्रवार": 4,
    "saturday": 5, "sat": 5, "星期六": 5, "周六": 5, "礼拜六": 5, "sabtu": 5, "சனிக்கிழமை": 5, "சனி": 5, "शनिवार": 5,
    "sunday": 6, "sun": 6, "星期日": 6, "星期天": 6, "周日": 6, "周天": 6, "礼拜日": 6, "礼拜天": 6, "ahad": 6, "ஞாயிற்றுக்கிழமை": 6, "ஞாயிறு": 6, "रविवार": 6, "इतवार": 6,
}


MONTH_MAP: dict[str, int] = {
    "jan": 1, "january": 1, "januari": 1,
    "feb": 2, "february": 2, "februari": 2,
    "mar": 3, "march": 3, "mac": 3,
    "apr": 4, "april": 4,
    "may": 5, "mei": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7, "julai": 7,
    "aug": 8, "august": 8, "ogos": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "oktober": 10, "okt": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12, "dis": 12, "disember": 12,
    "ஜனவரி": 1, "பிப்ரவரி": 2, "பெப்ரவரி": 2, "மார்ச்": 3, "ஏப்ரல்": 4,
    "ஜூன்": 6, "ஜூலை": 7, "ஆகஸ்ட்": 8, "ஆகஸ்டு": 8,
    "செப்டம்பர்": 9, "அக்டோபர்": 10, "நவம்பர்": 11, "டிசம்பர்": 12,
}

_TA_NUMBER_WORDS: list[tuple[str, str]] = [
    (r"முப்பத்தொன்[றப](?:றாம்|று)?|முப்பத்தி\s*ஒன்(?:று|றாம்)", "31"),
    (r"முப்ப(?:து|தாம்)", "30"),
    (r"இருபத்தொன்ப(?:து|தாம்)|இருபத்தி\s*ஒன்ப(?:து|தாம்)", "29"),
    (r"இருபத்தெட்ட(?:ு|ாம்)|இருபத்தி\s*எட்ட(?:ு|ாம்)", "28"),
    (r"இருபத்தேழ(?:ு|ாம்)|இருபத்தி\s*ஏழ(?:ு|ாம்)", "27"),
    (r"இருபத்தாற(?:ு|ாம்)|இருபத்தி\s*ஆற(?:ு|ாம்)", "26"),
    (r"இருபத்தைந்த(?:ு|ாம்)|இருபத்தி\s*ஐந்த(?:ு|ாம்)", "25"),
    (r"இருபத்து\s*நான்(?:கு|காம்)|இருபத்தி\s*நான்(?:கு|காம்)", "24"),
    (r"இருபத்து\s*மூன்(?:று|றாம்)|இருபத்தி\s*மூன்(?:று|றாம்)", "23"),
    (r"இருபத்திரண்ட(?:ு|ாம்)|இருபத்தி\s*இரண்ட(?:ு|ாம்)", "22"),
    (r"இருபத்தொன்(?:று|றாம்)|இருபத்தி\s*ஒன்(?:று|றாம்)", "21"),
    (r"இருப(?:து|தாம்)", "20"),
    (r"பத்தொன்ப(?:து|தாம்)", "19"),
    (r"பதினெட்ட(?:ு|ாம்)", "18"),
    (r"பதினேழ(?:ு|ாம்)", "17"),
    (r"பதினாற(?:ு|ாம்)", "16"),
    (r"பதினைந்த(?:ு|ாம்)", "15"),
    (r"பதினான்(?:கு|காம்)", "14"),
    (r"பதின்மூன்(?:று|றாம்)", "13"),
    (r"பன்னிரண்ட(?:ு|ாம்)", "12"),
    (r"பதினொன்(?:று|றாம்)", "11"),
    (r"பத்த(?:ு|ாம்)", "10"),
    (r"ஒன்ப(?:து|தாம்)", "9"),
    (r"எட்ட(?:ு|ாம்)", "8"),
    (r"ஏழ(?:ு|ாம்)", "7"),
    (r"ஆற(?:ு|ாம்)", "6"),
    (r"ஐந்த(?:ு|ாம்)", "5"),
    (r"நான்(?:கு|காம்)", "4"),
    (r"மூன்(?:று|றாம்)", "3"),
    (r"இரண்ட(?:ு|ாம்)", "2"),
    (r"ஒன்(?:று|றாம்)", "1"),
]

_MS_NUMBER_WORDS: list[tuple[str, str]] = [
    (r"\btiga\s+puluh\s+satu\b", "31"),
    (r"\btiga\s+puluh\b", "30"),
    (r"\bdua\s+puluh\s+sembilan\b", "29"),
    (r"\bdua\s+puluh\s+lapan\b", "28"),
    (r"\bdua\s+puluh\s+tujuh\b", "27"),
    (r"\bdua\s+puluh\s+enam\b", "26"),
    (r"\bdua\s+puluh\s+lima\b", "25"),
    (r"\bdua\s+puluh\s+empat\b", "24"),
    (r"\bdua\s+puluh\s+tiga\b", "23"),
    (r"\bdua\s+puluh\s+dua\b", "22"),
    (r"\bdua\s+puluh\s+satu\b", "21"),
    (r"\bdua\s+puluh\b", "20"),
    (r"\bsembilan\s+belas\b", "19"),
    (r"\blapan\s+belas\b", "18"),
    (r"\btujuh\s+belas\b", "17"),
    (r"\benam\s+belas\b", "16"),
    (r"\blima\s+belas\b", "15"),
    (r"\bempat\s+belas\b", "14"),
    (r"\btiga\s+belas\b", "13"),
    (r"\bdua\s+belas\b", "12"),
    (r"\bsebelas\b", "11"),
    (r"\bsepuluh\b", "10"),
]

_TA_MONTH_WORDS_MAP: list[tuple[str, str]] = [
    ("ஜனவரி", "January"), ("பிப்ரவரி", "February"), ("பெப்ரவரி", "February"),
    ("மார்ச்", "March"), ("ஏப்ரல்", "April"), ("ஜூன்", "June"), ("ஜூலை", "July"),
    ("ஆகஸ்டு", "August"), ("ஆகஸ்ட்", "August"), ("செப்டம்பர்", "September"),
    ("அக்டோபர்", "October"), ("நவம்பர்", "November"), ("டிசம்பர்", "December"),
]


def _normalize_spoken_dates(text: str) -> str:
    """Convert spoken Tamil and Malay number words / month names into numeric calendar expressions."""
    out = (text or "").strip()
    if not out:
        return out
    has_ta_date_hint = bool(re.search(r"ஆண்டு|தேதி|மாதம்|ஜனவரி|பிப்ரவரி|பெப்ரவரி|மார்ச்|ஏப்ரல்|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்", out))
    if has_ta_date_hint:
        for pat, digit in _TA_NUMBER_WORDS:
            out = re.sub(pat, digit, out)
        out = re.sub(r"(?:2000|இரண்டாயிரத்து)\s*(\d{1,2})\s*(?:ஆம்\s*)?ஆண்டு", lambda m: str(2000 + int(m.group(1))), out)
        out = re.sub(r"(\d{4})\s*(?:ஆம்\s*)?ஆண்டு", r"\1", out)
        for ta_m, en_m in _TA_MONTH_WORDS_MAP:
            out = out.replace(ta_m, en_m)
        out = re.sub(r"\bமே\s+(?=\d{1,2}\b)", "May ", out)
        out = re.sub(r"(?<=\d)\s*(?:ஆம்|ஆவது|வது)?\s*தேதி(?:யன்று|யில்|யின்)?", "", out)
    has_ms_date_hint = bool(re.search(r"\b(?:januari|februari|mac|april|mei|jun|julai|ogos|september|oktober|november|disember|ribu|haribulan)\b", out, re.IGNORECASE))
    if has_ms_date_hint:
        for pat, digit in _MS_NUMBER_WORDS:
            out = re.sub(pat, digit, out, flags=re.IGNORECASE)
        out = re.sub(r"\bdua\s+ribu\s+(\d{1,2})\b", lambda m: str(2000 + int(m.group(1))), out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d{1,2})\s+haribulan\b", r"\1", out, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", out).strip()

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

    # Malay clock time: pukul 3 petang, pukul 3 setengah, jam 9:30 pagi, 3 petang
    ms_m = re.search(
        r"\b(?:(?:pukul|jam)\s*)?(\d{1,2})(?:[:.](\d{2}))?(?:\s+(setengah))?\s*(pagi|tengahari|tengah\s+hari|petang|malam)\b"
        r"|\b(?:pukul|jam)\s*(\d{1,2})(?:[:.](\d{2}))?(?:\s+(setengah))?\b",
        text,
        flags=re.IGNORECASE,
    )
    if ms_m:
        if ms_m.group(1):
            hour = int(ms_m.group(1))
            minute = 30 if ms_m.group(3) else int(ms_m.group(2) or "0")
            period = (ms_m.group(4) or "").lower()
        else:
            hour = int(ms_m.group(5))
            minute = 30 if ms_m.group(7) else int(ms_m.group(6) or "0")
            period = ""
        if 1 <= hour <= 23 and 0 <= minute < 60:
            if hour > 12:
                meridiem = "PM"
                hour -= 12
            elif hour == 12:
                meridiem = "AM" if period == "malam" else "PM"
            else:
                meridiem = "PM" if period in ("petang", "malam", "tengahari", "tengah hari") else "AM"
            return f"{hour}:{minute:02d} {meridiem}"

    # Tamil clock time: காலை 9 மணி, மாலை 3:30 மணிக்கு, காலை 9.30 மணி
    ta_m = re.search(
        r"(?:(காலை|மதியம்|மாலை|இரவு)\s*)?(\d{1,2})(?:[:.](\d{2}))?\s*மணி(?:க்கு)?",
        text,
    )
    if ta_m:
        period = ta_m.group(1) or ""
        hour = int(ta_m.group(2))
        minute = int(ta_m.group(3) or "0")
        if 1 <= hour <= 23 and 0 <= minute < 60:
            if hour > 12:
                meridiem = "PM"
                hour -= 12
            elif hour == 12:
                meridiem = "AM" if period == "இரவு" else "PM"
            else:
                meridiem = "PM" if period in ("மதியம்", "மாலை", "இரவு") else "AM"
            return f"{hour}:{minute:02d} {meridiem}"

    # Hindi clock time: सुबह 9 बजे, शाम 3:30 बजे, सुबह साढ़े 9 बजे
    hi_m = re.search(
        r"(?:(सुबह|दोपहर|शाम|रात)\s*)?(?:(साढ़े)\s*)?(\d{1,2})(?:[:.](\d{2}))?\s*बजे",
        text,
    )
    if hi_m:
        period = hi_m.group(1) or ""
        half = bool(hi_m.group(2))
        hour = int(hi_m.group(3))
        minute = 30 if half else int(hi_m.group(4) or "0")
        if 1 <= hour <= 23 and 0 <= minute < 60:
            if hour > 12:
                meridiem = "PM"
                hour -= 12
            elif hour == 12:
                meridiem = "AM" if period == "रात" else "PM"
            else:
                meridiem = "PM" if period in ("दोपहर", "शाम", "रात") else "AM"
            return f"{hour}:{minute:02d} {meridiem}"

    return ""


def _resolve_relative_due_date(expr: str, ref_date: date | None = None) -> str:
    """Resolve relative date/time phrases (e.g. 'this coming Friday', 'next month january second week friday') to 'D MMM YYYY[, H:MM AM/PM]'."""
    raw = _normalize_spoken_dates(expr or "")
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

    ms_offset = re.search(r"\b(?:dalam\s+)?(\d{1,2})\s+(hari|minggu)(?:\s+lagi)?\b", lower)
    if ms_offset:
        cnt = int(ms_offset.group(1))
        mult = 7 if ms_offset.group(2) == "minggu" else 1
        return _format_due_date_value(today + timedelta(days=cnt * mult), time_str)

    ta_offset = re.search(r"(\d{1,2})\s*(நாட்களில்|நாளில்|வாரத்தில்|வாரங்களில்)", raw)
    if ta_offset:
        cnt = int(ta_offset.group(1))
        mult = 7 if "வார" in ta_offset.group(2) else 1
        return _format_due_date_value(today + timedelta(days=cnt * mult), time_str)

    hi_offset = re.search(r"(\d{1,2})\s*(दिन|हफ्ते|हफ़्ते|सप्ताह)\s*(?:बाद|में)", raw)
    if hi_offset:
        cnt = int(hi_offset.group(1))
        mult = 7 if hi_offset.group(2) != "दिन" else 1
        return _format_due_date_value(today + timedelta(days=cnt * mult), time_str)

    # Explicit calendar date like "15 Jan 2027", "2026 December 26", "15 Januari 2027", or "March 5th"
    month_names_re = r"(jan|january|januari|feb|february|februari|mar|march|mac|apr|april|may|mei|jun|june|jul|july|julai|aug|august|ogos|sep|sept|september|oct|october|oktober|okt|nov|november|dec|december|dis|disember)"
    explicit_ymd = re.search(
        rf"\b(20\d{{2}})\s+{month_names_re}\s+(\d{{1,2}})(?:st|nd|rd|th)?\b",
        lower,
    )
    if explicit_ymd:
        try:
            parsed_date = date(int(explicit_ymd.group(1)), MONTH_MAP[explicit_ymd.group(2)], int(explicit_ymd.group(3)))
            return _format_due_date_value(parsed_date, time_str)
        except ValueError:
            pass
    explicit = re.search(
        rf"\b(?:the\s+)?(\d{{1,2}})(?:st|nd|rd|th)?(?:\s+of)?\s+{month_names_re}(?:,?\s+(\d{{4}}))?\b",
        lower,
    )
    explicit_mf = None if explicit else re.search(
        rf"\b{month_names_re}\s+(?:the\s+)?(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(\d{{4}}))?\b",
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

    if any(k in lower for k in ("day after tomorrow", "后天", "lusa", "நாளை மறுநாள்", "परसों")):
        return _format_due_date_value(today + timedelta(days=2), time_str)
    if any(k in lower for k in ("tomorrow", "tmr", "明天", "明早", "esok", "besok", "நாளை", "कल")):
        return _format_due_date_value(today + timedelta(days=1), time_str)
    if any(k in lower for k in ("today", "tonight", "今天", "今晚", "hari ini", "malam ini", "இன்று", "आज")):
        return _format_due_date_value(today, time_str)

    # Detect month name + optional year + optional ordinal week + optional weekday
    month_match = re.search(
        rf"\b{month_names_re}\b",
        lower,
    )
    year_match = re.search(r"\b(20\d{2})\b", lower)
    ordinal_match = re.search(r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last)\b", lower)

    matched_wd: int | None = None
    for token, target_wd in WEEKDAY_MAP.items():
        if (token.isascii() and re.search(rf"\b{re.escape(token)}\b", lower)) or (not token.isascii() and token in raw):
            matched_wd = target_wd
            break

    if month_match or any(k in lower for k in ("next month", "bulan depan", "அடுத்த மாதம்", "अगले महीने")):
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
        if any(k in lower for k in ("next week", "下周", "下个星期", "下礼拜", "minggu depan", "அடுத்த வாரம்", "अगले हफ्ते", "अगले सप्ताह")):
            days_ahead = (7 - today.weekday()) + matched_wd
        else:
            days_ahead = (matched_wd - today.weekday()) % 7
            if days_ahead == 0 and any(k in lower for k in ("coming", "next", "depan", "下", "அடுத்த", "अगले")):
                days_ahead = 7
        return _format_due_date_value(today + timedelta(days=days_ahead), time_str)

    if any(k in lower for k in ("next week", "下周", "下个星期", "minggu depan", "அடுத்த வாரம்", "अगले हफ्ते", "अगले सप्ताह")):
        return _format_due_date_value(today + timedelta(days=7), time_str)
    if any(k in lower for k in ("this weekend", "周末", "hujung minggu", "வார இறுதி", "इस सप्ताहांत")):
        days_to_sat = (5 - today.weekday()) % 7
        return _format_due_date_value(today + timedelta(days=days_to_sat), time_str)
    if any(k in lower for k in ("this week", "本周", "minggu ini", "இந்த வாரம்", "इस हफ्ते")):
        return _format_due_date_value(today, time_str)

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
    if any(k in lower for k in ("every 6 months", "half-yearly", "half yearly", "每6个月", "每半年", "半年一次", "setiap 6 bulan", "6 மாதங்களுக்கு ஒருமுறை", "हर 6 महीने")):
        return "Every 6 months"
    if any(k in lower for k in ("every 3 months", "quarterly", "每3个月", "每季度", "setiap 3 bulan", "3 மாதங்களுக்கு ஒருமுறை", "हर 3 महीने")):
        return "Every 3 months"
    if any(k in lower for k in ("every 2 weeks", "fortnightly", "biweekly", "bi-weekly", "每两周", "每两个星期", "setiap 2 minggu", "2 வாரங்களுக்கு ஒருமுறை", "हर 2 हफ्ते")):
        return "Every 2 weeks"
    if any(k in lower for k in ("daily", "every day", "everyday", "every morning", "every night", "every evening", "once a day", "每天", "每日", "每早", "每晚", "setiap hari", "hari-hari", "setiap pagi", "setiap malam", "setiap petang", "தினமும்", "நாள்தோறும்", "ஒவ்வொரு நாளும்", "रोज़", "रोज", "हर दिन", "प्रतिदिन", "हर सुबह", "हर शाम", "हर रात")):
        return "Daily"
    if any(k in lower for k in ("weekly", "every week", "once a week", "每周", "每星期", "每个星期", "每礼拜", "setiap minggu", "mingguan", "வாரந்தோறும்", "हर हफ्ते", "हर सप्ताह")):
        return "Weekly"
    if any(k in lower for k in ("monthly", "every month", "once a month", "每月", "每个月", "setiap bulan", "bulanan", "மாதந்தோறும்", "மாதாந்திர", "हर महीने", "महीने में एक बार")):
        return "Monthly"
    if any(k in lower for k in ("yearly", "annually", "every year", "once a year", "每年", "每一年", "setiap tahun", "tahunan", "ஆண்டுதோறும்", "हर साल", "सालाना")):
        return "Every year"
    return "One-time"


def _clean_ta_place_suffix(place: str) -> str:
    raw = re.sub(r"\s{2,}", " ", (place or "").strip())
    raw = raw.replace("போலி கிளினிக்", "பாலிகிளினிக்").replace("பாலி கிளினிக்", "பாலிகிளினிக்")
    raw = raw.replace("மருத்துவ மனை", "மருத்துவமனை")
    if raw.endswith("த்தில்"):
        return raw[:-5] + "ம்"
    if raw.endswith("த்திற்கு"):
        return raw[:-7] + "ம்"
    candidate = re.sub(r"(?:விற்கு|கில்|க்குச்|க்கு|வில்|யில்|லில்|ில்|ல்)$", "", raw)
    if candidate.endswith(("பாலிகிளினிக்க", "கிளினிக்க", "வங்கிக்க")):
        candidate = candidate[:-1] + "்"
    return candidate.strip()


def _distill_ta_ms_task_title(working: str, raw: str, lang: str) -> str:
    """Turn long conversational Tamil/Malay speech into a concise 2-4 word To-Do title."""
    wl = (working or "").lower()
    rl = (raw or "").lower()
    if lang == "ta" or re.search(r"[\u0b80-\u0bff]", working):
        if "பல்" in wl or "பல்" in rl:
            return "பல் மருத்துவ சந்திப்பு"
        if "கண்" in wl:
            return "கண் பரிசோதனை"
        if "இரத்த" in wl:
            return "இரத்த பரிசோதனை"
        if "அறுவை சிகிச்சை" in wl:
            return "அறுவை சிகிச்சை ஆலோசனை"
        if "மருந்து" in wl or "மாத்திரை" in wl:
            return "மருந்து வாங்கு" if any(k in wl for k in ("வாங்க", "எடுக்க", "பெற")) else "மருந்து சாப்பிடு"
        if any(k in wl for k in ("மருத்துவர்", "மருத்துவரை", "டாக்டர்", "சந்திப்பு", "சந்திக்க")):
            return "மருத்துவர் சந்திப்பு"
        if "பரிசோதனை" in wl:
            return "உடல்நலப் பரிசோதனை"
        if "கட்டணம்" in wl or "பில்" in wl:
            return "கட்டணம் செலுத்து"
    if lang == "ms" and (len(working.split()) >= 4 or len(working) > 32):
        if any(k in wl for k in ("gigi", "pergigian")):
            return "Temujanji doktor gigi"
        if "mata" in wl:
            return "Pemeriksaan mata"
        if "darah" in wl:
            return "Ujian darah"
        if "pembedahan" in wl:
            return "Konsultasi pembedahan"
        if "ubat" in wl or "pil" in wl:
            return "Ambil ubat" if "ambil" in wl else "Makan ubat"
        if any(k in wl for k in ("doktor", "temujanji", "jumpa")):
            return "Temujanji doktor"
        if "pemeriksaan" in wl:
            return "Pemeriksaan kesihatan"
        if "bil" in wl:
            return "Bayar bil"
    return working


def _extract_todo_fields(question: str, language: str = "en", ref_date: date | None = None) -> dict[str, Any]:
    """Extract clean title, due_date, where, frequency, and tags from conversational/dialect speech."""
    raw = re.sub(r"[?!.。？！।]+$", "", _normalize_dialect_text(question or ""))
    lang = language if language == "hi" else normalize_lang(language)

    due_date = ""
    where = ""
    working = _normalize_spoken_dates(raw)
    frequency = _extract_frequency(raw)

    # Remove embedded/trailing conversational "can you add (it) to my (to) do list" clauses first (en, zh, ms, ta, hi)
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
    # Chinese/Malay/Tamil/Hindi embedded "add to todo" suffixes & clauses
    working = re.sub(
        r"(?:[，,。.?!]+\s*)?(?:请问)?(?:你)?(?:能|可以|能不能|可不可以)?(?:请|麻烦)?(?:帮我|请帮我|替我)?(?:把(?:它|这个|这件?事)[^，。？！?!]{0,20}|(?:添加|加入|加到|放到|写进|新增|记下)?(?:到|进)?(?:我的)?待办(?:清单|事项)?(?:里|中)?(?:吗|呢|吧)?)[。？！?!]*",
        " ",
        working,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?\b(?:boleh\s+|tolong\s+|sila\s+)?(?:tambah(?:kan)?|masukkan|catatkan)(?:\s+(?:ini|itu))?(?:\s+(?:ke|dalam)\s+senarai\s+tugas)?\b[?!.]*",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!]+\s*)?(?:செய்ய\s+வேண்டிய\s+(?:பட்டியலில்|பட்டியல்)\s*)?(?:சேர்க்கவும்|சேர்க்க\s+முடியுமா|சேர்|நினைவூட்டு|நினைவூட்டவும்|நினைவூட்ட\s+முடியுமா)[.?!]*",
        " ",
        working,
    ).strip()
    working = re.sub(
        r"(?:\s*[.,?!।]+\s*)?(?:कृपया\s+)?(?:टू-डू\s+लिस्ट\s+में\s+|लिस्ट\s+में\s+)?(?:जोड़\s+दें|जोड़\s+दो|जोड़ें|याद\s+दिला\s+देना|याद\s+दिलाओ|याद\s+दिलाना|नोट\s+कर\s+लो)[.?!।]*",
        " ",
        working,
    ).strip()

    # Extract explicit location: English "at/from/via <place>", Malay "di/ke/dari <place>", Chinese, Tamil, Hindi
    freq_tail = r"every\s+(?:day|morning|night|evening|week|month|year|\d+\s*(?:days?|weeks?|months?|years?))|daily|weekly|monthly|yearly|annually|once\s+a\s+(?:day|week|month|year)"
    month_stop = r"(?:jan|january|januari|feb|february|februari|mar|march|mac|apr|april|may|mei|jun|june|jul|july|julai|aug|august|ogos|sep|sept|september|oct|october|oktober|okt|nov|november|dec|december|dis|disember)"
    where_match = re.search(
        rf"\b(?:over\s+at|at|from|via)\s+(?!\d{{1,2}}(?:[:.]\d{{2}})?\s*(?:am|pm)\b)([A-Za-z0-9\s'&.-]{{2,45}}?)(?=\s+(?:this|next|coming|tomorrow|today|tonight|on\s+(?:the\s+)?\d|on\s+(?:the\s+)?{month_stop}|in\s+\d|in\s+the|to\s+my|in\s+my|for\s+my|{freq_tail}|please|can\s+you|could\s+you|$)|[,.?!]|$)",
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
        ms_stop = (
            r"untuk|kerana|sebab|bagi|supaya|tentang|berkenaan|pada|pukul|jam|pagi|petang|malam|tengahari|tengah\s+hari|esok|besok|lusa|hari|"
            r"jumaat|isnin|selasa|rabu|khamis|sabtu|ahad|minggu|bulan|setiap|boleh|tolong|sila|tambah|masukkan|"
            + month_stop
        )
        ms_where = re.search(
            rf"\b(?:di|ke|dari)\s+(?!\d{{1,2}}(?:[:.]\d{{2}})?\b)([A-Za-z0-9\s'&-]{{2,45}}?)(?=\s+(?:{ms_stop}|$)|[,.?!]|$)"
            rf"|\b((?:poliklinik|klinik(?:\s+pergigian)?|hospital|farmasi|kelab\s+masyarakat)\s+[A-Za-z0-9\s'&-]{{2,35}}?)(?=\s+(?:{ms_stop}|$)|[,.?!]|$)",
            working,
            flags=re.IGNORECASE,
        )
        if ms_where:
            candidate = (ms_where.group(1) or ms_where.group(2) or "").strip(" ,.")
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
        ta_place_nouns = r"(?:பாலி\s*கிளினிக்|போலி\s*கிளினிக்|பாலிகிளினிக்|மருத்துவ\s*மனை|மருத்துவமனை|கிளினிக்|மருந்தகம்|மையம்|சமூக\s+மன்றம்|பூங்கா|வங்கி|சந்தை)"
        ta_non_place = (
            r"(?:இந்த|அடுத்த|இன்று|நாளை|தினமும்|வாரந்தோறும்|மாதந்தோறும்|திங்க|செவ்வா|புதன்|வியாழ|வெள்ளி|சனி|ஞாயி|"
            r"காலை|மதியம்|மாலை|இரவு|எனது|என்|நான்|எனக்கு|தொடர்பாக|குறித்து|பற்றி|ஆண்டு|தேதி|மாதம்|அன்று|"
            r"january|february|march|april|may|june|july|august|september|october|november|december|"
            r"[^\s]*\d[^\s]*|[^\s]*மணி)"
        )
        ta_word = rf"(?!{ta_non_place})[^\s,.?!]+"
        ta_where = re.search(
            rf"(?:^|(?<=\s))({ta_word}(?:\s+{ta_word})?\s+{ta_place_nouns}(?:விற்கு|த்தில்|த்திற்கு|கில்|க்குச்|க்கு|வில்|யில்|லில்|ில்|ல்)?|{ta_place_nouns}(?:விற்கு|த்தில்|த்திற்கு|கில்|க்குச்|க்கு|வில்|யில்|லில்|ில்|ல்)?)",
            working,
            flags=re.IGNORECASE,
        )
        if ta_where:
            where = _clean_ta_place_suffix(ta_where.group(1))
            working = (working[:ta_where.start()] + " " + working[ta_where.end():]).strip()

    if not where:
        hi_place_nouns = r"(?:अस्पताल|पॉलीक्लिनिक|क्लिनिक|दवाखाना|फार्मेसी|बाज़ार|बाजार|पार्क|बैंक)"
        hi_non_place = r"(?:आज|कल|परसों|सुबह|शाम|दोपहर|रात|हर|रोज़|रोज|मुझे|दवा|दवाई|में|पर|को|[^\s]*\d[^\s]*|[^\s]*बजे[^\s]*)"
        hi_word = rf"(?!{hi_non_place}(?:\s|$))[^\s,।?!]+"
        hi_where = re.search(
            rf"(?:^|(?<=\s))((?:{hi_word}\s+){{0,2}}{hi_place_nouns})(?:\s*(?:में|पर|को|के\s+पास))?",
            working,
        )
        if hi_where:
            where = hi_where.group(1).strip()
            working = (working[:hi_where.start()] + " " + working[hi_where.end():]).strip()

    # Extract date/time expressions (explicit ISO/numeric/month-first/relative dates & times)
    month_words = r"(?:jan|january|januari|feb|february|februari|mar|march|mac|apr|april|may|mei|jun|june|jul|july|julai|aug|august|ogos|sep|sept|september|oct|october|oktober|okt|nov|november|dec|december|dis|disember)"
    weekday_words = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)"
    ordinal_words = r"(?:first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last)"
    en_time_opt = r"(?:\s+(?:at|around)?\s*\d{1,2}(?:[:.]\d{2})?\s*(?:am|pm))?"
    zh_num_re = r"(?:\d{1,2}|[一二两三四五六七八九十]{1,3})"
    zh_time_opt = rf"(?:\s*(?:上午|早上|清晨|中午|下午|傍晚|晚上|今晚)?\s*{zh_num_re}\s*[点點](?:\s*半|{zh_num_re}\s*分?)?)?"
    ms_time_opt = r"(?:\s*(?:pada\s+)?(?:(?:pukul|jam)\s*)?\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?\s*(?:pagi|tengahari|tengah\s+hari|petang|malam)|\s*(?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?|\s+(?:pagi|tengahari|tengah\s+hari|petang|malam))?"
    ta_time_opt = r"(?:\s*(?:காலை|மதியம்|மாலை|இரவு)?\s*\d{1,2}(?:[:.]\d{2})?\s*மணி(?:க்கு)?|\s+(?:காலை|மதியம்|மாலை|இரவு))?"
    hi_time_opt = r"(?:\s*(?:सुबह|दोपहर|शाम|रात)?\s*(?:साढ़े\s*)?\d{1,2}(?:[:.]\d{2})?\s*बजे|\s+(?:सुबह|दोपहर|शाम|रात))?"
    date_patterns = [
        rf"\b((?:on\s+|pada\s+)?20\d{{2}}\s+{month_words}\s+\d{{1,2}}(?:st|nd|rd|th)?{en_time_opt}{ms_time_opt})\b",
        rf"\b((?:on\s+)?20\d{{2}}[-/]\d{{1,2}}[-/]\d{{1,2}}{en_time_opt})\b",
        rf"\b((?:on\s+)?\d{{1,2}}[-/]\d{{1,2}}(?:[-/]\d{{2,4}})?{en_time_opt})\b",
        rf"\b((?:on\s+|pada\s+)?(?:the\s+)?\d{{1,2}}(?:st|nd|rd|th)?(?:\s+of)?\s+{month_words}(?:,?\s+\d{{4}})?{en_time_opt}{ms_time_opt})\b",
        rf"\b((?:on\s+)?{month_words}\s+(?:the\s+)?\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?{en_time_opt})\b",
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
        rf"\b((?:dalam\s+)?\d{{1,2}}\s+(?:hari|minggu)(?:\s+lagi)?{ms_time_opt})\b",
        rf"\b((?:(?:pada\s+)?(?:hari\s+)?(?:esok|besok|hari\s+ini|malam\s+ini|lusa|minggu\s+depan|minggu\s+ini|bulan\s+depan|hujung\s+minggu|(?:isnin|selasa|rabu|khamis|jumaat|sabtu|ahad)(?:\s+(?:ini|depan))?)){ms_time_opt})\b",
        r"\b((?:(?:pukul|jam)\s*)?\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?\s*(?:pagi|tengahari|tengah\s+hari|petang|malam)|(?:pukul|jam)\s*\d{1,2}(?:[:.]\d{2})?(?:\s+setengah)?)\b",
        rf"(\d{{1,2}}\s*(?:நாட்களில்|நாளில்|வாரத்தில்|வாரங்களில்){ta_time_opt})",
        rf"((?:(?:இந்த|அடுத்த)\s*)?(?:இன்று|நாளை\s+மறுநாள்|நாளை|அடுத்த\s+வாரம்|இந்த\s+வாரம்|அடுத்த\s+மாதம்|திங்கட்கிழமை|திங்கள்கிழமை|திங்கள்|செவ்வாய்க்கிழமை|செவ்வாய்|புதன்கிழமை|புதன்|வியாழக்கிழமை|வியாழன்|வெள்ளிக்கிழமை|வெள்ளி|சனிக்கிழமை|சனி|ஞாயிற்றுக்கிழமை|ஞாயிறு){ta_time_opt})",
        r"((?:காலை|மதியம்|மாலை|இரவு)?\s*\d{1,2}(?:[:.]\d{2})?\s*மணி(?:க்கு)?)",
        rf"(\d{{1,2}}\s*(?:दिन|हफ्ते|हफ़्ते|सप्ताह)\s*(?:बाद|में){hi_time_opt})",
        rf"((?:आज|कल|परसों|अगले\s+हफ्ते|अगले\s+सप्ताह|इस\s+हफ्ते|अगले\s+महीने|सोमवार|मंगलवार|बुधवार|गुरुवार|वीरवार|शुक्रवार|शनिवार|रविवार|इतवार)(?:\s+को)?{hi_time_opt})",
        r"((?:सुबह|दोपहर|शाम|रात)?\s*(?:साढ़े\s*)?\d{1,2}(?:[:.]\d{2})?\s*बजे)",
    ]
    extracted_parts: list[str] = []
    for pat in date_patterns:
        m = re.search(pat, working, flags=re.IGNORECASE)
        if m:
            matched_date = m.group(1).strip()
            # Avoid matching bare "may" as a month when used as modal verb ("may need...")
            if matched_date.lower() == "may" and not re.search(r"\b(?:in|on|next|this)\s+may\b", working, flags=re.IGNORECASE):
                continue
            matched_date = re.sub(r"^(?:on|pada)\s+", "", matched_date, flags=re.IGNORECASE)
            if matched_date:
                extracted_parts.append(matched_date)
                working = (working[:m.start()] + " " + working[m.end():]).strip()
                if re.search(r"\b(?:am|pm|pagi|petang|malam|tengahari)\b|\d{1,2}[:.]\d{2}|மணி|बजे|[点點]", matched_date, flags=re.IGNORECASE):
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
    working = re.sub(
        r"\b(?:setiap\s+(?:pagi|petang|malam|hari|minggu|bulan|tahun|\d+\s*(?:hari|minggu|bulan|tahun))|hari-hari|mingguan|bulanan|tahunan)\b",
        " ",
        working,
        flags=re.IGNORECASE,
    ).strip()
    working = re.sub(r"(?:தினமும்|நாள்தோறும்|ஒவ்வொரு\s+நாளும்|வாரந்தோறும்|மாதந்தோறும்|ஆண்டுதோறும்|\d+\s+மாதங்களுக்கு\s+ஒருமுறை)", " ", working).strip()
    working = re.sub(r"(?:रोज़|रोज|प्रतिदिन|हर\s+(?:दिन|सुबह|शाम|रात|हफ्ते|सप्ताह|महीने|साल|\d+\s*(?:दिन|हफ्ते|महीने))|सालाना)", " ", working).strip()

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
        r"^(?:oh\s+ya|sebenarnya|jangan\s+lupa|ingat\s+untuk|tolong|sila|boleh)[,\s]*",
        r"^(?:tambah(?:kan)?|ingatkan\s+saya|masukkan|catatkan|saya\s+(?:ada|perlu|mahu|hendak|kena|nak))\s+",
        r"^(?:ada|nak|mahu|hendak|kena|perlu|pergi\s+untuk|untuk|mengenai|tentang|berkenaan)\s+",
        r"^(?:மறக்காமல்|நினைவில்\s+வை|எனக்கு|தயவுசெய்து|இந்த|அடுத்த|நான்|எனது|என்|உங்கள்)\s+",
        r"^(?:कृपया|मुझे|मेरा|मेरी|मेरे|याद\s+दिलाओ|याद\s+दिलाना|जोड़ें|जोड़ो|भूलना\s+मत)\s+",
    ]
    for _ in range(4):
        prev = working
        for pat in strip_prefixes:
            working = re.sub(pat, "", working, flags=re.IGNORECASE).strip(" ,，.।")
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
        r"\s+(?:tolong|sila|terima\s+kasih|di|ke|dari|pada|untuk)$",
        r"\s*(?:செல்ல\s+வேண்டும்|போக\s+வேண்டும்|செல்லணும்|போகணும்|செய்ய\s+வேண்டும்|செய்யணும்|சந்திக்க\s+வேண்டும்|சந்திக்கணும்|சந்திக்க|பார்க்க\s+வேண்டும்|பார்க்க|உள்ளது|என்று\s+உள்ளது|வேண்டும்|வேணும்|இருக்கு)$",
        r"\s*(?:जाना\s+है|करना\s+है|करनी\s+है|लेना\s+है|लेनी\s+है|खाना\s+है|खानी\s+है|भरना\s+है|मिलना\s+है|है|हूँ|चाहिए)$",
    ]
    for _ in range(3):
        for pat in strip_suffixes:
            working = re.sub(pat, "", working, flags=re.IGNORECASE).strip(" ,，.।")

    working = re.sub(r"\s+(?:on|at|in|for|to|from|via)$", "", working, flags=re.IGNORECASE).strip()

    working = re.sub(r"\bcheck\s+up\b", "check-up", working, flags=re.IGNORECASE)
    # Shape "Appointment for knee surgery" -> "Knee surgery appointment" & Chinese "预约 做膝盖手术" -> "做膝盖手术"
    appt_for_m = re.match(r"^(?:an?\s+)?appointment\s+(?:for|about|regarding)\s+(.+)$", working, flags=re.IGNORECASE)
    if appt_for_m and appt_for_m.group(1).strip():
        inner = appt_for_m.group(1).strip()
        working = inner if re.search(r"\b(?:appointment|check[\s-]?up|consultation|surgery|review)\b$", inner, flags=re.IGNORECASE) else f"{inner} appointment"
    zh_appt_m = re.match(r"^(?:预约|安排)\s+(.+)$", working)
    if zh_appt_m and zh_appt_m.group(1).strip():
        working = zh_appt_m.group(1).strip()
    working = re.sub(r"\s{2,}", " ", working).strip(" ,.-:?!।")
    if lang in {"ta", "ms"} or re.search(r"[\u0b80-\u0bff]", working):
        if len(working.split()) >= 4 or len(working) > 32 or re.search(r"(?:சந்திக்க|அறுவை சிகிச்சை|தொடர்பாக)", working):
            working = _distill_ta_ms_task_title(working, raw, lang)
    if not working:
        working = raw

    title = working[0].upper() + working[1:] if working and working[0].isascii() else working

    ql = raw.lower()
    if not where:
        if any(k in ql for k in ("dental", "dentist", "tooth", "teeth", "牙", "gigi", "பல்", "दांत", "दंत")):
            where = {"zh": "牙科诊所", "ms": "Klinik pergigian", "ta": "பல் மருத்துவமனை", "hi": "दंत क्लिनिक"}.get(lang, "Dental clinic")
        elif any(k in ql for k in ("polyclinic", "综合诊疗所", "poliklinik", "பாலிகிளினிக்", "पॉलीक्लिनिक")):
            where = {"zh": "综合诊疗所", "ms": "Poliklinik", "ta": "பாலிகிளினிக்", "hi": "पॉलीक्लिनिक"}.get(lang, "Polyclinic")
        elif any(k in ql for k in ("hospital", "医院", "மருத்துவமனை", "अस्पताल")):
            where = {"zh": "医院", "ms": "Hospital", "ta": "மருத்துவமனை", "hi": "अस्पताल"}.get(lang, "Hospital")
        elif any(k in ql for k in ("clinic", "doctor", "诊所", "看病", "klinik", "doktor", "கிளினிக்", "மருத்துவர்", "क्लिनिक", "डॉक्टर")):
            where = {"zh": "诊所", "ms": "Klinik", "ta": "கிளினிக்", "hi": "क्लिनिक"}.get(lang, "Clinic")
        else:
            where = {"zh": "待确认", "ms": "Untuk disahkan", "ta": "உறுதிப்படுத்த வேண்டும்", "hi": "पुष्टि करनी है"}.get(lang, "To confirm")

    if not due_date:
        due_date = {"zh": "近期", "ms": "Tidak lama lagi", "ta": "விரைவில்", "hi": "जल्द ही"}.get(lang, "Soon")

    tags: list[str] = []
    if any(k in ql for k in ("dental", "dentist", "tooth", "teeth", "牙", "gigi", "பல்", "दांत", "दंत")):
        tags = ["Dental"]
    elif any(k in ql for k in ("check-up", "check up", "checkup", "体检", "pemeriksaan", "பரிசோதனை", "जांच", "चेकअप")):
        tags = ["Health", "Check-up"]
    elif any(k in ql for k in (
        "doctor", "clinic", "polyclinic", "medicine", "pill", "pills", "prescription", "blood test", "eye", "physio",
        "vaccination", "appointment", "surgery", "knee", "orthopaedic", "operation",
        "看病", "诊所", "拿药", "吃药", "抽血", "验血", "打针", "疫苗", "手术", "膝盖", "复诊", "预约",
        "ubat", "klinik", "doktor", "rawatan", "suntikan", "ujian darah", "pembedahan", "temujanji",
        "மருத்துவ", "மருந்து", "மாத்திரை", "ஊசி", "அறுவை சிகிச்சை", "சந்திப்பு",
        "डॉक्टर", "अस्पताल", "क्लिनिक", "दवाई", "दवा", "खून", "सर्जरी",
    )):
        tags = ["Health"]
    elif any(k in ql for k in ("bill", "pay", "fee", "utility", "water", "electricity", "tax", "账单", "水电", "交费", "缴交", "税", "bil", "பில்", "கட்டணம்", "बिल", "बिजली", "पानी")):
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
    clean = (raw_text or "").strip()
    norm_lang = normalize_lang(language)
    detected_lang = detect_text_language(clean, fallback=norm_lang)
    target_lang = norm_lang if (norm_lang != "en" and detected_lang == "en") else detected_lang
    fallback = _extract_todo_fields(raw_text, target_lang, ref_date=today)
    if _needs_todo_ai_translation(fallback["title"], target_lang):
        fallback["title"] = tr_task_title_offline(fallback["title"], target_lang)
    if _needs_todo_ai_translation(fallback["where"], target_lang):
        fallback["where"] = tr_venue_text(fallback["where"], target_lang)
    client = _get_gemini_client()
    if client is not None and clean and not _is_unclear_prompt(clean):
        try:
            lang_desc = LANGUAGE_NAMES.get(target_lang, LANGUAGE_NAMES["en"])
            today_iso = today.isoformat()
            weekday_name = today.strftime("%A")
            prompt = (
                f"Today is {today_iso} ({weekday_name}).\n"
                "Extract one structured To-Do item from this senior user's natural speech/text.\n"
                f"Target language for title/where: {lang_desc}.\n"
                "Rewrite long spoken sentences (especially in English, Chinese, Tamil, or Malay) into a crisp 2-4 word task title (e.g., 'Appointment for knee surgery at Nanyang Polyclinic on the 27th of january' -> title: 'Knee surgery appointment', due_date: '27 Jan 2027', where: 'Nanyang Polyclinic'), fix speech-to-text clinic typos (e.g. 'போலி கிளினிக்' -> 'பாலிகிளினிக்'), and convert spoken number words/dates into 'D MMM YYYY'.\n"
                f"Input: {clean}\n"
                "Return ONLY valid JSON with keys:\n"
                '  "title": crisp short task name in target language (no date, time, venue, or filler),\n'
                '  "due_date": resolved calendar date like "17 Jan 2027" or "17 Jan 2027, 2:00 PM", or "Soon" if unstated,\n'
                '  "where": clinic/location/channel name in target language or "To confirm",\n'
                '  "frequency": one of "One-time", "Daily", "Weekly", "Every 2 weeks", "Monthly", "Every 3 months", "Every 6 months", "Every year",\n'
                '  "tags": array from ["Dental", "Health", "Check-up", "Bill"].\n'
            )
            response = _generate_content_with_fallback(client, contents=prompt)
            parsed = json.loads(_clean_json_block(_extract_response_text(response)))
            if isinstance(parsed, dict) and str(parsed.get("title") or "").strip():
                title_str = str(parsed["title"]).strip()
                raw_where = str(parsed.get("where") or "").strip()
                if not _response_matches_target_lang(title_str, raw_where, target_lang):
                    return translate_todos_payload([fallback], language=target_lang)[0] if target_lang != detected_lang else fallback
                if (len(clean.split()) >= 5 or len(clean) >= 24) and (title_str.lower() == clean.lower() or len(title_str) >= len(clean) * 0.9) and fallback["title"] and fallback["title"].lower() != clean.lower():
                    title_str = fallback["title"]
                raw_due = str(parsed.get("due_date") or "").strip()
                resolved_due = (_resolve_relative_due_date(raw_due, ref_date=today) or raw_due) if raw_due else ""
                unspecified = {"soon", "近期", "tidak lama lagi", "விரைவில்", "जल्द ही", "unknown", "unstated", "not specified", "tbd"}
                if not resolved_due or (resolved_due.lower() in unspecified and fallback["due_date"].lower() not in unspecified):
                    resolved_due = fallback["due_date"]
                freq_raw = str(parsed.get("frequency") or fallback["frequency"]).strip()
                norm_freq = _extract_frequency(freq_raw) if freq_raw != "One-time" else "One-time"
                if not raw_where or raw_where.lower() in {"to confirm", "unknown", "n/a", "none", "unstated", "not specified", "tbd"}:
                    raw_where = fallback["where"]
                return {
                    "title": title_str,
                    "due_date": resolved_due or fallback["due_date"],
                    "where": raw_where,
                    "frequency": norm_freq,
                    "tags": parsed.get("tags") if isinstance(parsed.get("tags"), list) and parsed.get("tags") else fallback["tags"],
                }
        except Exception as exc:
            logger.warning("Gemini letter translation failed: %s", exc)
    if _needs_todo_ai_translation(fallback["title"], target_lang) or _needs_todo_ai_translation(fallback["where"], target_lang):
        return translate_todos_payload([fallback], language=target_lang)[0]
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
    lang = language if language == "hi" else normalize_lang(language)
    greeting_name = (profile or {}).get("greeting_name", "Uncle Teo")

    # Avoid misclassifying genuine informational questions about existing tasks/bills/medicines as add-todo requests,
    # while still allowing polite imperative requests like "Can you add..." or "Do you mind reminding me...".
    explicit_polite_request = bool(
        re.search(
            r"\b(?:can|could|would|will|do\s+you\s+mind)\b.*\b(?:add|put|save|remind|schedule|note|jot)\b"
            r"|(?:帮我|请帮我|替我|能不能|可不可以|麻烦).*(?:加|记|写|放|提醒|把)"
            r"|\b(?:boleh|tolong|sila)\b.*\b(?:tambah(?:kan)?|masukkan|ingatkan|catatkan)\b"
            r"|(?:சேர்க்க|நினைவூட்ட).*(?:முடியுமா|செய்யுங்கள்|வும்)"
            r"|(?:कृपया|जोड़|याद\s+दिला)",
            ql,
        )
    )
    if not explicit_polite_request:
        if re.match(r"^(?:what|when|where|which|who|why|how|do|does|did|is|are|am|has|have|was|were|apakah|bilakah|di\s+manakah|siapakah|bagaimanakah|adakah)\b", ql):
            return None
        if re.search(r"\b(?:shopping\s+list|grocery\s+list|recipe|ingredients?|how\s+to\s+find|where\s+to\s+find|where\s+is\s+the\s+nearest|nearest\s+polyclinic|nearest\s+clinic)\b", ql):
            return None
        if re.search(r"(?:什么时候|几点|几号|哪一天|哪天|为什么|怎么|哪[家个里]|哪里|是不是|有没有|可以吗|需要吗|食谱|材料|做法|在哪里找|怎么找|最近的|எப்போது|எங்கே|என்ன|யார்|எப்படி|कब|कहाँ|क्या|कैसे|\?$|[？]$)", q):
            if not re.search(r"(?:提醒我|帮我|加到|加入|记下|记一下|待办|சேர்|நினைவூட்டு|जोड़|याद\s+दिला)", q):
                return None

    task_nouns = (
        r"(?:appointment|check[\s-]?up|checkup|screening|blood\s+test|x-?ray|scan|vaccination|flu\s+shot|jab|"
        r"dental|dentist|eye\s+(?:check|doctor|exam)|physio(?:therapy)?|therapy|consultation|review|visit|meeting|"
        r"medicine|medication|pills?|prescription|bill|utility|water\s+bill|electricity|conservancy|tax|insurance|haircut|"
        r"grocer(?:y|ies)|market|park|bank|exercise|glasses|passport|nric|dinner|lunch|breakfast)"
    )
    zh_task_nouns = r"(?:预约|复诊|看牙医|看牙|洗牙|看医生|看眼科|看中医|看病|体检|检查|抽血|验血|打针|疫苗|拿药|吃药|配药|取药|理疗|洗肾|账单|水电费|水费|电费|交费|缴交|诊所|医院|买菜|散步|公园|巴刹|银行|理发|剪头发|锻炼|早操|喝茶|活动|聚餐|更新身份证)"
    ms_task_nouns = (
        r"(?:temujanji|janji\s+temu|doktor|klinik|poliklinik|hospital|gigi|pergigian|mata|pemeriksaan|"
        r"ujian\s+darah|darah|suntikan|vaksin|ubat|pil|rawatan|fisioterapi|dialisis|bil|air|elektrik|"
        r"pasar|barang\s+dapur|taman|bank|gunting|rambut|senaman|berjalan|sarapan|makan\s+malam|cermin\s+mata|pasport)"
    )
    ta_task_nouns = (
        r"(?:சந்திப்பு|அப்பாயின்ட்மென்ட்|பரிசோதனை|மருத்துவமனை|பாலிகிளினிக்|கிளினிக்|மருத்துவர்|டாக்டர்|"
        r"பல்|கண்|மருந்து|மாத்திரை|ஊசி|தடுப்பூசி|இரத்த|கட்டணம்|பில்|மின்சார|தண்ணீர்|சந்தை|மளிகை|"
        r"பூங்கா|வங்கி|முடி|உடற்பயிற்சி|நடைபயிற்சி)"
    )
    hi_task_nouns = (
        r"(?:डॉक्टर|अस्पताल|पॉलीक्लिनिक|क्लिनिक|दवाई|दवा|गोली|दांत|आँख|जांच|चेकअप|खून|"
        r"टीका|इंजेक्शन|बिल|बिजली|पानी|बाज़ार|बाजार|पार्क|बैंक|कसरत|टहलना)"
    )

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
        r"\b(?:tambah(?:kan)?|ingatkan\s+saya|masukkan|catatkan|jangan\s+lupa|ingat\s+untuk)\b",
        rf"\b(?:saya|aku)?\s*(?:ada|perlu|kena|mahu|hendak|nak|akan)\b.*{ms_task_nouns}\b",
        rf"\b(?:pergi|jumpa|ambil|makan|bayar|beli|buat|cuci|periksa|cek|rawat|berjalan)\b.*{ms_task_nouns}\b",
        rf"\b(?:esok|besok|lusa|hari\s+ini|malam\s+ini|minggu\s+depan|setiap\s+(?:hari|pagi|malam|minggu|bulan)|isnin|selasa|rabu|khamis|jumaat|sabtu|ahad|pukul\s+\d|jam\s+\d)\b.*\b(?:ada|nak|mahu|perlu|kena|pergi|jumpa|ambil|makan|bayar|beli|berjalan|senaman|periksa|cek)\b",
        r"(?:சேர்|சேர்க்கவும்|சேர்த்து|நினைவூட்டு|நினைவூட்டவும்|நினைவில்\s+வை|மறக்காமல்|குறித்து\s+வை)",
        rf"{ta_task_nouns}.*(?:உள்ளது|இருக்கு|வேண்டும்|வேணும்|போகணும்|போக\s+வேண்டும்|செல்ல\s+வேண்டும்|பார்க்கணும்|பார்க்க\s+வேண்டும்|பார்க்க|சந்திக்க\s+வேண்டும்|சந்திக்க|சந்திப்பு|வாங்கணும்|வாங்க\s+வேண்டும்|சாப்பிடணும்|சாப்பிட\s+வேண்டும்|எடுக்கணும்|எடுக்க\s+வேண்டும்|கட்டணும்|கட்ட\s+வேண்டும்|செய்யணும்|செய்ய\s+வேண்டும்|போகிறேன்|செல்கிறேன்)",
        rf"(?:இன்று|நாளை|நாளை\s+மறுநாள்|அடுத்த\s+வாரம்|தினமும்|வாரந்தோறும்|மாதந்தோறும்).*{ta_task_nouns}",
        r"(?:याद\s+दिला|जोड़\s+द|जोड़ें|जोड़ो|लिख\s+ल|नोट\s+कर|भूलना\s+मत|रिमाइंडर)",
        rf"(?:मुझे|मैं|आज|कल|परसों|सुबह|शाम|दोपहर|रात|रोज़|रोज|हर\s+(?:दिन|हफ्ते|महीने)).*{hi_task_nouns}",
        rf"{hi_task_nouns}.*(?:जाना\s+है|लेना\s+है|लेनी\s+है|करना\s+है|करनी\s+है|खाना\s+है|खानी\s+है|भरना\s+है|मिलना\s+है|दिखाना\s+है)",
    )
    if not any(re.search(pat, ql) for pat in add_patterns):
        # Also detect clean noun-phrase appointments/tasks that include a date or venue across all languages
        has_task_noun = bool(
            re.search(
                rf"\b{task_nouns}\b|\b(?:surgery|operation|consultation)\b|\b{ms_task_nouns}\b|\b(?:pembedahan|konsultasi)\b"
                rf"|{zh_task_nouns}|(?:手术|外科)|{ta_task_nouns}|(?:அறுவை\s+சிகிச்சை)|{hi_task_nouns}",
                ql,
            )
        )
        if not has_task_noun:
            return None
        probe_fields = _extract_todo_fields(q, lang)
        unspecified_dates = {"Soon", "近期", "Tidak lama lagi", "விரைவில்", "जल्द ही"}
        unspecified_places = {"To confirm", "待确认", "Untuk disahkan", "உறுதிப்படுத்த வேண்டும்", "पुष्टि करनी है"}
        if probe_fields["due_date"] in unspecified_dates and probe_fields["where"] in unspecified_places:
            return None

    if letter_context and any(k in ql for k in ("this letter", "this", "letter", "这封信", "surat ini", "இந்தக் கடிதம்")) and letter_context.get("suggested_todo"):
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
    elif lang == "hi":
        heading = f"आपकी कार्य सूची में जोड़ा गया, {greeting_name}"
        lead = "कार्य जोड़ा गया"
        link_label = "कार्य सूची देखें"
        spoken = f"ठीक है, {todo_fields['title']} ({todo_fields['due_date']}) आपकी कार्य सूची में जोड़ दिया गया है।"
    else:
        heading = f"Added to your To-Do List, {greeting_name}"
        lead = "Added to To-Do List"
        link_label = "See To-Do List"
        spoken = f"Added {todo_fields['title']} for {todo_fields['due_date']} to your To-Do List."

    ui_lang = normalize_lang(lang)
    return {
        "question": question,
        "action": {
            "type": "add_todo",
            "route": "todos",
            "label": {"en": "To-Do List", "zh": "待办清单", "ms": "Senarai Tugas", "ta": "செய்ய வேண்டியவை"}[ui_lang],
            "todo": todo_fields,
        },
        "heading": heading,
        "items": [{"lead": lead, "text": summary_line, "link_label": link_label, "link_route": "todos"}],
        "spoken_summary": spoken,
        "source": "assistant",
    }


def detect_voice_intent(question: str, language: str = "en") -> dict[str, Any] | None:
    """Detect direct or natural-language navigation commands spoken to the GanMa mic."""
    q = _normalize_dialect_text(question or "").strip().lower()
    if not q:
        return None

    # Keep informational benefit/health/scam/explanation queries on the Q&A screen.
    if any(
        k in q
        for k in (
            "rank ", "eligible", "what benefits", "which benefits", "how much",
            "i want to know", "i want to ask", "explain", "tell me about",
            "am i ", "is this ", "scam",
            "我想知道", "解释", "是不是", "怎么回事", "诈骗", "有什么", "有哪些",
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
        w in q for w in ("what", "which", "how", "when", "why", "rank", "who", "is this", "什么", "多少", "怎么", "哪些", "有没有", "啥", "咩", "乜", "apa", "siapa", "என்ன")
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
    if ascii_words and not re.search(r"[\u4e00-\u9fff\u0b80-\u0bff\u0900-\u097f]", raw):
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
    lang = language if language == "hi" else normalize_lang(language)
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
        "hi": {
            "heading": f"माफ़ कीजिए {greeting_name}, क्या आप फिर से बोल सकते हैं?",
            "lead": "मैं ठीक से समझ नहीं पाई",
            "text": "कृपया धीरे-धीरे बोलें या दूसरे तरीके से कहें — जैसे लाभ के बारे में पूछें, कोई कार्य जोड़ें, या पत्र स्कैन करें।",
            "spoken": f"माफ़ कीजिए {greeting_name}, क्या आप फिर से बोल सकते हैं? कृपया धीरे से दोबारा बोलें।",
        },
    }[lang]
    return {
        "question": question,
        "heading": copy_by_lang["heading"],
        "items": [{"lead": copy_by_lang["lead"], "text": copy_by_lang["text"]}],
        "spoken_summary": copy_by_lang["spoken"],
        "ranked_benefits": [],
        "contacts": _default_contacts("", language=normalize_lang(lang)),
        "needs_repeat": True,
        "detected_language": lang,
        "source": "assistant",
    }


def _response_matches_target_lang(heading: str, spoken_summary: str, target_lang: str) -> bool:
    """Verify Gemini's answer stays in the target language instead of drifting (e.g., en -> zh)."""
    sample = f"{heading or ''} {spoken_summary or ''}".strip()
    if not sample:
        return True
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", sample))
    has_ta = bool(re.search(r"[\u0b80-\u0bff]", sample))
    has_hi = bool(re.search(r"[\u0900-\u097f]", sample))
    if target_lang == "en":
        return not (has_cjk or has_ta or has_hi)
    if target_lang == "ms":
        return not (has_cjk or has_ta or has_hi)
    if target_lang == "zh":
        return has_cjk
    if target_lang == "ta":
        return has_ta
    if target_lang == "hi":
        return has_hi
    return True


def answer_question(
    question: str,
    profile: dict[str, Any],
    benefits: dict[str, Any],
    todos: list[dict[str, Any]],
    language: str = "en",
    letter_context: dict[str, Any] | None = None,
    page_context: dict[str, Any] | None = None,
    history: list[dict[str, Any]] | None = None,
    force_language: bool = False,
) -> dict[str, Any]:
    """Answer a senior's conversational speech/text using Gemini-first semantic NLU with offline rule fallback."""
    raw_q = (question or "").strip()
    norm_lang = normalize_lang(language)
    greeting_name = profile.get("greeting_name", "Uncle Teo")
    detected_q_lang = detect_text_language(raw_q, fallback=norm_lang)
    effective_lang = norm_lang if (force_language or (norm_lang != "en" and detected_q_lang == "en")) else detected_q_lang

    if _is_unclear_prompt(raw_q):
        return _repeat_request_payload(raw_q, language=effective_lang, greeting_name=greeting_name)

    clean_q = raw_q
    norm_q = _normalize_dialect_text(clean_q)
    query_lower = norm_q.lower()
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
            "hi": ("मैं यह पृष्ठ पढ़कर सुनाऊँगी।", "मैं इस पृष्ठ की जानकारी पढ़कर सुनाऊँगी।"),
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
            "hi": ("अक्षर का आकार बदल दिया गया है", "आसानी से पढ़ने के लिए मैंने अक्षरों का आकार बदल दिया है।"),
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

    ui_lang = normalize_lang(effective_lang)
    evaluated = evaluate_benefits(profile, language=ui_lang)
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
    contacts = _default_contacts(clean_q, language=ui_lang)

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
                for term in (
                    "benefit", "scheme", "voucher", "payout", "chas", "cpf", "cdc", "gst", "medisave",
                    "medishield", "careshield", "pioneer", "merdeka", "majulah", "silver support", "subsid",
                    "eligible", "eligibility", "rank", "welfare", "allowance", "pension", "support", "cash",
                    "福利", "津贴", "补助", "补贴", "优惠", "好处", "购物券", "花红", "公积金", "建国一代", "立国一代", "乐龄", "养老",
                    "manfaat", "bantuan", "baucar", "subsidi", "layak",
                    "சலுகை", "மானியம்", "வவுச்சர்", "लाभ", "योजना", "वाउचर",
                )
            )
            todos_relevant = route == "todos" or any(
                term in query_lower
                for term in ("appointment", "reminder", "to-do", "todo", "medicine", "medication", "when is", "where do", "提醒", "预约", "药", "temujanji", "ubat", "நினைவூட்டல்", "दवा", "अस्पताल")
            )
            letter_relevant = route in {"scan", "letter-result"} or any(
                term in query_lower for term in ("letter", "document", "scam", "信", "surat", "penipuan", "கடிதம்", "पत्र", "धोखाधड़ी")
            )
            location_relevant = any(
                term in query_lower
                for term in ("nearest", "near me", "near my", "polyclinic", "clinic", "hospital", "from my house", "附近", "最近", "综合诊疗所", "terdekat", "poliklinik", "அருகிலுள்ள")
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
            clean_history = [
                {
                    "user": str(turn.get("question", ""))[:200],
                    "assistant_heading": str(turn.get("heading", ""))[:160],
                    "assistant_summary": str(turn.get("summary", ""))[:300],
                }
                for turn in (history or [])[-4:]
                if isinstance(turn, dict) and str(turn.get("question", "")).strip()
            ]
            preferred_clinic = str(profile.get("preferred_clinic") or "").strip() if location_relevant else ""
            prompt = (
                "You are GanMa, a warm, respectful Singapore & Southeast Asian eldercare assistant. Do not infer or reveal personal details "
                "that are not present in the relevant context.\n"
                f"Today's date is {today_iso} ({weekday_name}).\n"
                f"CRITICAL LANGUAGE RULE: Respond 100% strictly in {lang_desc}. Every user-facing field (heading, items, spoken_summary, and any todo title/where) MUST be written in {lang_desc}. Do NOT switch languages.\n"
                + (
                    f"The user switched the app language to {lang_desc}; translate and answer in {lang_desc} even if the question below is in another language.\n"
                    if force_language
                    else ""
                )
                + f"User's input (may be casual speech or transcribed from Singapore dialects like Cantonese, Hokkien, Teochew, Hakka, or Singlish): {clean_q}\n"
                + (f"Normalized meaning hint: {norm_q}\n" if norm_q != clean_q else "")
                + (f"Recent conversation turns JSON (use to resolve follow-ups like 'what about dental?' or 'when do I claim it?'): {json.dumps(clean_history, ensure_ascii=False)}\n" if clean_history else "")
                + f"Relevant evaluated benefits JSON: {benefit_context}\n"
                + f"Relevant active to-dos JSON: {json.dumps(active_todos, ensure_ascii=False)}\n"
                + (f"Saved nearby clinic hint: {preferred_clinic}\n" if preferred_clinic else "")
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
                + "Classify the user's true conversational intent carefully (they may speak English/Singlish, Mandarin/Chinese dialects like Hokkien/Cantonese/Teochew/Hakka, Malay, Tamil, or Hindi):\n"
                '1. If they want to add a reminder/task/errand/bill/medicine schedule OR mention an upcoming personal appointment, clinic visit, medication schedule, or bill due date (e.g., "I have a dental appointment on 26 December 2026 at Nanyang Polyclinic", "Remind me to...", "明天去看牙医", "Ada temujanji doktor esok", "நாளை பல் மருத்துவரிடம் போக வேண்டும்"), output action as:\n'
                '   {"type": "add_todo", "route": "todos", "todo": {"title": short crisp task title in target language with NO date/venue/filler, "due_date": resolved calendar date like "17 Jan 2027" or "17 Jan 2027, 2:00 PM" or "Soon", "where": clinic/location in target language or "To confirm", "frequency": one of "One-time"|"Daily"|"Weekly"|"Every 2 weeks"|"Monthly"|"Every 3 months"|"Every 6 months"|"Every year", "tags": ["Dental"|"Health"|"Check-up"|"Bill"]}}\n'
                '2. ONLY if they explicitly ask to open, go to, or switch to an app page ("open benefits", "go to scan", "打开待办清单"), set action to {"type": "navigate", "route": "..."}. If they ask informational benefit/health questions ("what are my benefits?", "我有咩福利？", "我有啥好康？"), answer directly and set action to null.\n'
                '3. If they ask to read this page aloud, set action to {"type": "read_page"}.\n'
                '4. If they ask to make text larger/smaller, set action to {"type": "set_text_size", "size": "normal"|"large"|"extraLarge"}.\n'
                '5. If they are asking ANY informational question — including general everyday senior questions (nearest polyclinic/clinic directions, how to find TikTok/WhatsApp/apps on their phone, grocery/ingredient lists like pandan cake, cooking, benefits, scams, a letter, health, or follow-up questions) — answer warmly and practically in simple steps and set action to null (do NOT hijack shopping lists or recipes into add_todo unless they ask to add it to their to-do list).\n'
                '6. If the input is nonsensical, gibberish, random unrelated words (e.g., "purple elephant microwave toaster", "check the purple shoe"), garbled unintelligible speech, or unrelated small talk with no senior-assistant question/task intent, set "needs_repeat": true, "action": null, and politely ask the user to repeat strictly in ' + lang_desc + '.\n'
                "Return ONLY valid JSON with keys:\n"
                '  "heading": short warm heading,\n'
                '  "items": array of 1 to 4 objects, each with "lead" (bold short phrase), "text" (simple 1-sentence explanation), and optional "link_label" + "link_route" (one of "benefits", "todos", "hotlines", "profile", "scan", or null),\n'
                '  "spoken_summary": 1-3 clear sentences suitable for text-to-speech,\n'
                '  "needs_repeat": optional boolean (true only when asking user to repeat unclear input),\n'
                '  "action": null OR one of the navigate, read_page, set_text_size, or add_todo objects described above.\n'
            )
            response = _generate_content_with_fallback(
                client,
                contents=prompt,
            )
            parsed = json.loads(_clean_json_block(_extract_response_text(response)))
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
                    heading_str = heading.strip()[:200] if isinstance(heading, str) and heading.strip() else f"Here’s what I found, {greeting_name}"
                    spoken_str = spoken_summary.strip()[:500] if isinstance(spoken_summary, str) else ""
                    items_text = " ".join(f"{it['lead']} {it['text']}" for it in clean_items)
                    if _response_matches_target_lang(heading_str, f"{spoken_str} {items_text}", effective_lang):
                        needs_repeat = parsed.get("needs_repeat") is True
                        payload: dict[str, Any] = {
                            "question": clean_q,
                            "heading": heading_str,
                            "items": clean_items,
                            "ranked_benefits": [] if (needs_repeat or not benefits_relevant) else ranked_top,
                            "contacts": contacts if (benefits_relevant or letter_relevant or todos_relevant or location_relevant) else [],
                            "spoken_summary": spoken_str,
                            "needs_repeat": needs_repeat,
                            "detected_language": effective_lang,
                            "source": "gemini",
                        }
                        raw_action = parsed.get("action")
                        if isinstance(raw_action, dict):
                            act_type = raw_action.get("type")
                            allowed_routes = {"home", "todos", "others", "benefits", "profile", "scan", "hotlines"}
                            if act_type == "navigate" and raw_action.get("route") in allowed_routes:
                                payload["action"] = _localized_nav_payload(clean_q, raw_action["route"], ui_lang)["action"]
                            elif act_type == "read_page":
                                payload["action"] = {"type": "read_page"}
                            elif act_type == "set_text_size" and isinstance(raw_action.get("size"), str) and raw_action["size"] in {"normal", "large", "extraLarge"}:
                                payload["action"] = {"type": "set_text_size", "size": raw_action["size"]}
                            elif act_type == "add_todo" and isinstance(raw_action.get("todo"), dict) and str(raw_action["todo"].get("title", "")).strip():
                                todo_obj = raw_action["todo"]
                                raw_due = str(todo_obj.get("due_date") or "Soon").strip()[:100]
                                resolved_due = _resolve_relative_due_date(raw_due) or raw_due
                                if resolved_due.lower() in {"soon", "unstated", "not specified", "tbd"}:
                                    resolved_due = {"zh": "近期", "ms": "Tidak lama lagi", "ta": "விரைவில்", "hi": "जल्द ही"}.get(effective_lang, "Soon")
                                freq_raw = str(todo_obj.get("frequency") or "One-time").strip()[:40]
                                norm_freq = _extract_frequency(freq_raw) if freq_raw != "One-time" else "One-time"
                                raw_where = str(todo_obj.get("where") or "").strip()[:120]
                                if not raw_where or raw_where.lower() in {"to confirm", "unknown", "n/a", "none", "unstated", "not specified", "tbd"}:
                                    raw_where = {"zh": "待确认", "ms": "Untuk disahkan", "ta": "உறுதிப்படுத்த வேண்டும்", "hi": "पुष्टि करनी है"}.get(effective_lang, "To confirm")
                                raw_tags = todo_obj.get("tags")
                                safe_tags = [
                                    tag.strip()[:40]
                                    for tag in raw_tags[:8]
                                    if isinstance(tag, str) and tag.strip()
                                ] if isinstance(raw_tags, list) else []
                                localized_action_todo = translate_todos_payload(
                                    [
                                        {
                                            "id": "action-todo",
                                            "title": str(todo_obj.get("title", "")).strip()[:160],
                                            "due_date": resolved_due[:100],
                                            "where": raw_where,
                                            "frequency": norm_freq,
                                            "tags": safe_tags,
                                        }
                                    ],
                                    language=effective_lang,
                                )[0]
                                payload["action"] = {
                                    "type": "add_todo",
                                    "route": "todos",
                                    "label": {"en": "To-Do List", "zh": "待办清单", "ms": "Senarai Tugas", "ta": "செய்ய வேண்டியவை"}[ui_lang],
                                    "todo": {
                                        "title": localized_action_todo["title"],
                                        "due_date": localized_action_todo["due_date"],
                                        "where": localized_action_todo["where"],
                                        "frequency": localized_action_todo["frequency"],
                                        "tags": localized_action_todo["tags"],
                                    },
                                }
                        if needs_repeat:
                            probe_todo = detect_todo_intent(norm_q, language=effective_lang, profile=profile, letter_context=letter_context)
                            if probe_todo is not None:
                                probe_todo["question"] = clean_q
                                probe_todo["detected_language"] = effective_lang
                                return probe_todo
                            probe_offline = _offline_answer(norm_q, profile, benefits, todos, ui_lang, letter_context, history=history)
                            if not probe_offline.get("needs_repeat"):
                                probe_offline["question"] = clean_q
                                probe_offline["ranked_benefits"] = ranked_top if probe_offline.get("show_benefits", True) else []
                                probe_offline["contacts"] = contacts if probe_offline.get("show_contacts", True) else []
                                probe_offline.pop("show_benefits", None)
                                probe_offline.pop("show_contacts", None)
                                probe_offline["detected_language"] = effective_lang
                                return probe_offline
                        if payload.get("action") is None and not needs_repeat and not force_language:
                            fallback_todo = detect_todo_intent(
                                norm_q,
                                language=effective_lang,
                                profile=profile,
                                letter_context=letter_context,
                            )
                            if fallback_todo is not None and isinstance(fallback_todo.get("action"), dict):
                                payload["action"] = fallback_todo["action"]
                                payload["heading"] = fallback_todo["heading"]
                                payload["items"] = fallback_todo["items"]
                                payload["spoken_summary"] = fallback_todo["spoken_summary"]
                        return payload
        except Exception as exc:
            logger.warning("Gemini letter translation failed: %s", exc)

    todo_intent = detect_todo_intent(norm_q, language=effective_lang, profile=profile, letter_context=letter_context)
    if todo_intent is not None:
        todo_intent["question"] = clean_q
        todo_intent["detected_language"] = effective_lang
        return todo_intent

    nav_intent = None if letter_context else detect_voice_intent(norm_q, ui_lang)
    if nav_intent is not None:
        nav_intent["question"] = clean_q
        nav_intent["detected_language"] = effective_lang
        return nav_intent

    result = _offline_answer(norm_q, profile, benefits, todos, ui_lang, letter_context, history=history)
    result["question"] = clean_q
    if not result.get("needs_repeat") and result.get("show_benefits", True):
        result["ranked_benefits"] = ranked_top
    else:
        result["ranked_benefits"] = []
    if result.get("show_contacts", True):
        result["contacts"] = contacts
    else:
        result["contacts"] = []
    result.pop("show_benefits", None)
    result.pop("show_contacts", None)
    result["detected_language"] = effective_lang
    return result


def _offline_answer(
    question: str,
    profile: dict[str, Any],
    benefits: dict[str, Any],
    todos: list[dict[str, Any]],
    language: str,
    letter_context: dict[str, Any] | None,
    history: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    q = _normalize_dialect_text(question).lower()
    greeting_name = profile.get("greeting_name", "Uncle Teo")

    # Resolve short multi-turn follow-up questions against previous conversation turn
    if history and len(q.split()) <= 8:
        prev_q = " ".join(str(t.get("question", "") or "") + " " + str(t.get("heading", "") or "") for t in history[-2:]).lower()
        if any(k in q for k in ("dental", "dentist", "teeth", "牙", "gigi", "பல்")):
            lang = normalize_lang(language)
            dental_copy = {
                "en": ("CHAS Dental Subsidy", "CHAS cardholders get up to $256.50 off dental procedures like scaling, polishing, dentures, and crowns. Bring your NRIC to any clinic with a CHAS sticker."),
                "zh": ("CHAS 牙科津贴", "持有 CHAS 卡可在参与诊所享有洗牙、补牙、假牙等高达 $256.50 津贴。请携带身份证前往贴有 CHAS 标志的牙科诊所。"),
                "ms": ("Subsidi Pergigian CHAS", "Pemegang kad CHAS layak mendapat subsidi sehingga $256.50 untuk cuci gigi, tampalan dan gigi palsu di klinik bertanda CHAS."),
                "ta": ("CHAS பல் மானியம்", "CHAS அட்டை மூலம் பல் சுத்தம், செயற்கைப் பல் போன்ற சிகிச்சைகளுக்கு $256.50 வரை மானியம் பெறலாம்."),
            }[lang]
            return {
                "question": question,
                "heading": dental_copy[0],
                "items": [{"lead": dental_copy[0], "text": dental_copy[1], "link_label": {"en": "See My Benefits", "zh": "查看我的福利", "ms": "Lihat Manfaat", "ta": "என் சலுகைகள்"}[lang], "link_route": "benefits"}],
                "spoken_summary": dental_copy[1],
                "show_benefits": True,
                "source": "assistant",
            }
        if any(k in q for k in ("when", "how to claim", "where to claim", "claim it", "什么时候", "怎么领", "bila", "cara tuntut", "எப்போது")) and ("cdc" in prev_q or "benefit" in prev_q or "voucher" in prev_q or "福利" in prev_q):
            q = f"{q} benefits"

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

    # General everyday senior info: nearest polyclinic/clinic directions
    nearest_clinic_match = bool(
        re.search(r"\b(?:nearest|closest|near\s+my|near\s+me|from\s+my\s+house|directions?\s+to)\b.*\b(?:polyclinic|clinic|hospital|pharmacy)\b", q)
        or re.search(r"(?:最近|附近).*(?:综合诊疗所|诊所|医院)|(?:poliklinik|klinik|hospital)\s+(?:terdekat|dekat)|அருகிலுள்ள\s+(?:பாலிகிளினிக்|கிளினிக்|மருத்துவமனை)", q)
    )
    if nearest_clinic_match:
        lang = normalize_lang(language)
        saved_clinic = str(profile.get("preferred_clinic") or "Toa Payoh Polyclinic")
        clinic_copy = {
            "en": (
                f"Finding your nearest polyclinic, {greeting_name}",
                [
                    {"lead": "Your usual clinic", "text": f"Your profile clinic is {saved_clinic}. You can take a bus, MRT, or taxi there with your NRIC and CHAS card."},
                    {"lead": "Find nearest by postal code", "text": "Check HealthHub or Google Maps by typing 'polyclinic near me' to see the closest NHG, SingHealth, or NUP polyclinic and opening hours."},
                    {"lead": "Need transport or care help?", "text": "Call AIC at 1800 650 6060 if you need senior transport or clinic help.", "link_label": "See hotlines", "link_route": "hotlines"},
                ],
                f"Your usual clinic is {saved_clinic}. You can also search 'polyclinic near me' in HealthHub or Google Maps using your postal code.",
            ),
            "zh": (
                f"{greeting_name}，查找附近综合诊疗所",
                [
                    {"lead": "您的常用诊所", "text": f"您资料中的诊所是 {tr_venue_text(saved_clinic, 'zh')}，看诊请带身份证和 CHAS 卡。"},
                    {"lead": "按邮区查找", "text": "打开 HealthHub 或 Google 地图搜索“polyclinic near me”，即可看到离您最近的综合诊疗所与营业时间。"},
                    {"lead": "需要交通或看诊协助", "text": "可拨打护联中心 AIC 热线 1800 650 6060 询问。", "link_label": "查看求助电话", "link_route": "hotlines"},
                ],
                f"您常用的诊所是{tr_venue_text(saved_clinic, 'zh')}。您也可以在 HealthHub 或地图输入邮区号码查找最近的综合诊疗所。",
            ),
            "ms": (
                f"Mencari poliklinik terdekat, {greeting_name}",
                [
                    {"lead": "Klinik biasa anda", "text": f"Klinik dalam profil anda ialah {tr_venue_text(saved_clinic, 'ms')}. Bawa NRIC dan kad CHAS semasa melawat."},
                    {"lead": "Cari ikut poskod", "text": "Buka HealthHub atau Google Maps dan taip 'polyclinic near me' untuk melihat poliklinik terdekat serta waktu operasi."},
                    {"lead": "Perlukan bantuan pengangkutan?", "text": "Hubungi AIC di 1800 650 6060 untuk bantuan warga emas.", "link_label": "Lihat talian bantuan", "link_route": "hotlines"},
                ],
                f"Klinik biasa anda ialah {tr_venue_text(saved_clinic, 'ms')}. Anda juga boleh mencari 'polyclinic near me' di HealthHub atau Google Maps.",
            ),
            "ta": (
                f"அருகிலுள்ள பாலிகிளினிக் தகவல், {greeting_name}",
                [
                    {"lead": "உங்கள் வழக்கமான கிளினிக்", "text": f"உங்கள் சுயவிவர கிளினிக் {tr_venue_text(saved_clinic, 'ta')}. NRIC மற்றும் CHAS அட்டையை எடுத்துச் செல்லுங்கள்."},
                    {"lead": "அஞ்சல் குறியீடு மூலம் தேடுங்கள்", "text": "HealthHub அல்லது Google Maps-ல் 'polyclinic near me' எனத் தேடி அருகிலுள்ள பாலிகிளினிக் மற்றும் நேரத்தைப் பார்க்கலாம்."},
                    {"lead": "உதவி தேவையா?", "text": "மூத்தோர் உதவிக்கு AIC-ஐ 1800 650 6060-ல் அழைக்கலாம்.", "link_label": "உதவி எண்கள்", "link_route": "hotlines"},
                ],
                f"உங்கள் வழக்கமான கிளினிக் {tr_venue_text(saved_clinic, 'ta')}. அருகிலுள்ள கிளினிக்கை அறிய HealthHub அல்லது Google Maps-ல் தேடலாம்.",
            ),
        }[lang]
        return {
            "question": question,
            "heading": clinic_copy[0],
            "items": clinic_copy[1],
            "spoken_summary": clinic_copy[2],
            "show_benefits": False,
            "show_contacts": True,
            "source": "assistant",
        }

    # General everyday senior info: finding phone apps (TikTok, WhatsApp, HealthHub, etc.)
    app_help_match = bool(
        re.search(r"\b(?:tiktok|tikok|whatsapp|youtube|facebook|app\s+store|play\s+store|find\s+(?:the\s+)?\w+\s+app|where\s+(?:is|to\s+find)\s+.*app|on\s+my\s+phone)\b", q)
        or re.search(r"(?:找不到|怎么找|在哪里找).*(?:应用|软件|app|tiktok|whatsapp|微信)", q, re.IGNORECASE)
    )
    if app_help_match:
        lang = normalize_lang(language)
        app_copy = {
            "en": (
                f"How to find an app on your phone, {greeting_name}",
                [
                    {"lead": "Step 1: Search on your phone", "text": "Swipe down from the middle of your Home screen (iPhone) or swipe up to open the app list (Android) and type the app name like TikTok."},
                    {"lead": "Step 2: Check inside folders", "text": "Swipe left or right across your Home screen pages, or look inside folders like Social or Entertainment."},
                    {"lead": "Step 3: If it is not installed", "text": "Open the App Store (iPhone) or Google Play Store (Android), search the app name, and tap Get or Install."},
                ],
                "To find an app like TikTok, swipe down on iPhone or swipe up on Android and type its name in the search bar. If it is not there, check the App Store or Google Play Store.",
            ),
            "zh": (
                f"{greeting_name}，如何在手机上找到应用",
                [
                    {"lead": "第1步：在手机里搜索", "text": "在苹果手机主屏幕向下滑，或在安卓手机向上滑打开应用列表，然后输入应用名称（例如 TikTok）。"},
                    {"lead": "第2步：查看主屏幕或文件夹", "text": "左右滑动主屏幕页面，或点开“社交”“娱乐”等文件夹找找看。"},
                    {"lead": "第3步：如果还没安装", "text": "打开 App Store（苹果）或 Google Play 商店（安卓），搜索应用名称后点击“获取”或“安装”。"},
                ],
                "想找手机应用，可以在主屏幕滑动搜索并输入应用名字；如果找不到，可以到 App Store 或 Play 商店下载。",
            ),
            "ms": (
                f"Cara mencari aplikasi di telefon, {greeting_name}",
                [
                    {"lead": "Langkah 1: Cari di telefon", "text": "Leret ke bawah di skrin utama (iPhone) atau leret ke atas (Android) dan taip nama aplikasi seperti TikTok."},
                    {"lead": "Langkah 2: Semak folder", "text": "Leret ke kiri atau kanan halaman skrin utama, atau semak di dalam folder aplikasi."},
                    {"lead": "Langkah 3: Muat turun jika tiada", "text": "Buka App Store atau Google Play Store, cari nama aplikasi, dan tekan Pasang."},
                ],
                "Untuk mencari aplikasi seperti TikTok, leret skrin telefon dan taip namanya di ruang carian. Jika belum ada, muat turun di App Store atau Play Store.",
            ),
            "ta": (
                f"தொலைபேசியில் செயலியைக் கண்டறிவது எப்படி, {greeting_name}",
                [
                    {"lead": "படி 1: தொலைபேசியில் தேடுங்கள்", "text": "iPhone-ல் கீழே ஸ்வைப் செய்யவும் அல்லது Android-ல் மேலே ஸ்வைப் செய்து TikTok போன்ற செயலியின் பெயரைத் தேடுங்கள்."},
                    {"lead": "படி 2: கோப்புறைகளைப் பாருங்கள்", "text": "முகப்புத் திரையின் பக்கங்களை வலது அல்லது இடதுபுறம் ஸ்வைப் செய்து பாருங்கள்."},
                    {"lead": "படி 3: இல்லையென்றால் நிறுவுங்கள்", "text": "App Store அல்லது Google Play Store திறந்து செயலியைத் தேடி Install தட்டவும்."},
                ],
                "செயலியைக் கண்டறிய தொலைபேசித் தேடலில் அதன் பெயரைத் தட்டச்சு செய்யுங்கள். இல்லையென்றால் App Store அல்லது Play Store-ல் நிறுவலாம்.",
            ),
        }[lang]
        return {
            "question": question,
            "heading": app_copy[0],
            "items": app_copy[1],
            "spoken_summary": app_copy[2],
            "show_benefits": False,
            "show_contacts": False,
            "source": "assistant",
        }

    # General everyday senior info: grocery shopping lists & recipes (e.g., pandan cake)
    recipe_grocery_match = bool(
        re.search(r"\b(?:shopping\s+list|grocery\s+list|ingredients?|recipe|pandan\s+cake|bake|cook)\b", q)
        or re.search(r"(?:食谱|材料|购物清单|班兰蛋糕|怎么做|மளிகை|செய்முறை|தேவையானவை|रेसिपी|सामग्री)", q)
    )
    if recipe_grocery_match:
        lang = normalize_lang(language)
        if "pandan" in q or "班兰" in q:
            copy_map = {
                "en": (
                    "Pandan Cake Grocery List",
                    [
                        {"lead": "Fresh & pantry items", "text": "Fresh pandan leaves (about 10 leaves), cake flour (120g), 5 eggs, sugar (100g), and baking powder."},
                        {"lead": "Liquids & oil", "text": "Coconut milk (60ml), cooking or corn oil (50ml), and a pinch of salt + cream of tartar."},
                        {"lead": "Tip", "text": "If you want me to save 'Buy pandan cake ingredients' as a reminder, just say 'Add buy pandan cake ingredients to my to-do list.'", "link_label": "See To-Do List", "link_route": "todos"},
                    ],
                    "For pandan cake, you need fresh pandan leaves, cake flour, eggs, sugar, coconut milk, cooking oil, and a pinch of salt.",
                ),
                "zh": (
                    "班兰蛋糕采购清单",
                    [
                        {"lead": "主要食材", "text": "新鲜班兰叶（约10片）、低筋面粉（120克）、鸡蛋（5个）、细砂糖（100克）和泡打粉。"},
                        {"lead": "液体与油", "text": "椰浆（60毫升）、玉米油或食用油（50毫升）、少许盐。"},
                        {"lead": "小贴士", "text": "如需加入待办提醒，可以说“把买班兰蛋糕材料加入待办清单”。", "link_label": "查看待办清单", "link_route": "todos"},
                    ],
                    "做班兰蛋糕需要新鲜班兰叶、低筋面粉、鸡蛋、糖、椰浆、食用油和少许盐。",
                ),
                "ms": (
                    "Senarai Bahan Kek Pandan",
                    [
                        {"lead": "Bahan utama", "text": "Daun pandan segar (10 helai), tepung kek (120g), 5 biji telur, gula (100g), dan serbuk penaik."},
                        {"lead": "Santan & minyak", "text": "Santan (60ml), minyak masak atau minyak jagung (50ml), dan sedikit garam."},
                        {"lead": "Tip", "text": "Jika mahu simpan sebagai peringatan, sebut 'Ingatkan saya beli bahan kek pandan'.", "link_label": "Lihat Senarai Tugas", "link_route": "todos"},
                    ],
                    "Untuk kek pandan, anda perlukan daun pandan segar, tepung kek, telur, gula, santan, minyak masak dan sedikit garam.",
                ),
                "ta": (
                    f"பண்டான் கேக் பொருட்கள் பட்டியல், {greeting_name}",
                    [
                        {"lead": "முக்கிய பொருட்கள்", "text": "புதிய பண்டான் இலைகள் (10), கேக் மாவு (120g), 5 முட்டை, சர்க்கரை (100g), பேக்கிங் பவுடர்."},
                        {"lead": "தேங்காய்ப்பால் & எண்ணெய்", "text": "தேங்காய்ப்பால் (60ml), சமையல் எண்ணெய் (50ml), சிறிதளவு உப்பு."},
                        {"lead": "குறிப்பு", "text": "நினைவூட்டலாகச் சேர்க்க 'பண்டான் கேக் பொருட்கள் வாங்க நினைவூட்டு' எனச் சொல்லுங்கள்.", "link_label": "செய்ய வேண்டியவை", "link_route": "todos"},
                    ],
                    "பண்டான் கேக் செய்ய பண்டான் இலைகள், கேக் மாவு, முட்டை, சர்க்கரை, தேங்காய்ப்பால், எண்ணெய் மற்றும் உப்பு தேவை.",
                ),
            }[lang]
        else:
            copy_map = {
                "en": (
                    "Your Shopping List Helper",
                    [
                        {"lead": "Plan your items", "text": "Tell me the dish you want to cook (for example, pandan cake or chicken rice) and I can list the ingredients."},
                        {"lead": "Save a reminder", "text": "Say 'Remind me to buy groceries tomorrow' to add a shopping trip to your To-Do List.", "link_label": "See To-Do List", "link_route": "todos"},
                    ],
                    "Tell me what dish you are cooking and I can help list the ingredients, or say 'remind me to buy groceries' to save it to your To-Do List.",
                ),
                "zh": (
                    "买菜与食材小帮手",
                    [
                        {"lead": "列出所需食材", "text": "告诉我您想煮什么菜或做什么点心（例如班兰蛋糕），我可以帮您列出材料。"},
                        {"lead": "加入待办提醒", "text": "可以说“提醒我明天去买菜”，我会帮您记在待办清单里。", "link_label": "查看待办清单", "link_route": "todos"},
                    ],
                    "告诉我您想做什么菜，我可以帮您列出材料，也可以帮您把买菜加入待办清单。",
                ),
                "ms": (
                    "Pembantu Senarai Beli-belah",
                    [
                        {"lead": "Senaraikan bahan", "text": "Beritahu saya hidangan yang ingin dimasak (contohnya kek pandan) dan saya boleh senaraikan bahannya."},
                        {"lead": "Simpan peringatan", "text": "Sebut 'Ingatkan saya beli barang dapur esok' untuk simpan dalam Senarai Tugas.", "link_label": "Lihat Senarai Tugas", "link_route": "todos"},
                    ],
                    "Beritahu saya masakan yang anda mahu buat supaya saya dapat senaraikan bahannya.",
                ),
                "ta": (
                    "மளிகை பட்டியல் உதவி",
                    [
                        {"lead": "பொருட்களைப் பட்டியலிட", "text": "நீங்கள் சமைக்க விரும்பும் உணவைச் சொல்லுங்கள், தேவையான பொருட்களைச் சொல்கிறேன்."},
                        {"lead": "நினைவூட்டல் சேர்க்க", "text": "'நாளை மளிகை வாங்க நினைவூட்டு' எனச் சொன்னால் பட்டியலில் சேர்ப்பேன்.", "link_label": "செய்ய வேண்டியவை", "link_route": "todos"},
                    ],
                    "நீங்கள் சமைக்க விரும்பும் உணவைச் சொல்லுங்கள், தேவையான பொருட்களைச் சொல்கிறேன்.",
                ),
            }[lang]
        return {
            "question": question,
            "heading": copy_map[0],
            "items": copy_map[1],
            "spoken_summary": copy_map[2],
            "show_benefits": False,
            "show_contacts": False,
            "source": "assistant",
        }

    health_match = bool(
        re.search(
            r"\b(?:doctor|clinic|polyclinic|check[\s-]?up|checkup|health|medicine|pills?|appointment|todo|to-do|dental|dentist|blood\s+test)\b"
            r"|看病|体检|医生|诊所|吃药|拿药|牙科|看牙|医疗|医药|复诊|klinik|doktor|ubat|kesihatan|temujanji|மருத்துவ|மருந்து|பரிசோதனை|சந்திப்பு",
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
            r"support|government|govt|pension|senior|elderly|claim|cash|assistance|"
            r"hello|hi|hey|good\s+morning|good\s+afternoon|thanks?|thank\s+you|"
            r"manfaat|bantuan|baucar|duit|layak|terima\s+kasih|hai|selamat\s+pagi)\b"
            r"|福利|补助|补贴|津贴|优惠|好处|购物券|花红|保健储蓄|终身入息|建国一代|立国一代|乐龄|银发|帮忙|可以领|能领|可以拿|能拿|领钱|拿钱|什么钱|怎么领|怎么申请|有哪些|有什么|你好|早安|谢谢"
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


def _ocr_image_bytes(image_bytes: bytes) -> str:
    """Extract printed text locally using Windows built-in OCR when offline or Gemini fails."""
    if sys.platform != "win32" or not image_bytes:
        return ""
    try:
        with Image.open(io.BytesIO(image_bytes)) as probe:
            # Skip OCR on flat single-color synthetic test images
            if probe.getcolors(maxcolors=2) is not None:
                return ""
    except Exception:
        return ""

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            img_path = os.path.join(tmp_dir, "scan.jpg")
            with open(img_path, "wb") as fh:
                fh.write(image_bytes)
            ps_script = (
                "$ErrorActionPreference='Stop';"
                "Add-Type -AssemblyName System.Runtime.WindowsRuntime;"
                "$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime];"
                "$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime];"
                "$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime];"
                "$asTask=([System.WindowsRuntimeSystemExtensions].GetMethods()|Where-Object{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0];"
                "function AwaitOp($op,$t){$nt=$asTask.MakeGenericMethod($t).Invoke($null,@($op));$nt.Wait(-1)|Out-Null;return $nt.Result};"
                f"$file=AwaitOp ([Windows.Storage.StorageFile]::GetFileFromPathAsync('{img_path.replace(chr(39), chr(39)*2)}')) ([Windows.Storage.StorageFile]);"
                "$stream=AwaitOp ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream]);"
                "$dec=AwaitOp ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder]);"
                "$bmp=AwaitOp ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap]);"
                "$eng=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages();"
                "if($null -eq $eng){exit 0};"
                "$res=AwaitOp ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult]);"
                "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;"
                "$res.Lines|ForEach-Object{$_.Text}"
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
            )
            if proc.returncode == 0 and proc.stdout:
                lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
                return "\n".join(lines).strip()
    except Exception as exc:
        logger.debug("Local Windows OCR unavailable or failed: %s", exc)
    return ""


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
    ai_failed = False
    if client is not None and file_bytes:
        try:
            from google.genai import types

            lang_desc = LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES["en"])
            prompt = (
                f"Read this official letter, medical notice, bill, or screenshot for an elderly Singaporean and explain EVERY field strictly in {lang_desc}.\n"
                "CRITICAL RULES:\n"
                f"1. EVERY string value in the JSON MUST be translated completely into {lang_desc}. "
                "Do NOT copy English document headings or labels (such as 'Electricity Bill', 'Account Number', 'Total Amount Due', 'Due Date', 'From', 'Dated'), and do NOT write English sentences or greetings like 'Hello uncle/aunty' in 'in_short'.\n"
                "1b. NO English words may remain anywhere (steps, important, scam_check.note, key_info labels such as 'Total amount to pay', dates such as '12 October 2026') except brand names. Write dates as day-month-year in words, never '02-12, 2026'.\n"
                "2. Keep company/brand names, numeric amounts (e.g. $72.48), account numbers, phone numbers, URLs, and 'scam_check.status' accurate.\n"
                "3. Check carefully for scam signs (suspicious non-.gov.sg links, urgent threats, requests for bank PIN/OTP/Singpass).\n"
                "Return ONLY valid JSON with keys:\n"
                f'  "sender": string in {lang_desc} (keep Singapore clinic/hospital acronyms & utility brands accurate),\n'
                f'  "dated": date/period string formatted cleanly in {lang_desc},\n'
                f'  "letter_type": translated short type strictly in {lang_desc} (e.g., 电费账单 / 预约通知 / Bill / Notice),\n'
                f'  "in_short": 1 to 2 plain, warm sentences written completely in {lang_desc},\n'
                f'  "steps": array of 1 to 3 clear action steps written completely in {lang_desc},\n'
                f'  "important": short warning/deadline/amount string written completely in {lang_desc},\n'
                f'  "scam_check": {{"status": "safe"|"caution"|"warning", "label": string in {lang_desc}, "note": string in {lang_desc}}},\n'
                f'  "key_info": array of 2 to 4 {{"label": translated label in {lang_desc}, "value": translated/clear value in {lang_desc}}} pairs,\n'
                f'  "suggested_todo": {{"title": clean short action title in {lang_desc} with NO image filename like .jpg/.png, "due_date": string in {lang_desc}, "where": string in {lang_desc}, "frequency": string in {lang_desc}, "tags": []}}.\n'
            )
            contents: list[Any] = [prompt]
            if extracted_text:
                contents.append(extracted_text[:6000])
            else:
                img_payload = norm_image_bytes or file_bytes
                contents.append(types.Part.from_bytes(data=img_payload, mime_type="image/jpeg"))

            response = _generate_content_with_fallback(
                client,
                contents=contents,
            )
            raw_json = _clean_json_block(_extract_response_text(response))
            parsed = json.loads(raw_json)
            if isinstance(parsed, list) and len(parsed) == 1 and isinstance(parsed[0], dict):
                parsed = parsed[0]
            if isinstance(parsed, dict):
                if not parsed.get("in_short"):
                    for alias in ("summary", "overview", "explanation", "description"):
                        if isinstance(parsed.get(alias), str) and parsed[alias].strip():
                            parsed["in_short"] = parsed[alias].strip()
                            break
                if parsed.get("in_short"):
                    parsed.setdefault("sender", "Official Letter")
                    parsed.setdefault("dated", "Recent")
                    parsed.setdefault("letter_type", "Notice")
                    if isinstance(parsed.get("steps"), str) and parsed["steps"].strip():
                        parsed["steps"] = [parsed["steps"].strip()]
                    elif not isinstance(parsed.get("steps"), list) or not parsed["steps"]:
                        parsed["steps"] = [
                            "Keep this letter in a safe folder.",
                            "Ask a family member or call the helpline if unsure.",
                        ]
                    parsed.setdefault("important", "Check the date or payment deadline on the letter.")
                    scam_obj = parsed.get("scam_check")
                    if not isinstance(scam_obj, dict):
                        scam_obj = {}
                    if scam_obj.get("status") not in {"safe", "caution", "warning"}:
                        scam_obj["status"] = "caution"
                    scam_obj.setdefault("label", "Verify Before Acting")
                    scam_obj.setdefault("note", "Double-check phone numbers and official .gov.sg websites.")
                    parsed["scam_check"] = scam_obj
                    if not isinstance(parsed.get("key_info"), list) or not parsed["key_info"]:
                        parsed["key_info"] = [
                            {"label": "From", "value": parsed["sender"]},
                            {"label": "Dated", "value": parsed["dated"]},
                        ]
                    parsed = localize_letter_record(parsed, lang)
                    is_real_client = str(getattr(type(client), "__module__", "")).startswith("google.")
                    if is_real_client and not _letter_matches_target_lang(parsed, lang):
                        parsed = _repair_mixed_letter_fields(parsed, lang)
                    if preview_data_url:
                        parsed["preview_data_url"] = preview_data_url
                    if image_meta:
                        parsed["image_meta"] = image_meta
                    return parsed
            ai_failed = True
            logger.warning("Gemini letter analysis returned unexpected structure for %s.", filename or "upload")
        except Exception as exc:
            ai_failed = True
            logger.warning("Gemini letter analysis failed for %s: %s", filename or "upload", exc)

    if extracted_text:
        res = _parse_text_letter(extracted_text, filename or "Uploaded PDF", lang)
        res["preview_text"] = extracted_text[:2000]
        return res

    if norm_image_bytes:
        ocr_text = _ocr_image_bytes(norm_image_bytes)
        if len(re.findall(r"[A-Za-z0-9\u4e00-\u9fff]{2,}", ocr_text)) >= 2:
            res = _parse_text_letter(ocr_text, filename or "Uploaded Photo", lang)
            res["preview_text"] = ocr_text[:2000]
            if preview_data_url:
                res["preview_data_url"] = preview_data_url
            if image_meta:
                res["image_meta"] = image_meta
            return res

    size_label = (
        f"{image_meta['width']} × {image_meta['height']} px · {image_meta['format']}"
        if image_meta
        else None
    )
    retry_note_by_lang = {
        "en": (
            "Your letter photo is saved safely, but the system could not read printed text clearly from this image. "
            "Tap 'See the photo of the letter' to check it directly, or retake a brighter close-up photo."
        ),
        "zh": "您的信件照片已安全保存，但系统暂未能在图片中清晰识别到文字。请点击“查看信件照片”直接查看，或重拍更清晰明亮的近照。",
        "ms": "Foto surat anda disimpan dengan selamat, tetapi sistem belum dapat membaca teks pada gambar ini dengan jelas. Tekan 'Lihat gambar surat' atau ambil foto yang lebih terang dan jelas.",
        "ta": "உங்கள் கடிதப் படம் பாதுகாப்பாகச் சேமிக்கப்பட்டது, ஆனால் படத்தின் எழுத்துக்களைத் தெளிவாகப் படிக்க முடியவில்லை. 'கடிதப் படத்தைப் பார்' என்பதைத் தட்டவும் அல்லது தெளிவான வெளிச்சத்தில் மீண்டும் படம் எடுக்கவும்.",
    }
    retry_scam_by_lang = {
        "en": "Check that any link ends in .gov.sg or call ScamShield 1799 if unsure.",
        "zh": "请确认任何网址是否以 .gov.sg 结尾，如有疑问请致电反诈骗热线 1799。",
        "ms": "Pastikan sebarang pautan berakhir dengan .gov.sg atau hubungi ScamShield 1799 jika ragu-ragu.",
        "ta": "எந்த இணைப்பும் .gov.sg-ல் முடிகிறதா எனச் சரிபார்க்கவும் அல்லது ScamShield 1799-ஐ அழைக்கவும்.",
    }

    # Fallback when uploaded image has no detectable printed text
    offline_fallbacks = {
        "zh": {
            "dated": "今天",
            "letter_type": "已上传照片（需人工查看）",
            "in_short": retry_note_by_lang["zh"],
            "steps": [
                "点击下方的“查看信件照片”可放大查看您上传的信件。",
                "拨打信件上的热线电话，或点击“询问这封信”了解下一步该怎么做。",
                "将提醒加入待办清单，以免错过重要日期。",
            ],
            "important": "在核实寄件人身份前，切勿转账或透露您的 Singpass 验证码（OTP）。",
            "scam_check": {
                "status": "caution",
                "label": "建议人工核实",
                "note": retry_scam_by_lang["zh"],
            },
            "key_info": [
                {"label": "文件", "value": filename or "照片"},
                {"label": "图片信息", "value": size_label or "已保存照片"},
            ],
            "suggested_todo": {
                "title": "查看并跟进信件",
                "due_date": "本周",
                "where": "查看信件联系方式",
                "frequency": "一次性",
                "tags": ["信件"],
            },
        },
        "ms": {
            "dated": "Hari ini",
            "letter_type": "Foto dimuat naik (semakan manual)",
            "in_short": retry_note_by_lang["ms"],
            "steps": [
                "Tekan 'Lihat gambar surat' di bawah untuk melihat foto anda dengan lebih jelas.",
                "Hubungi talian pada surat atau tekan 'Tanya tentang surat ini' untuk semak langkah seterusnya.",
                "Tambah peringatan ke Senarai Tugas supaya tidak terlepas sebarang tarikh.",
            ],
            "important": "Jangan sekali-kali memindahkan wang atau berkongsi OTP Singpass sebelum mengesahkan pengirim.",
            "scam_check": {
                "status": "caution",
                "label": "Pengesahan Manual Disyorkan",
                "note": retry_scam_by_lang["ms"],
            },
            "key_info": [
                {"label": "Fail", "value": filename or "Foto"},
                {"label": "Butiran Imej", "value": size_label or "Foto disimpan"},
            ],
            "suggested_todo": {
                "title": "Semak dan susulan surat",
                "due_date": "Minggu ini",
                "where": "Semak maklumat surat",
                "frequency": "Sekali sahaja",
                "tags": ["Surat"],
            },
        },
        "ta": {
            "dated": "இன்று",
            "letter_type": "பதிவேற்றிய படம் (கைமுறை சரிபார்ப்பு)",
            "in_short": retry_note_by_lang["ta"],
            "steps": [
                "படத்தைத் தெளிவாகப் பார்க்க கீழே உள்ள 'கடிதப் படத்தைப் பார்' என்பதைத் தட்டவும்.",
                "கடிதத்தில் உள்ள எண்ணை அழைக்கவும் அல்லது அடுத்து செய்ய வேண்டியதை அறிய 'இதைப் பற்றி கேள்' என்பதைத் தட்டவும்.",
                "முக்கிய தேதியைத் தவறவிடாமல் இருக்க செய்ய வேண்டிய பட்டியலில் சேர்க்கவும்.",
            ],
            "important": "அனுப்புநரை உறுதிப்படுத்தாமல் பணம் அனுப்பவோ Singpass OTP பகிரவோ வேண்டாம்.",
            "scam_check": {
                "status": "caution",
                "label": "கைமுறை சரிபார்ப்பு பரிந்துரைக்கப்படுகிறது",
                "note": retry_scam_by_lang["ta"],
            },
            "key_info": [
                {"label": "கோப்பு", "value": filename or "படம்"},
                {"label": "பட விவரம்", "value": size_label or "படம் சேமிக்கப்பட்டது"},
            ],
            "suggested_todo": {
                "title": "கடிதத்தைச் சரிபார்த்து தொடர் நடவடிக்கை எடு",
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
        "letter_type": "Uploaded photo (manual review)",
        "in_short": retry_note_by_lang["en"],
        "steps": [
            "Tap 'See the photo of the letter' below to zoom in and view your uploaded photo clearly.",
            "Call the hotline on the letter or tap 'Ask about it' to check what to do next.",
            "Add a reminder to your To-Do List so you don't miss any date.",
        ],
        "important": "Never transfer money or share your Singpass OTP before verifying the sender.",
        "scam_check": {
            "status": "caution",
            "label": "Manual Verification Recommended",
            "note": retry_scam_by_lang["en"],
        },
        "key_info": [
            {"label": "File", "value": filename or "Photo"},
            {"label": "Image", "value": size_label or "Saved Photo"},
        ],
        "suggested_todo": {
            "title": "Review scanned letter",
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


_LETTER_TRANSLATION_CACHE: dict[tuple[str, str, bool], dict[str, Any]] = {}

_LETTER_TYPE_GROUPS: tuple[dict[str, str], ...] = (
    {"en": "Appointment notice", "zh": "预约通知", "ms": "Notis janji temu", "ta": "மருத்துவ சந்திப்பு"},
    {"en": "Clinic Notice", "zh": "诊所通知", "ms": "Notis Klinik", "ta": "கிளினிக் அறிவிப்பு"},
    {"en": "Hospital Notice", "zh": "医院通知", "ms": "Notis Hospital", "ta": "மருத்துவமனை அறிவிப்பு"},
    {"en": "Electricity Bill", "zh": "电费账单", "ms": "Bil Elektrik", "ta": "மின்சார கட்டண பில்"},
    {"en": "Water Bill", "zh": "水费账单", "ms": "Bil Air", "ta": "தண்ணீர் கட்டண பில்"},
    {"en": "Utilities Bill", "zh": "水电费账单", "ms": "Bil Utiliti", "ta": "பயன்பாட்டு கட்டண பில்"},
    {"en": "Utility Bill", "zh": "水电费账单", "ms": "Bil Utiliti", "ta": "பயன்பாட்டு கட்டண பில்"},
    {"en": "Gas Bill", "zh": "燃气费账单", "ms": "Bil Gas", "ta": "எரிவாயு பில்"},
    {"en": "Phone Bill", "zh": "电话费账单", "ms": "Bil Telefon", "ta": "தொலைபேசி கட்டண பில்"},
    {"en": "Mobile Bill", "zh": "手机账单", "ms": "Bil Telefon Bimbit", "ta": "மொபைல் கட்டண பில்"},
    {"en": "Medical Bill", "zh": "医疗账单", "ms": "Bil Perubatan", "ta": "மருத்துவ கட்டண பில்"},
    {"en": "Hospital Bill", "zh": "医院账单", "ms": "Bil Hospital", "ta": "மருத்துவமனை பில்"},
    {"en": "Clinic Bill", "zh": "诊所账单", "ms": "Bil Klinik", "ta": "கிளினிக் பில்"},
    {"en": "Invoice", "zh": "账单明细", "ms": "Invois", "ta": "கட்டண விவரம்"},
    {"en": "Payment Reminder", "zh": "付款提醒", "ms": "Peringatan Bayaran", "ta": "கட்டண நினைவூட்டல்"},
    {"en": "Reminder", "zh": "提醒通知", "ms": "Peringatan", "ta": "நினைவூட்டல்"},
    {"en": "Statement", "zh": "对账单", "ms": "Penyata", "ta": "அறிக்கை"},
    {"en": "Bill", "zh": "账单", "ms": "Bil", "ta": "கட்டணம்"},
    {"en": "Benefit notice", "zh": "福利补助通知", "ms": "Notis bantuan", "ta": "சலுகை அறிவிப்பு"},
    {"en": "Potential Scam Warning", "zh": "疑似诈骗警示", "ms": "Amaran Penipuan", "ta": "மோசடி எச்சரிக்கை"},
    {"en": "Official letter", "zh": "正式信件", "ms": "Surat rasmi", "ta": "அதிகாரப்பூர்வ கடிதம்"},
    {"en": "Notice", "zh": "通知", "ms": "Notis", "ta": "அறிவிப்பு"},
    {"en": "Scanned Letter", "zh": "扫描信件", "ms": "Surat Diimbas", "ta": "ஸ்கேன் செய்த கடிதம்"},
    {"en": "Uploaded photo (offline preview)", "zh": "已上传照片（离线预览）", "ms": "Foto dimuat naik (pratonton luar talian)", "ta": "பதிவேற்றிய படம் (ஆஃப்லைன் முன்னோட்டம்)"},
    {"en": "Uploaded photo (manual review)", "zh": "已上传照片（需人工查看）", "ms": "Foto dimuat naik (semakan manual)", "ta": "பதிவேற்றிய படம் (கைமுறை சரிபார்ப்பு)"},
)

_LETTER_SENTENCE_GROUPS: tuple[dict[str, str], ...] = (
    {
        "en": "Read the summary carefully and check the date or amount listed.",
        "zh": "仔细阅读摘要并核对日期或金额。",
        "ms": "Baca ringkasan dengan teliti dan semak tarikh atau jumlah tertera.",
        "ta": "சுருக்கத்தைப் படித்து தேதி அல்லது தொகையைச் சரிபார்க்கவும்.",
    },
    {
        "en": "Bring your NRIC and this letter if you need to visit a counter.",
        "zh": "如需前往柜台办理，请携带身份证和此信件。",
        "ms": "Bawa NRIC dan surat ini jika perlu ke kaunter.",
        "ta": "நேரில் செல்ல நேர்ந்தால் NRIC மற்றும் இக்கடிதத்தை எடுத்துச் செல்லவும்.",
    },
    {
        "en": "Tap 'Add to To-Do' below if you want a reminder.",
        "zh": "如需提醒，可点击下方“加入待办”。",
        "ms": "Tekan 'Tambah ke Senarai Tugas' di bawah jika mahu peringatan.",
        "ta": "நினைவூட்டலுக்குக் கீழே உள்ள 'செய்ய வேண்டியதில் சேர்' என்பதைத் தட்டவும்.",
    },
    {
        "en": "Read this carefully or ask a trusted family member to double-check.",
        "zh": "请仔细阅读信件内容，或请信任的家人帮您再核对一次。",
        "ms": "Baca surat ini dengan teliti atau minta ahli keluarga yang dipercayai menyemaknya.",
        "ta": "இக்கடிதத்தைக் கவனமாகப் படிக்கவும் அல்லது நம்பகமான குடும்ப உறுப்பினரிடம் சரிபார்க்கவும்.",
    },
    {
        "en": "Keep this letter in a safe folder.",
        "zh": "请将这封信保存在安全的地方。",
        "ms": "Simpan surat ini di tempat yang selamat.",
        "ta": "இக்கடிதத்தைப் பாதுகாப்பான கோப்பில் வைத்திருக்கவும்.",
    },
    {
        "en": "Ask a family member or call the helpline if unsure.",
        "zh": "如有疑问，请询问家人或致电咨询热线。",
        "ms": "Tanya ahli keluarga atau hubungi talian bantuan jika kurang pasti.",
        "ta": "சந்தேகம் இருந்தால் குடும்பத்தினரிடம் கேட்கவும் அல்லது உதவி எண்ணை அழைக்கவும்.",
    },
    {
        "en": "Check any deadline or official phone number shown on the letter.",
        "zh": "请核对信件上的截止日期和官方联系电话。",
        "ms": "Semak tarikh akhir dan nombor rasmi pada surat.",
        "ta": "கடிதத்தில் உள்ள கடைசி தேதி மற்றும் அதிகாரப்பூர்வ எண்ணைச் சரிபார்க்கவும்.",
    },
    {
        "en": "Check the date or payment deadline on the letter.",
        "zh": "请核对信件上的日期或付款截止日期。",
        "ms": "Semak tarikh atau tarikh akhir pembayaran pada surat.",
        "ta": "கடிதத்தில் உள்ள தேதி அல்லது கட்டணக் கடைசித் தேதியைச் சரிபார்க்கவும்.",
    },
    {
        "en": "Check if there is a due date or payment amount mentioned.",
        "zh": "请确认信件中是否有到期日或需缴付的金额。",
        "ms": "Semak sama ada terdapat tarikh akhir atau jumlah bayaran dinyatakan.",
        "ta": "கடிதத்தில் கடைசி தேதி அல்லது கட்டணத் தொகை உள்ளதா எனச் சரிபார்க்கவும்.",
    },
    {
        "en": "Check letter contact",
        "zh": "查看信件联系方式",
        "ms": "Semak maklumat surat",
        "ta": "கடிதத் தொடர்பைச் சரிபார்",
    },
    {
        "en": "Text extracted from your letter.",
        "zh": "已识别您信件中的文字。",
        "ms": "Teks berjaya dibaca daripada surat anda.",
        "ta": "உங்கள் கடிதத்திலிருந்து எழுத்துக்கள் படிக்கப்பட்டன.",
    },
    {
        "en": "Verify Before Acting",
        "zh": "行动前请核实",
        "ms": "Sahkan Sebelum Bertindak",
        "ta": "செயல்படும் முன் சரிபார்க்கவும்",
    },
    {
        "en": "Double-check phone numbers and official .gov.sg websites.",
        "zh": "请仔细核对联系电话和官方 .gov.sg 网站。",
        "ms": "Semak semula nombor telefon dan laman web rasmi .gov.sg.",
        "ta": "தொலைபேசி எண்கள் மற்றும் அதிகாரப்பூர்வ .gov.sg இணையதளங்களைச் சரிபார்க்கவும்.",
    },
    {
        "en": "High Scam Risk — Do Not Click",
        "zh": "高风险诈骗——切勿点击",
        "ms": "Risiko Penipuan Tinggi — Jangan Tekan",
        "ta": "அதிக மோசடி ஆபத்து — கிளிக் செய்யாதீர்கள்",
    },
    {
        "en": "Detected urgent verification or suspicious link / OTP request. Call ScamShield 1799.",
        "zh": "检测到紧急验证或可疑链接/OTP请求，请致电反诈骗热线 1799。",
        "ms": "Mengesan permintaan pengesahan segera atau pautan/OTP mencurigakan. Hubungi ScamShield 1799.",
        "ta": "அவசர சரிபார்ப்பு அல்லது சந்தேகமான இணைப்பு / OTP கோரிக்கை உள்ளது. ScamShield 1799-ஐ அழைக்கவும்.",
    },
    {
        "en": "Looks Like Clinic Notice",
        "zh": "看似诊所/医院通知",
        "ms": "Kelihatan Seperti Notis Klinik",
        "ta": "கிளினிக் அறிவிப்பு போல் உள்ளது",
    },
    {
        "en": "Verify clinic phone number on HealthHub before calling.",
        "zh": "拨打前请核对 HealthHub 官方诊所电话。",
        "ms": "Sahkan nombor klinik di HealthHub sebelum menelefon.",
        "ta": "அழைப்பதற்கு முன் HealthHub-ல் கிளினிக் எண்ணைச் சரிபார்க்கவும்.",
    },
    {
        "en": "Verify Billing Party",
        "zh": "核实收款机构",
        "ms": "Sahkan Pihak Bil",
        "ta": "பில் அனுப்புநரைச் சரிபார்க்கவும்",
    },
    {
        "en": "Pay only via official AXS, clinic counter, or verified PayNow UEN.",
        "zh": "请仅通过官方 AXS、柜台或核实后的 PayNow 付款。",
        "ms": "Bayar hanya melalui AXS rasmi, kaunter klinik atau PayNow UEN sah.",
        "ta": "அதிகாரப்பூர்வ AXS, கவுண்டர் அல்லது PayNow UEN மூலம் மட்டுமே செலுத்தவும்.",
    },
    {
        "en": "Benefit / Voucher Notice",
        "zh": "福利与购物券通知",
        "ms": "Notis Bantuan / Baucar",
        "ta": "சலுகை / வவுச்சர் அறிவிப்பு",
    },
    {
        "en": "Official Singapore benefits only use .gov.sg links and Singpass.",
        "zh": "新加坡官方福利仅使用 .gov.sg 网址及 Singpass。",
        "ms": "Bantuan rasmi hanya guna pautan .gov.sg dan Singpass.",
        "ta": "அரசு சலுகைகள் .gov.sg மற்றும் Singpass மட்டுமே பயன்படுத்தும்.",
    },
    {
        "en": "Verify Sender",
        "zh": "请核实寄件人",
        "ms": "Sahkan Pengirim",
        "ta": "அனுப்புநரைச் சரிபார்க்கவும்",
    },
    {
        "en": "Check official .gov.sg or hotline numbers before replying.",
        "zh": "回复前请核对 .gov.sg 官方网站或热线电话。",
        "ms": "Semak nombor rasmi atau laman .gov.sg sebelum membalas.",
        "ta": "பதிலளிக்கும் முன் .gov.sg அல்லது அதிகாரப்பூர்வ எண்ணைச் சரிபார்க்கவும்.",
    },
    {
        "en": "Manual Verification Recommended",
        "zh": "建议人工核对确认",
        "ms": "Semakan Manual Disyorkan",
        "ta": "கைமுறை சரிபார்ப்பு பரிந்துரைக்கப்படுகிறது",
    },
    {
        "en": "Check that any link ends in .gov.sg or call ScamShield 1799 if unsure.",
        "zh": "请确认任何网址是否以 .gov.sg 结尾，如有疑问请致电反诈骗热线 1799。",
        "ms": "Pastikan sebarang pautan berakhir dengan .gov.sg atau hubungi ScamShield 1799 jika ragu-ragu.",
        "ta": "எந்த இணைப்பும் .gov.sg-ல் முடிகிறதா எனச் சரிபார்க்கவும் அல்லது ScamShield 1799-ஐ அழைக்கவும்.",
    },
    {
        "en": "Verified",
        "zh": "已核实",
        "ms": "Disahkan",
        "ta": "சரிபார்க்கப்பட்டது",
    },
)

_KEY_INFO_LABEL_GROUPS: tuple[dict[str, str], ...] = (
    {"en": "From", "zh": "来自", "ms": "Daripada", "ta": "அனுப்புநர்"},
    {"en": "Dated", "zh": "日期", "ms": "Tarikh", "ta": "தேதி"},
    {"en": "Date", "zh": "日期", "ms": "Tarikh", "ta": "தேதி"},
    {"en": "Due Date", "zh": "截止付款日期", "ms": "Tarikh Akhir Bayaran", "ta": "கடைசி தேதி"},
    {"en": "Payment Due", "zh": "应付截止日", "ms": "Tarikh Akhir Bayaran", "ta": "செலுத்த வேண்டிய தேதி"},
    {"en": "Billing Period", "zh": "账单周期", "ms": "Tempoh Bil", "ta": "கட்டண காலம்"},
    {"en": "Bill Period", "zh": "账单周期", "ms": "Tempoh Bil", "ta": "கட்டண காலம்"},
    {"en": "Statement Date", "zh": "账单日期", "ms": "Tarikh Penyata", "ta": "அறிக்கை தேதி"},
    {"en": "Account Number", "zh": "账户号码", "ms": "Nombor Akaun", "ta": "கணக்கு எண்"},
    {"en": "Account No", "zh": "账户号码", "ms": "No. Akaun", "ta": "கணக்கு எண்"},
    {"en": "Account No.", "zh": "账户号码", "ms": "No. Akaun", "ta": "கணக்கு எண்"},
    {"en": "Total amount to pay", "zh": "应付总额", "ms": "Jumlah perlu dibayar", "ta": "செலுத்த வேண்டிய மொத்தத் தொகை"},
    {"en": "Total to pay", "zh": "应付总额", "ms": "Jumlah perlu dibayar", "ta": "செலுத்த வேண்டிய மொத்தத் தொகை"},
    {"en": "Total Amount Due", "zh": "应付总额", "ms": "Jumlah Perlu Dibayar", "ta": "செலுத்த வேண்டிய மொத்தத் தொகை"},
    {"en": "Total Amount", "zh": "总金额", "ms": "Jumlah Keseluruhan", "ta": "மொத்தத் தொகை"},
    {"en": "Total Bill", "zh": "账单总额", "ms": "Jumlah Bil", "ta": "மொத்த பில்"},
    {"en": "Amount Due", "zh": "应付金额", "ms": "Jumlah Perlu Dibayar", "ta": "செலுத்த வேண்டிய தொகை"},
    {"en": "Amount Payable", "zh": "应付金额", "ms": "Jumlah Perlu Dibayar", "ta": "செலுத்த வேண்டிய தொகை"},
    {"en": "Current Charges", "zh": "本期费用", "ms": "Caj Semasa", "ta": "தற்போதைய கட்டணம்"},
    {"en": "Previous Balance", "zh": "上期余额", "ms": "Baki Terdahulu", "ta": "முந்தைய நிலுவை"},
    {"en": "Balance", "zh": "余额", "ms": "Baki", "ta": "நிலுவை"},
    {"en": "Subtotal", "zh": "小计", "ms": "Jumlah Kecil", "ta": "கூட்டுத்தொகை"},
    {"en": "GST", "zh": "消费税 (GST)", "ms": "GST", "ta": "GST வரி"},
    {"en": "Total", "zh": "总额", "ms": "Jumlah", "ta": "மொத்தம்"},
    {"en": "Usage", "zh": "用量", "ms": "Penggunaan", "ta": "பயன்பாடு"},
    {"en": "Meter Reading", "zh": "电表读数", "ms": "Bacaan Meter", "ta": "மீட்டர் அளவு"},
    {"en": "Customer Name", "zh": "客户姓名", "ms": "Nama Pelanggan", "ta": "வாடிக்கையாளர் பெயர்"},
    {"en": "Customer", "zh": "客户", "ms": "Pelanggan", "ta": "வாடிக்கையாளர்"},
    {"en": "Service Address", "zh": "服务地址", "ms": "Alamat Perkhidmatan", "ta": "சேவை முகவரி"},
    {"en": "When", "zh": "时间", "ms": "Bila", "ta": "எப்போது"},
    {"en": "Time", "zh": "时间", "ms": "Masa", "ta": "நேரம்"},
    {"en": "Amount", "zh": "金额", "ms": "Jumlah", "ta": "தொகை"},
    {"en": "File", "zh": "文件", "ms": "Fail", "ta": "கோப்பு"},
    {"en": "Image", "zh": "图片", "ms": "Gambar", "ta": "படம்"},
    {"en": "Type of letter", "zh": "信件类型", "ms": "Jenis surat", "ta": "கடித வகை"},
    {"en": "Location", "zh": "地点", "ms": "Lokasi", "ta": "இடம்"},
    {"en": "Where", "zh": "地点", "ms": "Di mana", "ta": "எங்கே"},
    {"en": "Clinic", "zh": "诊所", "ms": "Klinik", "ta": "கிளினிக்"},
    {"en": "Hospital", "zh": "医院", "ms": "Hospital", "ta": "மருத்துவமனை"},
    {"en": "Polyclinic", "zh": "综合诊疗所", "ms": "Poliklinik", "ta": "பாலிகிளினிக்"},
    {"en": "Department", "zh": "科室", "ms": "Jabatan", "ta": "துறை"},
    {"en": "Doctor", "zh": "医生", "ms": "Doktor", "ta": "மருத்துவர்"},
    {"en": "Appointment Date", "zh": "预约日期", "ms": "Tarikh Temujanji", "ta": "சந்திப்பு தேதி"},
    {"en": "Appointment Time", "zh": "预约时间", "ms": "Masa Temujanji", "ta": "சந்திப்பு நேரம்"},
    {"en": "Queue Number", "zh": "排队号码", "ms": "Nombor Giliran", "ta": "வரிசை எண்"},
    {"en": "Hotline", "zh": "热线电话", "ms": "Talian Bantuan", "ta": "உதவி எண்"},
    {"en": "Phone", "zh": "电话", "ms": "Telefon", "ta": "தொலைபேசி"},
    {"en": "Deadline", "zh": "截止日期", "ms": "Tarikh akhir", "ta": "கடைசி தேதி"},
    {"en": "Contact", "zh": "联系方式", "ms": "Hubungan", "ta": "தொடர்பு"},
    {"en": "Reference", "zh": "参考编号", "ms": "Rujukan", "ta": "குறிப்பு எண்"},
    {"en": "Patient", "zh": "病人姓名", "ms": "Pesakit", "ta": "நோயாளி"},
)


def _lookup_group_translation(
    raw: str,
    groups: tuple[dict[str, str], ...],
    lang: str,
) -> str | None:
    clean = (raw or "").strip()
    if not clean:
        return None
    low = clean.lower()
    for grp in groups:
        for val in grp.values():
            if val.strip().lower() == low:
                return grp.get(lang) or grp["en"]
    return None


_MONTHS_EN = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3, "apr": 4, "april": 4,
    "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7, "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9, "oct": 10, "october": 10, "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}
_MONTH_NAMES_FULL: dict[str, tuple[str, ...]] = {
    "en": ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
    "ms": ("Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September", "Oktober", "November", "Disember"),
    "ta": ("ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"),
}
_MONTH_RE = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
_DATE_TOKEN_RE = (
    r"(?:(?P<d1>\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(?P<m1>" + _MONTH_RE + r")\b\.?(?:,?\s*(?P<y1>\d{4}))?"
    r"|(?P<d2>\d{1,2})[-/.](?P<m2>\d{1,2})(?:[-/.]|,\s*)(?P<y2>\d{4}))"
)


def _fmt_long_date(day: int, month: int, year: str | None, lang: str) -> str:
    if not 1 <= month <= 12:
        return f"{day}-{month}" + (f"-{year}" if year else "")
    if lang == "zh":
        return (f"{year}年" if year else "") + f"{month}月{day}日"
    names = _MONTH_NAMES_FULL.get(lang) or _MONTH_NAMES_FULL["en"]
    return f"{day} {names[month - 1]}" + (f" {year}" if year else "")


def _localize_dates_in_text(text: str, lang: str) -> str:
    """Turn '12 October 2026', '02-12-2026' or '02-12, 2026' (day-month-year, Singapore style) into a clear localized long date."""
    if not text:
        return text

    def one(m: re.Match[str]) -> str:
        if m.group("d1"):
            if lang == "en":
                return m.group(0)
            return _fmt_long_date(int(m.group("d1")), _MONTHS_EN[m.group("m1").lower().rstrip(".")], m.group("y1"), lang)
        return _fmt_long_date(int(m.group("d2")), int(m.group("m2")), m.group("y2"), lang)

    range_re = re.compile(rf"(?P<a>{_DATE_TOKEN_RE.replace('(?P<d1>', '(?P<d1a>').replace('(?P<m1>', '(?P<m1a>').replace('(?P<y1>', '(?P<y1a>').replace('(?P<d2>', '(?P<d2a>').replace('(?P<m2>', '(?P<m2a>').replace('(?P<y2>', '(?P<y2a>')}) *(?:to|until|till|-|–|—) *(?P<b>{_DATE_TOKEN_RE})", re.IGNORECASE)

    def rng(m: re.Match[str]) -> str:
        left = m.group("a")
        right = m.group("b")
        l_loc = _DATE_RE.sub(one, left)
        r_loc = _DATE_RE.sub(one, right)
        if lang == "zh":
            return f"{l_loc} 至 {r_loc}"
        if lang == "ms":
            return f"{l_loc} hingga {r_loc}"
        if lang == "ta":
            return f"{l_loc} முதல் {r_loc} வரை"
        return f"{l_loc} to {r_loc}"

    out = text if lang == "en" else range_re.sub(rng, text)
    return _DATE_RE.sub(one, out)


_DATE_RE = re.compile(_DATE_TOKEN_RE, re.IGNORECASE)

_BILL_KIND: dict[str, dict[str, str]] = {
    "electricity": {"zh": "电费账单", "ms": "bil elektrik", "ta": "மின்சாரக் கட்டண பில்"},
    "water": {"zh": "水费账单", "ms": "bil air", "ta": "தண்ணீர்க் கட்டண பில்"},
    "gas": {"zh": "煤气费账单", "ms": "bil gas", "ta": "எரிவாயுக் கட்டண பில்"},
    "utility": {"zh": "水电费账单", "ms": "bil utiliti", "ta": "பயன்பாட்டுக் கட்டண பில்"},
    "utilities": {"zh": "水电费账单", "ms": "bil utiliti", "ta": "பயன்பாட்டுக் கட்டண பில்"},
    "phone": {"zh": "电话费账单", "ms": "bil telefon", "ta": "தொலைபேசிக் கட்டண பில்"},
}
_USAGE_KIND: dict[str, dict[str, str]] = {
    "electricity": {"zh": "用电量", "ms": "penggunaan elektrik", "ta": "மின்சாரப் பயன்பாடு"},
    "water": {"zh": "用水量", "ms": "penggunaan air", "ta": "தண்ணீர்ப் பயன்பாடு"},
    "gas": {"zh": "用气量", "ms": "penggunaan gas", "ta": "எரிவாயுப் பயன்பாடு"},
}
_PERIOD_WORD: dict[str, dict[str, str]] = {
    "this month": {"zh": "本月", "ms": "bulan ini", "ta": "இந்த மாத"},
    "last month": {"zh": "上个月", "ms": "bulan lepas", "ta": "கடந்த மாத"},
}


def _translate_bill_sentence(text: str, lang: str) -> str | None:
    """Whole-sentence offline translations for the most common bill/notice lines (no word-by-word salad)."""
    if lang not in ("zh", "ms", "ta"):
        return None
    t = re.sub(r"\s+", " ", (text or "").strip())
    if not t:
        return None
    amt_re = r"(?P<amt>(?:S?\$)\s?\d[\d,]*(?:\.\d{2})?)"

    m = re.match(rf"^please pay {amt_re} by (?P<date>.+?) to avoid (?:any )?(?:interruption|disconnection|late (?:fees?|charges?))\.?$", t, re.IGNORECASE)
    if m:
        d = _localize_dates_in_text(m.group("date"), lang)
        a = m.group("amt")
        return {
            "zh": f"请在 {d} 前缴付 {a}，以免服务中断。",
            "ms": f"Sila bayar {a} sebelum {d} untuk mengelakkan gangguan perkhidmatan.",
            "ta": f"சேவை தடைபடாமல் இருக்க {d} தேதிக்குள் {a} செலுத்தவும்.",
        }[lang]

    m = re.match(r"^pay the bill (?:before|by) (?P<date>.+?)\.?$", t, re.IGNORECASE)
    if m:
        d = _localize_dates_in_text(m.group("date"), lang)
        return {
            "zh": f"请在 {d} 前缴付账单。",
            "ms": f"Bayar bil sebelum {d}.",
            "ta": f"{d} தேதிக்கு முன் பில்லைச் செலுத்தவும்.",
        }[lang]

    m = re.match(rf"^check (?:that )?your bill amount is {amt_re}\.?$", t, re.IGNORECASE)
    if m:
        a = m.group("amt")
        return {
            "zh": f"请核对账单金额为 {a}。",
            "ms": f"Semak jumlah bil anda ialah {a}.",
            "ta": f"உங்கள் பில் தொகை {a} என்பதைச் சரிபார்க்கவும்.",
        }[lang]

    if re.match(r"^keep this (?:paper|letter|bill) safe (?:after|once you have paid|after paying)(?: payment)?\.?$", t, re.IGNORECASE):
        return {
            "zh": "付款后请妥善保管此信件。",
            "ms": "Simpan surat ini dengan selamat selepas pembayaran.",
            "ta": "கட்டணம் செலுத்திய பிறகு இந்தக் கடிதத்தைப் பாதுகாப்பாக வைக்கவும்.",
        }[lang]

    m = re.match(
        rf"^(?:hello )?uncle\s*/\s*aunt(?:y|ie),?\s*your (?P<kind>electricity|water|gas|utility|utilities|phone) bill for (?P<per>this month|last month) is ready\.?\s*"
        rf"please (?:remember to )?pay {amt_re} (?:before|by) (?:the )?(?P<date>.+?)\.?$",
        t,
        re.IGNORECASE,
    )
    if m:
        kind = _BILL_KIND[m.group("kind").lower()][lang]
        per = _PERIOD_WORD[m.group("per").lower()][lang]
        date_raw = m.group("date")
        if not re.search(r"\d{4}", date_raw):
            date_loc = _localize_dates_in_text(date_raw, lang)
        else:
            date_loc = _localize_dates_in_text(date_raw, lang)
        a = m.group("amt")
        return {
            "zh": f"安哥/安娣，您{per}的{kind}已出。请在 {date_loc} 前缴付 {a}。",
            "ms": f"Pak Cik/Mak Cik, {kind} anda untuk {per} sudah sedia. Sila bayar {a} sebelum {date_loc}.",
            "ta": f"மாமா/அத்தை, {per} {kind} தயாராக உள்ளது. {date_loc} தேதிக்கு முன் {a} செலுத்த நினைவில் கொள்ளுங்கள்.",
        }[lang]

    m = re.match(
        r"^this is a (?:normal|regular|standard) (?P<kind>electricity|water|gas|utility|utilities|phone) bill(?: showing your (?P<res>electricity|water|gas) usage and charges)?\.?$",
        t,
        re.IGNORECASE,
    )
    if m:
        kind = _BILL_KIND[m.group("kind").lower()][lang]
        res = (m.group("res") or "").lower()
        if res:
            usage = _USAGE_KIND[res][lang]
            return {
                "zh": f"这是一份正常的{kind}，列出您的{usage}和费用。",
                "ms": f"Ini ialah {kind} biasa yang menunjukkan {usage} dan caj anda.",
                "ta": f"இது உங்கள் {usage} மற்றும் கட்டணங்களைக் காட்டும் சாதாரண {kind}.",
            }[lang]
        return {
            "zh": f"这是一份正常的{kind}。",
            "ms": f"Ini ialah {kind} biasa.",
            "ta": f"இது ஒரு சாதாரண {kind}.",
        }[lang]
    return None



def _translate_letter_snippet_offline(text: str, lang: str) -> str:
    """Deterministically translate common letter phrases/venues/dates into target language."""
    clean = (text or "").strip()
    if not clean:
        return clean
    for grp_table in (_LETTER_SENTENCE_GROUPS, _LETTER_TYPE_GROUPS, _KEY_INFO_LABEL_GROUPS):
        exact = _lookup_group_translation(clean, grp_table, lang)
        if exact:
            return exact

    whole = _translate_bill_sentence(clean, lang)
    if whole:
        return whole
    clean = _localize_dates_in_text(clean, lang)

    if lang == "en":
        snippet = tr_inline_terms(clean, lang)
        snippet = tr_todo_text(snippet, lang)
        snippet = re.sub(r"\b(?:sampai|hingga)\b", "to", snippet, flags=re.IGNORECASE)
        return re.sub(r"\s{2,}", " ", snippet).strip()

    snippet = clean
    month_num = {
        "jan": "1", "january": "1", "feb": "2", "february": "2", "mar": "3", "march": "3",
        "apr": "4", "april": "4", "may": "5", "jun": "6", "june": "6",
        "jul": "7", "july": "7", "aug": "8", "august": "8", "sep": "9", "sept": "9", "september": "9",
        "oct": "10", "october": "10", "nov": "11", "november": "11", "dec": "12", "december": "12",
    }
    month_ms = {
        "1": "Jan", "2": "Feb", "3": "Mac", "4": "Apr", "5": "Mei", "6": "Jun",
        "7": "Jul", "8": "Ogos", "9": "Sep", "10": "Okt", "11": "Nov", "12": "Dis",
    }
    month_ta = {
        "1": "ஜன", "2": "பிப்", "3": "மார்", "4": "ஏப்", "5": "மே", "6": "ஜூன்",
        "7": "ஜூலை", "8": "ஆக", "9": "செப்", "10": "அக்", "11": "நவ", "12": "டிச",
    }

    def _fmt_mdy(m: re.Match[str]) -> str:
        mo = month_num.get(m.group(1).lower(), m.group(1))
        day, yr = int(m.group(2)), m.group(3)
        if lang == "zh":
            return f"{yr}年{mo}月{day}日"
        if lang == "ms":
            return f"{day} {month_ms.get(mo, mo)} {yr}"
        return f"{day} {month_ta.get(mo, mo)} {yr}"

    snippet = re.sub(
        r"\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+(\d{1,2}),?\s+(\d{4})\b",
        _fmt_mdy,
        snippet,
        flags=re.IGNORECASE,
    )

    replacements: tuple[tuple[str, Any], ...] = (
        (
            r"\bfast\s+for\s+(\d+)\s*hours?\s*(?:before\s+)?",
            {
                "zh": lambda m: f"检查前请空腹 {m.group(1)} 小时 ",
                "ms": lambda m: f"berpuasa {m.group(1)} jam sebelum ",
                "ta": lambda m: f"பரிசோதனைக்கு முன் {m.group(1)} மணி நேரம் உண்ணாவிரதம் ",
            }[lang],
        ),
        (
            r"\bfast\s+after\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)",
            {
                "zh": lambda m: f"{m.group(1)} 后请勿进食",
                "ms": lambda m: f"berpuasa selepas {m.group(1)}",
                "ta": lambda m: f"{m.group(1)} பிறகு உண்ண வேண்டாம்",
            }[lang],
        ),
        (
            r"\barrive\s+(\d+)\s*mins?\s+early\b",
            {
                "zh": lambda m: f"请提前 {m.group(1)} 分钟到达",
                "ms": lambda m: f"tiba {m.group(1)} minit lebih awal",
                "ta": lambda m: f"{m.group(1)} நிமிடம் முன்னதாக வரவும்",
            }[lang],
        ),
        (
            r"\byour total electricity bill to pay is\b",
            {
                "zh": lambda _m: "您本次需缴付的电费总额为",
                "ms": lambda _m: "jumlah bil elektrik yang perlu dibayar ialah",
                "ta": lambda _m: "செலுத்த வேண்டிய மொத்த மின் கட்டணம்",
            }[lang],
        ),
        (
            r"\byour total water bill to pay is\b",
            {
                "zh": lambda _m: "您本次需缴付的水费总额为",
                "ms": lambda _m: "jumlah bil air yang perlu dibayar ialah",
                "ta": lambda _m: "செலுத்த வேண்டிய மொத்த தண்ணீர் கட்டணம்",
            }[lang],
        ),
        (
            r"\byour total bill to pay is\b",
            {
                "zh": lambda _m: "您本次需缴付的账单总额为",
                "ms": lambda _m: "jumlah bil yang perlu dibayar ialah",
                "ta": lambda _m: "செலுத்த வேண்டிய மொத்த கட்டணம்",
            }[lang],
        ),
    )
    for pat, repl_fn in replacements:
        snippet = re.sub(pat, repl_fn, snippet, flags=re.IGNORECASE)

    snippet = tr_inline_terms(snippet, lang)
    snippet = tr_todo_text(snippet, lang)

    # Sort multi-word phrases before single words so "total amount due" is matched before "amount due".
    static_terms: tuple[tuple[str, dict[str, str]], ...] = (
        (r"\bhello\s+uncle\s*/\s*aunt(?:y|ie),?\s*", {"zh": "安哥/安娣您好，", "ms": "Helo Pak Cik/Mak Cik, ", "ta": "வணக்கம் மாமா/அத்தை, "}),
        (r"\btotal amount due\b", {"zh": "应付总额", "ms": "jumlah perlu dibayar", "ta": "செலுத்த வேண்டிய மொத்தத் தொகை"}),
        (r"\btotal amount\b", {"zh": "总金额", "ms": "jumlah keseluruhan", "ta": "மொத்தத் தொகை"}),
        (r"\bthis is your\b", {"zh": "这是您的", "ms": "ini ialah", "ta": "இது உங்கள்"}),
        (r"\bfor last month\b", {"zh": "（上个月）", "ms": "untuk bulan lepas", "ta": "கடந்த மாதத்திற்கான"}),
        (r"\bfor this month\b", {"zh": "（本月）", "ms": "untuk bulan ini", "ta": "இந்த மாதத்திற்கான"}),
        (r"\baccount number\b", {"zh": "账户号码", "ms": "nombor akaun", "ta": "கணக்கு எண்"}),
        (r"\bbilling period\b", {"zh": "账单周期", "ms": "tempoh bil", "ta": "கட்டண காலம்"}),
        (r"\bamount mentioned\s*:", {"zh": "提及金额：", "ms": "Jumlah dinyatakan:", "ta": "குறிப்பிட்ட தொகை:"}),
        (r"\bappointment notice\b", {"zh": "预约通知", "ms": "notis janji temu", "ta": "மருத்துவ சந்திப்பு அறிவிப்பு"}),
        (r"\belectricity bill\b", {"zh": "电费账单", "ms": "bil elektrik", "ta": "மின்சார கட்டண பில்"}),
        (r"\butilities bill\b", {"zh": "水电费账单", "ms": "bil utiliti", "ta": "பயன்பாட்டு கட்டண பில்"}),
        (r"\butility bill\b", {"zh": "水电费账单", "ms": "bil utiliti", "ta": "பயன்பாட்டு கட்டண பில்"}),
        (r"\bbring your nric\b", {"zh": "请携带身份证", "ms": "bawa NRIC anda", "ta": "உங்கள் NRIC எடுத்துச் செல்லவும்"}),
        (r"\bwater bill\b", {"zh": "水费账单", "ms": "bil air", "ta": "தண்ணீர் கட்டண பில்"}),
        (r"\bphone bill\b", {"zh": "电话费账单", "ms": "bil telefon", "ta": "தொலைபேசி கட்டண பில்"}),
        (r"\bblood test\b", {"zh": "抽血检验", "ms": "ujian darah", "ta": "இரத்த பரிசோதனை"}),
        (r"\bamount due\b", {"zh": "应付金额", "ms": "jumlah perlu dibayar", "ta": "செலுத்த வேண்டிய தொகை"}),
        (r"\bcheck[\s-]?up\b", {"zh": "体检", "ms": "pemeriksaan kesihatan", "ta": "உடல்நலப் பரிசோதனை"}),
        (r"\bkey date\s*:", {"zh": "重要日期：", "ms": "Tarikh penting:", "ta": "முக்கிய தேதி:"}),
        (r"\bdue date\b", {"zh": "截止付款日期", "ms": "tarikh akhir bayaran", "ta": "கடைசி தேதி"}),
        (r"\blast month\b", {"zh": "上个月", "ms": "bulan lepas", "ta": "கடந்த மாதம்"}),
        (r"\bthis month\b", {"zh": "本月", "ms": "bulan ini", "ta": "இந்த மாதம்"}),
        (r"\bto pay is\b", {"zh": "需缴付为", "ms": "perlu dibayar ialah", "ta": "செலுத்த வேண்டியது"}),
        (r"\bappointment\b", {"zh": "预约", "ms": "janji temu", "ta": "சந்திப்பு"}),
        (r"\bpolyclinic\b", {"zh": "综合诊疗所", "ms": "poliklinik", "ta": "பாலிகிளினிக்"}),
        (r"\bhospital\b", {"zh": "医院", "ms": "hospital", "ta": "மருத்துவமனை"}),
        (r"\bclinic\b", {"zh": "诊所", "ms": "klinik", "ta": "கிளினிக்"}),
        (r"\bdental\b", {"zh": "牙科", "ms": "pergigian", "ta": "பல் மருத்துவம்"}),
        (r"\bdate\s*:", {"zh": "日期：", "ms": "Tarikh:", "ta": "தேதி:"}),
        (r"\btotal\b", {"zh": "总计", "ms": "jumlah", "ta": "மொத்தம்"}),
        (r"\bbill\b", {"zh": "账单", "ms": "bil", "ta": "பில்"}),
        (r"\bbefore\b", {"zh": "之前", "ms": "sebelum", "ta": "முன்"}),
        (r"\bafter\b", {"zh": "之后", "ms": "selepas", "ta": "பிறகு"}),
        (r"\bon\b", {"zh": "于", "ms": "pada", "ta": "அன்று"}),
        (r"\bat\b", {"zh": "在", "ms": "di", "ta": "-ல்"}),
    )
    for en_term, tr_map in static_terms:
        snippet = re.sub(en_term, lambda _m, rep=tr_map[lang]: rep, snippet, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", snippet).strip()


# Common Malay words that end like English "-ing" words; not a sign of untranslated English.
_MALAY_ING_WORDS = frozenset({
    "penting", "sering", "asing", "kering", "kuning", "kucing", "anjing", "dinding", "kambing",
    "pusing", "runding", "banding", "bersaing", "gunting", "piring", "miring", "genting",
    "keliling", "seimbang", "tanding", "bertanding", "berunding", "membanding",
})


def _text_needs_localization(text: str, lang: str) -> bool:
    clean = (text or "").strip()
    if not clean:
        return False
    # Never reclassify pure image metadata ("320 × 200 px · PNG"), account numbers, currency, or dates without words
    if re.match(r"^\d+\s*[×x]\s*\d+\s*px\b", clean, re.IGNORECASE):
        return False
    if not re.search(r"[A-Za-z\u4e00-\u9fff\u0b80-\u0bff\u0900-\u097f]{2,}", clean):
        return False
    if not _response_matches_target_lang(clean, clean, lang):
        return True
    if lang in ("zh", "ta", "hi"):
        # Catch mixed-language responses (e.g. "Total 应付金额" or partial English sentences alongside target script)
        english_markers = re.findall(
            r"\b(?:hello|uncle|aunt(?:y|ie)|this|is|your|the|for|last|month|please|pay|total|bill|"
            r"electricity|water|utility|utilities|account|number|due|date|amount|check|bring|need|"
            r"visit|before|after|dated|from|appointment|notice|verify|clinic|hospital|polyclinic|"
            r"warning|invoice|statement|summary|balance|subtotal|charges|period|deadline)\b",
            clean,
            re.IGNORECASE,
        )
        if len(clean) < 60 and english_markers:
            return True
        if len(english_markers) >= 3:
            return True
        keep = {"nric", "cpf", "chas", "cdc", "axs", "paynow", "uen", "otp", "gov", "singpass", "scamshield",
                "healthhub", "medisave", "sms", "pin", "dbs", "ocbc", "uob", "hdb", "moh", "mrt", "pte", "ltd", "group"}
        latin_words = [w for w in re.findall(r"[A-Za-z]{3,}", clean) if w.lower() not in keep]
        if len(latin_words) >= 4 or (len(latin_words) >= 3 and re.search(r"\b(?:the|your|please|pay|bill|amount|total|before|after)\b", clean, re.IGNORECASE)):
            return True
    if lang == "ms":
        if bool(
            re.search(
                r"\b(?:the|your|you|this|that|for|with|from|and|or|to|is|are|go|buy|take|eat|drink|"
                r"call|see|visit|check|bring|make|get|pay|tomorrow|today|soon|every|morning|evening|"
                r"night|week|month|year|appointment|check-?up|blood test|read the summary|tap|double-check|"
                r"phone numbers|due date|payment amount|mentioned|arrive|official letter|verify before|"
                r"deadline|uploaded photo|electricity bill|water bill|account number|total amount|hello|uncle|aunt(?:y|ie)|last|medicine|doctor|dentist|grocery|groceries|market|park|hospital|clinic)\b",
                clean,
                re.IGNORECASE,
            )
        ):
            # Ignore standalone cognates like "Hospital" / "Klinik" that are also valid Malay unless paired with English words
            if clean.lower() in {"hospital", "polyclinic", "clinic", "dental"}:
                return False
            return True
        # English-looking endings, ignoring Malay words that happen to end the same way ("penting" = important).
        english_shaped = re.findall(r"\b[a-z]{3,}(?:ing|tion|ment|ness|able|ible)\b", clean, re.IGNORECASE)
        return any(w.lower() not in _MALAY_ING_WORDS for w in english_shaped)
    if lang == "en":
        return bool(
            re.search(
                r"\b(?:temujanji|janji temu|poliklinik|klinik|tarikh|bil|surat rasmi|"
                r"jumlah dinyatakan|tarikh penting|semak|berpuasa|ujian darah|hubungi|"
                r"sampai|hingga|daripada|kepada|elektrik|akaun)\b",
                clean,
                re.IGNORECASE,
            )
        )
    return False


def _repair_mixed_letter_fields(letter: dict[str, Any], lang: str, max_models: int | None = None) -> dict[str, Any]:
    """Translate any leftover mixed-language fields in a Gemini letter payload in one batch."""
    out = copy.deepcopy(letter)
    to_fix: list[str] = []
    for k in ("dated", "letter_type", "in_short", "important"):
        v = str(out.get(k) or "").strip()
        if v and _text_needs_localization(v, lang):
            to_fix.append(v)
    for st in (out.get("steps") or []):
        v = str(st or "").strip()
        if v and _text_needs_localization(v, lang):
            to_fix.append(v)
    for item in (out.get("key_info") or []):
        if isinstance(item, dict):
            for kf in ("label", "value"):
                v = str(item.get(kf) or "").strip()
                if v and _text_needs_localization(v, lang):
                    to_fix.append(v)
    sc = out.get("scam_check")
    if isinstance(sc, dict):
        for sk in ("label", "note"):
            v = str(sc.get(sk) or "").strip()
            if v and _text_needs_localization(v, lang):
                to_fix.append(v)
    if not to_fix:
        return out
    tr_map = translate_texts_batch(to_fix, language=lang, max_models=max_models)
    for k in ("dated", "letter_type", "in_short", "important"):
        v = str(out.get(k) or "").strip()
        if v in tr_map:
            out[k] = tr_map[v]
    if isinstance(out.get("steps"), list):
        out["steps"] = [tr_map.get(str(s or "").strip(), s) for s in out["steps"]]
    if isinstance(out.get("key_info"), list):
        for item in out["key_info"]:
            if isinstance(item, dict):
                for kf in ("label", "value"):
                    v = str(item.get(kf) or "").strip()
                    if v in tr_map:
                        item[kf] = tr_map[v]
    if isinstance(sc, dict):
        for sk in ("label", "note"):
            v = str(sc.get(sk) or "").strip()
            if v in tr_map:
                sc[sk] = tr_map[v]
        out["scam_check"] = sc
    return out


def _letter_matches_target_lang(letter: dict[str, Any], lang: str) -> bool:
    """Return True only if every primary user-facing section matches target language."""
    if not isinstance(letter, dict):
        return False
    for key in ("in_short", "letter_type", "important"):
        val = str(letter.get(key) or "").strip()
        if val and _text_needs_localization(val, lang):
            return False
    for st in (letter.get("steps") or []):
        st_s = str(st or "").strip()
        if st_s and _text_needs_localization(st_s, lang):
            return False
    for item in (letter.get("key_info") or []):
        if isinstance(item, dict) and item.get("label"):
            if _text_needs_localization(str(item["label"]), lang):
                return False
    sc = letter.get("scam_check")
    if isinstance(sc, dict):
        for sk in ("label", "note"):
            sv = str(sc.get(sk) or "").strip()
            if sv and _text_needs_localization(sv, lang):
                return False
    return True


def localize_letter_record(letter: dict[str, Any], language: str = "en") -> dict[str, Any]:
    """Deterministically localize every user-facing field of a letter payload into language."""
    if not isinstance(letter, dict):
        return letter
    lang = normalize_lang(language)
    out = copy.deepcopy(letter)

    if out.get("sender"):
        sender_raw = str(out["sender"])
        mapped_sender = _lookup_group_translation(sender_raw, _LETTER_TYPE_GROUPS, lang)
        out["sender"] = mapped_sender or tr_venue_text(sender_raw, lang)

    if out.get("dated"):
        dated_raw = str(out["dated"])
        out["dated"] = _translate_letter_snippet_offline(_localize_dates_in_text(dated_raw, "en") if lang == "en" else dated_raw, lang)

    if out.get("letter_type"):
        lt_raw = str(out["letter_type"])
        mapped_lt = _lookup_group_translation(lt_raw, _LETTER_TYPE_GROUPS, lang)
        out["letter_type"] = mapped_lt or _translate_letter_snippet_offline(lt_raw, lang)

    if out.get("in_short"):
        in_short_raw = str(out["in_short"])
        mapped_short = _lookup_group_translation(in_short_raw, _LETTER_SENTENCE_GROUPS, lang)
        if mapped_short:
            out["in_short"] = mapped_short
        else:
            translated_short = _translate_letter_snippet_offline(in_short_raw, lang)
            if _text_needs_localization(translated_short, lang):
                s_lbl = out.get("sender") or _lookup_group_translation("Scanned Letter", _LETTER_TYPE_GROUPS, lang) or "Scanned Letter"
                t_lbl = out.get("letter_type") or _lookup_group_translation("Official letter", _LETTER_TYPE_GROUPS, lang) or "Official letter"
                d_lbl = out.get("dated") or tr_todo_text("Today", lang)
                if lang == "zh":
                    out["in_short"] = f"来自 {s_lbl} 的{t_lbl}（日期：{d_lbl}）：{translated_short}"
                elif lang == "ms":
                    out["in_short"] = f"{t_lbl} daripada {s_lbl} (Tarikh: {d_lbl}): {translated_short}"
                elif lang == "ta":
                    out["in_short"] = f"{s_lbl} இடமிருந்து {t_lbl} (தேதி: {d_lbl}): {translated_short}"
                else:
                    out["in_short"] = f"{t_lbl} from {s_lbl} ({d_lbl}): {translated_short}"
            else:
                out["in_short"] = translated_short

    if isinstance(out.get("steps"), list):
        new_steps: list[str] = []
        for idx, step in enumerate(out["steps"]):
            st_raw = str(step or "")
            mapped_st = _lookup_group_translation(st_raw, _LETTER_SENTENCE_GROUPS, lang)
            if mapped_st:
                new_steps.append(mapped_st)
                continue
            tr_st = _translate_letter_snippet_offline(st_raw, lang)
            if _text_needs_localization(tr_st, lang):
                if lang == "zh":
                    tr_st = f"步骤 {idx + 1}：{tr_st}"
                elif lang == "ms":
                    tr_st = f"Langkah {idx + 1}: {tr_st}"
                elif lang == "ta":
                    tr_st = f"படி {idx + 1}: {tr_st}"
            new_steps.append(tr_st)
        out["steps"] = new_steps

    if out.get("important"):
        imp_raw = str(out["important"])
        mapped_imp = _lookup_group_translation(imp_raw, _LETTER_SENTENCE_GROUPS, lang)
        if mapped_imp:
            out["important"] = mapped_imp
        else:
            tr_imp = _translate_letter_snippet_offline(imp_raw, lang)
            if _text_needs_localization(tr_imp, lang):
                prefix = {"en": "Note:", "zh": "重要提示：", "ms": "Nota:", "ta": "குறிப்பு:"}[lang]
                tr_imp = f"{prefix} {tr_imp}"
            out["important"] = tr_imp

    if isinstance(out.get("scam_check"), dict):
        sc = dict(out["scam_check"])
        status = sc.get("status") or "caution"
        if sc.get("label"):
            lbl_raw = str(sc["label"])
            mapped_lbl = _lookup_group_translation(lbl_raw, _LETTER_SENTENCE_GROUPS, lang)
            if mapped_lbl:
                sc["label"] = mapped_lbl
            else:
                tr_lbl = _translate_letter_snippet_offline(lbl_raw, lang)
                if _text_needs_localization(tr_lbl, lang):
                    fallback_by_status = {
                        "safe": {"en": "Looks Official", "zh": "看似官方通知", "ms": "Kelihatan Rasmi", "ta": "அதிகாரப்பூர்வ அறிவிப்பு போல் உள்ளது"},
                        "warning": {"en": "High Scam Risk — Do Not Click", "zh": "高风险诈骗——切勿点击", "ms": "Risiko Penipuan Tinggi — Jangan Tekan", "ta": "அதிக மோசடி ஆபத்து — கிளிக் செய்யாதீர்கள்"},
                        "caution": {"en": "Verify Before Acting", "zh": "行动前请核实", "ms": "Sahkan Sebelum Bertindak", "ta": "செயல்படும் முன் சரிபார்க்கவும்"},
                    }
                    tr_lbl = fallback_by_status.get(status, fallback_by_status["caution"])[lang]
                sc["label"] = tr_lbl
        if sc.get("note"):
            note_raw = str(sc["note"])
            mapped_note = _lookup_group_translation(note_raw, _LETTER_SENTENCE_GROUPS, lang)
            if mapped_note:
                sc["note"] = mapped_note
            else:
                # Keep the letter's own advice even if it can't be fully translated offline;
                # swapping in a generic line would hide what the letter actually says.
                # translate_letter_payload then rejects the incomplete translation.
                sc["note"] = _translate_letter_snippet_offline(note_raw, lang)
        out["scam_check"] = sc

    if isinstance(out.get("key_info"), list):
        new_ki: list[dict[str, str]] = []
        for item in out["key_info"]:
            if not isinstance(item, dict):
                continue
            k_lbl_raw = str(item.get("label") or "")
            k_val_raw = str(item.get("value") or "")
            k_lbl = _lookup_group_translation(k_lbl_raw, _KEY_INFO_LABEL_GROUPS, lang) or _translate_letter_snippet_offline(k_lbl_raw, lang)
            if re.match(r"^\d+\s*[×x]\s*\d+\s*px\b", k_val_raw.strip(), re.IGNORECASE):
                k_val = k_val_raw
            else:
                en_lbl_canon = (_lookup_group_translation(k_lbl_raw, _KEY_INFO_LABEL_GROUPS, "en") or k_lbl_raw).lower()
                if en_lbl_canon in ("from", "location", "where", "clinic"):
                    k_val = tr_venue_text(k_val_raw, lang)
                elif en_lbl_canon in ("dated", "date", "when", "deadline"):
                    k_val = _translate_letter_snippet_offline(tr_todo_text(k_val_raw, lang), lang)
                elif en_lbl_canon == "type of letter":
                    k_val = _lookup_group_translation(k_val_raw, _LETTER_TYPE_GROUPS, lang) or _translate_letter_snippet_offline(k_val_raw, lang)
                else:
                    k_val = _translate_letter_snippet_offline(k_val_raw, lang)
            new_ki.append({"label": k_lbl, "value": k_val})
        out["key_info"] = new_ki

    if isinstance(out.get("suggested_todo"), dict):
        st = dict(out["suggested_todo"])
        if st.get("title"):
            st["title"] = tr_task_title_offline(str(st["title"]), lang)
        if st.get("due_date"):
            st["due_date"] = tr_todo_text(str(st["due_date"]), lang)
        if st.get("where"):
            st["where"] = tr_venue_text(str(st["where"]), lang)
        if st.get("frequency"):
            st["frequency"] = tr_todo_text(str(st["frequency"]), lang)
        if isinstance(st.get("tags"), list):
            st["tags"] = [tr_todo_text(str(tg), lang) for tg in st["tags"]]
        out["suggested_todo"] = st

    return out


def _letter_cache_sig(letter: dict[str, Any]) -> str:
    canonical = {
        k: letter.get(k)
        for k in (
            "id",
            "sender",
            "dated",
            "letter_type",
            "in_short",
            "steps",
            "important",
            "scam_check",
            "key_info",
            "suggested_todo",
            "preview_text",
        )
        if k in letter
    }
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _with_preserved_media(result: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(result)
    for media_key in ("id", "scan_history_id", "preview_data_url", "image_meta", "preview_text"):
        if source.get(media_key) and not out.get(media_key):
            out[media_key] = source[media_key]
    if source.get("preview_data_url"):
        out["preview_data_url"] = source["preview_data_url"]
    if source.get("image_meta"):
        out["image_meta"] = source["image_meta"]
    return out


# Keys the app adds to a letter that are bookkeeping, not letter content.
_LETTER_META_KEYS = ("translation_status", "translation_language", "source_language", "_cacheGroup")

# Translated letter (by signature) -> the original it was translated from, so every
# language switch starts from the original instead of stacking translations.
_LETTER_ORIGINALS: dict[str, dict[str, Any]] = {}
_LETTER_ORIGINALS_MAX = 500

# A language switch gives up on Gemini (and shows the original) after this long.
_LETTER_TRANSLATE_BUDGET_SECONDS = 20.0


def _letter_content(letter: dict[str, Any]) -> dict[str, Any]:
    """The letter without bookkeeping keys or the (large) photo preview."""
    return {k: v for k, v in letter.items() if k not in _LETTER_META_KEYS and k != "preview_data_url"}


def _letter_source_language(letter: dict[str, Any]) -> str:
    """Language the letter's text is written in: as recorded at scan time, else detected."""
    recorded = str(letter.get("source_language") or "").strip().lower()
    if recorded:
        return normalize_lang(recorded)
    sample = " ".join([str(letter.get("in_short") or ""), *[str(st) for st in (letter.get("steps") or [])]])
    return detect_text_language(sample, fallback="en")


def _remember_original(translated: dict[str, Any], original: dict[str, Any]) -> None:
    if len(_LETTER_ORIGINALS) >= _LETTER_ORIGINALS_MAX:
        _LETTER_ORIGINALS.pop(next(iter(_LETTER_ORIGINALS)))
    _LETTER_ORIGINALS[_letter_cache_sig(translated)] = copy.deepcopy(original)


def _finish_letter(
    result: dict[str, Any],
    status: str,
    lang: str,
    source_lang: str,
    incoming: dict[str, Any],
    original: dict[str, Any],
) -> dict[str, Any]:
    """Attach media + translation status ("original", "translated" or "unavailable")."""
    out = _with_preserved_media(_with_preserved_media(result, incoming), original)
    out["source_language"] = source_lang
    out["translation_status"] = status
    out["translation_language"] = lang
    if status == "translated":
        _remember_original(out, original)
    return out


def translate_letter_payload(
    letter: dict[str, Any],
    language: str = "en",
    original: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Translate a scanned letter for a language switch.

    Always translates from the letter's original (passed in, or remembered from an
    earlier translation), never from a previous translation, so switching back and
    forth can't stack languages. A result is only used (and cached) if every section
    is in the target language. Otherwise the original is returned unchanged with
    translation_status "unavailable", so the app can say so instead of showing a mix.
    """
    lang = normalize_lang(language)
    sample_id = letter.get("id")
    if sample_id and sample_id in SAMPLE_LETTERS:
        return localize_sample_letter(SAMPLE_LETTERS[sample_id], lang)

    if letter.get("letter_type") in (
        "Uploaded photo (offline preview)",
        "Uploaded photo (manual review)",
        "已上传照片（离线预览）",
        "已上传照片（需人工查看）",
        "Foto dimuat naik (pratonton luar talian)",
        "Foto dimuat naik (semakan manual)",
        "பதிவேற்றிய படம் (ஆஃப்லைன் முன்னோட்டம்)",
        "பதிவேற்றிய படம் (கைமுறை சரிபார்ப்பு)",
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

    remembered = _LETTER_ORIGINALS.get(_letter_cache_sig(letter))
    if isinstance(original, dict) and original:
        source, recorded = original, original.get("source_language")
    elif remembered is not None:
        # The incoming letter is one of our translations; its source_language names the original's language.
        source, recorded = remembered, letter.get("source_language")
    else:
        source = letter
        # A translated copy we no longer remember: its text isn't in source_language, so detect instead.
        recorded = None if letter.get("translation_status") == "translated" else letter.get("source_language")
    source_lang = _letter_source_language({**source, "source_language": recorded})
    src = _letter_content(source)

    def finish(result: dict[str, Any], status: str) -> dict[str, Any]:
        return _finish_letter(result, status, lang, source_lang, letter, src)

    if source_lang == lang:
        return finish(src, "original")

    client = _get_gemini_client()
    cache_key = (_letter_cache_sig(src), lang, client is not None)
    cached = _LETTER_TRANSLATION_CACHE.get(cache_key)
    if cached is not None:
        return finish(cached, "translated")

    if client is not None:
        started = time.monotonic()
        try:
            lang_desc = LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES["en"])
            prompt = (
                f"CRITICAL: Translate ALL user-facing text fields in this scanned letter JSON strictly into {lang_desc}.\n"
                "Do NOT leave sentences, greetings (like 'Hello uncle/aunty'), document types (like 'Electricity Bill'), "
                "steps, key_info labels (like 'Account Number', 'Total Amount Due', 'Due Date'), important notes, or scam_check notes in English or another language.\n"
                "Keep image resolution strings like '320 × 200 px · PNG', account numbers, currency values (e.g. $72.48), phone numbers, URLs, and 'scam_check.status' accurate.\n"
                "Return ONLY valid JSON with the same structure.\n"
                f"Input JSON: {json.dumps(src, ensure_ascii=False)}"
            )
            response = _generate_content_with_fallback(client, contents=prompt, max_models=2, json_mode=True)
            parsed = json.loads(_clean_json_block(_extract_response_text(response)))
            if isinstance(parsed, dict) and parsed.get("in_short"):
                polished = localize_letter_record(parsed, lang)
                is_real_client = str(getattr(type(client), "__module__", "")).startswith("google.")
                if (
                    is_real_client
                    and not _letter_matches_target_lang(polished, lang)
                    and time.monotonic() - started < _LETTER_TRANSLATE_BUDGET_SECONDS
                ):
                    polished = _repair_mixed_letter_fields(polished, lang, max_models=1)
                if _letter_matches_target_lang(polished, lang):
                    _LETTER_TRANSLATION_CACHE[cache_key] = copy.deepcopy(_letter_content(polished))
                    return finish(polished, "translated")
                logger.warning("Gemini letter translation into %s was incomplete; not using it.", lang)
        except Exception as exc:
            logger.warning("Gemini letter translation failed: %s", exc)

    # Offline: only use a dictionary translation if it covers the whole letter.
    candidates: list[dict[str, Any]] = []
    if src.get("preview_text"):
        candidates.append(
            _parse_text_letter(str(src["preview_text"]), str(src.get("sender") or "Scanned Letter"), lang)
        )
    candidates.append(localize_letter_record(src, lang))
    for candidate in candidates:
        if _letter_matches_target_lang(candidate, lang):
            return finish(candidate, "translated")

    return finish(src, "unavailable")


_ADAPTIVE_TEXT_CACHE: dict[tuple[str, str], str] = {}


def translate_texts_batch(texts: list[str], language: str = "en", max_models: int | None = None) -> dict[str, str]:
    """Adaptively translate arbitrary page snippets into target language (dictionary + cached Gemini batch)."""
    lang = normalize_lang(language)
    results: dict[str, str] = {}
    pending_idx: list[str] = []
    seen: set[str] = set()
    client = _get_gemini_client()

    for raw_item in texts or []:
        if not isinstance(raw_item, str):
            continue
        clean = raw_item.strip()
        if not clean or clean in seen:
            continue
        seen.add(clean)

        if not _text_needs_localization(clean, lang):
            results[clean] = clean
            continue

        cached = _ADAPTIVE_TEXT_CACHE.get((clean, lang))
        if cached is not None:
            results[clean] = cached
            continue

        # Exact dictionary / phrase lookup first
        dict_hit = (
            _lookup_group_translation(clean, _LETTER_SENTENCE_GROUPS, lang)
            or _lookup_group_translation(clean, _LETTER_TYPE_GROUPS, lang)
            or _lookup_group_translation(clean, _KEY_INFO_LABEL_GROUPS, lang)
        )
        if not dict_hit:
            t_hit = tr_todo_text(clean, lang)
            if t_hit != clean:
                dict_hit = t_hit
        if not dict_hit:
            v_hit = tr_venue_text(clean, lang)
            if v_hit != clean:
                dict_hit = v_hit
        if dict_hit and not _text_needs_localization(dict_hit, lang):
            results[clean] = dict_hit
            _ADAPTIVE_TEXT_CACHE[(clean, lang)] = dict_hit
            continue

        if client is not None and len(pending_idx) < 60:
            pending_idx.append(clean)
            results[clean] = clean
        else:
            offline = _translate_letter_snippet_offline(clean, lang)
            results[clean] = offline

    if pending_idx and client is not None:
        try:
            lang_desc = LANGUAGE_NAMES.get(lang, LANGUAGE_NAMES["en"])
            payload_map = {str(i): txt for i, txt in enumerate(pending_idx)}
            prompt = (
                f"Translate EVERY UI/letter text string in this JSON object strictly and naturally into {lang_desc} "
                "for a Singapore senior assistant app.\n"
                "Rules:\n"
                f"1. Translate ALL human-readable text (headings, labels like 'Account Number', 'Due Date', sentences, greetings, statuses) completely into {lang_desc}.\n"
                "2. Keep company/brand names accurate, keep Singapore acronyms (CHAS, CPF, CDC, NRIC, AXS, PayNow, UEN), phone numbers, account IDs, and currency amounts ($72.48) intact.\n"
                "3. Return ONLY a valid JSON object mapping each exact string key ('0', '1', ...) to its translated string.\n"
                f"Input: {json.dumps(payload_map, ensure_ascii=False)}"
            )
            response = _generate_content_with_fallback(client, contents=prompt, max_models=max_models)
            parsed = json.loads(_clean_json_block(_extract_response_text(response)))
            if isinstance(parsed, dict):
                for i, src_text in enumerate(pending_idx):
                    tr_val = parsed.get(str(i))
                    if isinstance(tr_val, str) and tr_val.strip():
                        clean_tr = tr_val.strip()
                        if not _text_needs_localization(clean_tr, lang):
                            results[src_text] = clean_tr
                            _ADAPTIVE_TEXT_CACHE[(src_text, lang)] = clean_tr
                            src_lang = detect_text_language(src_text, fallback="en")
                            if src_lang != lang:
                                _ADAPTIVE_TEXT_CACHE.setdefault((clean_tr, src_lang), src_text)
                        else:
                            results[src_text] = _translate_letter_snippet_offline(clean_tr, lang)
        except Exception as exc:
            logger.warning("Gemini adaptive batch translation failed: %s", exc)
            for src_text in pending_idx:
                results[src_text] = _translate_letter_snippet_offline(src_text, lang)

    return results


_TODO_TRANSLATION_CACHE: dict[tuple[str, str], str] = {}


def _needs_todo_ai_translation(translated: str, target_lang: str) -> bool:
    """Return True if a title or location still appears to be in another language after dictionary lookup."""
    clean = (translated or "").strip()
    if not clean:
        return False
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", clean))
    has_tamil = bool(re.search(r"[\u0b80-\u0bff]", clean))
    has_hindi = bool(re.search(r"[\u0900-\u097f]", clean))
    if target_lang == "zh":
        return not has_cjk
    if target_lang == "ta":
        return not has_tamil
    if target_lang == "en":
        if has_cjk or has_tamil or has_hindi:
            return True
        return bool(
            re.search(
                r"\b(?:temujanji|janji\s+temu|konsultasi|pembedahan|klinik|poliklinik|hospital|doktor|jururawat|gigi|pergigian|mata|"
                r"pemeriksaan|kesihatan|susulan|ambil|bawa|hantar|periksa|ubat|bayar|bil|sewa|esok|lusa|untuk|saya|anda|yang|"
                r"pergi|beli|makan|jumpa|pasar|sayur|taman|berjalan|gunting|rawat\w*|cuci|suntikan|vaksin|ujian|darah|fisioterapi|"
                r"air|elektrik|senaman|sakit|minggu|bulan|tahun|setiap|hari)\b",
                clean.lower(),
            )
        )
    if target_lang == "ms":
        if has_cjk or has_tamil or has_hindi:
            return True
        if clean.lower() in {"hospital", "poliklinik", "klinik", "bil", "doktor"}:
            return False
        if re.search(
            r"\b(?:go|to|the|for|my|your|buy|take|eat|drink|call|pay|check|visit|see|get|bring|"
            r"make|tomorrow|today|soon|every|appointment|doctor|dentist|medicine|water|electricity|"
            r"grocery|groceries|after|before|blood test|health check|check-?up)\b",
            clean,
            re.IGNORECASE,
        ):
            return True
        return not bool(
            re.search(
                r"\b(?:temujanji|janji\s+temu|konsultasi|pembedahan|klinik|poliklinik|doktor|jururawat|gigi|pergigian|mata|"
                r"pemeriksaan|kesihatan|susulan|ambil|bawa|hantar|periksa|ubat|bayar|bil|sewa|esok|lusa|untuk|saya|anda|yang|"
                r"pergi|beli|makan|jumpa|pasar|sayur|taman|berjalan|gunting|rawat\w*|cuci|suntikan|vaksin|ujian|darah|fisioterapi|"
                r"air|elektrik|senaman|sakit|minggu|bulan|tahun|setiap|hari|tidak|lama|lagi)\b",
                clean.lower(),
            )
        )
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
                response = _generate_content_with_fallback(
                    client,
                    contents=prompt,
                )
                parsed = json.loads(_clean_json_block(_extract_response_text(response)))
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
                                src_t_lang = detect_text_language(entry["src_title"], fallback="en")
                                if src_t_lang != lang:
                                    _TODO_TRANSLATION_CACHE.setdefault((tr_t, src_t_lang), entry["src_title"])
                        if entry["translate_where"] == "1" and isinstance(hit.get("where"), str) and hit["where"].strip():
                            tr_w = hit["where"].strip()
                            if not _needs_todo_ai_translation(tr_w, lang) or lang == "ms":
                                localized[idx]["where"] = tr_w
                                _TODO_TRANSLATION_CACHE[(entry["src_where"], lang)] = tr_w
                                src_w_lang = detect_text_language(entry["src_where"], fallback="en")
                                if src_w_lang != lang:
                                    _TODO_TRANSLATION_CACHE.setdefault((tr_w, src_w_lang), entry["src_where"])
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
    lang = normalize_lang(language)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    # Skip status-bar noise lines like "9:41", "4G", "100%", or 1-2 char OCR artifacts when picking sender
    clean_lines = [ln for ln in lines if len(re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]", "", ln)) >= 3 and not re.match(r"^\d{1,2}:\d{2}(?:\s*[AP]M)?$", ln, re.IGNORECASE)]
    sg_org_line = next(
        (ln for ln in clean_lines[:6] if re.search(r"(?:polyclinic|hospital|clinic|moh|cpf|cdc|hdb|sp\s+group|dbs|ocbc|uob|singhealth|nhg|nup|chas|gov\.sg)", ln, re.IGNORECASE)),
        None,
    )
    is_raw_file = bool(re.search(r"\.(?:jpe?g|png|webp|gif|bmp|heic|heif|pdf)$", filename or "", re.IGNORECASE))
    default_sender = {"en": "Scanned Letter", "zh": "扫描信件", "ms": "Surat Diimbas", "ta": "ஸ்கேன் செய்த கடிதம்"}[lang]
    raw_sender = (sg_org_line or (clean_lines[0] if clean_lines else default_sender))[:60]
    sender = tr_venue_text(raw_sender, lang)

    date_match = re.search(r"\b(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b", text)
    time_match = re.search(r"\b(\d{1,2}[:.]\d{2}\s*(?:am|pm))\b", text, re.IGNORECASE)
    amount_match = re.search(r"(?:S?\$)\s?\d+(?:,\d{3})*(?:\.\d{2})?", text)
    dated_raw = date_match.group(1) if date_match else ""
    resolved_due = _resolve_relative_due_date(f"{dated_raw} {time_match.group(1) if time_match else ''}".strip()) if dated_raw else ""
    dated = resolved_due or dated_raw or {"en": "Today", "zh": "今天", "ms": "Hari ini", "ta": "இன்று"}[lang]

    lower = text.lower()
    scam_flags = any(k in lower for k in ("otp", "pin", "expire in", "verify your bank", "suspended", "http://", "bit.ly"))
    if scam_flags:
        letter_type = {"en": "Potential Scam Warning", "zh": "疑似诈骗警示", "ms": "Amaran Penipuan", "ta": "மோசடி எச்சரிக்கை"}[lang]
        scam_check = {
            "status": "warning",
            "label": {"en": "High Scam Risk — Do Not Click", "zh": "高风险诈骗——切勿点击", "ms": "Risiko Penipuan Tinggi — Jangan Tekan", "ta": "அதிக மோசடி ஆபத்து — கிளிக் செய்யாதீர்கள்"}[lang],
            "note": {"en": "Detected urgent verification or suspicious link / OTP request. Call ScamShield 1799.", "zh": "检测到紧急验证或可疑链接/OTP请求，请致电反诈骗热线 1799。", "ms": "Mengesan permintaan pengesahan segera atau pautan/OTP mencurigakan. Hubungi ScamShield 1799.", "ta": "அவசர சரிபார்ப்பு அல்லது சந்தேகமான இணைப்பு / OTP கோரிக்கை உள்ளது. ScamShield 1799-ஐ அழைக்கவும்."}[lang],
        }
        todo_title = {"en": "Verify suspicious message with ScamShield", "zh": "致电 1799 核实可疑信息", "ms": "Semak mesej mencurigakan dengan ScamShield", "ta": "சந்தேக செய்தியை ScamShield 1799-ல் சரிபார்"}[lang]
        todo_tag = "Scam Shield"
    elif any(k in lower for k in ("appointment", "polyclinic", "hospital", "clinic", "check-up", "checkup", "fast", "dental", "doctor")):
        letter_type = {"en": "Appointment notice", "zh": "预约通知", "ms": "Notis janji temu", "ta": "மருத்துவ சந்திப்பு"}[lang]
        scam_check = {
            "status": "safe",
            "label": {"en": "Looks Like Clinic Notice", "zh": "看似诊所/医院通知", "ms": "Kelihatan Seperti Notis Klinik", "ta": "கிளினிக் அறிவிப்பு போல் உள்ளது"}[lang],
            "note": {"en": "Verify clinic phone number on HealthHub before calling.", "zh": "拨打前请核对 HealthHub 官方诊所电话。", "ms": "Sahkan nombor klinik di HealthHub sebelum menelefon.", "ta": "அழைப்பதற்கு முன் HealthHub-ல் கிளினிக் எண்ணைச் சரிபார்க்கவும்."}[lang],
        }
        clinic_label = tr_venue_text(sender, lang) if re.search(r"(?:polyclinic|hospital|clinic)", sender, re.IGNORECASE) else ""
        todo_title = (
            {"en": "Clinic appointment", "zh": "诊所复诊预约", "ms": "Temujanji klinik", "ta": "கிளினிக் சந்திப்பு"}[lang]
            if clinic_label or "polyclinic" in lower or "clinic" in lower
            else {"en": "Medical appointment", "zh": "看医生预约", "ms": "Temujanji doktor", "ta": "மருத்துவ சந்திப்பு"}[lang]
        )
        todo_tag = "Health"
    elif any(k in lower for k in ("bill", "payable", "invoice", "amount due", "pay by", "gst")):
        letter_type = {"en": "Bill", "zh": "账单", "ms": "Bil", "ta": "கட்டணம்"}[lang]
        scam_check = {
            "status": "caution",
            "label": {"en": "Verify Billing Party", "zh": "核实收款机构", "ms": "Sahkan Pihak Bil", "ta": "பில் அனுப்புநரைச் சரிபார்க்கவும்"}[lang],
            "note": {"en": "Pay only via official AXS, clinic counter, or verified PayNow UEN.", "zh": "请仅通过官方 AXS、柜台或核实后的 PayNow 付款。", "ms": "Bayar hanya melalui AXS rasmi, kaunter klinik atau PayNow UEN sah.", "ta": "அதிகாரப்பூர்வ AXS, கவுண்டர் அல்லது PayNow UEN மூலம் மட்டுமே செலுத்தவும்."}[lang],
        }
        todo_title = {"en": "Pay utility or clinic bill", "zh": "缴付账单", "ms": "Bayar bil", "ta": "கட்டணம் செலுத்து"}[lang]
        todo_tag = "Bill"
    elif any(k in lower for k in ("voucher", "benefit", "payout", "cpf", "chas", "medisave", "cdc")):
        letter_type = {"en": "Benefit notice", "zh": "福利补助通知", "ms": "Notis bantuan", "ta": "சலுகை அறிவிப்பு"}[lang]
        scam_check = {
            "status": "safe",
            "label": {"en": "Benefit / Voucher Notice", "zh": "福利与购物券通知", "ms": "Notis Bantuan / Baucar", "ta": "சலுகை / வவுச்சர் அறிவிப்பு"}[lang],
            "note": {"en": "Official Singapore benefits only use .gov.sg links and Singpass.", "zh": "新加坡官方福利仅使用 .gov.sg 网址及 Singpass。", "ms": "Bantuan rasmi hanya guna pautan .gov.sg dan Singpass.", "ta": "அரசு சலுகைகள் .gov.sg மற்றும் Singpass மட்டுமே பயன்படுத்தும்."}[lang],
        }
        todo_title = {"en": "Check benefit notice", "zh": "查看政府福利通知", "ms": "Semak notis bantuan", "ta": "சலுகை அறிவிப்பைச் சரிபார்"}[lang]
        todo_tag = "Health"
    else:
        letter_type = {"en": "Official letter", "zh": "正式信件", "ms": "Surat rasmi", "ta": "அதிகாரப்பூர்வ கடிதம்"}[lang]
        scam_check = {
            "status": "caution",
            "label": {"en": "Verify Sender", "zh": "请核实寄件人", "ms": "Sahkan Pengirim", "ta": "அனுப்புநரைச் சரிபார்க்கவும்"}[lang],
            "note": {"en": "Check official .gov.sg or hotline numbers before replying.", "zh": "回复前请核对 .gov.sg 官方网站或热线电话。", "ms": "Semak nombor rasmi atau laman .gov.sg sebelum membalas.", "ta": "பதிலளிக்கும் முன் .gov.sg அல்லது அதிகாரப்பூர்வ எண்ணைச் சரிபார்க்கவும்."}[lang],
        }
        todo_title = {"en": "Follow up on letter", "zh": "跟进信件内容", "ms": "Susulan surat", "ta": "கடிதத்தைத் தொடர்"}[lang]
        todo_tag = "Letter"

    # Never dump raw OCR lines into the summary (that produced text like
    # "Ecocurrent Power Metropolis Electric Met ropclis Elecbio"). Build a short
    # plain-language sentence from what we actually detected instead.
    has_sender = sender != default_sender
    amt_txt = amount_match.group(0) if amount_match else ""
    due_txt = (resolved_due or dated_raw) if dated_raw else ""
    if lang == "zh":
        parts = [f"这是一封{'来自 ' + sender + ' 的' if has_sender else ''}{letter_type}。"]
        if amt_txt:
            parts.append(f"提到的金额：{amt_txt}。")
        if due_txt:
            parts.append(f"重要日期：{due_txt}。")
    elif lang == "ms":
        parts = [f"Ini ialah {letter_type}{' daripada ' + sender if has_sender else ''}."]
        if amt_txt:
            parts.append(f"Jumlah dinyatakan: {amt_txt}.")
        if due_txt:
            parts.append(f"Tarikh penting: {due_txt}.")
    elif lang == "ta":
        parts = [f"இது {sender + ' இடமிருந்து வந்த ' if has_sender else ''}{letter_type}."]
        if amt_txt:
            parts.append(f"குறிப்பிட்ட தொகை: {amt_txt}.")
        if due_txt:
            parts.append(f"முக்கிய தேதி: {due_txt}.")
    else:
        parts = [f"This looks like a {letter_type.lower()}{' from ' + sender if has_sender else ''}."]
        if amt_txt:
            parts.append(f"It mentions an amount of {amt_txt}.")
        if due_txt:
            parts.append(f"The key date is {due_txt}.")
        parts.append("Please check the details in the photo before acting.")
    summary_lines = " ".join(parts)

    important_parts = []
    if amount_match:
        amt_lbl = {"en": "Amount mentioned:", "zh": "提及金额：", "ms": "Jumlah dinyatakan:", "ta": "குறிப்பிட்ட தொகை:"}[lang]
        important_parts.append(f"{amt_lbl} {amount_match.group(0)}")
    if dated_raw:
        date_lbl = {"en": "Key date:", "zh": "重要日期：", "ms": "Tarikh penting:", "ta": "முக்கிய தேதி:"}[lang]
        important_parts.append(f"{date_lbl} {resolved_due or dated_raw}")
    sep_imp = "；" if lang == "zh" else ". "
    important = sep_imp.join(important_parts) if important_parts else {
        "en": "Check any deadline or official phone number shown on the letter.",
        "zh": "请核对信件上的截止日期和官方联系电话。",
        "ms": "Semak tarikh akhir dan nombor rasmi pada surat.",
        "ta": "கடிதத்தில் உள்ள கடைசி தேதி மற்றும் அதிகாரப்பூர்வ எண்ணைச் சரிபார்க்கவும்.",
    }[lang]

    key_info = [
        {"label": {"en": "From", "zh": "来自", "ms": "Daripada", "ta": "அனுப்புநர்"}[lang], "value": sender},
        {"label": {"en": "Dated", "zh": "日期", "ms": "Tarikh", "ta": "தேதி"}[lang], "value": dated},
    ]
    if amount_match:
        key_info.append({"label": {"en": "Amount", "zh": "金额", "ms": "Jumlah", "ta": "தொகை"}[lang], "value": amount_match.group(0)})
    elif is_raw_file and filename:
        key_info.append({"label": {"en": "File", "zh": "文件", "ms": "Fail", "ta": "கோப்பு"}[lang], "value": filename[:40]})

    where_clean = sender if sender != default_sender else {
        "en": "Check letter contact", "zh": "查看信件联系方式", "ms": "Semak maklumat surat", "ta": "கடிதத் தொடர்பைச் சரிபார்",
    }[lang]

    steps_by_lang = {
        "en": [
            "Read the summary carefully and check the date or amount listed.",
            "Bring your NRIC and this letter if you need to visit a counter.",
            "Tap 'Add to To-Do' below if you want a reminder.",
        ],
        "zh": [
            "仔细阅读摘要并核对日期或金额。",
            "如需前往柜台办理，请携带身份证和此信件。",
            "如需提醒，可点击下方“加入待办”。",
        ],
        "ms": [
            "Baca ringkasan dengan teliti dan semak tarikh atau jumlah tertera.",
            "Bawa NRIC dan surat ini jika perlu ke kaunter.",
            "Tekan 'Tambah ke Senarai Tugas' di bawah jika mahu peringatan.",
        ],
        "ta": [
            "சுருக்கத்தைப் படித்து தேதி அல்லது தொகையைச் சரிபார்க்கவும்.",
            "நேரில் செல்ல நேர்ந்தால் NRIC மற்றும் இக்கடிதத்தை எடுத்துச் செல்லவும்.",
            "நினைவூட்டலுக்குக் கீழே உள்ள 'செய்ய வேண்டியதில் சேர்' என்பதைத் தட்டவும்.",
        ],
    }

    def _show_dates(text: str) -> str:
        """Write dates the target language's way ("28 Dec 2026" -> "2026年12月28日") in on-screen text."""
        return _localize_dates_in_text(text, lang) if lang != "en" and text else text

    return {
        "sender": sender,
        "dated": _show_dates(dated),
        "letter_type": letter_type,
        "in_short": _show_dates(summary_lines) or {"en": "Text extracted from your letter.", "zh": "已识别您信件中的文字。", "ms": "Teks berjaya dibaca daripada surat anda.", "ta": "உங்கள் கடிதத்திலிருந்து எழுத்துக்கள் படிக்கப்பட்டன."}[lang],
        "steps": steps_by_lang[lang],
        "important": _show_dates(important),
        "scam_check": scam_check,
        "key_info": [{**k, "value": _show_dates(str(k.get("value") or ""))} for k in key_info],
        "suggested_todo": {
            "title": todo_title,
            "due_date": dated if resolved_due or dated_raw else {"en": "Soon", "zh": "近期", "ms": "Tidak lama lagi", "ta": "விரைவில்"}[lang],
            "where": tr_venue_text(where_clean, lang)[:40],
            "frequency": tr_todo_text("One-time", lang),
            "tags": [tr_todo_text(todo_tag, lang)],
        },
    }
