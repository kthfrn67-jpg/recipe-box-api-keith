class Config:
    DEBUG = False
    DB_PATH = "recipes-base.db"



class DevelopmentConfig(Config):
    DEBUG = True
    DB_PATH = "recipes-dev.db"


class TestingConfig(Config):
    DEBUG = False
    DB_PATH = "recipes-test.db"


class ProductionConfig(Config):
    DEBUG = False
    DB_PATH = "recipes.db"  