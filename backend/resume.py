import re
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db

resume = Blueprint("resume", __name__)
resumes = db["resumes"]
resumes.create_index("user_id", unique=True)

TEMPLATES = ["classic", "modern", "minimal"]
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+$")

# Limits keep one student from storing huge documents.
MAX_EDUCATION = 5
MAX_PROJECTS = 6
MAX_CERTS = 8
MAX_SKILLS = 40


def _text(value, limit):
    return str(value if value is not None else "").strip()[:limit]


def _clean_list(items, fields, max_items):
    """fields = {name: max_length}. Keeps only known fields and drops fully empty rows."""
    if not isinstance(items, list):
        return []
    cleaned = []
    for item in items[:max_items]:
        if not isinstance(item, dict):
            continue
        row = {name: _text(item.get(name), limit) for name, limit in fields.items()}
        if any(row.values()):
            cleaned.append(row)
    return cleaned


def clean_resume(data):
    """Returns (clean_resume, error_message)."""
    if not isinstance(data, dict):
        return None, "Invalid resume data."

    personal_in = data.get("personal") if isinstance(data.get("personal"), dict) else {}
    personal = {
        "full_name": _text(personal_in.get("full_name"), 80),
        "email": _text(personal_in.get("email"), 100),
        "phone": _text(personal_in.get("phone"), 25),
        "location": _text(personal_in.get("location"), 80),
        "linkedin": _text(personal_in.get("linkedin"), 150),
        "github": _text(personal_in.get("github"), 150),
        "summary": _text(personal_in.get("summary"), 600),
    }
    if personal["email"] and not EMAIL_RE.match(personal["email"]):
        return None, "Please enter a valid email address."

    template = data.get("template")
    if template not in TEMPLATES:
        template = "classic"

    skills_in = data.get("skills", [])
    if isinstance(skills_in, str):
        skills_in = skills_in.split(",")
    skills = []
    if isinstance(skills_in, list):
        for s in skills_in:
            s = _text(s, 40)
            if s and s.lower() not in [x.lower() for x in skills]:
                skills.append(s)
    skills = skills[:MAX_SKILLS]

    return {
        "template": template,
        "personal": personal,
        "education": _clean_list(
            data.get("education"),
            {"institute": 120, "degree": 100, "start": 15, "end": 15, "score": 30},
            MAX_EDUCATION,
        ),
        "skills": skills,
        "projects": _clean_list(
            data.get("projects"),
            {"name": 100, "tech": 150, "link": 150, "description": 500},
            MAX_PROJECTS,
        ),
        "certifications": _clean_list(
            data.get("certifications"),
            {"name": 120, "issuer": 100, "year": 10},
            MAX_CERTS,
        ),
    }, None


def _starter(user_id):
    """A new student starts with name and email from the account."""
    name = ""
    email = ""
    try:
        user = db["users"].find_one({"_id": ObjectId(user_id)})
        if user:
            name = user.get("name", "")
            email = user.get("email", "")
    except (InvalidId, TypeError):
        pass
    cleaned, _ = clean_resume({"personal": {"full_name": name, "email": email}})
    return cleaned


@resume.route("/resume", methods=["GET"])
@jwt_required()
def get_resume():
    user_id = get_jwt_identity()
    doc = resumes.find_one({"user_id": user_id})
    if not doc:
        return jsonify({"resume": _starter(user_id), "saved": False}), 200
    cleaned, _ = clean_resume(doc)
    return jsonify({"resume": cleaned, "saved": True}), 200


@resume.route("/resume", methods=["PUT"])
@jwt_required()
def save_resume():
    user_id = get_jwt_identity()
    cleaned, error = clean_resume(request.get_json(silent=True))
    if error:
        return jsonify({"message": error}), 400
    resumes.update_one(
        {"user_id": user_id},
        {"$set": {**cleaned, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )
    return jsonify({"resume": cleaned, "message": "Resume saved."}), 200
