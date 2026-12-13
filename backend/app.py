import os
from datetime import timedelta
from flask import Flask
from werkzeug.exceptions import HTTPException
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from db import db
from auth import auth
from careers import careers
from streak import streak
from dsa import dsa
from aptitude import aptitude
from core import core
from companies import companies
from mock import mock
from analytics import analytics
from mentor import mentor
from user_profile import profile
from active_path import active_path
from planner import planner
from resume import resume
from jobtracker import jobtracker

app = Flask(__name__)

# Only these frontend addresses may call the API. Change in backend/.env (CORS_ORIGINS).
allowed_origins = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]
CORS(app, origins=allowed_origins)

jwt_secret = os.getenv("JWT_SECRET_KEY")
if not jwt_secret or len(jwt_secret) < 16:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing or too short in backend/.env (use 32+ characters)."
    )
app.config["JWT_SECRET_KEY"] = jwt_secret
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=1)
jwt = JWTManager(app)

app.register_blueprint(auth, url_prefix="/api")
app.register_blueprint(careers, url_prefix="/api")
app.register_blueprint(streak, url_prefix="/api")
app.register_blueprint(dsa, url_prefix="/api")
app.register_blueprint(aptitude, url_prefix="/api")
app.register_blueprint(core, url_prefix="/api")
app.register_blueprint(companies, url_prefix="/api")
app.register_blueprint(mock, url_prefix="/api")
app.register_blueprint(analytics, url_prefix="/api")
app.register_blueprint(mentor, url_prefix="/api")
app.register_blueprint(profile, url_prefix="/api")
app.register_blueprint(active_path, url_prefix="/api")
app.register_blueprint(planner, url_prefix="/api")
app.register_blueprint(resume, url_prefix="/api")
app.register_blueprint(jobtracker, url_prefix="/api")

@app.route("/api/health")
def health_check():
    return {"status": "ok", "message": "PREPX backend is running"}

DEBUG_MODE = os.getenv("FLASK_DEBUG", "0") == "1"

# Database test route exists ONLY in local debug mode (FLASK_DEBUG=1). In normal mode it returns 404.
if DEBUG_MODE:
    @app.route("/api/db-test")
    def db_test():
        try:
            db.command("ping")
            return {"status": "ok", "message": "MongoDB Atlas connected"}
        except Exception as e:
            print("DB test failed:", type(e).__name__)
            return {"status": "error", "message": "Database connection failed. See the backend terminal."}, 500


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    # Normal HTTP errors (404, 405, 429...) keep their usual response.
    if isinstance(e, HTTPException):
        return e
    # Never send raw error text to the browser; log only the error type on the server.
    print("Unhandled server error:", type(e).__name__)
    return {"message": "Something went wrong on the server. Please try again."}, 500

if __name__ == "__main__":
    # Debug mode is OFF unless you add FLASK_DEBUG=1 to backend/.env (local development only).
    app.run(debug=DEBUG_MODE, port=5000)