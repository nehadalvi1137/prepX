from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import log_activity, remove_activity

dsa = Blueprint("dsa", __name__)
dsa_progress = db["dsa_progress"]
dsa_progress.create_index("user_id", unique=True)

E, M, H = "Easy", "Medium", "Hard"

TOPICS = [
    {
        "id": "arrays",
        "title": "Arrays",
        "icon": "🧱",
        "questions": [
            ("Two Sum", E),
            ("Best Time to Buy and Sell Stock", E),
            ("Maximum Subarray", M),
            ("Product of Array Except Self", M),
            ("Trapping Rain Water", H),
        ],
    },
    {
        "id": "strings",
        "title": "Strings",
        "icon": "🔤",
        "questions": [
            ("Valid Palindrome", E),
            ("Valid Anagram", E),
            ("Longest Substring Without Repeating Characters", M),
            ("Longest Palindromic Substring", M),
            ("Minimum Window Substring", H),
        ],
    },
    {
        "id": "linked-list",
        "title": "Linked List",
        "icon": "🔗",
        "questions": [
            ("Reverse Linked List", E),
            ("Merge Two Sorted Lists", E),
            ("Linked List Cycle", E),
            ("Remove Nth Node From End of List", M),
            ("Reverse Nodes in k-Group", H),
        ],
    },
    {
        "id": "stacks-queues",
        "title": "Stacks & Queues",
        "icon": "📚",
        "questions": [
            ("Valid Parentheses", E),
            ("Implement Queue using Stacks", E),
            ("Min Stack", M),
            ("Daily Temperatures", M),
            ("Largest Rectangle in Histogram", H),
        ],
    },
    {
        "id": "trees",
        "title": "Trees",
        "icon": "🌳",
        "questions": [
            ("Maximum Depth of Binary Tree", E),
            ("Invert Binary Tree", E),
            ("Binary Tree Level Order Traversal", M),
            ("Validate Binary Search Tree", M),
            ("Binary Tree Maximum Path Sum", H),
        ],
    },
    {
        "id": "graphs",
        "title": "Graphs",
        "icon": "🕸️",
        "questions": [
            ("Number of Islands", M),
            ("Clone Graph", M),
            ("Course Schedule", M),
            ("Rotting Oranges", M),
            ("Word Ladder", H),
        ],
    },
    {
        "id": "dp",
        "title": "Dynamic Programming",
        "icon": "🧩",
        "questions": [
            ("Climbing Stairs", E),
            ("House Robber", M),
            ("Coin Change", M),
            ("Longest Increasing Subsequence", M),
            ("Edit Distance", H),
        ],
    },
    {
        "id": "search-sort",
        "title": "Searching & Sorting",
        "icon": "🔍",
        "questions": [
            ("Binary Search", E),
            ("Search in Rotated Sorted Array", M),
            ("Merge Intervals", M),
            ("Kth Largest Element in an Array", M),
            ("Median of Two Sorted Arrays", H),
        ],
    },
]

TOPIC_BY_ID = {}
for t in TOPICS:
    items = []
    for i, (title, diff) in enumerate(t["questions"]):
        items.append({"id": f"{t['id']}-{i + 1}", "title": title, "difficulty": diff})
    t["items"] = items
    TOPIC_BY_ID[t["id"]] = t


def get_progress(user_id):
    doc = dsa_progress.find_one({"user_id": user_id}) or {}
    return set(doc.get("solved", [])), set(doc.get("revision", []))


@dsa.route("/dsa/catalog", methods=["GET"])
def catalog():
    return {
        "topics": [
            {"id": t["id"], "title": t["title"], "total": len(t["items"])}
            for t in TOPICS
        ]
    }, 200


@dsa.route("/dsa", methods=["GET"])
@jwt_required()
def overview():
    user_id = get_jwt_identity()
    solved, revision = get_progress(user_id)

    topics = []
    total = 0
    solved_total = 0
    levels = {
        E: {"solved": 0, "total": 0},
        M: {"solved": 0, "total": 0},
        H: {"solved": 0, "total": 0},
    }

    for t in TOPICS:
        count = 0
        for q in t["items"]:
            levels[q["difficulty"]]["total"] += 1
            if q["id"] in solved:
                count += 1
                levels[q["difficulty"]]["solved"] += 1
        topics.append(
            {
                "id": t["id"],
                "title": t["title"],
                "icon": t["icon"],
                "solved": count,
                "total": len(t["items"]),
            }
        )
        total += len(t["items"])
        solved_total += count

    return {
        "topics": topics,
        "solved": solved_total,
        "unsolved": total - solved_total,
        "total": total,
        "percent": round(solved_total * 100 / total) if total else 0,
        "revision_count": len(revision),
        "levels": levels,
    }, 200


@dsa.route("/dsa/<topic_id>", methods=["GET"])
@jwt_required()
def topic_detail(topic_id):
    user_id = get_jwt_identity()
    topic = TOPIC_BY_ID.get(topic_id)
    if not topic:
        return {"message": "Unknown topic"}, 404

    solved, revision = get_progress(user_id)
    questions = [
        {**q, "solved": q["id"] in solved, "revision": q["id"] in revision}
        for q in topic["items"]
    ]
    return {
        "topic": {"id": topic["id"], "title": topic["title"], "icon": topic["icon"]},
        "questions": questions,
        "solved": sum(1 for q in questions if q["solved"]),
        "total": len(questions),
    }, 200


@dsa.route("/dsa/<topic_id>/toggle", methods=["POST"])
@jwt_required()
def toggle(topic_id):
    user_id = get_jwt_identity()
    topic = TOPIC_BY_ID.get(topic_id)
    if not topic:
        return {"message": "Unknown topic"}, 404

    data = request.get_json() or {}
    qid = data.get("question_id")
    field = data.get("field")

    valid_ids = [q["id"] for q in topic["items"]]
    if qid not in valid_ids or field not in ("solved", "revision"):
        return {"message": "Invalid request"}, 400

    solved, revision = get_progress(user_id)
    current = solved if field == "solved" else revision

    if qid in current:
        dsa_progress.update_one(
            {"user_id": user_id}, {"$pull": {field: qid}}, upsert=True
        )
        if field == "solved":
            remove_activity(user_id, qid)
        return {"message": "Unmarked", "value": False}, 200

    dsa_progress.update_one(
        {"user_id": user_id}, {"$addToSet": {field: qid}}, upsert=True
    )
    if field == "solved":
        log_activity(user_id, qid, "dsa")
    return {"message": "Marked", "value": True}, 200