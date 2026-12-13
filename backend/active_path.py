from bson import ObjectId
from datetime import datetime, timezone
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from careers import CATALOG_BY_ID, user_paths

active_path = Blueprint("active_path", __name__)
users = db["users"]


def get_active_path_id(user_id):
    """Return the user's active career path id, or None if not chosen / no longer valid."""
    user = users.find_one({"_id": ObjectId(user_id)}, {"active_path": 1})
    path_id = (user or {}).get("active_path")

    # The saved path must still be one of the user's paths and still exist in the catalog.
    if (
        not path_id
        or path_id not in CATALOG_BY_ID
        or not user_paths.find_one({"user_id": user_id, "path_id": path_id})
    ):
        return None
    return path_id


@active_path.route("/active-path", methods=["GET"])
@jwt_required()
def get_active_path():
    path_id = get_active_path_id(get_jwt_identity())
    if not path_id:
        return {"active_path": None, "path": None}, 200
    return {"active_path": path_id, "path": CATALOG_BY_ID[path_id]}, 200


@active_path.route("/active-path", methods=["PUT"])
@jwt_required()
def set_active_path():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    path_id = data.get("path_id")

    if path_id not in CATALOG_BY_ID:
        return {"message": "Unknown career path"}, 400

    # Make sure the path is in the user's list (does nothing if it is already there).
    user_paths.update_one(
        {"user_id": user_id, "path_id": path_id},
        {
            "$setOnInsert": {
                "completed": [],
                "added_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )

    users.update_one({"_id": ObjectId(user_id)}, {"$set": {"active_path": path_id}})
    return {"message": "Active path updated", "path": CATALOG_BY_ID[path_id]}, 200