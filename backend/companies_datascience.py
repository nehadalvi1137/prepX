# Companies for the Data Science / AI career path (researched on 11 Dec 2026).
#
# Sources used:
#  - Fractal: the "Campus Imagineer Hiring (2026)" job post (copy listed on apna.co) for the
#    evaluation process and eligible branches, plus candidate reports on Glassdoor.
#  - LatentView Analytics: candidate reports on Glassdoor (2022 to 2026, mostly campus drives).
#  - Tiger Analytics: GeeksforGeeks campus experiences (2022 to 2024) and Glassdoor reports
#    (up to Oct 2026).
# Salary numbers are NOT included because they differ a lot between websites.
# Official links: Tiger Analytics and LatentView point to their careers pages (both appeared in
# search results on 11 Dec 2026). Fractal points to its main site fractal.ai (named by Fractal itself);
# its exact careers page was not verified, so open the Careers section from there.

DS_VERIFIED_ON = "11 Dec 2026"

# Order in which companies are shown on the Data Science / AI path.
DS_COMPANY_ORDER = ["fractal", "latentview", "tiger-analytics"]

DS_COMPANIES = [
    {
        "id": "fractal",
        "title": "Fractal Analytics",
        "icon": "🧠",
        "color": "#f43f5e",
        "path_only": "data-science-ai",
        "verified_on": DS_VERIFIED_ON,
        "about": (
            "Analytics and AI company. Freshers join through the Campus Imagineer program, where you work "
            "across tracks (Data Engineering, Data Science, Decision Science, Data Visualization) and your "
            "final track is decided by your performance and business need."
        ),
        "rounds": [
            ("Resume Screening",
             "The first step in Fractal's Campus Imagineer 2026 job post. Eligible branches in that post: "
             "B.Tech in CS, IT, EEE, ECE, AI and Data Science, and MSc/MA in Economics or Statistics."),
            ("Aptitude + Coding Test (about 90 minutes)",
             "From the 2026 job post. Candidates report quant, verbal and logic questions, and on some campuses "
             "a technical test with Python and SQL questions."),
            ("Technical Interview",
             "Reported: questions on your projects, SQL queries and machine learning basics. "
             "One candidate mentions a question on the transformer architecture."),
            ("Apex (Managerial) Interview",
             "Listed in the job post as the second interview (Tech / Apex / HR). Expect questions on "
             "your thinking, projects and business sense."),
            ("HR Interview",
             "Behavioural questions about your achievements and goals, as reported by candidates."),
        ],
        "topics": [
            "Aptitude (quant, verbal, logic)",
            "Python Coding",
            "SQL Queries",
            "Statistics & Machine Learning Basics",
            "Your End-to-End Projects",
            "Business Case Thinking",
        ],
        "questions": [
            ("Tell me about yourself in detail.",
             "Cover education, skills, one or two data projects and why you want a data role. (Reported on Glassdoor.)"),
            ("Explain one of your end-to-end data science projects.",
             "Problem, data, cleaning, model, metric, result and what you would improve. "
             "(Reported on Glassdoor.)"),
            ("Write a SQL query on a given table.",
             "Practice SELECT with WHERE, GROUP BY, HAVING, JOIN and ORDER BY. "
             "(Candidates report SQL queries being asked.)"),
            ("Explain the transformer architecture at a high level.",
             "Self-attention lets each word look at the others, stacked layers learn patterns, "
             "and it is the base of modern LLMs. (Reported on Glassdoor.)"),
            ("What is the difference between precision and recall?",
             "Precision: correct positives out of predicted positives. Recall: found positives out of real "
             "positives. (Practice question.)"),
            ("Why Fractal and why analytics?",
             "Link your projects and interests to Fractal's analytics and AI work. Be specific. "
             "(Practice question.)"),
        ],
        "official_url": "https://fractal.ai/",
        "note": (
            "The process comes from Fractal's 2026 Campus Imagineer job post and Glassdoor reports. "
            "The pattern differs by campus, so follow the instructions you receive. "
            "Open the Careers section on the website."
        ),
    },
    {
        "id": "latentview",
        "title": "LatentView Analytics",
        "icon": "📈",
        "color": "#06b6d4",
        "path_only": "data-science-ai",
        "verified_on": DS_VERIFIED_ON,
        "about": (
            "Analytics and digital services firm. Campus reports describe an aptitude test, SQL or coding "
            "checks, technical interviews and an HR round. The exact pattern changes by campus and year."
        ),
        "rounds": [
            ("Aptitude Test",
             "Reported as the first filter: quant, verbal and data interpretation. Some campuses add a "
             "group discussion or a game-based round."),
            ("SQL / Coding Round",
             "Reports mention table-based SQL queries, basic Python coding and easy DSA such as sorting. "
             "One candidate says the SQL test is not a copy-paste type."),
            ("Technical Interview",
             "CV walk-through, puzzles, guesstimates and ML project questions (for example regression "
             "assumptions, bias-variance, overfitting, precision vs recall)."),
            ("Case Study / Second Technical Round",
             "Some candidates report a case-study session or business scenarios, and the question "
             "\"Why analytics and why LatentView?\"."),
            ("HR Interview",
             "Usual questions about your studies, plans and fit, as reported."),
        ],
        "topics": [
            "Aptitude & Data Interpretation",
            "SQL (joins, group by, filtering)",
            "Python Basics & Coding",
            "Statistics & ML Concepts",
            "Puzzles & Guesstimates",
            "Why Analytics? Why LatentView?",
        ],
        "questions": [
            ("Why analytics and why LatentView?",
             "Reported as a compulsory question. Prepare a clear, honest answer linked to your projects."),
            ("Given some tables, write SQL queries to retrieve data.",
             "Practice joins, GROUP BY, subqueries and ranking. (Reported on Glassdoor.)"),
            ("What is the bias-variance tradeoff, and how do you reduce overfitting?",
             "High bias is underfitting, high variance is overfitting. Use more data, regularization and "
             "simpler models. (Reported on Glassdoor.)"),
            ("How do you handle class imbalance?",
             "Resampling (over or under sampling), class weights, better metrics such as precision, recall "
             "and F1. (Reported on Glassdoor.)"),
            ("Given a nested list in Python, how do you flatten it?",
             "Use recursion or a stack, or itertools for one level. Explain your approach before coding. "
             "(Reported on Glassdoor.)"),
            ("Guesstimate: estimate the number of phones sold in India in a year.",
             "Break it down: population, share who buy a phone, replacement cycle. State assumptions clearly. "
             "(Reported in an older experience.)"),
        ],
        "official_url": "https://latentview.com/career",
        "note": (
            "Everything here comes from candidate reports on Glassdoor (2022 to 2026). "
            "Rounds and their order differ by campus."
        ),
    },
    {
        "id": "tiger-analytics",
        "title": "Tiger Analytics",
        "icon": "🐯",
        "color": "#f59e0b",
        "path_only": "data-science-ai",
        "verified_on": DS_VERIFIED_ON,
        "about": (
            "Analytics and AI consulting firm. Campus reports (2024 and Oct 2026) describe an online "
            "assessment with coding and SQL, two technical interviews and an HR round for analyst trainee roles."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported: coding and SQL questions. Some campuses also report aptitude or logical puzzles."),
            ("Technical Interview 1",
             "A GeeksforGeeks campus experience (2024) says it tested coding including SQL and probability "
             "and statistics. One Glassdoor report mentions medium-level DSA problems."),
            ("Technical Interview 2",
             "Problem solving and logical puzzles, and a deep dive into your background and projects (reported)."),
            ("HR Interview",
             "A discussion about you and some case-based questions, as reported by candidates."),
        ],
        "topics": [
            "SQL Queries",
            "Python Coding & Basic DSA",
            "Probability & Statistics",
            "Logical Puzzles",
            "Your Projects & Background",
            "HR & Case Questions",
        ],
        "questions": [
            ("Walk me through your background and your best project.",
             "Candidates report a deep dive into their background. Know every line of your resume."),
            ("Write SQL queries on a given table.",
             "Practice joins, GROUP BY, window functions basics and filtering. (Reported on Glassdoor.)"),
            ("A probability question: what is the chance of getting two heads in two fair coin tosses?",
             "1/2 x 1/2 = 1/4. Explain independent events. (Practice question, since probability is reported.)"),
            ("How would you explain a p-value to someone who is not technical?",
             "How surprising the data would be if there were no real effect. Smaller means more surprising. "
             "(Practice question.)"),
            ("Solve a logic puzzle and explain your thinking.",
             "Think aloud, state assumptions and check your answer. Logical puzzles are reported."),
            ("Why do you want to join Tiger Analytics?",
             "Connect your skills in data and AI to the kind of problems the company works on. "
             "(Practice question.)"),
        ],
        "official_url": "",
        "note": (
            "Rounds come from GeeksforGeeks campus experiences and Glassdoor reports. "
            "The number of rounds differs by campus and role. "
            "No official link is shown because the Tiger Analytics website showed a revoked-certificate "
            "error when tested (11 Dec 2026). Search \"Tiger Analytics careers\" yourself and check the page is safe."
        ),
    },
]
