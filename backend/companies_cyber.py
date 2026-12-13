# Companies for the Cyber Security career path (researched on 11 Dec 2026).
#
# Sources used:
#  - Cognizant: Cognizant's own "Cybersecurity campus hiring 2025" letter to colleges
#    (2025 batch, hiring from March 2025).
#  - Deloitte: a GeeksforGeeks on-campus experience (2024) for the round order, and
#    candidate reports on Glassdoor (2025 and 2026) for the cyber questions.
#  - TCS / Infosys / Wipro security roles: the "18 Top Cybersecurity Companies in India
#    Hiring Freshers (2026 Guide)" article by a training academy (wininlifeacademy.com).
#    This is a guide, not an official source, so only role names are used.
# Salary numbers are NOT included because they differ a lot between websites.

CYBER_VERIFIED_ON = "11 Dec 2026"

# Order in which companies are shown on the Cyber Security path.
# TCS, Infosys and Wipro are the general companies from companies.py.
CYBER_COMPANY_ORDER = ["cognizant-cyber", "deloitte", "tcs", "infosys", "wipro"]

CYBER_COMPANIES = [
    {
        "id": "cognizant-cyber",
        "title": "Cognizant (Cybersecurity)",
        "icon": "🛡️",
        "color": "#0ea5e9",
        "path_only": "cyber-security",
        "verified_on": CYBER_VERIFIED_ON,
        "about": (
            "Cognizant runs a separate cybersecurity campus hiring for students with a cybersecurity "
            "degree, or a CS/IT degree with cybersecurity electives. This is based on Cognizant's "
            "2025-batch letter to colleges, so ask your placement officer for the current year's details."
        ),
        "rounds": [
            ("Registration & Screening",
             "One-stop registration on the Superset platform with a resume (maximum 2 pages) and a photo. "
             "The 2025 letter asks for at least 60% in X, XII, diploma and degree, and no standing arrears."),
            ("Round 1: Online Communication Assessment",
             "An online communication test. The letter says all assessments are mandatory to attend."),
            ("Round 2: Online Technical Assessment",
             "An online technical test. In the letter the default skill cluster is Java, ANSI SQL, "
             "HTML, CSS and JavaScript."),
            ("Round 3: Technical Interview (offline)",
             "For students who clear the earlier rounds. Keep your college ID, all marksheets and PAN card ready. "
             "Selected students get a Letter of Intent (LOI)."),
        ],
        "topics": [
            "English Communication (reading, listening, writing)",
            "Java Basics & OOP",
            "ANSI SQL Queries",
            "HTML, CSS & JavaScript Basics",
            "Security Fundamentals (CIA, malware, MFA)",
            "Network & Web Security Basics",
        ],
        "questions": [
            ("What is the difference between DELETE, TRUNCATE and DROP in SQL?",
             "DELETE removes selected rows (WHERE can be used). TRUNCATE removes all rows quickly. "
             "DROP removes the whole table."),
            ("What are the four pillars of OOP?",
             "Encapsulation, abstraction, inheritance and polymorphism. Give one short Java example for each."),
            ("Explain the CIA triad.",
             "Confidentiality (only allowed people see data), Integrity (data is not changed without permission), "
             "Availability (systems work when needed). Add one real example."),
            ("What is the difference between authentication and authorization?",
             "Authentication proves who you are (login). Authorization decides what you can do (permissions)."),
            ("What is SQL injection and how do you prevent it?",
             "Attacker puts SQL code into input. Prevent it with parameterized queries, input validation "
             "and a database user with minimum rights."),
            ("Explain your final-year project, including its security part.",
             "Cover the problem, your role, the tech stack, and how you handled passwords, login and input checks."),
        ],
        "official_url": "https://careers.cognizant.com/",
        "note": (
            "The rounds come from Cognizant's 2025-batch cybersecurity letter. The first four topics follow "
            "that letter; the two security topics are added because candidates have a cybersecurity background. "
            "The questions are practice questions for these topics, not reported interview questions."
        ),
    },
    {
        "id": "deloitte",
        "title": "Deloitte (Cyber)",
        "icon": "🕵️",
        "color": "#22c55e",
        "path_only": "cyber-security",
        "verified_on": CYBER_VERIFIED_ON,
        "about": (
            "Consulting firm. Its cyber teams hire freshers as analysts (for example Cyber Risk or Cyber "
            "Strategy). Candidate reports describe an online test, a case study and interviews. "
            "Deloitte does not publish one fixed pattern, so it changes by drive and role."
        ),
        "rounds": [
            ("Online Test",
             "Reported in a 2024 campus experience (GeeksforGeeks). Sections differ by drive, so follow your invite."),
            ("Case Study Round",
             "A short business or technology case where you explain your approach. Reported in the same 2024 experience."),
            ("Technical / Personal Interview",
             "Cyber questions reported on Glassdoor: phishing vs whaling, common types of attacks, "
             "SQL injection, identity and access management, and case scenarios."),
            ("Manager / HR Discussion",
             "Some candidates report a round with a manager that checks communication and attitude. "
             "\"Why Deloitte?\" is reported often."),
        ],
        "topics": [
            "Common Cyber Attacks (phishing, whaling, malware)",
            "SQL Injection & Web Attacks",
            "Identity & Access Management (IAM)",
            "Case Study Practice (explain your approach)",
            "Why Deloitte? & HR Answers",
            "Your Project & Security Basics",
        ],
        "questions": [
            ("What is phishing and whaling, and what is the difference?",
             "Phishing: fake messages sent to many people to steal data. Whaling: targeted phishing against "
             "senior executives. (Reported on Glassdoor.)"),
            ("What are the common types of cyber attacks?",
             "Phishing, malware and ransomware, DDoS, SQL injection, XSS, man-in-the-middle and "
             "brute force. Give one line for each. (Reported on Glassdoor.)"),
            ("What is SQL injection?",
             "Malicious SQL typed into an input field to change a query. Prevent with prepared statements "
             "and validation. (Reported on Glassdoor.)"),
            ("What is Identity and Access Management (IAM)?",
             "Managing who users are and what they can access: authentication, authorization, MFA, roles "
             "and least privilege. (Reported on Glassdoor.)"),
            ("Why do you want to work at Deloitte?",
             "Link the firm's cyber consulting work to your skills and projects. Be specific, not generic. "
             "(Reported on Glassdoor.)"),
            ("Practice case: a user gets an email asking to reset a password. What do you do?",
             "Do not click. Check sender and link, report to the security team, reset the password if "
             "it was used, and enable MFA. (Practice question, not a reported one.)"),
        ],
        "official_url": "https://southasiacareers.deloitte.com/",
        "note": (
            "The round order is from a 2024 campus experience that was not cyber-specific. "
            "The cyber questions are reported by candidates on Glassdoor in 2025 and 2026."
        ),
    },
]

# Extra note shown on a general company when the student is on the Cyber Security path.
CYBER_PATH_NOTES = {
    "tcs": (
        "Security roles reported for freshers: L1 SOC Analyst, Cyber Risk Analyst and Security Monitoring "
        "Executive, through campus hiring and the TCS NQT. (Source: a training-academy guide, 2026. "
        "Use it as a guide only.)"
    ),
    "infosys": (
        "Security roles reported for freshers: GRC Analyst and Security Trainee. "
        "(Source: a training-academy guide, 2026. Use it as a guide only.)"
    ),
    "wipro": (
        "Security roles reported for freshers: SOC Analyst Trainee, GRC Analyst and Security Monitoring "
        "Executive, through campus and off-campus programs. "
        "(Source: a training-academy guide, 2026. Use it as a guide only.)"
    ),
}
