"""
Authentication & Security Service for The Last Alibi.
- Password hashing via Argon2 (argon2-cffi). Never stores/returns plaintext or hashes.
- Signed expiring auth tokens via itsdangerous.URLSafeTimedSerializer.
- HTTP-only cookie authentication + double-submit CSRF token protection.
- Sliding-window rate limiting on login and registration endpoints.
"""

import hmac
import logging
import os
import re
import secrets
import threading
import time
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Tuple

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from flask import g, jsonify, make_response, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

logger = logging.getLogger(__name__)

_PH = PasswordHasher()

AUTH_COOKIE_NAME = "tla_auth_token"
CSRF_COOKIE_NAME = "tla_csrf_token"
CSRF_HEADER_NAME = "X-CSRF-Token"

TOKEN_MAX_AGE_SECONDS = int(os.getenv("AUTH_TOKEN_TTL_SECONDS", str(7 * 24 * 3600)))
TOKEN_REFRESH_THRESHOLD_SECONDS = int(os.getenv("AUTH_TOKEN_REFRESH_SECONDS", str(24 * 3600)))

_ENV_SECRET = (os.getenv("AUTH_SECRET_KEY") or "").strip()
if not _ENV_SECRET:
    _ENV_SECRET = secrets.token_urlsafe(48)
    logger.warning("AUTH_SECRET_KEY not set; using ephemeral per-process secret (set AUTH_SECRET_KEY for cross-restart token persistence).")

_SERIALIZER = URLSafeTimedSerializer(_ENV_SECRET, salt="tla-player-auth-v1")

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
USERNAME_REGEX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{2,23}$")

# Rate limiter: max requests per window per (bucket, key)
_RATE_LOCK = threading.Lock()
_RATE_BUCKETS: Dict[str, List[float]] = {}


def check_rate_limit(bucket: str, key: str, max_attempts: int = 10, window_seconds: int = 60) -> Tuple[bool, int]:
    """Returns (allowed, retry_after_seconds)."""
    now = time.time()
    cutoff = now - window_seconds
    full_key = f"{bucket}:{key}"
    with _RATE_LOCK:
        hits = [t for t in _RATE_BUCKETS.get(full_key, []) if t > cutoff]
        if len(hits) >= max_attempts:
            retry_after = max(1, int(window_seconds - (now - hits[0])))
            _RATE_BUCKETS[full_key] = hits
            return False, retry_after
        hits.append(now)
        _RATE_BUCKETS[full_key] = hits
        return True, 0


def reset_rate_limits() -> None:
    """Test helper to clear rate-limit counters."""
    with _RATE_LOCK:
        _RATE_BUCKETS.clear()


def hash_password(plain_password: str) -> str:
    return _PH.hash(plain_password)


def verify_password(password_hash: str, plain_password: str) -> bool:
    if not password_hash or not plain_password:
        return False
    try:
        return _PH.verify(password_hash, plain_password)
    except (VerifyMismatchError, InvalidHashError, Exception):
        return False


def validate_registration_input(
    username: str,
    email: str,
    password: str,
    confirm_password: Optional[str] = None,
) -> Optional[str]:
    u = (username or "").strip()
    e = (email or "").strip()
    p = password or ""

    if not USERNAME_REGEX.match(u):
        return "Username must be 3-24 characters, start with a letter/number, and contain only letters, numbers, '_', '.', or '-'."
    if not EMAIL_REGEX.match(e):
        return "Please enter a valid email address."
    if len(p) < 8:
        return "Password must be at least 8 characters long."
    if confirm_password is not None and p != confirm_password:
        return "Password and confirm password do not match."
    return None


def create_auth_token(user_id: str, username: str) -> str:
    return _SERIALIZER.dumps({
        "uid": user_id,
        "usr": username,
        "iat": int(time.time()),
    })


def verify_auth_token(token: str, max_age: int = TOKEN_MAX_AGE_SECONDS) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    try:
        payload = _SERIALIZER.loads(token, max_age=max_age)
        if not isinstance(payload, dict) or not payload.get("uid"):
            return None
        return payload
    except (SignatureExpired, BadSignature, Exception):
        return None


def _is_secure_request() -> bool:
    if os.getenv("COOKIE_SECURE", "").lower() == "true":
        return True
    proto = request.headers.get("X-Forwarded-Proto", "")
    return proto.lower() == "https" or request.is_secure


def attach_auth_cookies(response, token: str, csrf_token: Optional[str] = None):
    secure = _is_secure_request()
    response.set_cookie(
        AUTH_COOKIE_NAME,
        token,
        max_age=TOKEN_MAX_AGE_SECONDS,
        httponly=True,
        samesite="Lax",
        secure=secure,
        path="/",
    )
    csrf = csrf_token or secrets.token_urlsafe(24)
    response.set_cookie(
        CSRF_COOKIE_NAME,
        csrf,
        max_age=TOKEN_MAX_AGE_SECONDS,
        httponly=False,
        samesite="Lax",
        secure=secure,
        path="/",
    )
    return response, csrf


def clear_auth_cookies(response):
    response.delete_cookie(AUTH_COOKIE_NAME, path="/")
    response.delete_cookie(CSRF_COOKIE_NAME, path="/")
    return response


def extract_token_from_request() -> Tuple[Optional[str], bool]:
    """Returns (token, came_from_cookie)."""
    cookie_tok = request.cookies.get(AUTH_COOKIE_NAME)
    if cookie_tok:
        return cookie_tok, True
    auth_hdr = request.headers.get("Authorization") or ""
    if auth_hdr.startswith("Bearer "):
        return auth_hdr[7:].strip(), False
    return None, False


def verify_csrf_for_cookie_auth() -> bool:
    """Validates double-submit CSRF header when authenticating via cookie on unsafe methods."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return True
    cookie_csrf = request.cookies.get(CSRF_COOKIE_NAME)
    header_csrf = request.headers.get(CSRF_HEADER_NAME)
    if not cookie_csrf or not header_csrf:
        return False
    return hmac.compare_digest(cookie_csrf, header_csrf)


def sanitize_user(user_doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not user_doc:
        return None
    return {
        "user_id": user_doc["user_id"],
        "username": user_doc["username"],
        "email": user_doc["email"],
        "avatar": user_doc.get("avatar", "detective_1"),
        "created_at": user_doc.get("created_at"),
    }


def load_authenticated_user(get_user_by_id: Callable[[str], Optional[Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
    token, from_cookie = extract_token_from_request()
    if not token:
        return None
    payload = verify_auth_token(token)
    if not payload:
        return None
    user_doc = get_user_by_id(str(payload["uid"]))
    if not user_doc:
        return None
    g.auth_token_payload = payload
    g.auth_from_cookie = from_cookie
    g.current_user = sanitize_user(user_doc)
    return g.current_user


def make_login_required(get_user_by_id: Callable[[str], Optional[Dict[str, Any]]]):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = load_authenticated_user(get_user_by_id)
            if not user:
                return jsonify({"error": "Authentication required. Please log in."}), 401
            if getattr(g, "auth_from_cookie", False) and not verify_csrf_for_cookie_auth():
                return jsonify({"error": "Invalid or missing CSRF token."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def maybe_refresh_cookie(response, user: Optional[Dict[str, Any]]):
    """Refreshes cookie automatically if the valid token is nearing expiry."""
    if not user or not getattr(g, "auth_from_cookie", False):
        return response
    payload = getattr(g, "auth_token_payload", None) or {}
    iat = payload.get("iat")
    if iat and (time.time() - iat) >= (TOKEN_MAX_AGE_SECONDS - TOKEN_REFRESH_THRESHOLD_SECONDS):
        new_tok = create_auth_token(user["user_id"], user["username"])
        existing_csrf = request.cookies.get(CSRF_COOKIE_NAME)
        response, _ = attach_auth_cookies(response, new_tok, existing_csrf)
    return response
