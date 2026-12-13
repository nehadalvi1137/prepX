# PrepX: Placement Preparation & Skill Development Platform

PrepX is a full-stack web application that helps students build job-ready skills and prepare for placements. It supports **UN Sustainable Development Goal 4 – Quality Education** (in particular target 4.4, relevant skills for employment) by putting structured practice, learning paths, interview preparation and AI guidance in one free place.

Built for the **Lenovo LEAP – AICTE Internship Program 2026** capstone.



## Problem

Many students prepare for placements with scattered resources: separate sites for DSA, aptitude, core subjects and interviews, with no single place to plan, practise and see progress. PrepX brings these together and adds guidance and progress tracking.

## Features

| Area | What it does |
|---|---|
| Accounts | Register, login (JWT), profile, change name and password |
| Career paths | 6 guided paths (Full Stack, Cyber Security, Data Science/AI, Data Analysis, Cloud & DevOps, Mobile App) with roadmaps and progress |
| DSA tracker | 40 problems across 8 topics, mark solved or for revision |
| Aptitude practice | 30 questions in 3 categories, instant answers and explanations |
| Core subjects | 25 subjects with topic checklists and 250 quiz questions, shown per career path |
| Company preparation | 22 company guides with rounds, topics and practice questions |
| Mock interviews | 15 interview types, 133 questions, self-rated sessions with key points |
| Study planner | Daily tasks, weekly view and suggestions based on your progress |
| Resume builder | Live preview, saved to your account, export with the browser's Save as PDF |
| Job tracker | Track applications and their status |
| Analytics & streaks | Progress charts and a daily study streak |
| AI Mentor | Chat with a Gemini-powered mentor for doubts and career guidance |

All counts come from the content stored in the backend source.

## Tech stack

- **Frontend:** React 19, Vite, React Router, Axios, Chart.js
- **Backend:** Python, Flask, Flask-JWT-Extended, Flask-CORS, bcrypt, PyMongo
- **Database:** MongoDB (MongoDB Atlas or a local MongoDB)
- **AI:** Google Gemini API (called from the backend, key never sent to the browser)

## Project structure

```
PrepX/
├── backend/            Flask API (one blueprint per feature, all under /api)
│   ├── app.py          App setup, CORS, JWT, blueprint registration
│   ├── auth.py, user_profile.py, careers.py, dsa.py, aptitude.py, core*.py,
│   │   companies*.py, mock*.py, planner.py, resume.py, jobtracker.py,
│   │   analytics.py, streak.py, mentor.py
│   ├── tests/          Automated API tests (no database needed)
│   ├── requirements.txt, requirements-dev.txt
│   └── .env.example
├── frontend/           React app (Vite)
│   ├── src/pages/      One file per screen
│   ├── src/components/ Layout, route protection, shared UI
│   ├── src/api.js      Axios client (adds the login token)
│   └── .env.example
└── docs/               Project documentation (PDF + screenshot checklist)
```

## Run it locally

**You need:** Python 3.10+, Node.js 20.19+ (or 22.12+), and a MongoDB database ([free Atlas cluster](https://www.mongodb.com/atlas) or local MongoDB).

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows:  venv\Scripts\activate        macOS/Linux:  source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env
```

Open `backend/.env` and fill in your own values:

- `MONGO_URI`: your MongoDB connection string
- `JWT_SECRET_KEY`: any long random text (32+ characters)
- `GEMINI_API_KEY`: a Gemini API key from Google AI Studio (only needed for the AI Mentor)

Start the API:

```bash
python app.py                 # runs on http://127.0.0.1:5000
```

Check it: open http://127.0.0.1:5000/api/health, you should see `{"status":"ok", ...}`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env          # only needed if your backend is not on 127.0.0.1:5000
npm run dev                   # runs on http://localhost:5173
```

Open http://localhost:5173, create an account and choose a career path.

## Tests and checks

```bash
# Backend: 12 API tests using an in-memory database (no MongoDB or API key needed)
cd backend
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v

# Frontend
cd frontend
npm run lint
npm run build
```

## Security notes

- Passwords are hashed with bcrypt; sign-in uses JWT with a 1-day expiry.
- Secrets live only in `backend/.env`, which is git-ignored. Never commit it.
- Login, register, password change and AI chat are rate limited.
- Every user's data is filtered by their account id on the server.
- The API only accepts browser requests from the origins in `CORS_ORIGINS`.

## Known limitations

- Mock interviews are self-rated; answers are not automatically evaluated.
- The rate limiter keeps counts in memory (fine for one server process; use Redis for several).
- The login token is kept in the browser's `localStorage`.
- Company information in the app is for preparation guidance; always check the company's official careers page.
- AI Mentor answers can be wrong; verify important facts.

## Future scope

See the project documentation in `docs/` for the full list. Highlights: AI-evaluated mock interviews, an admin/mentor dashboard, a larger question bank managed from the database, multi-language support and offline-friendly access.

## License

Add your preferred license here.
