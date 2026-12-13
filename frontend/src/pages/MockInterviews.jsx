import { useState, useEffect } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./MockInterviews.css";

const RATINGS = [
  { value: 1, label: "😕 Needs work" },
  { value: 2, label: "🙂 Okay" },
  { value: 3, label: "💪 Strong" },
];

function MockInterviews() {
  const { sessionId } = useParams();
  const navigate = useNavigate();

  const [overview, setOverview] = useState(null);
  const [data, setData] = useState(null);
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState(null);
  const [error, setError] = useState("");

  const loadSession = async () => {
    try {
      const res = await api.get("/mock/session/" + sessionId);
      setData(res.data);
    } catch {
      setError("Could not load this interview session.");
    }
  };

  // When the user moves to another session (or back to the overview), start from a clean screen.
  const [shownSessionId, setShownSessionId] = useState(sessionId);
  if (shownSessionId !== sessionId) {
    setShownSessionId(sessionId);
    setFeedback(null);
    setAnswer("");
    setData(null);
  }

  useEffect(() => {
    let ignore = false;
    if (sessionId) {
      api
        .get("/mock/session/" + sessionId)
        .then((res) => {
          if (!ignore) setData(res.data);
        })
        .catch(() => {
          if (!ignore) setError("Could not load this interview session.");
        });
    } else {
      api
        .get("/mock")
        .then((res) => {
          if (!ignore) setOverview(res.data);
        })
        .catch(() => {
          if (!ignore) setError("Could not load mock interviews. Please login again.");
        });
    }
    return () => {
      ignore = true;
    };
  }, [sessionId]);

  const startInterview = async (type) => {
    try {
      const res = await api.post("/mock/start", { type: type });
      navigate("/mock/" + res.data.session_id);
    } catch {
      setError("Could not start the interview.");
    }
  };

  const submitAnswer = async (rating) => {
    if (answer.trim().length < 3) {
      setError("Please write your answer first.");
      return;
    }
    setError("");
    try {
      const res = await api.post("/mock/session/" + sessionId + "/answer", {
        answer: answer,
        rating: rating,
      });
      setFeedback(res.data);
    } catch {
      setError("Could not save your answer.");
    }
  };

  const goNext = () => {
    setFeedback(null);
    setAnswer("");
    loadSession();
  };

  if (error && !data && !overview) {
    return (
      <AppLayout>
        <p className="mk-error">{error}</p>
      </AppLayout>
    );
  }

  // ---------- Overview screen ----------
  if (!sessionId) {
    if (!overview) {
      return (
        <AppLayout>
          <p className="mk-sub">Loading...</p>
        </AppLayout>
      );
    }

    return (
      <AppLayout>
        <div className="mk-wrapper">
          <h1 className="mk-title">Mock Interviews</h1>
          <p className="mk-sub">
            Practice 5 questions, write your answers, compare with key points
            and rate yourself honestly.
          </p>

          <div className="mk-summary">
            <div className="mk-card">
              <p className="mk-label">Interviews Completed</p>
              <h2 className="mk-big">{overview.completed}</h2>
            </div>
            <div className="mk-card">
              <p className="mk-label">Average Score</p>
              <h2 className="mk-big">{overview.average}%</h2>
            </div>
          </div>

          {error && <p className="mk-error">{error}</p>}

          <div className="mk-types">
            {overview.types.map((t) => (
              <div className="mk-card mk-type" key={t.id}>
                <span
                  className="mk-icon"
                  style={{ background: t.color + "33", borderColor: t.color }}
                >
                  {t.icon}
                </span>
                <h3>{t.title}</h3>
                <p className="mk-sub">{t.description}</p>
                <button
                  className="btn btn-primary"
                  onClick={() => startInterview(t.id)}
                >
                  Start Interview →
                </button>
              </div>
            ))}
          </div>

          <div className="mk-card">
            <h3 className="mk-h3">Recent Interviews</h3>
            {overview.history.length === 0 && (
              <p className="mk-sub">No interviews yet. Start your first one!</p>
            )}
            <div className="mk-history">
              {overview.history.map((h) => (
                <Link to={"/mock/" + h.id} className="mk-history-item" key={h.id}>
                  <span>
                    {h.icon} {h.title}
                  </span>
                  <span className="mk-sub">{h.date}</span>
                  <span className="mk-sub">
                    {h.status === "completed"
                      ? "Score " + h.score + "%"
                      : "In progress " + h.answered + "/" + h.total}
                  </span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </AppLayout>
    );
  }

  // ---------- Session screen ----------
  if (!data) {
    return (
      <AppLayout>
        <p className="mk-sub">Loading...</p>
      </AppLayout>
    );
  }

  const { session, current, review } = data;
  const percent = Math.round((session.answered * 100) / session.total);

  // Result screen
  if (session.status === "completed" && !feedback) {
    return (
      <AppLayout>
        <div className="mk-wrapper">
          <Link to="/mock" className="mk-back">
            ← Back to Mock Interviews
          </Link>
          <h1 className="mk-title">
            {session.icon} {session.title} — Result
          </h1>

          <div className="mk-card mk-score-card">
            <p className="mk-label">Your Self-Rated Score</p>
            <h2 className="mk-big">{session.score}%</h2>
            <p className="mk-sub">
              {session.score >= 75
                ? "Great job! Keep practicing to stay sharp."
                : session.score >= 50
                ? "Good start. Review the key points and try again."
                : "Keep going. Revise the key points and retry."}
            </p>
          </div>

          <div className="mk-card">
            <h3 className="mk-h3">Review</h3>
            <div className="mk-review">
              {review.map((r, index) => (
                <div className="mk-review-item" key={index}>
                  <strong>
                    {index + 1}. {r.question}
                  </strong>
                  <p className="mk-your">Your answer: {r.answer}</p>
                  <p className="mk-sub">
                    Self rating: {RATINGS.find((x) => x.value === r.rating).label}
                  </p>
                  <ul className="mk-points">
                    {r.key_points.map((p, i) => (
                      <li key={i}>{p}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>

          <Link to="/mock" className="btn btn-primary mk-again">
            Start Another Interview
          </Link>
        </div>
      </AppLayout>
    );
  }

  // Question screen
  const questionIndex = feedback ? session.answered : current.index;
  const questionText = feedback
    ? review.length > 0 && review[session.answered - 1]
      ? review[session.answered - 1].question
      : current
      ? current.question
      : ""
    : current.question;

  return (
    <AppLayout>
      <div className="mk-wrapper">
        <Link to="/mock" className="mk-back">
          ← Back to Mock Interviews
        </Link>
        <h1 className="mk-title">
          {session.icon} {session.title}
        </h1>

        <div className="mk-bar">
          <div className="mk-bar-fill" style={{ width: percent + "%" }} />
        </div>
        <p className="mk-sub">
          {session.answered}/{session.total} answered
        </p>

        <div className="mk-card">
          <p className="mk-label">
            Question {Math.min(questionIndex + 1, session.total)} of{" "}
            {session.total}
          </p>
          <h2 className="mk-question">{questionText}</h2>

          <textarea
            className="mk-textarea"
            rows={6}
            placeholder="Type your answer here, as if you are speaking to the interviewer..."
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            disabled={!!feedback}
          />

          {error && <p className="mk-error">{error}</p>}

          {!feedback && (
            <div>
              <p className="mk-sub">
                Rate how confident you feel about your answer:
              </p>
              <div className="mk-rate">
                {RATINGS.map((r) => (
                  <button
                    key={r.value}
                    className="btn mk-rate-btn"
                    onClick={() => submitAnswer(r.value)}
                  >
                    {r.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {feedback && (
            <div className="mk-feedback">
              <h3 className="mk-h3">💡 Key points to cover</h3>
              <ul className="mk-points">
                {feedback.key_points.map((p, i) => (
                  <li key={i}>{p}</li>
                ))}
              </ul>
              <button className="btn btn-primary" onClick={goNext}>
                {feedback.finished ? "See Result →" : "Next Question →"}
              </button>
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}

export default MockInterviews;