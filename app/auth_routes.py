import sqlite3
from flask import Blueprint, jsonify, request, current_app
from app.db import get_db
from datetime import datetime, timedelta
import jwt
from security import hash_password, verify_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/users")
def create_user():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not all(
        isinstance(data.get(field), str) and data[field].strip()
        for field in ("username", "email", "password")
    ):
        return jsonify({
            "error": "username, email, and password are required"
        }), 400

    username = data["username"].strip()
    email = data["email"].strip()
    password_hash = hash_password(data["password"])
    role = "user"

    db = get_db()

    try:
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash, role) "
            "VALUES (?, ?, ?, ?)",
            (username, email, password_hash, role),
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({"error": "a user with that username or email already exists"}), 409

    row = db.execute(
        "SELECT id, username, email FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify({
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not all(
        isinstance(data.get(field), str) and data[field].strip()
        for field in ("username", "password")
    ):
        return jsonify({
            "error": "username and password are required"
        }), 400

    username = data["username"].strip()
    password = data["password"]

    db = get_db()

    row = db.execute(
        "SELECT id, password_hash, role FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    if row is None or not verify_password(row["password_hash"], password):
        return jsonify({"error": "invalid username or password"}), 401

    payload = {
        "sub": str(row["id"]),
        "role": row["role"],
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")

    return jsonify({"token": token})