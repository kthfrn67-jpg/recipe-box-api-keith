import os

def str_to_bool(value: str) -> bool:
    return value.lower() in ("1", "true", "yes", "on")

class Config:
    _jwt = os.getenv("JWT_SECRET")
    if not _jwt:
        raise RuntimeError("JWT_SECRET environment variable is required")
    JWT_SECRET = _jwt
    
    _debug = os.getenv("DEBUG", "false")
    DEBUG = str_to_bool(_debug)

    _db_path = os.getenv("DB_PATH")
    if not _db_path:
        raise RuntimeError("DB_PATH environment variable is required")
    DB_PATH = _db_path

class DevelopmentConfig(Config):
    _jwt = os.getenv("JWT_SECRET")
    if not _jwt:
        raise RuntimeError("JWT_SECRET environment variable is required")
    JWT_SECRET = _jwt

    _debug = os.getenv("DEBUG", "true")
    DEBUG = str_to_bool(_debug)

    _db_path = os.getenv("DB_PATH")
    if not _db_path:
        raise RuntimeError("DB_PATH environment variable is required")
    DB_PATH = _db_path  

class TestingConfig(Config):
    _debug = os.getenv("DEBUG", "false")

    DEBUG = str_to_bool(_debug)

    _db_path = os.getenv("DB_PATH")
    if not _db_path:
        raise RuntimeError("DB_PATH environment variable is required")
    DB_PATH = _db_path


class ProductionConfig(Config):
    _debug = os.getenv("DEBUG", "false")
    DEBUG = str_to_bool(_debug)
    
    _db_path = os.getenv("DB_PATH")
    if not _db_path:
        raise RuntimeError("DB_PATH environment variable is required")
    DB_PATH = _db_path    