from flask import Flask
from flask_bcrypt import Bcrypt

from config import Config
from models import db
from models.user import User


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

bcrypt = Bcrypt(app)


def create_user(
    user_id,
    name,
    email,
    password,
    role
):

    existing_user = User.query.filter_by(
        user_id=user_id
    ).first()

    if existing_user:

        print(
            f"{user_id} already exists"
        )

        return

    hashed_password = (
        bcrypt
        .generate_password_hash(password)
        .decode("utf-8")
    )

    user = User(
        user_id=user_id,
        name=name,
        email=email,
        password=hashed_password,
        role=role,
        status="active"
    )

    db.session.add(user)

    db.session.commit()

    print(
        f"{user_id} created successfully"
    )


with app.app_context():

    create_user(
        "STU2026001",
        "Akash",
        "akash@student.com",
        "123456",
        "student"
    )

    create_user(
        "TCH2026001",
        "Dr. Kumar",
        "kumar@college.com",
        "123456",
        "teacher"
    )

    create_user(
        "ADM0001",
        "System Admin",
        "admin@college.com",
        "admin123",
        "admin"
    )