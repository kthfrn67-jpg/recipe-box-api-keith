import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

class GatewayConfig:
    USERS_SERVICE_URL = os.environ["USERS_SERVICE_URL"]
    RECIPES_SERVICE_URL = os.environ["RECIPES_SERVICE_URL"]
    INTERNAL_SERVICE_TOKEN = os.environ["INTERNAL_SERVICE_TOKEN"]