from datetime import date, datetime, timedelta, timezone
from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db

streak = Blueprint("streak", __name__)
activity = db["activity"]
activity.create_index([("user_id", 1), ("date", 1), ("ref", 1)], unique=True)

IST = timezone(timedelta(hours=5, minutes=30))


def today_ist():
    return datetime.now(IST).date()


def log_activity(user_id, ref, kind):
    # Each module earns streak credit only once, so tick/untick cannot be farmed.
    if activity.find_one({"user_id": user_id, "ref": ref}):
        return
    activity.insert_one(
        {
            "user_id": user_id,
            "ref": ref,
            "kind": kind,
            "date": today_ist().isoformat(),
            "created_at": datetime.now(timezone.utc),
        }
    )


def remove_activity(user_id, ref):
    # Unticking on the same day removes that day's credit.
    activity.delete_many(
        {"user_id": user_id, "ref": ref, "date": today_ist().isoformat()}
    )


def compute_streaks(dates, today):
    # Current streak stays alive until the end of today.
    current = 0
    d = today if today in dates else today - timedelta(days=1)
    while d in dates:
        current += 1
        d -= timedelta(days=1)

    longest = 0
    run = 0
    prev = None
    for d in sorted(dates):
        if prev and (d - prev).days == 1:
            run += 1
        else:
            run = 1
        longest = max(longest, run)
        prev = d
    return current, longest


@streak.route("/streak", methods=["GET"])
@jwt_required()
def get_streak():
    user_id = get_jwt_identity()
    raw = activity.distinct("date", {"user_id": user_id})
    dates = {date.fromisoformat(x) for x in raw}
    today = today_ist()
    current, longest = compute_streaks(dates, today)

    week = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        week.append(
            {"day": d.strftime("%a"), "date": d.isoformat(), "active": d in dates}
        )

    return {
        "current": current,
        "longest": longest,
        "today_done": today in dates,
        "total_days": len(dates),
        "week": week,
    }, 200