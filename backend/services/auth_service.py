from functools import wraps
from typing import Any, Dict, Optional

from flask import g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from config import Config
from database.db import get_db
from security import hash_password, verify_password


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(Config.SECRET_KEY, salt="veruscan-auth")


def create_token(user_id: int) -> str:
    return _serializer().dumps({"uid": int(user_id)})


def decode_token(token: str) -> int:
    data = _serializer().loads(token, max_age=Config.TOKEN_MAX_AGE_SECONDS)
    return int(data["uid"])


def public_user(user: Dict[str, Any], total_analyses: int = 0) -> Dict[str, Any]:
    return {
        "id": user["id"],
        "name": user["name"],
        "mobile": user["mobile"],
        "email": user.get("email"),
        "theme_preference": user.get("theme_preference") or "system",
        "notifications_enabled": bool(user.get("notifications_enabled", 1)),
        "created_at": str(user.get("created_at") or ""),
        "total_analyses": int(total_analyses),
    }


def count_user_analyses(user_id: int) -> int:
    db = get_db()
    row = db.execute("SELECT COUNT(*) AS n FROM scans WHERE user_id = ?", (user_id,)).fetchone()
    return int(row["n"] if row else 0)


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def find_user_by_identifier(identifier: str) -> Optional[Dict[str, Any]]:
    identifier = (identifier or "").strip()
    db = get_db()
    if "@" in identifier:
        row = db.execute("SELECT * FROM users WHERE lower(email) = ?", (identifier.lower(),)).fetchone()
        return dict(row) if row else None
    digits = "".join(ch for ch in identifier if ch.isdigit())
    row = db.execute(
        "SELECT * FROM users WHERE mobile = ? OR mobile = ?",
        (identifier, digits),
    ).fetchone()
    return dict(row) if row else None


def register_user(name: str, mobile: str, password: str, email: Optional[str] = None) -> Dict[str, Any]:
    db = get_db()
    email_norm = email.lower().strip() if email else None
    if db.execute("SELECT id FROM users WHERE mobile = ?", (mobile,)).fetchone():
        raise ValueError("An account with this mobile number already exists.")
    if email_norm and db.execute("SELECT id FROM users WHERE lower(email) = ?", (email_norm,)).fetchone():
        raise ValueError("An account with this email already exists.")
    db.execute(
        """
        INSERT INTO users (name, mobile, email, password_hash)
        VALUES (?, ?, ?, ?)
        """,
        (name, mobile, email_norm, hash_password(password)),
    )
    db.commit()
    user = find_user_by_identifier(mobile)
    if user is None:
        raise RuntimeError("Could not create account.")
    return user


def authenticate(identifier: str, password: str) -> Optional[Dict[str, Any]]:
    user = find_user_by_identifier(identifier)
    if user is None or not verify_password(password, user["password_hash"]):
        return None
    return user


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization") or ""
        if not header.startswith("Bearer "):
            return jsonify({"error": "Please log in to continue.", "code": "UNAUTHORIZED"}), 401
        try:
            user_id = decode_token(header.split(" ", 1)[1].strip())
        except SignatureExpired:
            return jsonify({"error": "Your session expired. Please log in again.", "code": "UNAUTHORIZED"}), 401
        except (BadSignature, KeyError, TypeError, ValueError):
            return jsonify({"error": "Invalid session. Please log in again.", "code": "UNAUTHORIZED"}), 401
        user = get_user_by_id(user_id)
        if user is None:
            return jsonify({"error": "Account not found. Please log in again.", "code": "UNAUTHORIZED"}), 401
        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper
