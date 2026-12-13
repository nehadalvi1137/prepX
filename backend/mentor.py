import os
import time
from datetime import datetime, timezone
import requests
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from careers import CATALOG_BY_ID
from security import rate_limit

mentor = Blueprint("mentor", __name__)
chats = db["mentor_chats"]
chats.create_index("user_id", unique=True)

MAX_MESSAGE_CHARS = 1000
HISTORY_SENT_TO_AI = 12
HISTORY_KEPT = 40
RETRIES = 2
BUSY_CODES = (500, 503)

SYSTEM_PROMPT = (
    "You are PREPX AI Mentor, a friendly and practical placement-preparation mentor "
    "for Indian engineering students. Help with DSA, aptitude, core subjects "
    "(DBMS, OS, CN, OOP), company preparation, interviews, career guidance and study plans. "
    "Keep answers clear, short and beginner-friendly. Use simple English. "
    "Use short bullet points and small examples when useful. "
    "If a question is unrelated to studies, careers or placements, politely steer back. "
    "Never claim to guarantee a job or give false company-specific facts; "
    "say when the student should check the official careers page."
)


def main_model():
    return os.getenv("GEMINI_MODEL", "gemini-flash-latest")


def api_url(model):
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def student_context(user_id):
    names = []
    for doc in db["user_paths"].find({"user_id": user_id}):
        info = CATALOG_BY_ID.get(doc["path_id"])
        if info:
            names.append(info["title"])
    if names:
        return "The student's chosen career paths: " + ", ".join(names) + "."
    return "The student has not chosen a career path yet."


def call_model(model, key, body):
    # Tries the model a few times when Google says it is busy.
    res = None
    for attempt in range(RETRIES + 1):
        res = requests.post(
            api_url(model),
            headers={"x-goog-api-key": key, "Content-Type": "application/json"},
            json=body,
            timeout=90,
        )
        if res.status_code not in BUSY_CODES:
            return res
        print("AI busy on", model, "status", res.status_code, "attempt", attempt + 1)
        if attempt < RETRIES:
            time.sleep(2 * (attempt + 1))
    return res


@mentor.route("/mentor/status", methods=["GET"])
def status():
    # Never returns the key itself, only whether one is set.
    return {
        "configured": bool(os.getenv("GEMINI_API_KEY")),
        "model": main_model(),
        "fallback": bool(os.getenv("GEMINI_FALLBACK_MODEL")),
    }, 200


@mentor.route("/mentor/history", methods=["GET"])
@jwt_required()
def history():
    user_id = get_jwt_identity()
    doc = chats.find_one({"user_id": user_id}) or {}
    return {"messages": doc.get("messages", [])}, 200


@mentor.route("/mentor/clear", methods=["POST"])
@jwt_required()
def clear():
    user_id = get_jwt_identity()
    chats.delete_one({"user_id": user_id})
    return {"message": "Chat cleared"}, 200


@mentor.route("/mentor/chat", methods=["POST"])
@jwt_required()
@rate_limit("mentor_min", 10, 60, key_func=get_jwt_identity, message="You are sending messages too fast. Please wait a minute.")
@rate_limit("mentor_hour", 100, 3600, key_func=get_jwt_identity, message="Hourly AI Mentor limit reached. Please try again later.")
def chat():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    message = (data.get("message") or "").strip()

    if not message:
        return {"message": "Please type a question"}, 400
    if len(message) > MAX_MESSAGE_CHARS:
        return {"message": f"Please keep your question under {MAX_MESSAGE_CHARS} characters"}, 400

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return {"message": "AI key is not set on the server (.env)"}, 500

    doc = chats.find_one({"user_id": user_id}) or {}
    saved = doc.get("messages", [])

    contents = []
    for m in saved[-HISTORY_SENT_TO_AI:]:
        role = "user" if m["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": m["text"]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    body = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT + " " + student_context(user_id)}]
        },
        "contents": contents,
    }

    models = [main_model()]
    fallback = os.getenv("GEMINI_FALLBACK_MODEL")
    if fallback and fallback != models[0]:
        models.append(fallback)

    res = None
    for model in models:
        try:
            res = call_model(model, key, body)
        except requests.RequestException as e:
            print("AI request failed:", type(e).__name__, str(e)[:300])
            res = None
            continue
        if res.status_code == 200:
            break

    if res is None:
        return {"message": "Could not reach the AI service. Try again in a moment."}, 502

    if res.status_code != 200:
        print("AI status:", res.status_code, res.text[:300])

    if res.status_code in BUSY_CODES:
        return {"message": "The AI is very busy right now. Please try again in a minute."}, 503
    if res.status_code == 404:
        return {"message": "AI model name not found. Check GEMINI_MODEL in backend/.env"}, 502
    if res.status_code == 429:
        return {"message": "AI limit reached for now. Please wait a minute and try again."}, 429
    if res.status_code in (400, 401, 403):
        return {"message": "AI request was rejected. Check your GEMINI_API_KEY and model in .env"}, 502
    if res.status_code != 200:
        return {"message": "AI service error. Try again later."}, 502

    try:
        reply = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, ValueError, TypeError):
        reply = "I could not answer that one. Please try rephrasing your question."

    now = datetime.now(timezone.utc).isoformat()
    new_items = [
        {"role": "user", "text": message, "time": now},
        {"role": "mentor", "text": reply, "time": now},
    ]
    chats.update_one(
        {"user_id": user_id},
        {"$push": {"messages": {"$each": new_items, "$slice": -HISTORY_KEPT}}},
        upsert=True,
    )

    return {"reply": reply}, 200