"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3

from flask import Flask, g, jsonify, request, current_app
from security import hash_password, verify_password
from dotenv import load_dotenv
import os
import jwt
from datetime import datetime, timedelta
load_dotenv(override=True)  # Load environment variables from .env file
from app.config import DevelopmentConfig, TestingConfig, ProductionConfig

JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is missing")

from functools import wraps


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({"error": "Authorization header is missing"}), 401

        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "Authorization header must use Bearer <token>"
            }), 401

        token = parts[1]

        try:
            payload = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "Invalid token"}), 401

        if payload.get("sub") is None or payload.get("role") is None:
            return jsonify({"error": "Invalid token payload"}), 401

        g.user_id = payload["sub"]
        g.role = payload["role"]

        return f(*args, **kwargs)

    return wrapper



def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object({
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig
    }.get(config_name, DevelopmentConfig))

    from app.recipe_routes import recipes_bp
    from app.auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    return app


def get_db():
    if "db" not in g:
        path = current_app.config["DB_PATH"]
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


if __name__ == "__main__":
    app.run(debug=True)
