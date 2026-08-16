from flask import Blueprint, render_template


public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    return render_template("home.html")


@public_bp.route("/courses")
def courses():
    return render_template("courses.html")


@public_bp.route("/academics")
def academics():
    return render_template("academics.html")


@public_bp.route("/examinations")
def examinations():
    return render_template("examinations.html")


@public_bp.route("/assignments")
def assignments():
    return render_template("assignments.html")


@public_bp.route("/announcements")
def announcements():
    return render_template("announcements.html")


@public_bp.route("/contact")
def contact():
    return render_template("contact.html")


@public_bp.route("/login")
def login():
    return render_template("login.html")