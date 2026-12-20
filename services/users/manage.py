from flask_migrate import Migrate
from services.users.app import create_app, db

app = create_app()
migrate = Migrate(app, db, directory="services/users/migrations")
  