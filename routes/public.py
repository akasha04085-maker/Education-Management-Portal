from flask import Blueprint, render_template


public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    return render_template("home.html")


@public_bp.route("/login")
def login():
    return render_template("login.html")


@public_bp.route("/courses")
def courses():
    return "<h1>Courses Page</h1>"


@public_bp.route("/contact")
def contact():
    return "<h1>Contact Page</h1>"