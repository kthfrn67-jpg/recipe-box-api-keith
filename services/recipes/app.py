import hmac
from flask import Flask, request
from .config import RecipesConfig
from .jwt_utils import verify_jwt

def create_app():
    app = Flask(__name__)
    app.config.from_object(RecipesConfig)

    @app.get("/health")
    def health():
        return {"status": "ok"}, 200

    @app.get("/recipes")
    def list_recipes():
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return {"error": "missing or invalid token"}, 401

        secret = app.config.get("JWT_SECRET")
        if not secret:
            return {"error": "missing or invalid token"}, 401

        try:
            verify_jwt(auth[len("Bearer "):], secret)
        except Exception:
            return {"error": "missing or invalid token"}, 401

        supplied = request.headers.get("X-Internal-Service-Token", "")
        expected = app.config.get("INTERNAL_SERVICE_TOKEN") or ""
        if not expected or not hmac.compare_digest(supplied, expected):
            return {"error": "forbidden"}, 403

        return [{"id": 1, "title": "test recipe"}], 200
    
    return app