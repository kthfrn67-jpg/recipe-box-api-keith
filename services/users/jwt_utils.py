from datetime import datetime, timedelta, timezone
import jwt
from .config import UsersConfig

def create_jwt(user_id: int, role: str = "user") -> str:
    payload = {"sub": str(user_id), "role": role,
               "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    return jwt.encode(payload, UsersConfig.JWT_SECRET, algorithm="HS256")

def verify_jwt(token: str) -> dict:
    return jwt.decode(token, UsersConfig.JWT_SECRET, algorithms=["HS256"])