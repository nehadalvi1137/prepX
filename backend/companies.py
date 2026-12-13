from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import log_activity, remove_activity
from company_facts import COMPANY_FACTS, VERIFIED_ON, SOURCE_NOTE
from companies_cyber import CYBER_COMPANIES, CYBER_COMPANY_ORDER, CYBER_PATH_NOTES
from companies_datascience import DS_COMPANIES, DS_COMPANY_ORDER
from companies_paths import (
    PATH_COMPANIES,
    DA_COMPANY_ORDER,
    CLOUD_COMPANY_ORDER,
    MOBILE_COMPANY_ORDER,
)
from active_path import get_active_path_id

companies = Blueprint("companies", __name__)
company_progress = db["company_progress"]
company_progress.create_index("user_id", unique=True)

# Hiring patterns change every year. This is general guidance, so always
# check the company's official careers page for the latest process.
COMPANIES = [
    {
        "id": "tcs",
        "title": "TCS",
        "icon": "🏢",
        "color": "#3b82f6",
        "about": "Large IT services company that hires freshers through the TCS NQT.",
        "rounds": [
            ("Online Test (NQT)", "Aptitude (numerical, verbal, reasoning) and a coding section."),
            ("Technical Interview", "Projects, programming basics, DBMS, OS and problem solving."),
            ("Managerial / HR Interview", "Communication, flexibility, relocation and career goals."),
        ],
        "topics": [
            "Quantitative Aptitude", "Logical Reasoning", "Verbal Ability",
            "Basic Coding (arrays, strings)", "DBMS & SQL Basics", "Your Final-Year Project",
        ],
        "questions": [
            ("Tell me about yourself.", "Keep it to 1 minute: education, skills, one project, why this role."),
            ("Explain your final-year project.", "Cover the problem, your role, the tech stack and one challenge you solved."),
            ("What is the difference between a primary key and a unique key?", "Primary key: one per table, no NULL. Unique key: many allowed, one NULL allowed."),
            ("Are you willing to relocate?", "Answer honestly and positively; companies prefer flexibility."),
        ],
    },
    {
        "id": "infosys",
        "title": "Infosys",
        "icon": "💼",
        "color": "#10b981",
        "about": "IT services and consulting company with online assessments for freshers.",
        "rounds": [
            ("Online Assessment", "Reasoning, mathematical ability, verbal ability and pseudocode."),
            ("Technical Interview", "Core CS fundamentals, programming and your projects."),
            ("HR Interview", "Background, strengths, weaknesses and company knowledge."),
        ],
        "topics": [
            "Reasoning & Puzzles", "Mathematical Ability", "Verbal Ability",
            "Pseudocode & Output Questions", "OOP Concepts", "SQL Basics",
        ],
        "questions": [
            ("What are the four pillars of OOP?", "Encapsulation, abstraction, inheritance and polymorphism, with one real example each."),
            ("Write a program to reverse a string.", "Use two pointers or slicing and explain time complexity O(n)."),
            ("Why do you want to join Infosys?", "Mention learning culture, training programs and growth, not just salary."),
            ("What is your biggest weakness?", "Name a real one and say how you are improving it."),
        ],
    },
    {
        "id": "wipro",
        "title": "Wipro",
        "icon": "🧾",
        "color": "#a855f7",
        "about": "IT services company that hires freshers through an online talent assessment.",
        "rounds": [
            ("Online Assessment", "Aptitude, written communication and a coding section."),
            ("Technical Interview", "Programming, DBMS, OS basics and project discussion."),
            ("HR Interview", "Communication, teamwork and company fit."),
        ],
        "topics": [
            "Aptitude Basics", "Written Communication (essay / email)", "Coding Basics",
            "Data Structures Basics", "DBMS Basics", "Operating System Basics",
        ],
        "questions": [
            ("What is the difference between a process and a thread?", "A process has its own memory; threads share memory inside one process."),
            ("What is normalization?", "Organizing tables to reduce redundancy, with an example of 1NF to 3NF."),
            ("Describe a time you worked in a team.", "Use the STAR method: Situation, Task, Action, Result."),
            ("Where do you see yourself in 5 years?", "Show a growth plan in skills and responsibility, in the same field."),
        ],
    },
    {
        "id": "accenture",
        "title": "Accenture",
        "icon": "🧠",
        "color": "#ec4899",
        "about": "Global consulting and technology company with assessment-based fresher hiring.",
        "rounds": [
            ("Cognitive & Technical Assessment", "Reasoning and technical MCQs on programming concepts and networking basics."),
            ("Coding Round", "Basic to medium coding problems in your preferred language."),
            ("Communication Assessment", "Speaking and listening skills test."),
            ("Interview", "Technical and HR discussion."),
        ],
        "topics": [
            "Cognitive Reasoning", "Programming Concepts MCQs", "Computer Networks Basics",
            "Coding (arrays, strings, loops)", "Spoken English Practice", "Cloud & Agile Basics",
        ],
        "questions": [
            ("What is the difference between TCP and UDP?", "TCP is reliable and connection-oriented; UDP is faster and connectionless."),
            ("What is Agile?", "An iterative way of building software in short sprints with regular feedback."),
            ("Explain a challenge you faced and how you solved it.", "Use the STAR method and finish with the result."),
            ("What is cloud computing?", "Using servers, storage and services over the internet instead of owning hardware."),
        ],
    },
    {
        "id": "cognizant",
        "title": "Cognizant",
        "icon": "🧩",
        "color": "#f59e0b",
        "about": "IT services company that hires freshers through the GenC program.",
        "rounds": [
            ("Online Aptitude & Technical Test", "Quant, logical, verbal and basic technical MCQs."),
            ("Coding / Technical Round", "Programming problems and concept questions."),
            ("Communication Assessment", "Spoken and written English check."),
            ("Interview", "Technical and HR discussion."),
        ],
        "topics": [
            "Quantitative Aptitude", "Logical Reasoning", "Verbal Ability",
            "Programming Basics", "SQL & DBMS", "Spoken English Practice",
        ],
        "questions": [
            ("What is a join in SQL?", "Combining rows from two tables on a related column; name INNER and LEFT join."),
            ("What is the difference between an array and a linked list?", "Array: fast index access. Linked list: easy insert and delete."),
            ("Tell me about a project you are proud of.", "Explain the goal, your part, the tools and what you learned."),
            ("Why should we hire you?", "Link your skills and learning attitude to what the role needs."),
        ],
    },
    {
        "id": "amazon",
        "title": "Amazon",
        "icon": "📦",
        "color": "#06b6d4",
        "about": "Product company with a strong focus on DSA and leadership principles.",
        "rounds": [
            ("Online Assessment", "Coding problems plus a work-style / behavioural section."),
            ("Technical Interview 1", "Data structures and algorithms, with problem solving out loud."),
            ("Technical Interview 2", "More DSA, plus a deeper look at your code quality."),
            ("Bar Raiser / HR", "Behavioural questions based on the leadership principles."),
        ],
        "topics": [
            "Arrays & Strings", "Linked Lists & Trees", "Graphs (BFS / DFS)",
            "Dynamic Programming Basics", "Leadership Principles (STAR stories)", "Time & Space Complexity",
        ],
        "questions": [
            ("Find two numbers in an array that add up to a target.", "Use a hash map for O(n) time, and explain why brute force is O(n^2)."),
            ("How do you detect a cycle in a linked list?", "Floyd's slow and fast pointers, O(n) time and O(1) space."),
            ("Tell me about a time you took ownership.", "Use STAR: describe the situation, what you did yourself and the measurable result."),
            ("What is the time complexity of binary search?", "O(log n), because the search space halves each step."),
        ],
    },
    {
        "id": "zoho",
        "title": "Zoho",
        "icon": "🧩",
        "color": "#ef4444",
        "about": "",
        "rounds": [],
        "topics": [],
        "questions": [
            ("Print a matrix in spiral order.", "Keep four boundaries (top, bottom, left, right) and move them inward after each side. Matrix problems are reported in Zoho coding rounds."),
            ("How would you make a slow piece of code faster?", "Find the repeated work, use a better data structure such as a hash map, then compare time complexity before and after."),
            ("Design a multi-floor parking lot using OOP.", "List the classes (ParkingLot, Floor, Slot, Vehicle, Ticket), give each one a clear job and use inheritance for vehicle types."),
            ("Tell me about your project and your own part in it.", "Explain the goal, your exact contribution, the tools and one problem you solved."),
        ],
    },
    {
        "id": "capgemini",
        "title": "Capgemini",
        "icon": "🌐",
        "color": "#0ea5e9",
        "about": "",
        "rounds": [],
        "topics": [],
        "questions": [
            ("What are the four pillars of OOP?", "Encapsulation, abstraction, inheritance and polymorphism. Give one short real example for each."),
            ("What is the difference between a process and a thread?", "A process has its own memory; threads share the memory of their process and are lighter to create."),
            ("What is SDLC and what are its phases?", "Software Development Life Cycle: requirements, design, development, testing, deployment and maintenance."),
            ("Tell me about yourself.", "Keep it to about a minute: education, one project or skill, and why you want this role."),
        ],
    },
]

# Companies that belong to one career path only (see companies_cyber.py).
COMPANIES.extend(CYBER_COMPANIES)
COMPANIES.extend(DS_COMPANIES)
COMPANIES.extend(PATH_COMPANIES)

# Replace the general text with the researched details (rounds, about, official link).
for _c in COMPANIES:
    _c.update(COMPANY_FACTS.get(_c["id"], {}))

COMPANY_BY_ID = {}
for c in COMPANIES:
    c["round_items"] = [
        {"id": f"{c['id']}-r{i + 1}", "title": t, "detail": d}
        for i, (t, d) in enumerate(c["rounds"])
    ]
    c["topic_items"] = [
        {"id": f"{c['id']}-t{i + 1}", "title": t} for i, t in enumerate(c["topics"])
    ]
    c["question_items"] = [
        {"question": q, "tip": a} for q, a in c["questions"]
    ]
    COMPANY_BY_ID[c["id"]] = c

# Extra notes on general companies for a career path.
for _cid, _note in CYBER_PATH_NOTES.items():
    COMPANY_BY_ID[_cid].setdefault("path_notes", {})["cyber-security"] = _note

# Companies shown for each career path. A path that is not listed here shows
# all general companies (the ones that are not made for one path only).
PATH_COMPANY_IDS = {
    "cyber-security": CYBER_COMPANY_ORDER,
    "data-science-ai": DS_COMPANY_ORDER,
    "data-analysis": DA_COMPANY_ORDER,
    "cloud-devops": CLOUD_COMPANY_ORDER,
    "mobile-app": MOBILE_COMPANY_ORDER,
}


def companies_for_path(path_id):
    ids = PATH_COMPANY_IDS.get(path_id)
    if ids:
        return [COMPANY_BY_ID[i] for i in ids]
    return [c for c in COMPANIES if not c.get("path_only")]


def get_doc(user_id):
    return company_progress.find_one({"user_id": user_id}) or {}


def total_items(c):
    return len(c["round_items"]) + len(c["topic_items"])


def done_items(c, prepared):
    ids = [x["id"] for x in c["round_items"]] + [x["id"] for x in c["topic_items"]]
    return sum(1 for i in ids if i in prepared)


@companies.route("/companies", methods=["GET"])
@jwt_required()
def list_companies():
    user_id = get_jwt_identity()
    doc = get_doc(user_id)
    targets = set(doc.get("targets", []))
    prepared = set(doc.get("prepared", []))
    path_id = get_active_path_id(user_id)

    result = []
    for c in companies_for_path(path_id):
        total = total_items(c)
        done = done_items(c, prepared)
        result.append(
            {
                "id": c["id"],
                "title": c["title"],
                "icon": c["icon"],
                "color": c["color"],
                "about": c["about"],
                "rounds_count": len(c["round_items"]),
                "target": c["id"] in targets,
                "done": done,
                "total": total,
                "progress": round(done * 100 / total),
            }
        )

    target_list = [r for r in result if r["target"]]
    overall = (
        round(sum(r["progress"] for r in target_list) / len(target_list))
        if target_list
        else 0
    )
    return {
        "companies": result,
        "targets": len(target_list),
        "overall": overall,
        "path_id": path_id,
    }, 200


@companies.route("/companies/<cid>", methods=["GET"])
@jwt_required()
def company_detail(cid):
    user_id = get_jwt_identity()
    c = COMPANY_BY_ID.get(cid)
    if not c:
        return {"message": "Unknown company"}, 404

    doc = get_doc(user_id)
    prepared = set(doc.get("prepared", []))
    total = total_items(c)
    done = done_items(c, prepared)

    return {
        "company": {
            "id": c["id"],
            "title": c["title"],
            "icon": c["icon"],
            "color": c["color"],
            "about": c["about"],
            "official_url": c.get("official_url", ""),
            "note": c.get("note", ""),
            "verified_on": c.get("verified_on", VERIFIED_ON),
            "source_note": SOURCE_NOTE,
            "path_note": c.get("path_notes", {}).get(get_active_path_id(user_id), ""),
        },
        "target": cid in doc.get("targets", []),
        "rounds": [{**r, "done": r["id"] in prepared} for r in c["round_items"]],
        "topics": [{**t, "done": t["id"] in prepared} for t in c["topic_items"]],
        "questions": c["question_items"],
        "done": done,
        "total": total,
        "progress": round(done * 100 / total),
    }, 200


@companies.route("/companies/<cid>/target", methods=["POST"])
@jwt_required()
def toggle_target(cid):
    user_id = get_jwt_identity()
    if cid not in COMPANY_BY_ID:
        return {"message": "Unknown company"}, 404

    doc = get_doc(user_id)
    if cid in doc.get("targets", []):
        company_progress.update_one({"user_id": user_id}, {"$pull": {"targets": cid}})
        return {"target": False}, 200

    company_progress.update_one(
        {"user_id": user_id}, {"$addToSet": {"targets": cid}}, upsert=True
    )
    return {"target": True}, 200


@companies.route("/companies/<cid>/prepare", methods=["POST"])
@jwt_required()
def toggle_prepare(cid):
    user_id = get_jwt_identity()
    c = COMPANY_BY_ID.get(cid)
    if not c:
        return {"message": "Unknown company"}, 404

    data = request.get_json() or {}
    item_id = data.get("item_id")
    valid = [x["id"] for x in c["round_items"]] + [x["id"] for x in c["topic_items"]]
    if item_id not in valid:
        return {"message": "Unknown item"}, 400

    doc = get_doc(user_id)
    if item_id in doc.get("prepared", []):
        company_progress.update_one({"user_id": user_id}, {"$pull": {"prepared": item_id}})
        remove_activity(user_id, item_id)
        return {"done": False}, 200

    company_progress.update_one(
        {"user_id": user_id}, {"$addToSet": {"prepared": item_id}}, upsert=True
    )
    log_activity(user_id, item_id, "company")
    return {"done": True}, 200