"""JSON-backed persistence and seed data for Uncle Teo's GanMa app."""

from __future__ import annotations

import copy
import json
import os
import tempfile
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from app.benefits import evaluate_benefits

DEFAULT_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "store.json"
_LOCK = threading.Lock()


def _default_store_path() -> Path:
    if os.getenv("VERCEL"):
        return Path(tempfile.gettempdir()) / "ganma" / "store.json"
    return DEFAULT_STORE_PATH


SINGPASS_PERSONAS: dict[str, dict[str, Any]] = {
    "teo": {
        "nric_masked": "SXXXX771A",
        "name": "Teo En Ming",
        "greeting_name": "Uncle Teo",
        "initials": "TE",
        "tier": "Pioneer Generation",
        "gender": "Male",
        "age": 77,
        "marital_status": "Single",
        "occupation": "Retired",
        "home": "2-room flat",
        "health": ["High cholesterol", "High blood pressure", "Diabetes"],
    },
    "tan": {
        "nric_masked": "SXXXX392H",
        "name": "Tan Mei Ling",
        "greeting_name": "Auntie Mei Ling",
        "initials": "TM",
        "tier": "Merdeka Generation",
        "gender": "Female",
        "age": 68,
        "marital_status": "Married",
        "occupation": "Retired",
        "home": "3-room flat",
        "health": ["High blood pressure"],
    },
}

SEED_DATA: dict[str, Any] = {
    "language": "en",
    "auth": {
        "logged_in": False,
        "method": "singpass",
        "persona_id": "teo",
        "nric_masked": "SXXXX771A",
        "last_login": None,
    },
    "profile": {
        "name": "Teo En Ming",
        "greeting_name": "Uncle Teo",
        "initials": "TE",
        "tier": "Pioneer Generation",
        "gender": "Male",
        "age": 77,
        "marital_status": "Single",
        "occupation": "Retired",
        "home": "2-room flat",
        "health": ["High cholesterol", "High blood pressure", "Diabetes"],
    },
    "todos": [
        {
            "id": "todo-3highs",
            "title": "Health check-up for 3 highs",
            "frequency": "Every 6 months",
            "tags": ["High cholesterol", "High blood pressure", "Diabetes"],
            "due_date": "15 Jan 2027",
            "where": "Toa Payoh Polyclinic",
            "reminded": False,
            "done": False,
        },
        {
            "id": "todo-done-1",
            "title": "Health check-up for 3 highs",
            "frequency": "Every 6 months",
            "tags": ["High cholesterol", "High blood pressure", "Diabetes"],
            "last_done": "15 Jul 2026",
            "where": "Toa Payoh Polyclinic",
            "reminded": False,
            "done": True,
        },
    ],
    "benefits": {
        "active": [
            {
                "id": "chas",
                "title": "CHAS Card",
                "subtitle": "Pioneer Generation tier",
                "description": "Cheaper visits at CHAS GP and dental clinics. Show this card at the counter.",
                "meta_label": "Valid until",
                "meta_value": "31 Dec 2027",
                "icon": "card",
            },
            {
                "id": "cpf-life",
                "title": "CPF LIFE",
                "subtitle": "Monthly payout, for life",
                "highlight_amount": "$500",
                "highlight_unit": "/ month",
                "meta_label": "Next payout:",
                "meta_value": "1 Jan 2027",
                "icon": "home",
            },
            {
                "id": "pg-card",
                "title": "Pioneer Generation Card",
                "subtitle": "Member",
                "description": "Extra help with medical bills, MediShield Life premiums and outpatient care.",
                "icon": "shield",
            },
        ],
        "coming_up": [
            {
                "id": "cdc-vouchers",
                "title": "CDC Vouchers",
                "subtitle": "For heartland shops and hawkers",
                "badge": "New",
                "amount": "$300",
                "date_label": "Claim from",
                "date_value": "3 Jan 2027",
                "cta": "How to claim",
                "how_to_claim": [
                    "Go to go.gov.sg/cdcv or ask a family member or Community Centre volunteer to help.",
                    "Log in using your Singpass.",
                    "Show the QR code on your phone at participating hawker stalls, heartland shops, or supermarkets.",
                    "If you do not use a smartphone for vouchers, visit your nearest Community Club with your NRIC to print paper vouchers.",
                ],
            },
            {
                "id": "gst-voucher",
                "title": "GST Voucher – Cash",
                "subtitle": "Government payout",
                "amount": "$450",
                "date_label": "Paid on",
                "date_value": "1 Aug 2027",
                "auto_note": "Paid into your bank account automatically",
            },
        ],
    },
    "hotlines": {
        "emergency": [
            {"name": "Ambulance / Fire", "number": "995", "style": "solid"},
            {"name": "Police", "number": "999", "style": "solid"},
        ],
        "non_emergency": {
            "name": "Non-emergency ambulance",
            "description": "Not urgent, but need a ride to hospital",
            "number": "1777",
        },
        "care_for_seniors": {
            "name": "AIC & Silver Generation Office",
            "description": "Help with care at home, nursing, senior centres and schemes. English, 华语, Melayu, தமிழ்.",
            "hours": "Mon–Fri 8.30am–8.30pm · Sat 8.30am–4pm",
            "number": "1800 650 6060",
        },
        "my_benefits": [
            {"name": "CPF Board", "description": "CPF LIFE payouts", "number": "1800 227 1188"},
            {"name": "CHAS", "description": "CHAS card, clinic subsidies", "number": "1800 275 2427"},
            {"name": "GovBenefits", "description": "GST Voucher, Pioneer Generation", "number": "1800 2222 888"},
            {"name": "CDC Vouchers", "description": "Claiming and using vouchers", "number": "6225 5322"},
            {"name": "ComCare", "description": "Short of money for daily needs", "number": "1800 222 0000"},
        ],
        "other_support": [
            {"name": "ScamShield Helpline", "description": "Not sure if a call or message is a scam", "number": "1799"},
            {"name": "Samaritans of Singapore", "description": "Feeling down and need to talk · 24 hours", "number": "1767"},
        ],
    },
}


class Store:
    """Thread-safe JSON store for GanMa user data."""

    def __init__(self, path: Path | str | None = None) -> None:
        env_path = os.getenv("GANMA_STORE_PATH")
        self.path = Path(path or env_path or _default_store_path())
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        with _LOCK:
            if not self.path.exists():
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self._write_unlocked(copy.deepcopy(SEED_DATA))

    def _read_unlocked(self) -> dict[str, Any]:
        if not self.path.exists():
            data = copy.deepcopy(SEED_DATA)
            self._write_unlocked(data)
            return data
        with self.path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if "auth" not in data:
            data["auth"] = copy.deepcopy(SEED_DATA["auth"])
        return data

    def _write_unlocked(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

    def get_state(self) -> dict[str, Any]:
        with _LOCK:
            data = self._read_unlocked()
            data["evaluated_benefits"] = evaluate_benefits(data.get("profile", {}))
            return data

    def singpass_login(self, persona_id: str = "teo") -> dict[str, Any]:
        persona = SINGPASS_PERSONAS.get(persona_id, SINGPASS_PERSONAS["teo"])
        now_str = datetime.now().strftime("%d %b %Y, %I:%M %p").lstrip("0")
        with _LOCK:
            data = self._read_unlocked()
            profile_copy = copy.deepcopy(persona)
            nric = profile_copy.pop("nric_masked", "SXXXX771A")
            data["profile"] = profile_copy
            data["auth"] = {
                "logged_in": True,
                "method": "singpass",
                "persona_id": persona_id if persona_id in SINGPASS_PERSONAS else "teo",
                "nric_masked": nric,
                "last_login": now_str,
            }
            self._write_unlocked(data)
            data["evaluated_benefits"] = evaluate_benefits(data["profile"])
            return data

    def logout(self) -> dict[str, Any]:
        with _LOCK:
            data = self._read_unlocked()
            data["auth"] = {
                **data.get("auth", {}),
                "logged_in": False,
            }
            self._write_unlocked(data)
            data["evaluated_benefits"] = evaluate_benefits(data.get("profile", {}))
            return data

    def set_language(self, language: str) -> dict[str, Any]:
        allowed = {"en", "zh", "ms", "ta"}
        lang = language if language in allowed else "en"
        with _LOCK:
            data = self._read_unlocked()
            data["language"] = lang
            self._write_unlocked(data)
            return data

    def update_profile(self, updates: dict[str, Any]) -> dict[str, Any]:
        with _LOCK:
            data = self._read_unlocked()
            profile = data["profile"]
            for field in ("name", "greeting_name", "gender", "marital_status", "occupation", "home", "tier"):
                if field in updates and isinstance(updates[field], str) and updates[field].strip():
                    profile[field] = updates[field].strip()
            if "age" in updates:
                try:
                    age_val = int(updates["age"])
                    if 1 <= age_val <= 125:
                        profile["age"] = age_val
                except (TypeError, ValueError):
                    pass
            if "health" in updates and isinstance(updates["health"], list):
                profile["health"] = [str(item).strip() for item in updates["health"] if str(item).strip()]
            # Recompute initials from name
            parts = profile.get("name", "").split()
            if parts:
                profile["initials"] = "".join(p[0].upper() for p in parts[:2])
            self._write_unlocked(data)
            return profile

    def add_todo(
        self,
        title: str,
        due_date: str = "Soon",
        where: str = "To confirm",
        frequency: str = "One-time",
        tags: list[str] | None = None,
    ) -> dict[str, Any]:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("To-do title cannot be empty.")
        new_item = {
            "id": f"todo-{uuid.uuid4().hex[:8]}",
            "title": clean_title,
            "frequency": frequency.strip() or "One-time",
            "tags": [t.strip() for t in (tags or []) if t.strip()],
            "due_date": due_date.strip() or "Soon",
            "where": where.strip() or "To confirm",
            "reminded": False,
            "done": False,
        }
        with _LOCK:
            data = self._read_unlocked()
            data["todos"].insert(0, new_item)
            self._write_unlocked(data)
            return new_item

    def toggle_todo_done(self, todo_id: str) -> dict[str, Any] | None:
        today = datetime.now().strftime("%d %b %Y").lstrip("0")
        with _LOCK:
            data = self._read_unlocked()
            for item in data["todos"]:
                if item["id"] == todo_id:
                    item["done"] = not bool(item.get("done", False))
                    if item["done"]:
                        item["last_done"] = today
                    else:
                        item.setdefault("due_date", "Soon")
                    self._write_unlocked(data)
                    return item
            return None

    def toggle_todo_remind(self, todo_id: str, remind_at: str | None = None) -> dict[str, Any] | None:
        with _LOCK:
            data = self._read_unlocked()
            for item in data["todos"]:
                if item["id"] == todo_id:
                    item["reminded"] = not bool(item.get("reminded", False))
                    if item["reminded"]:
                        item["remind_at"] = remind_at or item.get("remind_at") or "Scheduled"
                    else:
                        item.pop("remind_at", None)
                    self._write_unlocked(data)
                    return item
            return None

    def delete_todo(self, todo_id: str) -> bool:
        with _LOCK:
            data = self._read_unlocked()
            before = len(data["todos"])
            data["todos"] = [item for item in data["todos"] if item["id"] != todo_id]
            if len(data["todos"]) == before:
                return False
            self._write_unlocked(data)
            return True
