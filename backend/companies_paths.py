# Companies for: Data Analysis, Cloud & DevOps, Mobile App Development.
# Researched on 11 Dec 2026 from Glassdoor candidate reports, GeeksforGeeks experiences and similar sites
# found by web search. Many of these companies have only a few fresher reports, so each note says so.
# Tiger Analytics and LatentView (also shown on the Data Analysis path) are in companies_datascience.py.
# "official_url" is left empty when no official page was found.

DA_VERIFIED_ON = "11 Dec 2026"

# Order in which companies are shown on each path.
DA_COMPANY_ORDER = ["tiger-analytics", "latentview", "musigma", "zs"]
CLOUD_COMPANY_ORDER = ["kyndryl", "rackspace", "persistent"]
MOBILE_COMPANY_ORDER = ["xcelore", "geekyants", "freo", "tide"]

PATH_COMPANIES = [
    {
        "id": "musigma",
        "path_only": "data-analysis",
        "title": "Mu Sigma",
        "icon": "🔷",
        "color": "#6366f1",
        "verified_on": "11 Dec 2026",
        "about": (
            "Decision sciences and analytics company. Freshers are hired as Trainee Decision Scientists. "
            "Reports show the number of rounds changes between drives."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported: aptitude, SQL, Python and DBMS questions."),
            ("Bot / Resume-based Assessment",
             "A 2026 report mentions an automated assessment that asks mostly about your resume."),
            ("Personal Interview (Technical)",
             "Reported: SQL concepts and queries, Python, OOPs and your college projects in detail."),
            ("HR Interview",
             "Reported: how well you know the company and your projects. Some reports describe only two or three rounds."),
        ],
        "topics": [
            "Aptitude & Reasoning", "SQL Basics", "Python Basics", "DBMS & OOPs Basics",
            "Your Projects", "Problem Solving & Puzzles",
        ],
        "questions": [
            ("Tell me about a project you built and your own contribution.",
             "Reported in many reviews. Explain the goal, tools and what you personally did."),
            ("What do you know about Mu Sigma?",
             "Reported: interviewers check how well you understood the company. Read its website and know what a decision scientist does."),
            ("What is the difference between INNER JOIN and LEFT JOIN?",
             "SQL concepts are reported in the interview. INNER keeps only matches; LEFT keeps all left rows."),
            ("What is something you did recently that you had not done before? What did you learn?",
             "Reported in a 2024 review. Give a real, recent example and the lesson."),
        ],
        "official_url": "",
        "note": (
            "Reports differ a lot (2 rounds in some, 4 in others). Older campus reports also mention puzzles and a "
            "group case study. No official careers link was found."
        ),
    },
    {
        "id": "zs",
        "path_only": "data-analysis",
        "title": "ZS Associates",
        "icon": "🧮",
        "color": "#ef4444",
        "verified_on": "11 Dec 2026",
        "about": (
            "Management consulting and technology firm. Campus roles in reports: Decision Analytics Associate, "
            "Business Operations Associate and Business Technology Solutions Associate. The process depends on the role."
        ),
        "rounds": [
            ("Online Test",
             "Reported: aptitude with data interpretation, logical, verbal and quant. For technology roles some reports add SQL and a coding question."),
            ("Behavioural / Video Assessment",
             "Reports mention a behavioural or video-based assessment and a communication round."),
            ("Case Study / Guesstimate Interview",
             "Decision Analytics reports mention guesstimates and case studies, for example where to add EV chargers in a city."),
            ("HR Interview",
             "Reported: why ZS and why you chose this role."),
        ],
        "topics": [
            "Aptitude & Data Interpretation", "Guesstimates", "Case Study Framework",
            "Basic SQL", "Communication & Behavioural Answers", "Why ZS?",
        ],
        "questions": [
            ("How many squares are there on a chessboard?",
             "Reported for Decision Analytics. Count squares of every size: 8x8 has 1, 7x7 has 4 ... so the total is 1+4+9+...+64 = 204."),
            ("Given data about electric vehicles, which city would you add EV chargers in?",
             "Reported in 2026. Define the goal, list factors such as EV count and traffic, rank cities, then explain your choice."),
            ("Why are you choosing this role, and why ZS?",
             "Reported in reviews, including from B.Tech candidates choosing a non-tech role."),
            ("How would you tell a client you made a mistake and still get the work done?",
             "A role-play question reported in an older review. Be honest, give a fix and a timeline."),
        ],
        "official_url": "",
        "note": (
            "Reports are from different years (2017 to 2026) and from different roles. "
            "ZS also uses a Campus Beats competition as a route in some colleges. No official careers link was found."
        ),
    },
    {
        "id": "kyndryl",
        "path_only": "cloud-devops",
        "title": "Kyndryl",
        "icon": "🏢",
        "color": "#f97316",
        "verified_on": "11 Dec 2026",
        "about": (
            "IT infrastructure services company. Fresher reports mention Infrastructure Specialist and "
            "Associate Technical Engineer roles."
        ),
        "rounds": [
            ("Online Test",
             "Reported: an online English assessment and an aptitude test. One notice describes an online test followed by a virtual interview."),
            ("Technical Interview",
             "Reported: your projects and your knowledge of cloud, AI/ML and networking. Some reports mention Azure and Microsoft Intune."),
            ("HR / Final Round",
             "Reported: relocation and basic HR questions."),
        ],
        "topics": [
            "English & Aptitude", "Cloud Basics", "Networking Basics",
            "Operating Systems Basics", "Azure Basics (reported for some roles)", "Your Projects & Relocation",
        ],
        "questions": [
            ("Tell me about your projects and your knowledge of cloud, AI/ML and networking.",
             "Reported in a 2026 review. Prepare a short answer for each of the three areas."),
            ("What is cloud technology?",
             "Reported in a review. Explain on-demand computing, then IaaS, PaaS and SaaS."),
            ("Are you willing to relocate?",
             "Reported in a 2026 review. Answer honestly."),
        ],
        "official_url": "https://www.kyndryl.com/in/en/careers/early-careers",
        "note": (
            "Only a few recent fresher reports were found. The official link is Kyndryl's early careers page in India."
        ),
    },
    {
        "id": "rackspace",
        "path_only": "cloud-devops",
        "title": "Rackspace Technology",
        "icon": "🖥️",
        "color": "#ef4444",
        "verified_on": "11 Dec 2026",
        "about": (
            "Cloud services company. Reports for India cover cloud and data roles and mix freshers with experienced candidates."
        ),
        "rounds": [
            ("Written / Aptitude Test",
             "A Jun 2025 report says a written test came first, then two interviews. Another mentions an aptitude test before the interviews."),
            ("Technical Interviews",
             "Reported: AWS, DevOps tools, Linux, CI/CD, Terraform, Docker and Kubernetes. A 2021 report had two technical rounds."),
            ("Managerial / HR Round",
             "Reported: scenario-based questions with a manager, then an HR discussion."),
        ],
        "topics": [
            "Linux Basics", "AWS / Cloud Basics", "Docker & Kubernetes",
            "CI/CD & Terraform", "Networking Basics", "Scenario & Managerial Questions",
        ],
        "questions": [
            ("Explain the AWS 3-tier architecture.",
             "Reported for Cloud Engineer. Presentation, application and data tiers, each in its own layer for scaling and security."),
            ("What is Infrastructure as Code and how does Terraform help?",
             "Terraform questions are reported. Infrastructure is defined in code files that are repeatable and version controlled."),
            ("What is the difference between a container and a virtual machine?",
             "Docker and Kubernetes questions are reported. Containers share the host kernel and are lighter."),
            ("How would you troubleshoot a problem on a live system?",
             "A review mentions live troubleshooting. Check logs and metrics, narrow down the cause, fix, then verify."),
        ],
        "official_url": "",
        "note": (
            "Many reports are from experienced candidates or other countries, so fresher-specific information is limited. "
            "No official careers link was found."
        ),
    },
    {
        "id": "persistent",
        "path_only": "cloud-devops",
        "title": "Persistent Systems",
        "icon": "🧱",
        "color": "#22c55e",
        "verified_on": "11 Dec 2026",
        "about": (
            "IT services and product engineering company. The reports found are for the general fresher Software Engineer "
            "process. They do not describe a separate cloud role."
        ),
        "rounds": [
            ("Aptitude / Online Test",
             "Reported: aptitude (quant, logical, English) with technical questions, often on AMCAT. Some drives add coding."),
            ("Advanced Coding Round",
             "Reported in some campus drives: two coding questions."),
            ("Technical Interviews (1 to 2 rounds)",
             "Reported: OS, DBMS, computer networks, OOPs, SQL, data structures (stack, queue, strings) and your projects."),
            ("HR Interview",
             "General HR discussion. Some reports also mention a psychometric test."),
        ],
        "topics": [
            "Aptitude & English", "OS & DBMS", "Computer Networks",
            "OOPs (Java / C++)", "Data Structures (stack, queue, strings)", "Your Projects",
        ],
        "questions": [
            ("What is encapsulation?",
             "Reported in a 2023 review. Wrap data and methods together and hide the internal details."),
            ("What is the difference between a process and a thread?",
             "OS and thread questions are reported. A thread lives inside a process and shares its memory."),
            ("Write a program using strings, for example reversing the words of a sentence.",
             "A report mentions two coding questions based on strings in the second technical round."),
            ("Tell me about your projects.",
             "Reported in many reviews. Prepare the problem, tools and your own part."),
        ],
        "official_url": "",
        "note": (
            "This is the general fresher process, not a cloud-specific one. Core subjects (OS, DBMS, CN, OOPs) are strongly recommended in the reports. "
            "No official careers link was found."
        ),
    },
    {
        "id": "xcelore",
        "path_only": "mobile-app",
        "title": "Xcelore",
        "icon": "📲",
        "color": "#a855f7",
        "verified_on": "11 Dec 2026",
        "about": (
            "Noida-based software company. A Jan 2026 campus report describes a Flutter developer process."
        ),
        "rounds": [
            ("Group Discussion",
             "Tests communication, confidence and how clearly you express ideas."),
            ("Technical Interview (Flutter)",
             "Reported: Flutter, Dart and OOP in Dart, widgets and state management, a practical Flutter problem, "
             "and simple pattern-printing programs."),
            ("HR Interview",
             "General HR, communication skills and interest in the role and company."),
        ],
        "topics": [
            "Flutter Widgets & State", "Dart Basics & OOP", "State Management",
            "Basic Coding (pattern printing)", "GD & Communication Practice", "Your Projects",
        ],
        "questions": [
            ("What are widgets, and what is state management in Flutter?",
             "Reported in the Jan 2026 technical round."),
            ("Explain object-oriented programming concepts in Dart.",
             "Reported. Cover classes, inheritance, encapsulation and polymorphism with short Dart examples."),
            ("Write a program to print a simple pattern.",
             "Pattern-printing problems are reported. Practise stars and number triangles with nested loops."),
            ("How would you solve a practical Flutter problem? Explain your approach.",
             "The interviewer asked candidates to explain their approach, not only write code."),
        ],
        "official_url": "",
        "note": (
            "Based on one recent campus report for a Flutter role. Other Xcelore reports are for different roles. "
            "No official careers link was found."
        ),
    },
    {
        "id": "geekyants",
        "path_only": "mobile-app",
        "title": "GeekyAnts",
        "icon": "🐜",
        "color": "#06b6d4",
        "verified_on": "11 Dec 2026",
        "about": (
            "Bengaluru-based software company. Reports describe a screening round followed by a technical interview for Flutter roles."
        ),
        "rounds": [
            ("Screening Round",
             "A Nov 2025 report says the first round tested core Flutter concepts, basic problem understanding and how clearly you explain technical ideas. "
             "An older report mentions an AI-based screening."),
            ("Technical Interview",
             "Reported as the second round."),
        ],
        "topics": [
            "Flutter Core Concepts", "Dart Basics", "Problem Understanding",
            "Explaining Technical Ideas", "Your Projects", "Communication",
        ],
        "questions": [
            ("Explain core Flutter concepts such as widgets and the build method.",
             "Core Flutter concepts are reported in the first round."),
            ("Explain your approach to a problem step by step.",
             "Reports say clarity in explaining ideas is tested."),
            ("Tell me about a Flutter project you built.",
             "A common technical-round question. Explain the features, state management and one challenge."),
        ],
        "official_url": "",
        "note": (
            "Only a couple of reports were found and the details are thin. No official careers link was found."
        ),
    },
    {
        "id": "freo",
        "path_only": "mobile-app",
        "title": "Freo",
        "icon": "💳",
        "color": "#22c55e",
        "verified_on": "11 Dec 2026",
        "about": (
            "A Glassdoor report describes the Flutter developer process at Freo (India). It is not specific to freshers."
        ),
        "rounds": [
            ("Flutter Basics & Advanced Concepts",
             "Reported as the first round."),
            ("Live Flutter Coding",
             "Reported as a live coding round of about 2 hours."),
            ("Managerial Round",
             "Reported as the third round."),
        ],
        "topics": [
            "Flutter Basics", "Advanced Flutter (state, async)", "Live Coding Practice",
            "Dart", "REST APIs", "Managerial Questions",
        ],
        "questions": [
            ("Explain Flutter basics and a few advanced concepts.",
             "Reported for the first round. Revise widgets, state management and async code."),
            ("How would you prepare for a 2-hour live Flutter coding round?",
             "This tip is mine, not from a report. Practise building a list screen with an API call, a form and navigation within the time limit."),
        ],
        "official_url": "",
        "note": (
            "Based on one or two reports for a Flutter Developer role, not specifically for freshers. No official careers link was found."
        ),
    },
    {
        "id": "tide",
        "path_only": "mobile-app",
        "title": "Tide",
        "icon": "🌊",
        "color": "#3b82f6",
        "verified_on": "11 Dec 2026",
        "about": (
            "A Glassdoor report describes the Flutter developer process. It is not specific to freshers."
        ),
        "rounds": [
            ("HR Screening",
             "A basic introduction round."),
            ("Technical Round 1",
             "Reported as one of two technical rounds."),
            ("Technical Round 2",
             "Reported as the second technical round."),
            ("Managerial Round",
             "Reported as the final round."),
        ],
        "topics": [
            "Flutter & Dart Basics", "State Management", "Async & APIs",
            "Problem Solving", "Introduction & Communication", "Managerial Questions",
        ],
        "questions": [
            ("Introduce yourself.",
             "The first round is a basic introduction. Keep it to a minute and mention your Flutter work."),
            ("Which state management approach have you used, and why?",
             "A common Flutter interview question. This tip is mine, not from the report."),
        ],
        "official_url": "",
        "note": (
            "Based on a single report for a Flutter Developer role, not specifically for freshers. No official careers link was found."
        ),
    },
]
