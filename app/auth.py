"""Singpass OIDC / MyInfo integration, PKCE helpers, and signed session tokens for GanMa."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

_RUNTIME_SECRET = secrets.token_urlsafe(32)
SESSION_COOKIE_NAME = "ganma_session"
OIDC_TX_COOKIE_NAME = "ganma_oidc_tx"


def _session_secret() -> bytes:
    secret = (os.getenv("SESSION_SECRET") or os.getenv("GANMA_SESSION_SECRET") or _RUNTIME_SECRET).strip()
    return secret.encode("utf-8")


def is_demo_mode() -> bool:
    """Return True unless SINGPASS_DEMO_MODE is explicitly disabled for strict production OIDC."""
    raw = (os.getenv("SINGPASS_DEMO_MODE") or "").strip().lower()
    if raw in ("0", "false", "no", "off"):
        return False
    return True


def sign_token(payload: dict[str, Any], max_age_seconds: int = 86400 * 7) -> str:
    """Create an HMAC-SHA256 signed URL-safe token with expiration."""
    body = dict(payload)
    body["exp"] = int(time.time()) + max_age_seconds
    raw = base64.urlsafe_b64encode(json.dumps(body, separators=(",", ":"), sort_keys=True).encode("utf-8")).decode("ascii").rstrip("=")
    sig = hmac.new(_session_secret(), raw.encode("ascii"), hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).decode("ascii").rstrip("=")
    return f"{raw}.{sig_b64}"


def verify_token(token: str | None) -> dict[str, Any] | None:
    """Verify HMAC signature and expiry of a token; return claims dict or None."""
    if not token or "." not in token:
        return None
    raw, sig_b64 = token.split(".", 1)
    expected_sig = base64.urlsafe_b64encode(
        hmac.new(_session_secret(), raw.encode("ascii"), hashlib.sha256).digest()
    ).decode("ascii").rstrip("=")
    if not hmac.compare_digest(sig_b64, expected_sig):
        return None
    try:
        padded = raw + "=" * (-len(raw) % 4)
        claims = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
    except Exception:
        return None
    if not isinstance(claims, dict):
        return None
    if int(claims.get("exp", 0)) < int(time.time()):
        return None
    return claims


@dataclass
class SingpassOIDCConfig:
    client_id: str
    client_secret: str
    issuer: str
    redirect_uri: str
    scopes: str

    @classmethod
    def from_env(cls) -> SingpassOIDCConfig:
        return cls(
            client_id=(os.getenv("SINGPASS_CLIENT_ID") or "").strip(),
            client_secret=(os.getenv("SINGPASS_CLIENT_SECRET") or "").strip(),
            issuer=(os.getenv("SINGPASS_ISSUER") or "https://id.singpass.gov.sg").strip().rstrip("/"),
            redirect_uri=(os.getenv("SINGPASS_REDIRECT_URI") or "").strip(),
            scopes=(os.getenv("SINGPASS_SCOPES") or "openid uinfin name dob sex housingtype residentialstatus").strip(),
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.client_id and self.redirect_uri)


def get_auth_config() -> dict[str, Any]:
    cfg = SingpassOIDCConfig.from_env()
    return {
        "demo_mode": is_demo_mode(),
        "oidc_configured": cfg.is_configured,
    }


def _extract_claim_val(claims: dict[str, Any], key: str, default: str = "") -> str:
    val = claims.get(key)
    if isinstance(val, dict):
        if "value" in val and val["value"] is not None:
            return str(val["value"]).strip()
        if "desc" in val and val["desc"] is not None:
            return str(val["desc"]).strip()
    if val is not None:
        return str(val).strip()
    return default


def _mask_nric(uinfin: str) -> str:
    clean = (uinfin or "").strip().upper()
    if len(clean) >= 5:
        return f"{clean[0]}XXXX{clean[-4:]}"
    return "SXXXX000A"


def normalize_myinfo_claims(claims: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    """Convert Singpass ID Token / MyInfo claims into (user_id, profile_dict, masked_nric)."""
    sub = _extract_claim_val(claims, "sub")
    uinfin = _extract_claim_val(claims, "uinfin")
    identity_seed = sub or uinfin or secrets.token_hex(8)
    user_id = f"sp-{hashlib.sha256(identity_seed.encode('utf-8')).hexdigest()[:16]}"
    nric_masked = _mask_nric(uinfin)

    full_name = _extract_claim_val(claims, "name") or "Singpass Senior"
    dob_str = _extract_claim_val(claims, "dob")
    today = datetime.now().date()
    age = 70
    birth_year = today.year - age
    if dob_str:
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
            try:
                dob_dt = datetime.strptime(dob_str[:10], fmt).date()
                birth_year = dob_dt.year
                age = max(1, today.year - dob_dt.year - ((today.month, today.day) < (dob_dt.month, dob_dt.day)))
                break
            except ValueError:
                continue

    if birth_year <= 1949 or age >= 77:
        tier = "Pioneer Generation"
    elif birth_year <= 1959 or age >= 67:
        tier = "Merdeka Generation"
    else:
        tier = "Majulah Package"

    sex_raw = _extract_claim_val(claims, "sex").lower()
    gender = "Female" if sex_raw.startswith("f") else "Male"

    home_raw = _extract_claim_val(claims, "housingtype") or _extract_claim_val(claims, "hdbtype") or "3-room flat"
    parts = [p for p in full_name.split() if p]
    initials = "".join(p[0].upper() for p in parts[:2]) or "SG"
    greeting_name = parts[0].title() if parts else "Friend"

    profile: dict[str, Any] = {
        "name": full_name.title() if full_name.isupper() else full_name,
        "greeting_name": greeting_name,
        "initials": initials,
        "tier": tier,
        "gender": gender,
        "age": age,
        "marital_status": _extract_claim_val(claims, "marital", "Married").title(),
        "occupation": "Retired" if age >= 62 else _extract_claim_val(claims, "occupation", "Employed"),
        "home": home_raw,
        "health": [],
    }
    return user_id, profile, nric_masked


class SingpassOIDCClient:
    """Lightweight PKCE OIDC / MyInfo client for Singpass integration."""

    def __init__(self, config: SingpassOIDCConfig | None = None) -> None:
        self.config = config or SingpassOIDCConfig.from_env()

    @staticmethod
    def generate_pkce_pair() -> tuple[str, str]:
        verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii").rstrip("=")
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
        return verifier, challenge

    def build_authorize_url(self, state: str, nonce: str, code_challenge: str) -> str:
        params = {
            "client_id": self.config.client_id,
            "redirect_uri": self.config.redirect_uri,
            "response_type": "code",
            "scope": self.config.scopes,
            "state": state,
            "nonce": nonce,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }
        return f"{self.config.issuer}/auth?{urllib.parse.urlencode(params)}"

    def exchange_code(self, code: str, code_verifier: str) -> dict[str, Any]:
        payload: dict[str, str] = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.config.redirect_uri,
            "client_id": self.config.client_id,
            "code_verifier": code_verifier,
        }
        if self.config.client_secret:
            payload["client_secret"] = self.config.client_secret
        data = urllib.parse.urlencode(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.config.issuer}/token",
            data=data,
            method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def fetch_userinfo(self, access_token: str) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.config.issuer}/userinfo",
            method="GET",
            headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    @staticmethod
    def decode_id_token_claims(id_token: str) -> dict[str, Any]:
        parts = (id_token or "").split(".")
        if len(parts) != 3:
            return {}
        try:
            padded = parts[1] + "=" * (-len(parts[1]) % 4)
            decoded = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
            return decoded if isinstance(decoded, dict) else {}
        except Exception:
            return {}

    def complete_login(self, code: str, code_verifier: str) -> tuple[str, dict[str, Any], str]:
        tokens = self.exchange_code(code, code_verifier)
        claims: dict[str, Any] = {}
        id_token = str(tokens.get("id_token") or "")
        if id_token:
            claims.update(self.decode_id_token_claims(id_token))
        access_token = str(tokens.get("access_token") or "")
        if access_token:
            try:
                claims.update(self.fetch_userinfo(access_token))
            except Exception:
                if not claims:
                    raise
        return normalize_myinfo_claims(claims)
