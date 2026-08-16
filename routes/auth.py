from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token

from models.user import User


auth_bp = Blueprint("auth", __name__)

bcrypt = Bcrypt()


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Request body is required"
        }), 400

    user_id = data.get("user_id")
    password = data.get("password")

    if not user_id or not password:
        return jsonify({
            "success": False,
            "message": "User ID and password are required"
        }), 400

    user_id = user_id.strip()

    user = User.query.filter_by(
        user_id=user_id
    ).first()

    if not user:
        return jsonify({
            "success": False,
            "message": "Invalid User ID or password"
        }), 401

    if user.status != "active":
        return jsonify({
            "success": False,
            "message": "Account is inactive"
        }), 403

    if not bcrypt.check_password_hash(
        user.password,
        password
    ):
        return jsonify({
            "success": False,
            "message": "Invalid User ID or password"
        }), 401

    token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
            "user_id": user.user_id,
            "name": user.name
        }
    )

    return jsonify({
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "user_id": user.user_id,
            "name": user.name,
            "role": user.role
        }
    }), 200