import random
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import log_activity
from active_path import get_active_path_id
from mock_fullstack import FULLSTACK_MOCK_TYPES
from mock_cyber import CYBER_MOCK_TYPES
from mock_datascience import DATASCIENCE_MOCK_TYPES
from mock_paths import PATH_MOCK_TYPES

mock = Blueprint("mock", __name__)
sessions = db["mock_sessions"]
sessions.create_index([("user_id", 1), ("created_at", -1)])

SESSION_SIZE = 5

TYPES = {
    "hr": {
        "title": "HR Interview",
        "icon": "🤝",
        "color": "#10b981",
        "description": "Introduction, strengths, goals and workplace questions.",
        "questions": [
            ("Tell me about yourself.",
             ["Start with your name and education", "Mention 2 or 3 key skills",
              "Include one project or achievement", "End with why you want this role", "Keep it under 90 seconds"]),
            ("What are your strengths?",
             ["Pick 2 strengths relevant to the job", "Support each with a short real example",
              "Avoid generic words without proof"]),
            ("What is your biggest weakness?",
             ["Choose a real but not critical weakness", "Explain what you are doing to improve it",
              "Never say 'I have no weakness'"]),
            ("Why should we hire you?",
             ["Match your skills to the job requirements", "Show willingness to learn quickly",
              "Give one example of results you delivered"]),
            ("Where do you see yourself in 5 years?",
             ["Show a growth plan in skills and responsibility", "Stay in the same field",
              "Avoid saying you will leave for another company"]),
            ("Are you willing to relocate or work in shifts?",
             ["Answer honestly", "Show flexibility where possible", "Mention any real limits politely"]),
            ("Why do you want to join our company?",
             ["Research the company before the interview", "Mention its products, culture or learning programs",
              "Connect it to your own goals"]),
            ("How do you handle pressure or tight deadlines?",
             ["Prioritize tasks", "Break work into small steps", "Communicate early if help is needed",
              "Give one real example"]),
        ],
    },
    "technical": {
        "title": "Technical Interview",
        "icon": "💻",
        "color": "#3b82f6",
        "description": "DBMS, OS, networks, OOP and programming basics.",
        "questions": [
            ("What is the difference between a process and a thread?",
             ["A process has its own memory space", "Threads share memory inside a process",
              "Threads are lighter and switch faster", "A crash in one process does not affect others"]),
            ("Explain normalization and why we use it.",
             ["Organizing data to reduce redundancy", "Avoids update, insert and delete anomalies",
              "Mention 1NF, 2NF and 3NF briefly"]),
            ("What are the four pillars of OOP?",
             ["Encapsulation", "Abstraction", "Inheritance", "Polymorphism", "Give one short example of each"]),
            ("What is the difference between TCP and UDP?",
             ["TCP is reliable and connection-oriented", "UDP is faster and connectionless",
              "TCP for web and email, UDP for streaming and gaming"]),
            ("What is a deadlock and how can it be prevented?",
             ["Processes wait for each other forever", "Four conditions: mutual exclusion, hold and wait, no preemption, circular wait",
              "Prevent by breaking at least one condition"]),
            ("What is the difference between an array and a linked list?",
             ["Array: contiguous memory, fast index access", "Linked list: easy insert and delete, slow search",
              "Mention time complexities"]),
            ("What is a REST API?",
             ["Architecture style for client-server communication over HTTP", "Uses methods like GET, POST, PUT, DELETE",
              "Stateless, usually exchanges JSON"]),
            ("What is the difference between SQL and NoSQL databases?",
             ["SQL: tables, fixed schema, joins", "NoSQL: flexible schema, documents or key-value",
              "Choose based on data structure and scale needs"]),
        ],
    },
    "behavioral": {
        "title": "Project & Behavioral",
        "icon": "🧠",
        "color": "#a855f7",
        "description": "Your projects, teamwork and problem-solving stories.",
        "questions": [
            ("Explain your best project.",
             ["Problem it solves", "Your exact role", "Tech stack and why you chose it",
              "One challenge and how you solved it", "Result or what you learned"]),
            ("Tell me about a time you worked in a team.",
             ["Use the STAR method: Situation, Task, Action, Result", "Describe your own contribution",
              "Mention how you handled any disagreement"]),
            ("Describe a challenge you faced and how you solved it.",
             ["Be specific about the problem", "Explain the steps you took", "Share the outcome and the lesson"]),
            ("Tell me about a time you failed.",
             ["Pick a real example", "Take responsibility without blaming others",
              "Explain what you changed afterwards"]),
            ("How do you learn a new technology quickly?",
             ["Start with official docs or a short course", "Build a small project", "Ask questions and review others' code"]),
            ("How do you handle disagreement with a teammate?",
             ["Listen first", "Focus on facts, not personalities", "Agree on a common goal and test options"]),
            ("What would you do if you did not know the answer in an interview?",
             ["Stay calm and be honest", "Explain how you would approach it", "Never bluff"]),
            ("What did you do in your last college semester that you are proud of?",
             ["Mention a concrete achievement", "Show effort and consistency", "Link it to your career goal"]),
        ],
    },
}


# Career-specific interview types are kept in their own files and added here.
TYPES.update(FULLSTACK_MOCK_TYPES)
TYPES.update(CYBER_MOCK_TYPES)
TYPES.update(DATASCIENCE_MOCK_TYPES)
TYPES.update(PATH_MOCK_TYPES)

# Which interview types are shown for each career path (HR and Project & Behavioral are for everyone).
DEFAULT_TYPE_IDS = ["hr", "technical", "behavioral"]
PATH_TYPE_IDS = {
    "full-stack": ["hr", "technical", "fs-frontend", "fs-backend", "behavioral"],
    "cyber-security": ["hr", "technical", "cy-security", "cy-webnet", "behavioral"],
    "data-science-ai": ["hr", "technical", "ds-pystats", "ds-mlai", "behavioral"],
    "data-analysis": ["hr", "technical", "da-sql", "da-analytics", "behavioral"],
    "cloud-devops": ["hr", "technical", "cd-cloud", "cd-devops", "behavioral"],
    "mobile-app": ["hr", "technical", "mb-flutter", "mb-app", "behavioral"],
}


# These three interview types are the same for every career path.
COMMON_TYPE_IDS = ["hr", "technical", "behavioral"]


def sessions_query(user_id, path_id, extra=None):
    """Mongo filter for the interviews that belong to one career path.

    New interviews save the path they were taken in. Older interviews have no saved path,
    so they are counted only if their type belongs to this path alone (for example fs-frontend).
    """
    query = {"user_id": user_id}
    if path_id:
        own_types = [
            t for t in PATH_TYPE_IDS.get(path_id, DEFAULT_TYPE_IDS)
            if t not in COMMON_TYPE_IDS
        ]
        query["$or"] = [
            {"path_id": path_id},
            {"path_id": {"$exists": False}, "type": {"$in": own_types}},
        ]
    if extra:
        query.update(extra)
    return query


def sessions_query_multi(user_id, path_ids, extra=None):
    """Same as sessions_query, but for several career paths together."""
    query = {"user_id": user_id}
    options = []
    for p in path_ids:
        options.extend(sessions_query(user_id, p).get("$or", []))
    if options:
        query["$or"] = options
    if extra:
        query.update(extra)
    return query


def public_types(path_id=None):
    type_ids = PATH_TYPE_IDS.get(path_id, DEFAULT_TYPE_IDS)
    return [
        {
            "id": tid,
            "title": TYPES[tid]["title"],
            "icon": TYPES[tid]["icon"],
            "color": TYPES[tid]["color"],
            "description": TYPES[tid]["description"],
        }
        for tid in type_ids
    ]


def to_object_id(value):
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def score_percent(answers, total):
    if not total:
        return 0
    return round(sum(a["rating"] for a in answers) * 100 / (3 * total))


@mock.route("/mock/types", methods=["GET"])
def list_types():
    return {"types": public_types()}, 200


@mock.route("/mock", methods=["GET"])
@jwt_required()
def overview():
    user_id = get_jwt_identity()
    path_id = get_active_path_id(user_id)
    history = []
    completed = 0
    total_score = 0
    # Only interviews of the active career path are counted (a new path starts at 0).
    path_sessions = list(
        sessions.find(sessions_query(user_id, path_id)).sort("created_at", -1)
    )
    for s in path_sessions:
        if s["status"] == "completed":
            completed += 1
            total_score += s["score"]
    for s in path_sessions[:10]:
        history.append(
            {
                "id": str(s["_id"]),
                "type": s["type"],
                "title": TYPES[s["type"]]["title"],
                "icon": TYPES[s["type"]]["icon"],
                "status": s["status"],
                "score": s.get("score", 0),
                "answered": len(s["answers"]),
                "total": len(s["questions"]),
                "date": s["created_at"].strftime("%d %b %Y"),
            }
        )

    return {
        "types": public_types(path_id),
        "path_id": path_id,
        "history": history,
        "completed": completed,
        "average": round(total_score / completed) if completed else 0,
    }, 200


@mock.route("/mock/start", methods=["POST"])
@jwt_required()
def start():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    type_id = data.get("type")
    if type_id not in TYPES:
        return {"message": "Unknown interview type"}, 400

    bank = TYPES[type_id]["questions"]
    chosen = random.sample(bank, min(SESSION_SIZE, len(bank)))
    questions = [{"question": q, "key_points": kp} for q, kp in chosen]

    result = sessions.insert_one(
        {
            "user_id": user_id,
            "type": type_id,
            "path_id": get_active_path_id(user_id),
            "questions": questions,
            "answers": [],
            "status": "in_progress",
            "score": 0,
            "created_at": datetime.now(timezone.utc),
        }
    )
    return {"session_id": str(result.inserted_id)}, 201


@mock.route("/mock/session/<session_id>", methods=["GET"])
@jwt_required()
def get_session(session_id):
    user_id = get_jwt_identity()
    oid = to_object_id(session_id)
    s = sessions.find_one({"_id": oid, "user_id": user_id}) if oid else None
    if not s:
        return {"message": "Session not found"}, 404

    answered = len(s["answers"])
    done = s["status"] == "completed"
    index = min(answered, len(s["questions"]) - 1)

    current = None
    if not done:
        current = {
            "index": answered,
            "question": s["questions"][answered]["question"],
        }

    review = []
    for i, a in enumerate(s["answers"]):
        review.append(
            {
                "question": s["questions"][i]["question"],
                "answer": a["answer"],
                "rating": a["rating"],
                "key_points": s["questions"][i]["key_points"],
            }
        )

    return {
        "session": {
            "id": str(s["_id"]),
            "type": s["type"],
            "title": TYPES[s["type"]]["title"],
            "icon": TYPES[s["type"]]["icon"],
            "status": s["status"],
            "total": len(s["questions"]),
            "answered": answered,
            "score": s.get("score", 0),
        },
        "current": current,
        "review": review,
    }, 200


@mock.route("/mock/session/<session_id>/answer", methods=["POST"])
@jwt_required()
def submit_answer(session_id):
    user_id = get_jwt_identity()
    oid = to_object_id(session_id)
    s = sessions.find_one({"_id": oid, "user_id": user_id}) if oid else None
    if not s:
        return {"message": "Session not found"}, 404
    if s["status"] == "completed":
        return {"message": "Session already completed"}, 409

    data = request.get_json() or {}
    answer = (data.get("answer") or "").strip()
    rating = data.get("rating")

    if len(answer) < 3:
        return {"message": "Please write your answer first"}, 400
    if rating not in (1, 2, 3):
        return {"message": "Invalid rating"}, 400

    index = len(s["answers"])
    entry = {"answer": answer[:2000], "rating": rating}
    answers = s["answers"] + [entry]
    total = len(s["questions"])
    finished = len(answers) >= total
    score = score_percent(answers, total) if finished else 0

    sessions.update_one(
        {"_id": oid},
        {
            "$push": {"answers": entry},
            "$set": {
                "status": "completed" if finished else "in_progress",
                "score": score,
            },
        },
    )

    if finished:
        log_activity(user_id, str(oid), "mock")

    return {
        "key_points": s["questions"][index]["key_points"],
        "finished": finished,
        "score": score,
    }, 200