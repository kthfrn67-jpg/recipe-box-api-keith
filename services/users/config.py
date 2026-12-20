import os
from dotenv import load_dotenv
load_dotenv(override=True)

class UsersConfig:
    SQLALCHEMY_DATABASE_URI = "sqlite:///users-dev.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("USERS_SECRET_KEY", "dev-users-secret")
    JWT_SECRET = os.getenv("JWT_SECRET")