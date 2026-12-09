from datetime import datetime, timedelta

import jwt
from flask import Blueprint, current_app, jsonify, request, g
from sqlalchemy.exc import IntegrityError
from app.auth_service import require_auth   
from app.extensions import db, limiter
from app.models import User
from security import hash_password, verify_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/users")
@limiter.limit("6 per minute")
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
    bio = data.get("bio")
    if bio is not None:
       if not isinstance(bio, str) or len(bio.strip()) > 200:
           return jsonify({"error": "bio must be a string of 200 characters or fewer"}), 400
       bio = bio.strip() or None

    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        role=role,
        bio=bio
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
        "email": user.email,
        "bio": user.bio
    }), 201

@auth_bp.patch("/users/<int:user_id>")
@limiter.limit("10 per minute")
@require_auth
def update_user_bio(user_id):
    if str(user_id) != g.user_id and g.role != "admin":
        return jsonify({"error": "forbidden"}), 403

    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "user not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {"bio"}:
        return jsonify({"error": "only bio can be updated"}), 400

    bio = data["bio"]
    if bio is not None:
        if not isinstance(bio, str) or len(bio.strip()) > 200:
            return jsonify({"error": "bio must be a string of 200 characters or fewer"}), 400
        bio = bio.strip() or None

    user.bio = bio
    db.session.commit()
    return jsonify({"id": user.id, "username": user.username, "bio": user.bio}), 200

@auth_bp.post("/login")
@limiter.limit("6 per minute")  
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