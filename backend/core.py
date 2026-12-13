from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import log_activity, remove_activity
from active_path import get_active_path_id
from core_fullstack import FULLSTACK_SUBJECTS
from core_cyber import CYBER_SUBJECTS
from core_datascience import DATASCIENCE_SUBJECTS
from core_paths import DATA_ANALYSIS_SUBJECTS, CLOUD_DEVOPS_SUBJECTS, MOBILE_SUBJECTS

core = Blueprint("core", __name__)
core_progress = db["core_progress"]
core_progress.create_index("user_id", unique=True)

QUIZ_SIZE = 5

SUBJECTS = [
    {
        "id": "dbms",
        "title": "DBMS",
        "icon": "🗄️",
        "color": "#3b82f6",
        "topics": [
            "Introduction & DBMS Architecture",
            "ER Model & Keys",
            "SQL Queries & Joins",
            "Normalization (1NF to BCNF)",
            "Transactions & ACID",
            "Indexing",
        ],
        "questions": [
            ("Which key uniquely identifies each row in a table?",
             ["Foreign key", "Primary key", "Composite attribute", "Alternate index"], 1,
             "A primary key uniquely identifies every row and cannot be NULL."),
            ("In ACID, what does the letter I stand for?",
             ["Integrity", "Isolation", "Indexing", "Inheritance"], 1,
             "ACID = Atomicity, Consistency, Isolation, Durability."),
            ("Which normal form removes partial dependency?",
             ["1NF", "2NF", "3NF", "BCNF"], 1,
             "2NF removes partial dependency of non-key attributes on part of a composite key."),
            ("Which SQL clause is used to filter groups after GROUP BY?",
             ["WHERE", "ORDER BY", "HAVING", "LIMIT"], 2,
             "HAVING filters groups, while WHERE filters rows before grouping."),
            ("Which join returns all rows from the left table and matching rows from the right?",
             ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"], 1,
             "LEFT JOIN keeps every left-table row, with NULLs where the right side has no match."),
            ("Which SQL command removes the table itself, including its structure?",
             ["DELETE", "TRUNCATE", "DROP", "CLEAR"], 2,
             "DROP removes the whole table (structure and data)."),
            ("What is a foreign key?",
             ["A key that uniquely identifies a row",
              "A column that refers to the primary key of another table",
              "A key used for encryption", "A duplicate key"], 1,
             "A foreign key links one table to the primary key of another table."),
            ("Which normal form deals with transitive dependency?",
             ["1NF", "2NF", "3NF", "None of these"], 2,
             "3NF removes transitive dependencies between non-key attributes."),
            ("What does Durability in ACID mean?",
             ["Data is encrypted", "Committed data survives crashes",
              "Data is deleted after use", "Data is duplicated"], 1,
             "Once a transaction is committed, its changes are permanent even after a crash."),
            ("Which SQL function counts the number of rows?",
             ["SUM", "COUNT", "TOTAL", "ROWS"], 1,
             "COUNT() returns the number of rows that match the query."),
        ],
    },
    {
        "id": "os",
        "title": "Operating Systems",
        "icon": "🖥️",
        "color": "#10b981",
        "topics": [
            "Introduction & Types of OS",
            "Processes & Threads",
            "CPU Scheduling",
            "Synchronization & Deadlocks",
            "Memory Management",
            "Virtual Memory & Paging",
        ],
        "questions": [
            ("Which scheduling algorithm gives each process a fixed time slice?",
             ["FCFS", "SJF", "Round Robin", "Priority"], 2,
             "Round Robin gives every process a fixed time quantum in turn."),
            ("Which is NOT a necessary condition for deadlock?",
             ["Mutual exclusion", "Hold and wait", "Preemption", "Circular wait"], 2,
             "The condition is 'no preemption'. Having preemption would prevent deadlock."),
            ("What is thrashing?",
             ["Very high CPU speed", "Excessive paging activity", "Disk failure", "Fast context switching"], 1,
             "Thrashing is when the system spends more time paging than executing."),
            ("What is the smallest unit of CPU execution inside a process?",
             ["Thread", "Kernel", "Page", "Frame"], 0,
             "A thread is the smallest unit of execution within a process."),
            ("Which technique divides memory into fixed-size blocks?",
             ["Segmentation", "Paging", "Swapping", "Spooling"], 1,
             "Paging divides memory into fixed-size pages and frames."),
            ("What is a context switch?",
             ["Switching the CPU from one process to another", "Changing the monitor",
              "Switching user accounts", "Rebooting the system"], 0,
             "A context switch saves one process's state and loads another's so the CPU can run it."),
            ("Which memory is the fastest among these?",
             ["Hard disk", "RAM", "Cache", "ROM"], 2,
             "Cache memory sits closest to the CPU and is faster than RAM and disk."),
            ("Two processes each waiting for a resource held by the other is called?",
             ["Starvation", "Deadlock", "Thrashing", "Spooling"], 1,
             "That circular waiting situation is a deadlock."),
            ("Which page replacement algorithm replaces the oldest page in memory?",
             ["LRU", "FIFO", "Optimal", "LFU"], 1,
             "FIFO (First In First Out) removes the page that has been in memory the longest."),
            ("What does a semaphore help with?",
             ["Process synchronization", "Disk formatting", "Network routing", "Compiling code"], 0,
             "Semaphores control access to shared resources between processes."),
        ],
    },
    {
        "id": "cn",
        "title": "Computer Networks",
        "icon": "🌐",
        "color": "#f59e0b",
        "topics": [
            "OSI & TCP/IP Models",
            "IP Addressing & Subnetting",
            "Routing Basics",
            "TCP vs UDP",
            "HTTP, DNS & Application Layer",
            "Network Security Basics",
        ],
        "questions": [
            ("How many layers does the OSI model have?",
             ["4", "5", "7", "6"], 2,
             "The OSI model has 7 layers, from Physical to Application."),
            ("Which protocol is connectionless?",
             ["TCP", "UDP", "FTP", "SMTP"], 1,
             "UDP does not set up a connection before sending data."),
            ("What does DNS do?",
             ["Converts IP to MAC", "Converts domain names to IP addresses", "Encrypts traffic", "Assigns IPs"], 1,
             "DNS maps human-friendly domain names to IP addresses."),
            ("Which device works at the Network layer?",
             ["Hub", "Switch", "Router", "Repeater"], 2,
             "A router forwards packets using IP addresses at the Network layer."),
            ("What is the default port of HTTPS?",
             ["80", "21", "443", "25"], 2,
             "HTTPS uses port 443 by default, while HTTP uses 80."),
            ("Which protocol is used to send email?",
             ["HTTP", "SMTP", "FTP", "SNMP"], 1,
             "SMTP (Simple Mail Transfer Protocol) is used to send email."),
            ("What is the size of an IPv4 address?",
             ["16 bits", "32 bits", "64 bits", "128 bits"], 1,
             "An IPv4 address is 32 bits long, while IPv6 is 128 bits."),
            ("Which OSI layer provides end-to-end delivery (TCP/UDP)?",
             ["Network", "Transport", "Session", "Presentation"], 1,
             "The Transport layer handles end-to-end communication between hosts."),
            ("What does ARP do?",
             ["Maps an IP address to a MAC address", "Maps a domain to an IP address",
              "Encrypts data", "Assigns IP addresses"], 0,
             "ARP finds the MAC address that belongs to a given IP address on the local network."),
            ("Which topology connects every device to a central switch or hub?",
             ["Bus", "Ring", "Star", "Mesh"], 2,
             "In a star topology all devices connect to one central device."),
        ],
    },
    {
        "id": "oop",
        "title": "OOP Concepts",
        "icon": "🧱",
        "color": "#a855f7",
        "topics": [
            "Classes & Objects",
            "Encapsulation",
            "Inheritance",
            "Polymorphism",
            "Abstraction & Interfaces",
            "SOLID Principles",
        ],
        "questions": [
            ("Bundling data and methods in a class and restricting access is called?",
             ["Polymorphism", "Encapsulation", "Inheritance", "Recursion"], 1,
             "Encapsulation wraps data and methods together and controls access."),
            ("A child class giving its own version of a parent's method is called?",
             ["Overloading", "Overriding", "Overwriting", "Chaining"], 1,
             "That is method overriding, a form of runtime polymorphism."),
            ("Which concept lets a class acquire properties of another class?",
             ["Inheritance", "Encapsulation", "Abstraction", "Compilation"], 0,
             "Inheritance lets a child class reuse the parent's fields and methods."),
            ("Which type of class cannot be instantiated directly?",
             ["Concrete class", "Abstract class", "Final class", "Normal class"], 1,
             "An abstract class is meant to be extended and cannot be created directly."),
            ("What does the S in SOLID stand for?",
             ["Single Responsibility", "Simple Responsibility", "Static Resource", "Secure Runtime"], 0,
             "S = Single Responsibility Principle: a class should have one reason to change."),
            ("Having several methods with the same name but different parameters is called?",
             ["Overriding", "Overloading", "Inheritance", "Encapsulation"], 1,
             "That is method overloading, a form of compile-time polymorphism."),
            ("Hiding internal details and showing only the essential features is called?",
             ["Abstraction", "Inheritance", "Polymorphism", "Composition"], 0,
             "Abstraction exposes what an object does and hides how it does it."),
            ("What is a constructor used for?",
             ["Initializing an object", "Destroying an object", "Copying a file", "Compiling code"], 0,
             "A constructor runs when an object is created and sets up its initial state."),
            ("Which relationship is described as 'has-a'?",
             ["Inheritance", "Composition", "Overriding", "Overloading"], 1,
             "Composition means one class contains another (a car has an engine)."),
            ("Which OOP principle lets one interface have many forms?",
             ["Encapsulation", "Polymorphism", "Abstraction", "Inheritance"], 1,
             "Polymorphism means 'many forms': the same call can behave differently."),
        ],
    },
]

# Career-specific subjects are kept in their own files and added here.
SUBJECTS.extend(FULLSTACK_SUBJECTS)
SUBJECTS.extend(CYBER_SUBJECTS)
SUBJECTS.extend(DATASCIENCE_SUBJECTS)
SUBJECTS.extend(DATA_ANALYSIS_SUBJECTS)
SUBJECTS.extend(CLOUD_DEVOPS_SUBJECTS)
SUBJECTS.extend(MOBILE_SUBJECTS)

SUBJECT_BY_ID = {}
for s in SUBJECTS:
    s["topic_items"] = [
        {"id": f"{s['id']}-t{i + 1}", "title": t} for i, t in enumerate(s["topics"])
    ]
    s["question_items"] = [
        {
            "id": f"{s['id']}-q{i + 1}",
            "text": text,
            "options": options,
            "correct": correct,
            "explanation": why,
        }
        for i, (text, options, correct, why) in enumerate(s["questions"])
    ]
    SUBJECT_BY_ID[s["id"]] = s


# Which career paths each subject belongs to (used to show the right syllabus per career).
SUBJECT_PATHS = {
    "dbms": ["full-stack", "data-science-ai", "data-analysis"],
    "os": ["cyber-security", "cloud-devops"],
    "cn": ["cyber-security", "cloud-devops"],
    "oop": ["full-stack", "mobile-app"],
}

for _s in FULLSTACK_SUBJECTS:
    SUBJECT_PATHS[_s["id"]] = ["full-stack"]

for _s in CYBER_SUBJECTS:
    SUBJECT_PATHS[_s["id"]] = ["cyber-security"]

for _s in DATASCIENCE_SUBJECTS:
    SUBJECT_PATHS[_s["id"]] = ["data-science-ai"]

for _group, _path in (
    (DATA_ANALYSIS_SUBJECTS, "data-analysis"),
    (CLOUD_DEVOPS_SUBJECTS, "cloud-devops"),
    (MOBILE_SUBJECTS, "mobile-app"),
):
    for _s in _group:
        SUBJECT_PATHS[_s["id"]] = [_path]

# Git & Deployment (from Full Stack) is also part of the Cloud & DevOps syllabus.
SUBJECT_PATHS["git"] = ["full-stack", "cloud-devops"]


def subjects_for_path(path_id):
    """Subjects for a career path. If no path is chosen (or none match), show all subjects."""
    if not path_id:
        return SUBJECTS
    chosen = [s for s in SUBJECTS if path_id in SUBJECT_PATHS.get(s["id"], [])]
    return chosen or SUBJECTS


def get_doc(user_id):
    return core_progress.find_one({"user_id": user_id}) or {}


def quiz_set(s, round_no):
    items = s["question_items"]
    start = (round_no * QUIZ_SIZE) % len(items)
    return items[start : start + QUIZ_SIZE]


def current_round(doc, sid):
    return doc.get("rounds", {}).get(sid, 0)


@core.route("/core", methods=["GET"])
@jwt_required()
def overview():
    user_id = get_jwt_identity()
    doc = get_doc(user_id)
    done_topics = set(doc.get("topics", []))
    answers = doc.get("answers", {})
    path_id = get_active_path_id(user_id)

    subjects = []
    all_topics = 0
    all_done = 0
    for s in subjects_for_path(path_id):
        topics_done = sum(1 for t in s["topic_items"] if t["id"] in done_topics)
        current = quiz_set(s, current_round(doc, s["id"]))
        attempted = 0
        correct = 0
        for q in current:
            a = answers.get(q["id"])
            if a:
                attempted += 1
                if a["correct"]:
                    correct += 1
        total_topics = len(s["topic_items"])
        subjects.append(
            {
                "id": s["id"],
                "title": s["title"],
                "icon": s["icon"],
                "color": s["color"],
                "topics_done": topics_done,
                "topics_total": total_topics,
                "progress": round(topics_done * 100 / total_topics),
                "attempted": attempted,
                "quiz_total": len(current),
                "accuracy": round(correct * 100 / attempted) if attempted else 0,
            }
        )
        all_topics += total_topics
        all_done += topics_done

    return {
        "subjects": subjects,
        "path_id": path_id,
        "percent": round(all_done * 100 / all_topics) if all_topics else 0,
    }, 200


@core.route("/core/<sid>", methods=["GET"])
@jwt_required()
def detail(sid):
    user_id = get_jwt_identity()
    s = SUBJECT_BY_ID.get(sid)
    if not s:
        return {"message": "Unknown subject"}, 404

    doc = get_doc(user_id)
    done_topics = set(doc.get("topics", []))
    answers = doc.get("answers", {})

    topics = [{**t, "done": t["id"] in done_topics} for t in s["topic_items"]]

    questions = []
    for q in quiz_set(s, current_round(doc, sid)):
        a = answers.get(q["id"])
        item = {"id": q["id"], "text": q["text"], "options": q["options"]}
        if a:
            item["answered"] = True
            item["choice"] = a["choice"]
            item["correct_index"] = q["correct"]
            item["is_correct"] = a["correct"]
            item["explanation"] = q["explanation"]
        else:
            item["answered"] = False
        questions.append(item)

    return {
        "subject": {"id": s["id"], "title": s["title"], "icon": s["icon"]},
        "topics": topics,
        "questions": questions,
    }, 200


@core.route("/core/<sid>/topic", methods=["POST"])
@jwt_required()
def toggle_topic(sid):
    user_id = get_jwt_identity()
    s = SUBJECT_BY_ID.get(sid)
    if not s:
        return {"message": "Unknown subject"}, 404

    data = request.get_json() or {}
    tid = data.get("topic_id")
    if tid not in [t["id"] for t in s["topic_items"]]:
        return {"message": "Unknown topic"}, 400

    doc = get_doc(user_id)
    if tid in doc.get("topics", []):
        core_progress.update_one({"user_id": user_id}, {"$pull": {"topics": tid}})
        remove_activity(user_id, tid)
        return {"done": False}, 200

    core_progress.update_one(
        {"user_id": user_id}, {"$addToSet": {"topics": tid}}, upsert=True
    )
    log_activity(user_id, tid, "core-topic")
    return {"done": True}, 200


@core.route("/core/<sid>/answer", methods=["POST"])
@jwt_required()
def answer(sid):
    user_id = get_jwt_identity()
    s = SUBJECT_BY_ID.get(sid)
    if not s:
        return {"message": "Unknown subject"}, 404

    data = request.get_json() or {}
    qid = data.get("question_id")
    choice = data.get("choice")

    doc = get_doc(user_id)
    current = quiz_set(s, current_round(doc, sid))
    question = next((q for q in current if q["id"] == qid), None)
    if (
        not question
        or not isinstance(choice, int)
        or not 0 <= choice < len(question["options"])
    ):
        return {"message": "Invalid request"}, 400

    if qid in doc.get("answers", {}):
        return {"message": "Already answered"}, 409

    is_correct = choice == question["correct"]
    core_progress.update_one(
        {"user_id": user_id},
        {"$set": {f"answers.{qid}": {"choice": choice, "correct": is_correct}}},
        upsert=True,
    )
    log_activity(user_id, qid, "core-quiz")

    return {
        "correct": is_correct,
        "correct_index": question["correct"],
        "explanation": question["explanation"],
    }, 200


@core.route("/core/<sid>/reset", methods=["POST"])
@jwt_required()
def new_quiz(sid):
    # Moves to the next set of 5 questions. After the last set it starts again
    # from the first set, and those old answers are cleared so they can be solved again.
    user_id = get_jwt_identity()
    s = SUBJECT_BY_ID.get(sid)
    if not s:
        return {"message": "Unknown subject"}, 404

    doc = get_doc(user_id)
    next_round = current_round(doc, sid) + 1
    incoming = quiz_set(s, next_round)
    unset = {f"answers.{q['id']}": "" for q in incoming}

    core_progress.update_one(
        {"user_id": user_id},
        {"$set": {f"rounds.{sid}": next_round}, "$unset": unset},
        upsert=True,
    )
    return {"message": "New quiz ready"}, 200