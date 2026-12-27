import re
import bcrypt
from bson import ObjectId
from pymongo.errors import DuplicateKeyError, PyMongoError
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from db import db
from security import password_problem, rate_limit

auth = Blueprint("auth", __name__)
users = db["users"]

# One account per email, enforced by the database (also stops double sign-ups).
try:
    users.create_index("email", unique=True)
except PyMongoError as e:
    # Existing duplicate emails would block the index. Log it and keep running.
    print("Could not create unique email index:", type(e).__name__)

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+")


@auth.route("/register", methods=["POST"])
@rate_limit("register", 5, 600, message="Too many sign-up attempts. Please try again in a few minutes.")
def register():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return {"message": "Name, email and password are required"}, 400

    if len(name) < 2 or len(name) > 50:
        return {"message": "Name must be between 2 and 50 characters"}, 400

    if len(email) > 120 or not EMAIL_PATTERN.fullmatch(email):
        return {"message": "Please enter a valid email address"}, 400

    problem = password_problem(password)
    if problem:
        return {"message": problem}, 400

    if users.find_one({"email": email}):
        return {"message": "Email already registered"}, 409

    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        users.insert_one({"name": name, "email": email, "password": hashed})
    except DuplicateKeyError:
        return {"message": "Email already registered"}, 409

    return {"message": "Registration successful"}, 201


@auth.route("/login", methods=["POST"])
@rate_limit("login", 10, 300, message="Too many login attempts. Please wait a few minutes and try again.")
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return {"message": "Email and password are required"}, 400

    user = users.find_one({"email": email})

    if not user or not bcrypt.checkpw(password.encode("utf-8"), user["password"]):
        return {"message": "Invalid email or password"}, 401

    token = create_access_token(identity=str(user["_id"]))

    return {
        "message": "Login successful",
        "token": token,
        "user": {"name": user["name"], "email": user["email"]},
    }, 200


@auth.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = users.find_one({"_id": ObjectId(user_id)}, {"password": 0})

    if not user:
        return {"message": "User not found"}, 404

    return {"name": user["name"], "email": user["email"]}, 200
