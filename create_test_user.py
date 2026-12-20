from services.users.app import create_app, db, User
from security import hash_password

app = create_app()
with app.app_context():
    email = "test@example.com"
    if User.query.filter_by(email=email).first():
        print("user already exists")
    else:
        db.session.add(User(email=email, password_hash=hash_password("test-password-123")))
        db.session.commit()
        print("created")