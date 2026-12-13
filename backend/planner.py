from datetime import date, datetime, timedelta, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import today_ist
from dsa import TOPICS as DSA_TOPICS
from aptitude import CATEGORIES as APT_CATEGORIES
from core import subjects_for_path
from active_path import get_active_path_id
from mock import public_types, sessions_query

planner = Blueprint("planner", __name__)
tasks_col = db["planner_tasks"]
tasks_col.create_index([("user_id", 1), ("date", 1)])

CATEGORIES = ["DSA", "Aptitude", "Core Subjects", "Interview"]
MAX_TITLE = 120
MAX_TASKS_PER_DAY = 30


def _parse_date(value):
    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None


def _clean_task_input(data, partial=False):
    """Check the fields sent by the browser. Returns (clean_dict, error_message)."""
    clean = {}

    if "title" in data or not partial:
        title = str(data.get("title", "")).strip()
        if not title:
            return None, "Task title is required."
        if len(title) > MAX_TITLE:
            return None, "Task title must be at most %d characters." % MAX_TITLE
        clean["title"] = title

    if "category" in data or not partial:
        category = data.get("category")
        if category not in CATEGORIES:
            return None, "Choose a valid category."
        clean["category"] = category

    if "date" in data or not partial:
        d = _parse_date(data.get("date"))
        if not d:
            return None, "Choose a valid date."
        clean["date"] = d.isoformat()

    if "minutes" in data:
        raw = data.get("minutes")
        if raw in (None, ""):
            clean["minutes"] = None
        else:
            try:
                minutes = int(raw)
            except (ValueError, TypeError):
                return None, "Minutes must be a number."
            if minutes < 5 or minutes > 600:
                return None, "Minutes must be between 5 and 600."
            clean["minutes"] = minutes
    elif not partial:
        clean["minutes"] = None

    if "status" in data:
        if data.get("status") not in ("pending", "completed"):
            return None, "Status must be pending or completed."
        clean["status"] = data["status"]

    return clean, None


def _to_json(doc):
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "category": doc["category"],
        "date": doc["date"],
        "minutes": doc.get("minutes"),
        "status": doc.get("status", "pending"),
    }


def _progress(tasks):
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "completed")
    return {"total": total, "done": done, "percent": round(done * 100 / total) if total else 0}


def _object_id(task_id):
    try:
        return ObjectId(task_id)
    except (InvalidId, TypeError):
        return None


@planner.route("/planner/tasks", methods=["GET"])
@jwt_required()
def list_tasks():
    user_id = get_jwt_identity()
    start = _parse_date(request.args.get("start"))
    end = _parse_date(request.args.get("end"))
    if not start or not end or end < start or (end - start).days > 31:
        return jsonify({"message": "Choose a valid date range (max 31 days)."}), 400

    docs = tasks_col.find(
        {"user_id": user_id, "date": {"$gte": start.isoformat(), "$lte": end.isoformat()}}
    ).sort([("date", 1), ("created_at", 1)])
    tasks = [_to_json(d) for d in docs]
    return jsonify(
        {
            "tasks": tasks,
            "progress": _progress(tasks),
            "today": today_ist().isoformat(),
            "categories": CATEGORIES,
        }
    ), 200


@planner.route("/planner/tasks", methods=["POST"])
@jwt_required()
def add_task():
    user_id = get_jwt_identity()
    clean, error = _clean_task_input(request.get_json(silent=True) or {})
    if error:
        return jsonify({"message": error}), 400

    if tasks_col.count_documents({"user_id": user_id, "date": clean["date"]}) >= MAX_TASKS_PER_DAY:
        return jsonify({"message": "You can add up to %d tasks per day." % MAX_TASKS_PER_DAY}), 400

    clean.update(
        {
            "user_id": user_id,
            "status": "pending",
            "created_at": datetime.now(timezone.utc),
        }
    )
    result = tasks_col.insert_one(clean)
    clean["_id"] = result.inserted_id
    return jsonify({"task": _to_json(clean)}), 201


@planner.route("/planner/tasks/<task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id):
    user_id = get_jwt_identity()
    oid = _object_id(task_id)
    if not oid:
        return jsonify({"message": "Task not found."}), 404

    clean, error = _clean_task_input(request.get_json(silent=True) or {}, partial=True)
    if error:
        return jsonify({"message": error}), 400
    if not clean:
        return jsonify({"message": "Nothing to update."}), 400
    if clean.get("status") == "completed":
        clean["completed_at"] = datetime.now(timezone.utc)

    # user_id is part of the filter, so one student can never change another student's task.
    result = tasks_col.find_one_and_update(
        {"_id": oid, "user_id": user_id}, {"$set": clean}, return_document=True
    )
    if not result:
        return jsonify({"message": "Task not found."}), 404
    return jsonify({"task": _to_json(result)}), 200


@planner.route("/planner/tasks/<task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    user_id = get_jwt_identity()
    oid = _object_id(task_id)
    if not oid:
        return jsonify({"message": "Task not found."}), 404
    result = tasks_col.delete_one({"_id": oid, "user_id": user_id})
    if result.deleted_count == 0:
        return jsonify({"message": "Task not found."}), 404
    return jsonify({"message": "Task deleted."}), 200


def build_suggestions(user_id, path_id, pending_titles):
    """Simple suggestions from the student's real progress (weak or untouched topics)."""
    suggestions = []

    # 1. Weak aptitude categories (at least 3 answers and accuracy below 60%).
    apt_doc = db["aptitude_progress"].find_one({"user_id": user_id}) or {}
    answers = apt_doc.get("answers", {})
    weak = []
    for c in APT_CATEGORIES:
        attempted = [answers[q["id"]] for q in c["items"] if q["id"] in answers]
        if len(attempted) >= 3:
            accuracy = round(sum(1 for a in attempted if a.get("correct")) * 100 / len(attempted))
            if accuracy < 60:
                weak.append((accuracy, c["title"]))
    weak.sort()
    for accuracy, title in weak[:2]:
        suggestions.append(
            {
                "title": "Revise Aptitude: " + title,
                "category": "Aptitude",
                "minutes": 30,
                "reason": "Your accuracy here is %d%%." % accuracy,
            }
        )

    # 2. First DSA topic that still has unsolved questions.
    dsa_doc = db["dsa_progress"].find_one({"user_id": user_id}) or {}
    solved = set(dsa_doc.get("solved", []))
    for t in DSA_TOPICS:
        left = [q for q in t["items"] if q["id"] not in solved]
        if left:
            suggestions.append(
                {
                    "title": "Solve 2 DSA problems: " + t["title"],
                    "category": "DSA",
                    "minutes": 45,
                    "reason": "%d problems are still unsolved in this topic." % len(left),
                }
            )
            break

    # 3. Core subject with the lowest progress in the active career path.
    core_doc = db["core_progress"].find_one({"user_id": user_id}) or {}
    done_ids = set(core_doc.get("topics", []))
    lowest = None
    for s in subjects_for_path(path_id):
        total = len(s["topic_items"])
        done = sum(1 for t in s["topic_items"] if t["id"] in done_ids)
        if done < total:
            ratio = done / total if total else 1
            if lowest is None or ratio < lowest[0]:
                nxt = next(t for t in s["topic_items"] if t["id"] not in done_ids)
                lowest = (ratio, s["title"], nxt["title"], done, total)
    if lowest:
        suggestions.append(
            {
                "title": "Study %s: %s" % (lowest[1], lowest[2]),
                "category": "Core Subjects",
                "minutes": 30,
                "reason": "%d of %d topics done in this subject." % (lowest[3], lowest[4]),
            }
        )

    # 4. A mock interview if none is completed yet for this career path.
    completed = db["mock_sessions"].count_documents(
        sessions_query(user_id, path_id, {"status": "completed"})
    )
    if completed == 0:
        types = public_types(path_id)
        pick = types[2] if len(types) > 2 else (types[0] if types else None)
        if pick:
            suggestions.append(
                {
                    "title": "Take a mock interview: " + pick["title"],
                    "category": "Interview",
                    "minutes": 30,
                    "reason": "You have not completed a mock interview in this path yet.",
                }
            )

    return [s for s in suggestions if s["title"] not in pending_titles][:4]


@planner.route("/planner/suggestions", methods=["GET"])
@jwt_required()
def suggestions():
    user_id = get_jwt_identity()
    path_id = get_active_path_id(user_id)
    pending = {
        d["title"]
        for d in tasks_col.find({"user_id": user_id, "status": "pending"}, {"title": 1})
    }
    return jsonify({"suggestions": build_suggestions(user_id, path_id, pending)}), 200
