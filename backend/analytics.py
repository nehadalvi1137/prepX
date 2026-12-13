from datetime import date, timedelta
from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import activity, today_ist, compute_streaks
from dsa import TOPICS as DSA_TOPICS
from aptitude import CATEGORIES as APT_CATEGORIES
from core import subjects_for_path, SUBJECTS, SUBJECT_PATHS
from active_path import get_active_path_id
from mock import PATH_TYPE_IDS, DEFAULT_TYPE_IDS, sessions_query, sessions_query_multi
from companies import companies_for_path, total_items, done_items
from careers import CATALOG_BY_ID

analytics = Blueprint("analytics", __name__)


def pct(part, whole):
    return round(part * 100 / whole) if whole else 0


def build_tasks(solved, apt_answers, core_done_ids, targets, prepared, core_subjects_list, company_list):
    tasks = []

    for t in DSA_TOPICS:
        left = [q for q in t["items"] if q["id"] not in solved]
        if left:
            tasks.append(
                {
                    "name": "DSA - " + t["title"],
                    "time": "20 min",
                    "link": "/dsa",
                }
            )
            break

    for c in APT_CATEGORIES:
        left = [q for q in c["items"] if q["id"] not in apt_answers]
        if left:
            tasks.append(
                {
                    "name": "Aptitude - " + c["title"],
                    "time": "15 min",
                    "link": "/aptitude",
                }
            )
            break

    for s in core_subjects_list:
        left = [t for t in s["topic_items"] if t["id"] not in core_done_ids]
        if left:
            tasks.append(
                {
                    "name": s["title"] + " - " + left[0]["title"],
                    "time": "30 min",
                    "link": "/core",
                }
            )
            break

    for c in company_list:
        if c["id"] not in targets:
            continue
        items = c["round_items"] + c["topic_items"]
        left = [x for x in items if x["id"] not in prepared]
        if left:
            tasks.append(
                {
                    "name": c["title"] + " - " + left[0]["title"],
                    "time": "25 min",
                    "link": "/companies",
                }
            )
            break

    return tasks[:4]


@analytics.route("/analytics", methods=["GET"])
@jwt_required()
def get_analytics():
    user_id = get_jwt_identity()
    today = today_ist()
    path_id = get_active_path_id(user_id)
    path_subjects = subjects_for_path(path_id)
    path_type_ids = PATH_TYPE_IDS.get(path_id, DEFAULT_TYPE_IDS)

    # All career paths the student has chosen. Analytics cover all of them together
    # (one path chosen = that path only, two paths = both, three paths = all three).
    user_path_ids = [
        d["path_id"]
        for d in db["user_paths"].find({"user_id": user_id}).sort("added_at", 1)
        if d["path_id"] in CATALOG_BY_ID
    ]

    def own_subjects(p):
        return [s for s in SUBJECTS if p in SUBJECT_PATHS.get(s["id"], [])]

    seen_subjects = {}
    for p in user_path_ids:
        for s in own_subjects(p):
            seen_subjects.setdefault(s["id"], s)
    analytics_subjects = list(seen_subjects.values()) or path_subjects

    seen_companies = {}
    for p in user_path_ids or [path_id]:
        for c in companies_for_path(p):
            seen_companies.setdefault(c["id"], c)
    analytics_companies = list(seen_companies.values())

    # ---------- DSA ----------
    dsa_doc = db["dsa_progress"].find_one({"user_id": user_id}) or {}
    solved = set(dsa_doc.get("solved", []))
    dsa_total = 0
    dsa_solved = 0
    levels = {"Easy": [0, 0], "Medium": [0, 0], "Hard": [0, 0]}
    for t in DSA_TOPICS:
        for q in t["items"]:
            dsa_total += 1
            levels[q["difficulty"]][1] += 1
            if q["id"] in solved:
                dsa_solved += 1
                levels[q["difficulty"]][0] += 1

    # ---------- Aptitude ----------
    apt_doc = db["aptitude_progress"].find_one({"user_id": user_id}) or {}
    apt_answers = apt_doc.get("answers", {})
    apt_total = 0
    apt_attempted = 0
    apt_cats = []
    for c in APT_CATEGORIES:
        attempted = 0
        correct = 0
        for q in c["items"]:
            apt_total += 1
            a = apt_answers.get(q["id"])
            if a:
                attempted += 1
                if a["correct"]:
                    correct += 1
        apt_attempted += attempted
        apt_cats.append({"label": c["title"], "accuracy": pct(correct, attempted)})

    # ---------- Core subjects ----------
    core_doc = db["core_progress"].find_one({"user_id": user_id}) or {}
    core_done_ids = set(core_doc.get("topics", []))
    core_total = 0
    core_done = 0
    core_subjects = []
    for s in analytics_subjects:
        done = sum(1 for t in s["topic_items"] if t["id"] in core_done_ids)
        core_total += len(s["topic_items"])
        core_done += done
        core_subjects.append(
            {"label": s["title"], "progress": pct(done, len(s["topic_items"]))}
        )

    # ---------- Company prep ----------
    comp_doc = db["company_progress"].find_one({"user_id": user_id}) or {}
    targets = comp_doc.get("targets", [])
    prepared = set(comp_doc.get("prepared", []))
    target_progress = []
    for c in analytics_companies:
        if c["id"] in targets:
            target_progress.append(pct(done_items(c, prepared), total_items(c)))
    company_overall = (
        round(sum(target_progress) / len(target_progress)) if target_progress else 0
    )

    # ---------- Career paths ----------
    paths = []
    for doc in db["user_paths"].find({"user_id": user_id}):
        info = CATALOG_BY_ID.get(doc["path_id"])
        if info:
            paths.append(pct(len(doc.get("completed", [])), info["total_modules"]))
    roadmap_overall = round(sum(paths) / len(paths)) if paths else 0

    # ---------- Mock interviews ----------
    mock_scores = []
    all_finished = list(
        db["mock_sessions"]
        .find(
            sessions_query_multi(user_id, user_path_ids, {"status": "completed"})
        )
        .sort("created_at", -1)
    )
    finished = all_finished[:8]
    finished.reverse()
    for s in finished:
        mock_scores.append(
            {"label": s["created_at"].strftime("%d %b"), "score": s.get("score", 0)}
        )

    # ---------- Each chosen career path ----------
    paths_summary = []
    for p in user_path_ids:
        info = CATALOG_BY_ID[p]
        own = own_subjects(p)
        c_total = sum(len(s["topic_items"]) for s in own)
        c_done = sum(1 for s in own for t in s["topic_items"] if t["id"] in core_done_ids)
        p_done = list(
            db["mock_sessions"].find(sessions_query(user_id, p, {"status": "completed"}))
        )
        p_comp = [
            pct(done_items(c, prepared), total_items(c))
            for c in companies_for_path(p)
            if c["id"] in targets
        ]
        paths_summary.append(
            {
                "id": p,
                "title": info["title"],
                "icon": info.get("icon", ""),
                "color": info.get("color", "#7c3aed"),
                "core_subjects": len(own),
                "core_progress": pct(c_done, c_total),
                "interviews": len(p_done),
                "average_score": (
                    round(sum(s.get("score", 0) for s in p_done) / len(p_done)) if p_done else 0
                ),
                "targets": len(p_comp),
                "company_prep": round(sum(p_comp) / len(p_comp)) if p_comp else 0,
            }
        )

    # ---------- Activity (last 14 days) ----------
    start = (today - timedelta(days=13)).isoformat()
    counts = {}
    for a in activity.find({"user_id": user_id, "date": {"$gte": start}}):
        counts[a["date"]] = counts.get(a["date"], 0) + 1

    daily = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        daily.append({"label": d.strftime("%d %b"), "count": counts.get(d.isoformat(), 0)})

    all_dates = {
        date.fromisoformat(x) for x in activity.distinct("date", {"user_id": user_id})
    }
    current, longest = compute_streaks(all_dates, today)

    return {
        "summary": {
            "dsa_solved": dsa_solved,
            "questions_attempted": apt_attempted,
            "active_days": len(all_dates),
            "current_streak": current,
            "longest_streak": longest,
            "interviews_done": len(all_finished),
        },
        "areas": [
            {"label": "DSA", "value": pct(dsa_solved, dsa_total)},
            {"label": "Aptitude", "value": pct(apt_attempted, apt_total)},
            {"label": "Core Subjects", "value": pct(core_done, core_total)},
            {"label": "Company Prep", "value": company_overall},
            {"label": "Roadmaps", "value": roadmap_overall},
        ],
        "dsa_levels": [
            {"label": k, "solved": v[0], "total": v[1]} for k, v in levels.items()
        ],
        "aptitude": apt_cats,
        "core": core_subjects,
        "mock": mock_scores,
        "paths": paths_summary,
        "daily": daily,
        "tasks": build_tasks(
            solved, apt_answers, core_done_ids, targets, prepared, path_subjects,
            companies_for_path(path_id),
        ),
    }, 200