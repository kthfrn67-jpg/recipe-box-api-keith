import os
from dotenv import load_dotenv

load_dotenv()

class RecipesConfig:
    INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN")
    JWT_SECRET = os.getenv("JWT_SECRET")