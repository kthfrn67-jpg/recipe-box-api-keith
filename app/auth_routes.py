from datetime import datetime, timedelta

import jwt
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User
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

    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        role=role
    )

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "a user with that username or email already exists"}), 409

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email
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

    user = User.query.filter_by(username=username).first()

    if user is None or not verify_password(user.password_hash, password):
        return jsonify({"error": "invalid username or password"}), 401

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")

    return jsonify({"token": token})