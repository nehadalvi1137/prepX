# Researched hiring details for each company (checked on VERIFIED_ON).
# Sources: candidate reports (Glassdoor), and preparation sites such as FACE Prep, GUVI,
# Unstop and Fresherhunt. Hiring patterns change every year, so students must always confirm
# the exact process in the company's own notification or careers page.
# Package / salary numbers are NOT included because they differ a lot between websites.

VERIFIED_ON = "08 Dec 2026"
SOURCE_NOTE = (
    "Compiled from candidate reports and preparation websites. "
    "Patterns change every year, so confirm the latest process on the official page."
)

COMPANY_FACTS = {
    "tcs": {
        "about": (
            "Hires freshers through the TCS National Qualifier Test (NQT). "
            "Your NQT performance places you in the Ninja, Digital or Prime category."
        ),
        "rounds": [
            ("NQT: Foundation section (about 75 min)",
             "Numerical, verbal and reasoning ability. This is the first filter for everyone. "
             "No negative marking is reported."),
            ("NQT: Advanced section (about 115 min)",
             "Advanced quantitative and reasoning questions plus coding problems. "
             "Needed for the Digital and Prime categories. Languages like C, C++, Java and Python are reported."),
            ("Technical, Managerial and HR Interviews",
             "Projects and programming basics; situational questions for Digital and Prime; "
             "HR covers relocation, shifts and the service agreement."),
        ],
        "topics": [
            "Numerical Ability", "Verbal Ability", "Reasoning Ability",
            "Advanced Quant & Reasoning", "Coding (arrays, strings, basic algorithms)",
            "Your Final-Year Project & Core CS",
        ],
        "official_url": "https://www.tcs.com/careers/india/tcs-all-india-nqt-hiring",
        "note": (
            "The 2026 NQT is reported as one integrated test of about 190 minutes. "
            "Question counts differ between websites, so check your own admit card."
        ),
    },
    "infosys": {
        "about": (
            "Hires freshers mainly as Systems Engineer. Stronger coders can aim for Digital Specialist "
            "Engineer or Specialist Programmer through a harder coding test, InfyTQ or HackWithInfy."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported sections: mathematical ability, logical reasoning, verbal ability, pseudocode and puzzles. "
             "Specialist tracks add a longer coding test."),
            ("Technical Interview",
             "Programming, OOP, DBMS and SQL basics, and your projects."),
            ("HR Interview",
             "Background, strengths, relocation and company knowledge. Sometimes combined with the technical interview."),
        ],
        "topics": [
            "Mathematical Ability", "Logical Reasoning & Puzzles", "Verbal Ability",
            "Pseudocode & Output Questions", "OOP & SQL Basics",
            "Coding (arrays, strings, recursion)",
        ],
        "official_url": "https://www.infosys.com/careers/",
        "note": "Track names and test lengths change between drives. Read your invitation email carefully.",
    },
    "wipro": {
        "about": (
            "Hires freshers through the Elite National Talent Hunt (also written Elite NTH or NLTH). "
            "Elite and Turbo are the main fresher categories."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported parts: aptitude, written English and two coding problems. The length changes between drives."),
            ("Communication Assessment",
             "Reported by some candidates: listening, reading and spoken English. Not part of every drive."),
            ("Business Discussion (Technical) and HR",
             "Projects, OOP, DBMS and SQL, OS basics and a short program. HR covers relocation and the service agreement."),
        ],
        "official_url": "https://careers.wipro.com/",
        "note": "Wipro's own public page for this test is older, so rely on your current Wipro notification.",
    },
    "accenture": {
        "about": (
            "Hires freshers as Associate Software Engineer (ASE) and Advanced ASE. "
            "Both tracks start with the same assessments."
        ),
        "rounds": [
            ("Cognitive & Technical Assessment",
             "Reported: reasoning, verbal ability, technical fundamentals and pseudocode (about 90 minutes in recent reports)."),
            ("Coding Assessment",
             "Programming problems in your preferred language. A stronger score is linked to the Advanced ASE track."),
            ("Communication Assessment",
             "Spoken and written English test, mostly automated."),
            ("Technical & HR Interview",
             "Short combined interview on projects, technical basics, communication and fit."),
        ],
        "topics": [
            "Verbal & Critical Reasoning", "Logical Reasoning",
            "Technical Fundamentals & Pseudocode", "Coding (arrays, strings, loops)",
            "Spoken English Practice", "Your Projects & Core CS",
        ],
        "official_url": "https://www.accenture.com/in-en/careers",
        "note": "The number and order of stages can differ by hiring channel (campus or off-campus).",
    },
    "cognizant": {
        "about": (
            "Hires freshers through Generation Cognizant (GenC, GenC Pro and GenC Next). "
            "The process can vary by role and location."
        ),
        "rounds": [
            ("Communication Assessment",
             "Mostly an automated English test (reading, listening, speaking or writing). Reported in many campus drives."),
            ("Aptitude Assessment",
             "Quantitative, logical and verbal questions."),
            ("Technical Assessment",
             "Programming and database skills. GenC Next uses skill clusters, so check your drive's notice."),
            ("Technical & HR Interviews",
             "Projects, programming fundamentals, SQL and an HR discussion."),
        ],
        "official_url": "https://careers.cognizant.com/",
        "note": "Cognizant says the hiring process depends on the role. Follow the email you receive after registering.",
    },
    "amazon": {
        "about": (
            "Product company. Fresher SDE hiring starts with an online assessment, then interview rounds "
            "that mix DSA, object-oriented design and Amazon's Leadership Principles."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported: coding problems, a work simulation and a work-style survey. Recent reports also mention "
             "a debugging or AI-assisted coding task. Usually webcam-proctored."),
            ("Technical Interview 1",
             "Data structures and algorithms with thinking out loud. Reported topics: arrays, strings, trees, graphs and DP."),
            ("Technical Interview 2",
             "More coding plus object-oriented or low-level design. Some reports also mention system design."),
            ("Hiring Manager / Bar Raiser",
             "Behavioural questions based on the Leadership Principles."),
        ],
        "official_url": "https://www.amazon.jobs/",
        "note": "Interview loops usually have about 3 to 5 rounds of 45 to 60 minutes, depending on the role.",
    },
    "zoho": {
        "verified_on": "10 Dec 2026",
        "about": (
            "Chennai-based product company. Freshers are mostly hired as Member Technical Staff (MTS). "
            "Reports describe a coding-heavy process where the number of rounds changes between drives."
        ),
        "rounds": [
            ("Written Test: Aptitude and Programming",
             "Reported: aptitude (for example speed and distance, probability) plus C-style output and dry-run questions. "
             "This is the first filter."),
            ("Coding Rounds",
             "One or two rounds of coding problems, reported as medium to hard. Matrix-based and data structure "
             "problems are mentioned. Reports differ on how many coding rounds there are."),
            ("Application / Design Round",
             "Build a small application or solve a design problem, for example a multi-floor parking lot with "
             "object-oriented design. Reported in several experiences, but not in every drive."),
            ("Technical Interview",
             "Questions on your own code, data structures, SQL and logical puzzles. Some reports call this Technical HR."),
            ("General HR",
             "Final discussion about your projects, plans and goals."),
        ],
        "topics": [
            "Aptitude (speed-distance, probability, work-time)", "C Output & Dry-run Questions",
            "Arrays, Strings & Matrix Problems", "Data Structures & Algorithms",
            "OOP & Application Design", "SQL, Puzzles & Your Projects",
        ],
        "official_url": "https://www.zoho.com/careers/",
        "note": (
            "Reports mention anywhere from 4 to 6 rounds, and the process can differ for campus and off-campus. "
            "Follow the instructions you receive after you apply."
        ),
    },
    "capgemini": {
        "verified_on": "10 Dec 2026",
        "about": (
            "Hires freshers in India through its Exceller programme. Candidate reports describe an online "
            "assessment, a communication test, then technical and HR interviews. "
            "Capgemini does not publish one fixed pattern for every drive."
        ),
        "rounds": [
            ("Online Assessment",
             "Reported: pseudocode, technical fundamentals, English and a game-based aptitude section. "
             "Some drives add an essay or a coding section."),
            ("Communication Assessment",
             "A spoken and written English test, reported as a separate round in recent experiences."),
            ("Technical Interview",
             "Reported topics: Java, C or Python basics, OOPs, DBMS, OS, SDLC and basic problem solving or pseudocode."),
            ("HR Interview",
             "Behavioural questions, your strengths and why Capgemini. Use the STAR method for examples."),
        ],
        "topics": [
            "Pseudocode & Output Tracing", "Game-Based Aptitude (logic, patterns)",
            "English & Verbal", "Programming Basics (C / Java / Python)",
            "OOPs, DBMS, OS & SDLC", "HR & STAR Answers",
        ],
        "official_url": "https://www.capgemini.com/in-en/careers/join-capgemini/recruitment-process/",
        "note": (
            "Capgemini's own page says its India hiring runs only through official channels and never asks for fees. "
            "Rounds and order can change by campus or drive."
        ),
    },
}
