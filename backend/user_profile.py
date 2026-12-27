
import bcrypt
from bson import ObjectId
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from security import password_problem, rate_limit
from streak import activity, today_ist, compute_streaks
from datetime import date

profile = Blueprint("profile", __name__)
users = db["users"]


def get_user(user_id):
    return users.find_one({"_id": ObjectId(user_id)})


@profile.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = get_user(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    dates = {
        date.fromisoformat(x)
        for x in activity.distinct("date", {"user_id": user_id})
    }

    current, longest = compute_streaks(dates, today_ist())

    return jsonify({
        "name": user["name"],
        "email": user["email"],
        "paths": db["user_paths"].count_documents({"user_id": user_id}),
        "active_days": len(dates),
        "current_streak": current,
        "longest_streak": longest,
    }), 200


@profile.route("/profile/name", methods=["PUT"])
@jwt_required()
def update_name():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()

    if len(name) < 2:
        return jsonify({"message": "Name must be at least 2 characters"}), 400

    if len(name) > 50:
        return jsonify({"message": "Name must be under 50 characters"}), 400

    users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"name": name}}
    )

    return jsonify({"message": "Name updated", "name": name}), 200


@profile.route("/profile/password", methods=["POST"])
@jwt_required()
@rate_limit(
    "change_password",
    5,
    600,
    key_func=get_jwt_identity,
    message="Too many password attempts. Please wait a few minutes."
)
def change_password():
    user_id = get_jwt_identity()
    user = get_user(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    data = request.get_json() or {}
    current = data.get("current_password") or ""
    new = data.get("new_password") or ""

    if not bcrypt.checkpw(current.encode("utf-8"), user["password"]):
        return jsonify({"message": "Current password is wrong"}), 401

    problem = password_problem(new)

    if problem:
        return jsonify({
            "message": "New password: " + problem[0].lower() + problem[1:]
        }), 400

    if new == current:
        return jsonify({"message": "New password must be different"}), 400

    hashed = bcrypt.hashpw(new.encode("utf-8"), bcrypt.gensalt())

    users.update_one(
        {"_id": user["_id"]},
        {"$set": {"password": hashed}}
    )

    return jsonify({"message": "Password changed"}), 200
