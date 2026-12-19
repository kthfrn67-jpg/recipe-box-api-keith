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
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DB_PATH)}"

    SLOW_SERVICE_BASE_URL = os.getenv("SLOW_SERVICE_BASE_URL", "http://127.0.0.1:5001")

    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30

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
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DB_PATH)}"

    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30

class TestingConfig(Config):
    DEBUG = False
    TESTING = True
    DB_PATH = "./test_recipes.sqlite"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DB_PATH)}"

    CACHE_TYPE = "NullCache"
    CACHE_DEFAULT_TIMEOUT = 30

    RATELIMIT_ENABLED = False  # Disable rate limiting for testing

class ProductionConfig(Config):
    _debug = os.getenv("DEBUG", "false")
    DEBUG = str_to_bool(_debug)

    _db_path = os.getenv("DB_PATH")
    if not _db_path:
        raise RuntimeError("DB_PATH environment variable is required")
    DB_PATH = _db_path 

    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30   