from datetime import date, datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import today_ist

jobtracker = Blueprint("jobtracker", __name__)
jobs_col = db["job_applications"]
jobs_col.create_index([("user_id", 1), ("applied_date", -1)])

STATUSES = ["Applied", "Shortlisted", "Interview Scheduled", "Selected", "Rejected"]
MAX_PER_USER = 200


def _clean(data, partial=False):
    """Returns (clean_dict, error_message)."""
    if not isinstance(data, dict):
        return None, "Invalid data."
    clean = {}

    for field, label, limit in (("company", "Company", 80), ("role", "Role", 80)):
        if field in data or not partial:
            value = str(data.get(field) or "").strip()
            if not value:
                return None, label + " is required."
            if len(value) > limit:
                return None, "%s must be at most %d characters." % (label, limit)
            clean[field] = value

    if "applied_date" in data or not partial:
        try:
            clean["applied_date"] = date.fromisoformat(str(data.get("applied_date"))).isoformat()
        except (ValueError, TypeError):
            return None, "Choose a valid application date."

    if "link" in data:
        link = str(data.get("link") or "").strip()
        if link and not link.lower().startswith(("http://", "https://")):
            return None, "Link must start with http:// or https://"
        if len(link) > 300:
            return None, "Link is too long."
        clean["link"] = link
    elif not partial:
        clean["link"] = ""

    if "notes" in data:
        notes = str(data.get("notes") or "").strip()
        if len(notes) > 300:
            return None, "Notes must be at most 300 characters."
        clean["notes"] = notes
    elif not partial:
        clean["notes"] = ""

    if "status" in data or not partial:
        status = data.get("status", "Applied")
        if status not in STATUSES:
            return None, "Choose a valid status."
        clean["status"] = status

    return clean, None


def _to_json(doc):
    return {
        "id": str(doc["_id"]),
        "company": doc["company"],
        "role": doc["role"],
        "applied_date": doc["applied_date"],
        "link": doc.get("link", ""),
        "notes": doc.get("notes", ""),
        "status": doc.get("status", "Applied"),
    }


def _object_id(value):
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


@jobtracker.route("/jobs", methods=["GET"])
@jwt_required()
def list_jobs():
    user_id = get_jwt_identity()
    docs = jobs_col.find({"user_id": user_id}).sort(
        [("applied_date", -1), ("created_at", -1)]
    )
    jobs = [_to_json(d) for d in docs]
    counts = {s: 0 for s in STATUSES}
    for j in jobs:
        counts[j["status"]] = counts.get(j["status"], 0) + 1
    return jsonify(
        {
            "jobs": jobs,
            "counts": counts,
            "total": len(jobs),
            "statuses": STATUSES,
            "today": today_ist().isoformat(),
        }
    ), 200


@jobtracker.route("/jobs", methods=["POST"])
@jwt_required()
def add_job():
    user_id = get_jwt_identity()
    clean, error = _clean(request.get_json(silent=True))
    if error:
        return jsonify({"message": error}), 400
    if jobs_col.count_documents({"user_id": user_id}) >= MAX_PER_USER:
        return jsonify({"message": "You can track up to %d applications." % MAX_PER_USER}), 400
    clean.update({"user_id": user_id, "created_at": datetime.now(timezone.utc)})
    result = jobs_col.insert_one(clean)
    clean["_id"] = result.inserted_id
    return jsonify({"job": _to_json(clean)}), 201


@jobtracker.route("/jobs/<job_id>", methods=["PUT"])
@jwt_required()
def update_job(job_id):
    user_id = get_jwt_identity()
    oid = _object_id(job_id)
    if not oid:
        return jsonify({"message": "Application not found."}), 404
    clean, error = _clean(request.get_json(silent=True), partial=True)
    if error:
        return jsonify({"message": error}), 400
    if not clean:
        return jsonify({"message": "Nothing to update."}), 400
    # user_id is part of the filter: nobody can change another student's application.
    doc = jobs_col.find_one_and_update(
        {"_id": oid, "user_id": user_id}, {"$set": clean}, return_document=True
    )
    if not doc:
        return jsonify({"message": "Application not found."}), 404
    return jsonify({"job": _to_json(doc)}), 200


@jobtracker.route("/jobs/<job_id>", methods=["DELETE"])
@jwt_required()
def delete_job(job_id):
    user_id = get_jwt_identity()
    oid = _object_id(job_id)
    if not oid:
        return jsonify({"message": "Application not found."}), 404
    result = jobs_col.delete_one({"_id": oid, "user_id": user_id})
    if result.deleted_count == 0:
        return jsonify({"message": "Application not found."}), 404
    return jsonify({"message": "Deleted."}), 200
