from flask import Flask, g, jsonify
from dotenv import load_dotenv
from app.models import User, Recipe
load_dotenv(override=True)
from app.extensions import db, migrate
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

    from app.recipe_routes import recipes_bp
    from app.auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    return app



