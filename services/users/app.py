from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from .config import UsersConfig
from security import verify_password
from .jwt_utils import create_jwt

db = SQLAlchemy()

class User(db.Model):
        id = db.Column(db.Integer, 
    primary_key=True)
        email = db.Column(db.String(255), 
    unique=True, nullable=False)
        password_hash = db.Column(db.String(255), 
    nullable=False)

def create_app():
    app = Flask(__name__)
    app.config.from_object(UsersConfig)

    db.init_app(app)

    
    @app.get("/health")
    def health():
        return {"status": "users service ok"}

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        user = User.query.filter_by(email=data.get("email")).first()
        if user is None or not verify_password(user.password_hash, data.get("password", "")):
            return jsonify({"error": "invalid credentials"}), 401
        return jsonify({"token": create_jwt(user.id)})
    
    return app