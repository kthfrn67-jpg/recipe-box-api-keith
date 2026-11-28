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

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    @app.get("/recipes")
    def list_recipes():
        rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])

    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        row = get_db().execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        return jsonify(recipe_to_dict(row))

    @app.post("/recipes")
    @require_auth
    def create_recipe():
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not all(
            isinstance(data.get(field), str) and data[field].strip()
            for field in ("title", "ingredients", "instructions")
        ):
            return jsonify({
                "error": "title, ingredients, and instructions are required"
            }), 400

        title = data["title"].strip()
        ingredients = data["ingredients"].strip()
        instructions = data["instructions"].strip()
        is_public = 1 if data.get("is_public") else 0
        owner_id = g.user_id

        db = get_db()

        try:
            cur = db.execute(
                "INSERT INTO recipes (title, ingredients, instructions, "
                "is_public, owner_id) VALUES (?, ?, ?, ?, ?)",
                (title, ingredients, instructions, is_public, owner_id),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            return jsonify({"error": "a recipe with that title already exists"}), 409

        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()

    @app.post("/users")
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
        role = "user"  # default role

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

    @app.post("/login")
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
        token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

        return jsonify({"token": token})

    @app.patch("/recipes/<int:recipe_id>")
    @require_auth
    def update_recipe(recipe_id):
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not any(
            field in data for field in ("title", "ingredients", "instructions", "is_public")
        ):
            return jsonify({
                "error": "at least one of title, ingredients, instructions, or is_public is required"
            }), 400

        db = get_db()

        recipe_row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()

        if recipe_row is None:
            return jsonify({"error": "recipe not found"}), 404

        # Only the recipe owner or an admin can update it.
        user_id = g.user_id
        role = g.role
        if str(recipe_row["owner_id"]) != user_id and role != "admin":
            return jsonify({
                "error": "you do not have permission to update this recipe"
            }), 403

        # Prepare the update statement dynamically based on provided fields.
        fields_to_update = []
        values = []

        for field in ("title", "ingredients", "instructions", "is_public"):
            if field in data:
                fields_to_update.append(f"{field} = ?")
                values.append(data[field])

        if not fields_to_update:
            return jsonify({"error": "no valid fields to update"}), 400

        values.append(recipe_id)

        try:
            db.execute(
                f"UPDATE recipes SET {', '.join(fields_to_update)} WHERE id = ?",
                tuple(values)
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            return jsonify({"error": "a recipe with that title already exists"}), 409

        updated_row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()

    @app.delete("/recipes/<int:recipe_id>")
    @require_auth
    def delete_recipe(recipe_id):
        db = get_db()

        recipe_row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()

        if recipe_row is None:
            return jsonify({"error": "recipe not found"}), 404

        # Only the recipe owner or an admin can delete it.
        user_id = g.user_id
        role = g.role
        if str(recipe_row["owner_id"]) != user_id and role != "admin":
            return jsonify({
                "error": "you do not have permission to delete this recipe"
            }), 403

        db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()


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
