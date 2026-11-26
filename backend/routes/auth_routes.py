import re

from flask import Blueprint, g, jsonify, request

from services.auth_service import (
    authenticate,
    count_user_analyses,
    create_token,
    get_user_by_id,
    login_required,
    public_user,
    register_user,
)
from database.db import get_db

auth_bp = Blueprint("auth", __name__)

MOBILE_RE = re.compile(r"^[0-9]{10,15}$")


def _user_payload(user: dict) -> dict:
    return public_user(user, count_user_analyses(user["id"]))


@auth_bp.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = " ".join(str(data.get("name") or "").split())
    mobile = re.sub(r"\D", "", str(data.get("mobile") or ""))
    email = str(data.get("email") or "").strip() or None
    password = str(data.get("password") or "")
    confirm = str(data.get("confirm_password") or data.get("confirmPassword") or password)

    if len(name) < 2:
        return jsonify({"error": "Please enter your full name.", "code": "VALIDATION"}), 400
    if not MOBILE_RE.match(mobile):
        return jsonify({"error": "Enter a valid mobile number (10–15 digits).", "code": "VALIDATION"}), 400
    if email and "@" not in email:
        return jsonify({"error": "Enter a valid email address or leave it blank.", "code": "VALIDATION"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters.", "code": "VALIDATION"}), 400
    if password != confirm:
        return jsonify({"error": "Password and confirmation do not match.", "code": "VALIDATION"}), 400

    try:
        user = register_user(name, mobile, password, email)
    except ValueError as exc:
        return jsonify({"error": str(exc), "code": "DUPLICATE"}), 409

    token = create_token(user["id"])
    return jsonify({"access_token": token, "token_type": "bearer", "user": _user_payload(user)}), 201


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    identifier = str(data.get("identifier") or data.get("mobile") or data.get("email") or "")
    password = str(data.get("password") or "")
    if not identifier or not password:
        return jsonify({"error": "Enter your mobile/email and password.", "code": "VALIDATION"}), 400
    user = authenticate(identifier, password)
    if user is None:
        return jsonify({"error": "Incorrect mobile/email or password.", "code": "INVALID_LOGIN"}), 401
    token = create_token(user["id"])
    return jsonify({"access_token": token, "token_type": "bearer", "user": _user_payload(user)}), 200


@auth_bp.route("/auth/logout", methods=["POST"])
@login_required
def logout():
    return jsonify({"ok": True, "message": "Logged out."}), 200


@auth_bp.route("/auth/me", methods=["GET"])
@login_required
def me():
    return jsonify(_user_payload(g.current_user)), 200


@auth_bp.route("/profile", methods=["GET"])
@login_required
def get_profile():
    return jsonify(_user_payload(g.current_user)), 200


@auth_bp.route("/profile", methods=["PUT"])
@login_required
def update_profile():
    data = request.get_json(silent=True) or {}
    user = g.current_user
    db = get_db()

    name = data.get("name")
    email = data.get("email")
    mobile = data.get("mobile")
    theme = data.get("theme_preference")
    notifications = data.get("notifications_enabled")

    if name is not None:
        name = " ".join(str(name).split())
        if len(name) < 2:
            return jsonify({"error": "Name is too short.", "code": "VALIDATION"}), 400
        db.execute("UPDATE users SET name = ? WHERE id = ?", (name, user["id"]))
    if email is not None:
        email_norm = str(email).strip().lower() or None
        if email_norm:
            taken = db.execute(
                "SELECT id FROM users WHERE lower(email) = ? AND id != ?",
                (email_norm, user["id"]),
            ).fetchone()
            if taken:
                return jsonify({"error": "That email is already in use.", "code": "DUPLICATE"}), 409
        db.execute("UPDATE users SET email = ? WHERE id = ?", (email_norm, user["id"]))
    if mobile is not None:
        mobile_digits = re.sub(r"\D", "", str(mobile))
        if not MOBILE_RE.match(mobile_digits):
            return jsonify({"error": "Enter a valid mobile number.", "code": "VALIDATION"}), 400
        taken = db.execute(
            "SELECT id FROM users WHERE mobile = ? AND id != ?",
            (mobile_digits, user["id"]),
        ).fetchone()
        if taken:
            return jsonify({"error": "That mobile number is already in use.", "code": "DUPLICATE"}), 409
        db.execute("UPDATE users SET mobile = ? WHERE id = ?", (mobile_digits, user["id"]))
    if theme in ("system", "light", "dark"):
        db.execute("UPDATE users SET theme_preference = ? WHERE id = ?", (theme, user["id"]))
    if notifications is not None:
        db.execute(
            "UPDATE users SET notifications_enabled = ? WHERE id = ?",
            (1 if notifications else 0, user["id"]),
        )
    db.commit()
    updated = get_user_by_id(user["id"])
    return jsonify(_user_payload(updated)), 200
