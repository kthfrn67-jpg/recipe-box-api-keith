import httpx
from flask import Flask, request
from .config import GatewayConfig

def create_app():
    app = Flask(__name__)
    app.config.from_object(GatewayConfig)

    @app.get("/health")
    def health():
        return {"status": "ok"}, 200

    @app.post("/login")
    async def login():
        data = request.get_json(silent=True) or {}
        users_url = app.config["USERS_SERVICE_URL"]

        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.post(f"{users_url}/login", json=data)
        except httpx.RequestError:
            return {"error": "users service unavailable"}, 502

        try:
            body = resp.json()
        except ValueError:
            return {"error": "bad response from users service"}, 502

        return body, resp.status_code

    @app.get("/dashboard")
    async def dashboard():
        auth_header = request.headers.get("Authorization", "")
        token = auth_header[len("Bearer "):].strip() if auth_header.startswith("Bearer ") else ""

        if not token:
            return {"error": "missing or invalid token"}, 401

        recipes_url = app.config["RECIPES_SERVICE_URL"]
        internal_token = app.config["INTERNAL_SERVICE_TOKEN"]

        recipes_data = None
        try:
            async with httpx.AsyncClient(timeout=1.0) as client:
                resp = await client.get(
                    f"{recipes_url}/recipes",
                    headers={
                        "Authorization": auth_header,
                        "X-Internal-Service-Token": internal_token,
                    },
                )
            if resp.status_code == 401:
                return {"error": "missing or invalid token"}, 401
            if resp.is_success:
                recipes_data = resp.json()
        except (httpx.TimeoutException, httpx.RequestError, ValueError):
            recipes_data = None

        user = {"id": "from-token", "role": "user"}

        if recipes_data is None:
            return {
                "user": user,
                "recipes": None,
                "partial": True,
                "missing": ["recipes"],
                "message": "Recipes service unavailable; returning user info only.",
            }, 200

        return {"user": user, "recipes": recipes_data, "partial": False}, 200
    
    return app