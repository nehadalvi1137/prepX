```python
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timezone
from db import db
from streak import log_activity, remove_activity

careers = Blueprint("careers", __name__)
user_paths = db["user_paths"]
user_paths.create_index([("user_id", 1), ("path_id", 1)], unique=True)

BASE = [
    {
        "id": "full-stack",
        "title": "Full Stack Development",
        "icon": "🌐",
        "color": "#3b82f6",
        "description": "Master frontend, backend, databases and modern tools.",
    },
    {
        "id": "cyber-security",
        "title": "Cyber Security",
        "icon": "🛡️",
        "color": "#10b981",
        "description": "Build your career in security and ethical hacking.",
    },
    {
        "id": "data-science-ai",
        "title": "Data Science / AI",
        "icon": "🧠",
        "color": "#f59e0b",
        "description": "Data analysis, machine learning, AI and real-world projects.",
    },
    {
        "id": "data-analysis",
        "title": "Data Analysis",
        "icon": "📈",
        "color": "#06b6d4",
        "description": "Excel, SQL, Power BI and storytelling with data.",
    },
    {
        "id": "cloud-devops",
        "title": "Cloud & DevOps",
        "icon": "☁️",
        "color": "#a855f7",
        "description": "Work with cloud platforms, CI/CD and deployment tools.",
    },
    {
        "id": "mobile-app",
        "title": "Mobile App Development",
        "icon": "📱",
        "color": "#ec4899",
        "description": "Build Android and cross-platform mobile apps.",
    },
]

MODULES = {
    "full-stack": [
        "HTML & CSS Basics",
        "JavaScript Fundamentals",
        "React Basics",
        "React Advanced (Hooks, Router)",
        "Python / Flask Backend",
        "REST APIs",
        "Databases (SQL & MongoDB)",
        "Deployment & Git",
    ],
    "cyber-security": [
        "Networking Basics",
        "Linux Fundamentals",
        "Security Concepts (CIA Triad)",
        "Cryptography Basics",
        "Web Security (OWASP Top 10)",
        "Ethical Hacking Tools",
        "Network Security",
        "Incident Response",
    ],
    "data-science-ai": [
        "Python for Data Science",
        "NumPy & Pandas",
        "Data Visualization",
        "Statistics & Probability",
        "Machine Learning Basics",
        "Model Evaluation",
        "Deep Learning Intro",
        "Mini Project",
    ],
    "data-analysis": [
        "Excel Essentials",
        "SQL Basics",
        "Advanced SQL",
        "Power BI / Tableau",
        "Data Cleaning",
        "Dashboard Project",
    ],
    "cloud-devops": [
        "Linux & Shell",
        "Git & GitHub",
        "Cloud Basics (AWS / Azure)",
        "Docker",
        "CI/CD Pipelines",
        "Kubernetes Intro",
        "Monitoring & Logging",
    ],
    "mobile-app": [
        "Mobile Basics",
        "Dart & Flutter Intro",
        "UI Widgets & Layouts",
        "State Management",
        "APIs & Storage",
        "Publish Your App",
    ],
}

CATALOG = []
for p in BASE:
    CATALOG.append({**p, "total_modules": len(MODULES[p["id"]])})

CATALOG_BY_ID = {p["id"]: p for p in CATALOG}


@careers.route("/careers/catalog", methods=["GET"])
def catalog():
    return {"paths": CATALOG}, 200


@careers.route("/my-paths", methods=["GET"])
@jwt_required()
def my_paths():
    user_id = get_jwt_identity()
    result = []

    for doc in user_paths.find({"user_id": user_id}).sort("added_at", 1):
        info = CATALOG_BY_ID.get(doc["path_id"])
        if not info:
            continue

        done = len(doc.get("completed", []))
        result.append({
            **info,
            "modules_done": done,
            "progress": round(done * 100 / info["total_modules"]),
        })

    return {"paths": result}, 200


@careers.route("/my-paths", methods=["POST"])
@jwt_required()
def add_path():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    path_id = data.get("path_id")

    if path_id not in CATALOG_BY_ID:
        return {"message": "Unknown career path"}, 400

    if user_paths.find_one({"user_id": user_id, "path_id": path_id}):
        return {"message": "Path already added"}, 409

    user_paths.insert_one({
        "user_id": user_id,
        "path_id": path_id,
        "completed": [],
        "added_at": datetime.now(timezone.utc),
    })

    return {"message": "Path added"}, 201


@careers.route("/my-paths/<path_id>", methods=["DELETE"])
@jwt_required()
def remove_path(path_id):
    user_id = get_jwt_identity()
    user_paths.delete_one({"user_id": user_id, "path_id": path_id})
    return {"message": "Path removed"}, 200


@careers.route("/roadmap/<path_id>", methods=["GET"])
@jwt_required()
def get_roadmap(path_id):
    user_id = get_jwt_identity()
    info = CATALOG_BY_ID.get(path_id)

    if not info:
        return {"message": "Unknown career path"}, 404

    doc = user_paths.find_one({"user_id": user_id, "path_id": path_id})

    if not doc:
        return {"message": "Add this path first"}, 403

    completed = doc.get("completed", [])
    modules = []

    for i, title in enumerate(MODULES[path_id]):
        module_id = f"{path_id}-{i + 1}"
        modules.append({
            "id": module_id,
            "title": title,
            "done": module_id in completed,
        })

    done = len(completed)

    return jsonify({
        "path": info,
        "modules": modules,
        "modules_done": done,
        "progress": round(done * 100 / info["total_modules"]),
    }), 200


@careers.route("/roadmap/<path_id>/toggle", methods=["POST"])
@jwt_required()
def toggle_module(path_id):
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    module_id = data.get("module_id")

    valid_ids = [
        f"{path_id}-{i + 1}"
        for i in range(len(MODULES.get(path_id, [])))
    ]

    if module_id not in valid_ids:
        return {"message": "Unknown module"}, 400

    doc = user_paths.find_one({"user_id": user_id, "path_id": path_id})

    if not doc:
        return {"message": "Add this path first"}, 403

    if module_id in doc.get("completed", []):
        user_paths.update_one(
            {"_id": doc["_id"]},
            {"$pull": {"completed": module_id}},
        )
        remove_activity(user_id, module_id)
        return {"message": "Module unchecked", "done": False}, 200

    user_paths.update_one(
        {"_id": doc["_id"]},
        {"$addToSet": {"completed": module_id}},
    )
    log_activity(user_id, module_id, "module")

    return {"message": "Module completed", "done": True}, 200
```
