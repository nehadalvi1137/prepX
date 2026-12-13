from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from streak import log_activity

aptitude = Blueprint("aptitude", __name__)
apt_progress = db["aptitude_progress"]
apt_progress.create_index("user_id", unique=True)

QUIZ_SIZE = 5

CATEGORIES = [
    {
        "id": "quant",
        "title": "Quantitative",
        "icon": "🧮",
        "color": "#f59e0b",
        "questions": [
            ("What is 15% of 240?", ["24", "30", "36", "40"], 2,
             "15% of 240 = 0.15 x 240 = 36."),
            ("A train runs at 60 km/h. How far does it go in 2.5 hours?",
             ["120 km", "150 km", "160 km", "180 km"], 1,
             "Distance = speed x time = 60 x 2.5 = 150 km."),
            ("Two numbers are in the ratio 3:5 and their sum is 64. What is the larger number?",
             ["24", "32", "40", "48"], 2,
             "3x + 5x = 64, so x = 8 and the larger number is 5 x 8 = 40."),
            ("What is the simple interest on Rs 5000 at 8% per year for 3 years?",
             ["Rs 1000", "Rs 1200", "Rs 1500", "Rs 2000"], 1,
             "SI = P x R x T / 100 = 5000 x 8 x 3 / 100 = 1200."),
            ("A can do a work in 10 days and B in 15 days. How many days will they take together?",
             ["5", "6", "8", "12.5"], 1,
             "1/10 + 1/15 = 1/6, so they finish in 6 days."),
            ("A shopkeeper buys an article for Rs 400 and sells it for Rs 500. What is the profit percentage?",
             ["20%", "25%", "30%", "15%"], 1,
             "Profit = 100 on a cost of 400, so 100/400 x 100 = 25%."),
            ("What is the average of 10, 20, 30, 40 and 50?",
             ["25", "30", "35", "40"], 1,
             "The sum is 150 and 150 / 5 = 30."),
            ("What is the LCM of 12 and 18?",
             ["36", "54", "72", "6"], 0,
             "12 = 2x2x3 and 18 = 2x3x3, so the LCM is 2x2x3x3 = 36."),
            ("A car travels 150 km in 3 hours. What is its average speed?",
             ["40 km/h", "45 km/h", "50 km/h", "55 km/h"], 2,
             "Speed = distance / time = 150 / 3 = 50 km/h."),
            ("If 8 pens cost Rs 120, what is the cost of 5 pens?",
             ["Rs 60", "Rs 70", "Rs 75", "Rs 80"], 2,
             "One pen costs 120 / 8 = Rs 15, so 5 pens cost Rs 75."),
        ],
    },
    {
        "id": "logical",
        "title": "Logical Reasoning",
        "icon": "🧩",
        "color": "#a855f7",
        "questions": [
            ("Find the next number: 2, 6, 12, 20, 30, ?",
             ["40", "42", "44", "46"], 1,
             "The differences are 4, 6, 8, 10, so the next difference is 12 and 30 + 12 = 42."),
            ("Find the odd one out.",
             ["Apple", "Banana", "Carrot", "Mango"], 2,
             "Carrot is a vegetable, the others are fruits."),
            ("If CAT is coded as 3120 (C=3, A=1, T=20), how is DOG coded?",
             ["4157", "41507", "4167", "4147"], 0,
             "D=4, O=15, G=7, so DOG = 4 15 7 = 4157."),
            ("Rahul is taller than Amit. Amit is taller than Sunil. Who is the shortest?",
             ["Rahul", "Amit", "Sunil", "Cannot say"], 2,
             "Rahul > Amit > Sunil, so Sunil is the shortest."),
            ("Pointing to a man, Riya says, \"He is the son of my mother's only brother.\" How is the man related to Riya?",
             ["Uncle", "Cousin", "Brother", "Nephew"], 1,
             "Her mother's brother's son is her cousin."),
            ("Find the next letter: A, C, E, G, ?",
             ["H", "I", "J", "K"], 1,
             "The letters skip one each time (A, C, E, G), so the next is I."),
            ("Complete the series: 3, 9, 27, 81, ?",
             ["162", "243", "324", "108"], 1,
             "Each number is multiplied by 3, so 81 x 3 = 243."),
            ("All cats are animals. Some animals are pets. Which conclusion is definitely true?",
             ["All cats are pets", "Some cats are pets", "All cats are animals", "No animal is a pet"], 2,
             "Only 'All cats are animals' is given directly. The others cannot be confirmed."),
            ("If today is Monday, what day will it be after 10 days?",
             ["Wednesday", "Thursday", "Friday", "Saturday"], 1,
             "10 days = 1 week + 3 days, and Monday + 3 days = Thursday."),
            ("A is the father of B. B is the sister of C. How is C related to A?",
             ["Son or daughter", "Brother", "Uncle", "Nephew"], 0,
             "C is B's sibling, so C is also a child of A."),
        ],
    },
    {
        "id": "verbal",
        "title": "Verbal Ability",
        "icon": "📝",
        "color": "#3b82f6",
        "questions": [
            ("Choose the synonym of \"Rapid\".",
             ["Slow", "Quick", "Weak", "Calm"], 1,
             "Rapid means fast, so Quick is the synonym."),
            ("Choose the antonym of \"Ancient\".",
             ["Old", "Modern", "Historic", "Antique"], 1,
             "Ancient means very old, so Modern is the opposite."),
            ("Choose the correct sentence.",
             ["She don't like tea.", "She doesn't like tea.", "She not like tea.", "She didn't liked tea."], 1,
             "With 'she' we use 'doesn't' followed by the base verb."),
            ("Fill in the blank: He is very good ___ mathematics.",
             ["at", "in", "on", "of"], 0,
             "We say 'good at' a subject or skill."),
            ("One word for: a person who writes books.",
             ["Author", "Editor", "Reader", "Printer"], 0,
             "A person who writes books is an author."),
            ("Choose the synonym of \"Brave\".",
             ["Cowardly", "Fearless", "Weak", "Shy"], 1,
             "Brave means courageous, so Fearless is the synonym."),
            ("Choose the antonym of \"Generous\".",
             ["Kind", "Selfish", "Honest", "Polite"], 1,
             "Generous means giving freely, so Selfish is the opposite."),
            ("Choose the correct spelling.",
             ["Recieve", "Receive", "Receeve", "Receve"], 1,
             "Remember: 'i' before 'e' except after 'c', so 'receive'."),
            ("Fill in the blank: She has been working here ___ 2020.",
             ["since", "for", "from", "by"], 0,
             "We use 'since' with a starting point in time, like a year."),
            ("Choose the correct plural of \"child\".",
             ["Childs", "Childrens", "Children", "Childes"], 2,
             "The plural of child is the irregular form 'children'."),
        ],
    },
]

CAT_BY_ID = {}
for c in CATEGORIES:
    items = []
    for i, (text, options, correct, why) in enumerate(c["questions"]):
        items.append(
            {
                "id": f"{c['id']}-{i + 1}",
                "text": text,
                "options": options,
                "correct": correct,
                "explanation": why,
            }
        )
    c["items"] = items
    CAT_BY_ID[c["id"]] = c


def get_doc(user_id):
    return apt_progress.find_one({"user_id": user_id}) or {}


def current_round(doc, cat_id):
    return doc.get("rounds", {}).get(cat_id, 0)


def quiz_set(cat, round_no):
    items = cat["items"]
    start = (round_no * QUIZ_SIZE) % len(items)
    return items[start : start + QUIZ_SIZE]


def stats_for(questions, answers):
    attempted = 0
    correct = 0
    for q in questions:
        a = answers.get(q["id"])
        if a:
            attempted += 1
            if a["correct"]:
                correct += 1
    accuracy = round(correct * 100 / attempted) if attempted else 0
    return attempted, correct, accuracy


@aptitude.route("/aptitude/catalog", methods=["GET"])
def catalog():
    return {
        "categories": [
            {"id": c["id"], "title": c["title"], "total": len(c["items"])}
            for c in CATEGORIES
        ]
    }, 200


@aptitude.route("/aptitude", methods=["GET"])
@jwt_required()
def overview():
    user_id = get_jwt_identity()
    doc = get_doc(user_id)
    answers = doc.get("answers", {})

    cats = []
    total_attempted = 0
    total_correct = 0
    for c in CATEGORIES:
        current = quiz_set(c, current_round(doc, c["id"]))
        attempted, correct, accuracy = stats_for(current, answers)
        cats.append(
            {
                "id": c["id"],
                "title": c["title"],
                "icon": c["icon"],
                "color": c["color"],
                "total": len(current),
                "attempted": attempted,
                "correct": correct,
                "accuracy": accuracy,
            }
        )
        total_attempted += attempted
        total_correct += correct

    return {
        "categories": cats,
        "attempted": total_attempted,
        "correct": total_correct,
        "accuracy": round(total_correct * 100 / total_attempted)
        if total_attempted
        else 0,
    }, 200


@aptitude.route("/aptitude/<cat_id>", methods=["GET"])
@jwt_required()
def questions(cat_id):
    user_id = get_jwt_identity()
    cat = CAT_BY_ID.get(cat_id)
    if not cat:
        return {"message": "Unknown category"}, 404

    doc = get_doc(user_id)
    answers = doc.get("answers", {})
    result = []
    for q in quiz_set(cat, current_round(doc, cat_id)):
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
        result.append(item)

    return {"category": {"id": cat["id"], "title": cat["title"]}, "questions": result}, 200


@aptitude.route("/aptitude/<cat_id>/answer", methods=["POST"])
@jwt_required()
def answer(cat_id):
    user_id = get_jwt_identity()
    cat = CAT_BY_ID.get(cat_id)
    if not cat:
        return {"message": "Unknown category"}, 404

    data = request.get_json() or {}
    qid = data.get("question_id")
    choice = data.get("choice")

    doc = get_doc(user_id)
    current = quiz_set(cat, current_round(doc, cat_id))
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
    apt_progress.update_one(
        {"user_id": user_id},
        {"$set": {f"answers.{qid}": {"choice": choice, "correct": is_correct}}},
        upsert=True,
    )
    log_activity(user_id, qid, "aptitude")

    return {
        "correct": is_correct,
        "correct_index": question["correct"],
        "explanation": question["explanation"],
    }, 200


@aptitude.route("/aptitude/<cat_id>/reset", methods=["POST"])
@jwt_required()
def new_set(cat_id):
    # Moves to the next set of 5 questions. After the last set it starts again
    # from the first set, and those old answers are cleared so they can be solved again.
    user_id = get_jwt_identity()
    cat = CAT_BY_ID.get(cat_id)
    if not cat:
        return {"message": "Unknown category"}, 404

    doc = get_doc(user_id)
    next_round = current_round(doc, cat_id) + 1
    incoming = quiz_set(cat, next_round)
    unset = {f"answers.{q['id']}": "" for q in incoming}

    apt_progress.update_one(
        {"user_id": user_id},
        {"$set": {f"rounds.{cat_id}": next_round}, "$unset": unset},
        upsert=True,
    )
    return {"message": "New set ready"}, 200