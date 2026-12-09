from flask import Flask, jsonify
from dotenv import load_dotenv
load_dotenv(override=True)
from app.models import User, Recipe
from app.extensions import db, migrate, cache, limiter
from app.config import DevelopmentConfig, TestingConfig, ProductionConfig

def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object({
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig
    }.get(config_name, DevelopmentConfig))

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)
    
    from app.recipe_routes import recipes_bp
    from app.auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    return app



