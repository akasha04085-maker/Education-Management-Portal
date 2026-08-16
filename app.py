from flask import Flask, redirect, url_for
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager

from config import Config
from models import db

from routes.public import public_bp
from routes.auth import auth_bp


app = Flask(__name__)
app.config.from_object(Config)

# Extensions
db.init_app(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Blueprints
app.register_blueprint(public_bp)
app.register_blueprint(auth_bp, url_prefix="/api/auth")


# Create database tables
with app.app_context():
    db.create_all()


# -------------------------
# Dashboard Routes
# -------------------------

@app.route("/student/dashboard")
def student_dashboard():
    return """
    <h1>Student Dashboard</h1>
    <p>Welcome to the Student Portal</p>
    """


@app.route("/teacher/dashboard")
def teacher_dashboard():
    return """
    <h1>Teacher Dashboard</h1>
    <p>Welcome to the Teacher Portal</p>
    """


@app.route("/admin/dashboard")
def admin_dashboard():
    return """
    <h1>Admin Dashboard</h1>
    <p>Welcome to the Admin Portal</p>
    """


@app.route("/health")
def health():
    return {
        "success": True,
        "message": "Education Management Portal API is running"
    }


if __name__ == "__main__":
    app.run(debug=True)