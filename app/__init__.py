import sqlite3

from flask import Flask, g, jsonify, request, current_app
from security import hash_password, verify_password
from dotenv import load_dotenv
import os
import jwt
from datetime import datetime, timedelta
load_dotenv(override=True)  # Load environment variables from .env file
from app.config import DevelopmentConfig, TestingConfig, ProductionConfig
from app.db import get_db
JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is missing")

def create_app(config_name="development"):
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

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


