"""JSON-backed persistence and seed data for Uncle Teo's GanMa app."""

from __future__ import annotations

from abc import ABC, abstractmethod
import copy
import json
import os
import sqlite3
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.benefits import evaluate_benefits

DEFAULT_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "store.json"
_LOCK = threading.Lock()

# Internal record (stored like a user) listing which users have push reminders.
PUSH_REGISTRY_ID = "__push_registry__"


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
        "preferred_clinic": "Toa Payoh Polyclinic",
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
        "preferred_clinic": "Ang Mo Kio Polyclinic",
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
    "scanned_history": [],
}


def _seed_state_copy() -> dict[str, Any]:
    data = copy.deepcopy(SEED_DATA)
    if "auth" not in data:
        data["auth"] = copy.deepcopy(SEED_DATA["auth"])
    return data


def _normalize_loaded_state(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return _seed_state_copy()
    data = dict(raw)
    if "auth" not in data or not isinstance(data["auth"], dict):
        data["auth"] = copy.deepcopy(SEED_DATA["auth"])
    if "profile" not in data or not isinstance(data["profile"], dict):
        data["profile"] = copy.deepcopy(SEED_DATA["profile"])
    if "todos" not in data or not isinstance(data["todos"], list):
        data["todos"] = copy.deepcopy(SEED_DATA["todos"])
    if "benefits" not in data or not isinstance(data["benefits"], dict):
        data["benefits"] = copy.deepcopy(SEED_DATA["benefits"])
    if "hotlines" not in data or not isinstance(data["hotlines"], dict):
        data["hotlines"] = copy.deepcopy(SEED_DATA["hotlines"])
    if "scanned_history" not in data or not isinstance(data["scanned_history"], list):
        data["scanned_history"] = []
    if "language" not in data:
        data["language"] = "en"
    return data


class BaseStoreRepository(ABC):
    """Persistence contract for single- and multi-user GanMa state backends."""

    @abstractmethod
    def load_user_state(self, user_id: str = "default") -> dict[str, Any]:
        """Return a mutable state dict for the given user (seeding on first access)."""

    @abstractmethod
    def save_user_state(self, user_id: str, data: dict[str, Any]) -> None:
        """Persist the full state dict for the given user."""


class JsonFileRepository(BaseStoreRepository):
    """Thread-safe JSON file repository preserving top-level SEED_DATA for 'default' user and '_users' partitions for others."""

    def __init__(self, path: Path) -> None:
        self.path = path
        with _LOCK:
            if not self.path.exists():
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self._write_file_unlocked(_seed_state_copy())

    def _read_file_unlocked(self) -> dict[str, Any]:
        if not self.path.exists():
            data = _seed_state_copy()
            self._write_file_unlocked(data)
            return data
        with self.path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _write_file_unlocked(self, root_data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as fh:
            json.dump(root_data, fh, indent=2, ensure_ascii=False)

    def load_user_state(self, user_id: str = "default") -> dict[str, Any]:
        uid = user_id or "default"
        root = self._read_file_unlocked()
        if uid == "default":
            state = _normalize_loaded_state({k: v for k, v in root.items() if k != "_users"})
            return state
        users_map = root.get("_users") if isinstance(root.get("_users"), dict) else {}
        if uid not in users_map:
            fresh = _seed_state_copy()
            users_map[uid] = fresh
            root["_users"] = users_map
            self._write_file_unlocked(root)
            return fresh
        return _normalize_loaded_state(users_map[uid])

    def save_user_state(self, user_id: str, data: dict[str, Any]) -> None:
        uid = user_id or "default"
        clean = _normalize_loaded_state(data)
        root = self._read_file_unlocked()
        if uid == "default":
            users_map = root.get("_users")
            updated = dict(clean)
            if isinstance(users_map, dict):
                updated["_users"] = users_map
            self._write_file_unlocked(updated)
            return
        users_map = root.get("_users") if isinstance(root.get("_users"), dict) else {}
        users_map[uid] = clean
        root["_users"] = users_map
        self._write_file_unlocked(root)


class SqliteRepository(BaseStoreRepository):
    """Per-user durable SQLite repository using Python's built-in sqlite3 module."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ganma_user_states (
                    user_id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path), check_same_thread=False)

    def load_user_state(self, user_id: str = "default") -> dict[str, Any]:
        uid = user_id or "default"
        with self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM ganma_user_states WHERE user_id = ?",
                (uid,),
            ).fetchone()
            if row:
                return _normalize_loaded_state(json.loads(row[0]))
            fresh = _seed_state_copy()
            conn.execute(
                "INSERT INTO ganma_user_states (user_id, state_json, updated_at) VALUES (?, ?, ?)",
                (uid, json.dumps(fresh, ensure_ascii=False), datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()
            return fresh

    def save_user_state(self, user_id: str, data: dict[str, Any]) -> None:
        uid = user_id or "default"
        clean = _normalize_loaded_state(data)
        payload = json.dumps(clean, ensure_ascii=False)
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ganma_user_states (user_id, state_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET state_json = excluded.state_json, updated_at = excluded.updated_at
                """,
                (uid, payload, now_iso),
            )
            conn.commit()


class RestKVRepository(BaseStoreRepository):
    """Vercel KV / Upstash Redis REST API repository (zero extra pip dependencies)."""

    def __init__(self, rest_url: str, rest_token: str, prefix: str = "ganma:user:") -> None:
        self.rest_url = rest_url.rstrip("/")
        self.rest_token = rest_token
        self.prefix = prefix

    def _request(self, method: str, path: str, body: bytes | None = None) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.rest_url}/{path.lstrip('/')}",
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {self.rest_token}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def load_user_state(self, user_id: str = "default") -> dict[str, Any]:
        uid = urllib.parse.quote(user_id or "default", safe="")
        res = self._request("GET", f"get/{self.prefix}{uid}")
        raw = res.get("result")
        if raw:
            parsed = json.loads(raw) if isinstance(raw, str) else raw
            return _normalize_loaded_state(parsed)
        fresh = _seed_state_copy()
        self.save_user_state(user_id or "default", fresh)
        return fresh

    def save_user_state(self, user_id: str, data: dict[str, Any]) -> None:
        uid = urllib.parse.quote(user_id or "default", safe="")
        clean = _normalize_loaded_state(data)
        encoded = json.dumps(clean, ensure_ascii=False).encode("utf-8")
        self._request("POST", f"set/{self.prefix}{uid}", body=encoded)


class PostgresRepository(BaseStoreRepository):
    """PostgreSQL JSONB repository for DATABASE_URL / POSTGRES_URL (requires psycopg)."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self._initialized = False

    def _connect(self):
        try:
            import psycopg  # type: ignore[import-not-found]

            return psycopg.connect(self.dsn)
        except ImportError as exc:
            raise RuntimeError("PostgreSQL persistence requires the 'psycopg' package installed.") from exc

    def _ensure_table(self, conn: Any) -> None:
        if self._initialized:
            return
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS ganma_user_states (
                    user_id TEXT PRIMARY KEY,
                    state_json JSONB NOT NULL,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
                """
            )
        conn.commit()
        self._initialized = True

    def load_user_state(self, user_id: str = "default") -> dict[str, Any]:
        uid = user_id or "default"
        with self._connect() as conn:
            self._ensure_table(conn)
            with conn.cursor() as cur:
                cur.execute("SELECT state_json FROM ganma_user_states WHERE user_id = %s", (uid,))
                row = cur.fetchone()
                if row:
                    val = json.loads(row[0]) if isinstance(row[0], str) else row[0]
                    return _normalize_loaded_state(val)
                fresh = _seed_state_copy()
                cur.execute(
                    "INSERT INTO ganma_user_states (user_id, state_json) VALUES (%s, %s::jsonb)",
                    (uid, json.dumps(fresh, ensure_ascii=False)),
                )
            conn.commit()
            return fresh

    def save_user_state(self, user_id: str, data: dict[str, Any]) -> None:
        uid = user_id or "default"
        clean = _normalize_loaded_state(data)
        with self._connect() as conn:
            self._ensure_table(conn)
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO ganma_user_states (user_id, state_json, updated_at)
                    VALUES (%s, %s::jsonb, NOW())
                    ON CONFLICT (user_id) DO UPDATE SET state_json = EXCLUDED.state_json, updated_at = NOW()
                    """,
                    (uid, json.dumps(clean, ensure_ascii=False)),
                )
            conn.commit()


def create_repository(
    store_path: Path | str | None = None,
    database_url: str | None = None,
) -> BaseStoreRepository:
    """Select an explicit file, SQLite, REST KV, or Postgres persistence backend."""
    if store_path is not None:
        return JsonFileRepository(Path(store_path))

    env_path = (os.getenv("GANMA_STORE_PATH") or "").strip()
    if env_path:
        return JsonFileRepository(Path(env_path))

    kv_url = (os.getenv("KV_REST_API_URL") or "").strip()
    kv_token = (os.getenv("KV_REST_API_TOKEN") or "").strip()
    if kv_url and kv_token:
        return RestKVRepository(kv_url, kv_token)

    dsn = (database_url or os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or "").strip()
    if dsn:
        if dsn.startswith("sqlite:///"):
            return SqliteRepository(Path(dsn.removeprefix("sqlite:///")))
        if dsn.startswith(("postgres://", "postgresql://")):
            return PostgresRepository(dsn)

    db_path = (os.getenv("GANMA_DB_PATH") or "").strip()
    if db_path:
        return SqliteRepository(Path(db_path))

    return JsonFileRepository(_default_store_path())


class Store:
    """Thread-safe multi-user state facade backed by a pluggable StoreRepository."""

    def __init__(
        self,
        path: Path | str | None = None,
        repository: BaseStoreRepository | None = None,
        database_url: str | None = None,
    ) -> None:
        self.repository = repository or create_repository(store_path=path, database_url=database_url)
        self.path = self.repository.path if isinstance(self.repository, JsonFileRepository) else None

    def get_state(self, user_id: str = "default") -> dict[str, Any]:
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            data["evaluated_benefits"] = evaluate_benefits(data.get("profile", {}))
            return data

    def singpass_login(self, persona_id: str = "teo", user_id: str = "default") -> dict[str, Any]:
        persona = SINGPASS_PERSONAS.get(persona_id, SINGPASS_PERSONAS["teo"])
        now_str = datetime.now().strftime("%d %b %Y, %I:%M %p").lstrip("0")
        with _LOCK:
            data = self.repository.load_user_state(user_id)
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
            self.repository.save_user_state(user_id, data)
            data["evaluated_benefits"] = evaluate_benefits(data["profile"])
            return data

    def singpass_oidc_login(
        self,
        profile_data: dict[str, Any],
        nric_masked: str = "",
        user_id: str = "default",
        sub: str = "",
    ) -> dict[str, Any]:
        """Sign in using verified Singpass OIDC / MyInfo claims and persist per-user state."""
        now_str = datetime.now().strftime("%d %b %Y, %I:%M %p").lstrip("0")
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            existing_profile = data.get("profile", {})
            merged = {**copy.deepcopy(SEED_DATA["profile"]), **existing_profile, **copy.deepcopy(profile_data)}
            parts = str(merged.get("name") or "").split()
            if parts:
                merged["initials"] = "".join(p[0].upper() for p in parts[:2])
            data["profile"] = merged
            data["auth"] = {
                "logged_in": True,
                "method": "singpass_oidc",
                "persona_id": user_id,
                "sub": sub or user_id,
                "nric_masked": nric_masked or str(data.get("auth", {}).get("nric_masked") or "SXXXX000A"),
                "last_login": now_str,
            }
            self.repository.save_user_state(user_id, data)
            data["evaluated_benefits"] = evaluate_benefits(data["profile"])
            return data

    def logout(self, user_id: str = "default") -> dict[str, Any]:
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            data["auth"] = {
                **data.get("auth", {}),
                "logged_in": False,
            }
            self.repository.save_user_state(user_id, data)
            data["evaluated_benefits"] = evaluate_benefits(data.get("profile", {}))
            return data

    def set_language(self, language: str, user_id: str = "default") -> dict[str, Any]:
        allowed = {"en", "zh", "ms", "ta"}
        lang = language if language in allowed else "en"
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            data["language"] = lang
            self.repository.save_user_state(user_id, data)
            return data

    def update_profile(self, updates: dict[str, Any], user_id: str = "default") -> dict[str, Any]:
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            profile = data["profile"]
            for field in (
                "name", "greeting_name", "gender", "marital_status",
                "occupation", "home", "tier", "preferred_clinic", "clinic", "next_checkup_date",
            ):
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
            self.repository.save_user_state(user_id, data)
            return profile

    def add_todo(
        self,
        title: str,
        due_date: str = "Soon",
        where: str = "To confirm",
        frequency: str = "One-time",
        tags: list[str] | None = None,
        user_id: str = "default",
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
            data = self.repository.load_user_state(user_id)
            data["todos"].insert(0, new_item)
            self.repository.save_user_state(user_id, data)
            return new_item

    def toggle_todo_done(self, todo_id: str, user_id: str = "default") -> dict[str, Any] | None:
        """Tick a to-do done (or undo it).

        Recurring tasks ("Every 6 months", "Monthly", ...) automatically get their
        next occurrence when ticked done. Unticking removes that auto-created next
        occurrence again, so tapping back and forth never makes duplicates.
        The next occurrence stays hidden until 1 month before it is due
        (see ``todo_visible``), so it can't be ticked again straight away.
        The created item is returned under the key "next_todo" (not saved in the store).
        Returns None if the to-do doesn't exist or is still hidden.
        """
        now = datetime.now()
        today = f"{now.day} {now:%b %Y}"
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            todos = data["todos"]
            for index, item in enumerate(todos):
                if item["id"] != todo_id:
                    continue
                if not todo_visible(item, now.date()):
                    return None
                item["done"] = not bool(item.get("done", False))
                next_item: dict[str, Any] | None = None
                if item["done"]:
                    item["last_done"] = today
                    if _frequency_step(item.get("frequency")) and not item.get("next_id"):
                        next_due = next_due_date(item.get("due_date"), item.get("frequency"), done_on=now)
                        next_item = {
                            "id": f"todo-{uuid.uuid4().hex[:8]}",
                            "title": item.get("title", ""),
                            "frequency": item.get("frequency"),
                            "tags": list(item.get("tags") or []),
                            "due_date": next_due,
                            "where": item.get("where", "To confirm"),
                            "reminded": False,
                            "done": False,
                            "recurring_from": item["id"],
                        }
                        show_from = reappear_date(next_due)
                        if show_from:
                            next_item["show_from"] = show_from.isoformat()
                        item["next_id"] = next_item["id"]
                        todos.insert(index, next_item)
                else:
                    item.setdefault("due_date", "Soon")
                    next_id = item.pop("next_id", None)
                    if next_id:
                        # Undo: drop the auto-created next occurrence if it hasn't been touched.
                        data["todos"] = [
                            t for t in todos if not (t["id"] == next_id and not t.get("done"))
                        ]
                self.repository.save_user_state(user_id, data)
                result = dict(item)
                result["next_todo"] = next_item
                return result
            return None

    def toggle_todo_remind(
        self,
        todo_id: str,
        remind_at: str | None = None,
        user_id: str = "default",
        remind_at_ts: float | None = None,
    ) -> dict[str, Any] | None:
        """Turn a reminder on/off.

        `remind_at` is the label shown to the senior ("Tomorrow 9:00 AM").
        `remind_at_ts` (seconds since epoch, UTC) is the exact time the background
        push should fire (Milestone 3.2). Without it, only the label is saved.
        """
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            for item in data["todos"]:
                if item["id"] == todo_id:
                    item["reminded"] = not bool(item.get("reminded", False))
                    if item["reminded"]:
                        item["remind_at"] = remind_at or item.get("remind_at") or "Scheduled"
                        if remind_at_ts:
                            item["remind_at_ts"] = float(remind_at_ts)
                            item["push_sent"] = False
                    else:
                        item.pop("remind_at", None)
                        item.pop("remind_at_ts", None)
                        item.pop("push_sent", None)
                    self.repository.save_user_state(user_id, data)
                    if item["reminded"] and remind_at_ts:
                        self._register_push_user_unlocked(user_id)
                    return item
            return None

    # ------------------------------------------------------------------
    # Background Web Push (Milestone 3.2)
    # ------------------------------------------------------------------

    def _register_push_user_unlocked(self, user_id: str) -> None:
        """Remember which users have push reminders, so the dispatcher can find them."""
        registry = self.repository.load_user_state(PUSH_REGISTRY_ID)
        users = [u for u in registry.get("push_users", []) if isinstance(u, str)]
        if user_id not in users:
            users.append(user_id)
            registry["push_users"] = users
            self.repository.save_user_state(PUSH_REGISTRY_ID, registry)

    def save_push_subscription(self, subscription: dict[str, Any], user_id: str = "default") -> dict[str, Any]:
        endpoint = str(subscription.get("endpoint") or "").strip()
        keys = subscription.get("keys") if isinstance(subscription.get("keys"), dict) else {}
        p256dh = str(keys.get("p256dh") or "").strip()
        auth = str(keys.get("auth") or "").strip()
        if not endpoint.startswith("https://") or not p256dh or not auth:
            raise ValueError("Invalid push subscription.")
        clean = {
            "endpoint": endpoint,
            "keys": {"p256dh": p256dh, "auth": auth},
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            subs = [s for s in data.get("push_subscriptions", []) if s.get("endpoint") != endpoint]
            subs.append(clean)
            data["push_subscriptions"] = subs[-10:]  # keep the 10 most recent devices
            self.repository.save_user_state(user_id, data)
            self._register_push_user_unlocked(user_id)
        return clean

    def remove_push_subscription(self, endpoint: str, user_id: str = "default") -> bool:
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            subs = data.get("push_subscriptions", [])
            kept = [s for s in subs if s.get("endpoint") != endpoint]
            if len(kept) == len(subs):
                return False
            data["push_subscriptions"] = kept
            self.repository.save_user_state(user_id, data)
            return True

    def add_scan_history(
        self,
        letter: dict[str, Any],
        filename: str = "",
        user_id: str = "default",
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Record a scanned/uploaded letter breakdown and thumbnail in per-user history."""
        now_label = datetime.now().strftime("%d %b %Y, %I:%M %p").lstrip("0")
        record = {
            "id": f"scan-{uuid.uuid4().hex[:8]}",
            "filename": str(filename or letter.get("sender") or "Scanned photo")[:140],
            "scanned_at": now_label,
            "sender": str(letter.get("sender") or "Uploaded Letter")[:160],
            "dated": str(letter.get("dated") or "Today")[:80],
            "letter_type": str(letter.get("letter_type") or "Scanned Letter")[:120],
            "in_short": str(letter.get("in_short") or "")[:1000],
            "steps": list(letter.get("steps") or [])[:5],
            "important": str(letter.get("important") or "")[:500],
            "scam_check": dict(letter.get("scam_check") or {}),
            "key_info": list(letter.get("key_info") or [])[:6],
            "suggested_todo": dict(letter.get("suggested_todo") or {}),
            "preview_text": str(letter.get("preview_text") or "")[:2000],
            "preview_data_url": letter.get("preview_data_url"),
            "image_meta": letter.get("image_meta"),
        }
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            history = list(data.get("scanned_history") or [])
            history.insert(0, record)
            data["scanned_history"] = history[:20]
            self.repository.save_user_state(user_id, data)
            return record, copy.deepcopy(data["scanned_history"])

    def delete_scan_history(self, scan_id: str, user_id: str = "default") -> list[dict[str, Any]] | None:
        """Delete a tracked scanned-letter record by id, returning the updated history or None if not found."""
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            history = list(data.get("scanned_history") or [])
            filtered = [item for item in history if item.get("id") != scan_id]
            if len(filtered) == len(history):
                return None
            data["scanned_history"] = filtered
            self.repository.save_user_state(user_id, data)
            return copy.deepcopy(filtered)

    def claim_due_push_reminders(self, now: float | None = None) -> list[dict[str, Any]]:
        """Find reminders that are due, mark them as sent, and return what to send.

        Marking happens before sending, so two dispatchers running at once (e.g. the
        local loop and a cron call) never send the same reminder twice.
        """
        now_ts = now if now is not None else datetime.now(timezone.utc).timestamp()
        due: list[dict[str, Any]] = []
        with _LOCK:
            registry = self.repository.load_user_state(PUSH_REGISTRY_ID)
            for user_id in registry.get("push_users", []):
                data = self.repository.load_user_state(user_id)
                subs = list(data.get("push_subscriptions") or [])
                changed = False
                for item in data.get("todos", []):
                    ts = item.get("remind_at_ts")
                    if (
                        item.get("reminded")
                        and not item.get("done")
                        and not item.get("push_sent")
                        and isinstance(ts, (int, float))
                        and ts <= now_ts
                    ):
                        item["push_sent"] = True
                        changed = True
                        if subs:
                            due.append({
                                "user_id": user_id,
                                "language": data.get("language", "en"),
                                "todo": copy.deepcopy(item),
                                "subscriptions": copy.deepcopy(subs),
                            })
                if changed:
                    self.repository.save_user_state(user_id, data)
        return due

    def delete_todo(self, todo_id: str, user_id: str = "default") -> bool:
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            before = len(data["todos"])
            data["todos"] = [item for item in data["todos"] if item["id"] != todo_id]
            if len(data["todos"]) == before:
                return False
            self.repository.save_user_state(user_id, data)
            return True

    def add_scan_history(
        self,
        letter: dict[str, Any],
        filename: str = "",
        user_id: str = "default",
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Record a scanned/uploaded letter breakdown and thumbnail in per-user history."""
        now_label = datetime.now().strftime("%d %b %Y, %I:%M %p").lstrip("0")
        record = {
            "id": f"scan-{uuid.uuid4().hex[:8]}",
            "filename": str(filename or letter.get("sender") or "Scanned photo")[:140],
            "scanned_at": now_label,
            "sender": str(letter.get("sender") or "Uploaded Letter")[:160],
            "dated": str(letter.get("dated") or "Today")[:80],
            "letter_type": str(letter.get("letter_type") or "Scanned Letter")[:120],
            "in_short": str(letter.get("in_short") or "")[:1000],
            "steps": list(letter.get("steps") or [])[:5],
            "important": str(letter.get("important") or "")[:500],
            "scam_check": dict(letter.get("scam_check") or {}),
            "key_info": list(letter.get("key_info") or [])[:6],
            "suggested_todo": dict(letter.get("suggested_todo") or {}),
            "preview_text": str(letter.get("preview_text") or "")[:2000],
            "preview_data_url": letter.get("preview_data_url"),
            "image_meta": letter.get("image_meta"),
        }
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            history = list(data.get("scanned_history") or [])
            history.insert(0, record)
            data["scanned_history"] = history[:20]
            self.repository.save_user_state(user_id, data)
            return record, copy.deepcopy(data["scanned_history"])

    def delete_scan_history(self, scan_id: str, user_id: str = "default") -> list[dict[str, Any]] | None:
        """Delete a tracked scanned-letter record by id, returning the updated history or None if not found."""
        with _LOCK:
            data = self.repository.load_user_state(user_id)
            history = list(data.get("scanned_history") or [])
            filtered = [item for item in history if item.get("id") != scan_id]
            if len(filtered) == len(history):
                return None
            data["scanned_history"] = filtered
            self.repository.save_user_state(user_id, data)
            return copy.deepcopy(filtered)


# ---------------------------------------------------------------------------
# Recurring to-dos (Milestone 3.3)
# ---------------------------------------------------------------------------

# frequency label -> (days, months) to step forward
RECURRING_STEPS: dict[str, tuple[int, int]] = {
    "Daily": (1, 0),
    "Weekly": (7, 0),
    "Every 2 weeks": (14, 0),
    "Monthly": (0, 1),
    "Every 3 months": (0, 3),
    "Every 6 months": (0, 6),
    "Every year": (0, 12),
}

_DATE_FORMATS = ("%d %b %Y", "%d %B %Y", "%A, %d %B %Y", "%A, %d %b %Y", "%a, %d %b %Y", "%a %d %b %Y")


def _frequency_step(frequency: Any) -> tuple[int, int] | None:
    return RECURRING_STEPS.get(str(frequency or "").strip())


def _parse_due_date(due_date: Any) -> tuple[datetime, str] | None:
    """Parse '15 Jan 2027', 'Friday, 15 January 2027' or '15 Jan 2027, 9:30 AM'.

    Returns (date, time_suffix) where time_suffix is e.g. ', 9:30 AM' or ''.
    """
    text = str(due_date or "").strip()
    if not text:
        return None
    candidates = [(text, "")]
    if "," in text:
        head, _, tail = text.rpartition(",")
        candidates.append((head.strip(), f", {tail.strip()}"))
    for date_part, suffix in candidates:
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(date_part, fmt), suffix
            except ValueError:
                continue
    return None


def _step_date(date: datetime, days: int, months: int) -> datetime:
    if months:
        month_index = date.month - 1 + months
        year = date.year + month_index // 12
        month = month_index % 12 + 1
        # clamp e.g. 31 Jan + 1 month -> 28/29 Feb
        next_month_first = datetime(year + (month // 12), month % 12 + 1, 1)
        last_day = (next_month_first - timedelta(days=1)).day
        date = date.replace(year=year, month=month, day=min(date.day, last_day))
    if days:
        date = date + timedelta(days=days)
    return date


def next_due_date(due_date: Any, frequency: Any, done_on: datetime | None = None) -> str:
    """Work out the next due date for a recurring task.

    Steps forward from the current due date (or from the day it was done, if the
    due date isn't a real date like "Soon"), and keeps stepping until the result
    is after the day it was done, so an overdue task never gets a past date.
    """
    step = _frequency_step(frequency)
    done_on = done_on or datetime.now()
    if not step:
        return str(due_date or "Soon")
    parsed = _parse_due_date(due_date)
    base, suffix = parsed if parsed else (done_on, "")
    nxt = _step_date(base, *step)
    guard = 0
    while nxt.date() <= done_on.date() and guard < 1000:
        nxt = _step_date(nxt, *step)
        guard += 1
    return f"{nxt.day} {nxt:%b %Y}{suffix}"


# How long before its due date an auto-created recurring to-do shows up again.
REAPPEAR_LEAD_MONTHS = 1


def reappear_date(due_date: Any) -> date | None:
    """Day a recurring to-do due on `due_date` should reappear (1 month before), or None if the date can't be read."""
    parsed = _parse_due_date(due_date)
    if not parsed:
        return None
    return _step_date(parsed[0], 0, -REAPPEAR_LEAD_MONTHS).date()


def todo_visible(item: dict[str, Any], today: date | None = None) -> bool:
    """False while a to-do is waiting for its `show_from` day (an ISO date)."""
    show_from = item.get("show_from")
    if not show_from:
        return True
    try:
        start = date.fromisoformat(str(show_from))
    except ValueError:
        return True
    return (today or datetime.now().date()) >= start


def visible_todos(todos: list[dict[str, Any]], today: date | None = None) -> list[dict[str, Any]]:
    """The to-dos the senior should see right now (hides recurring ones not due within a month)."""
    return [t for t in todos if todo_visible(t, today)]