import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./CoreSubjects.css";

function CoreSubjects() {
  const [overview, setOverview] = useState(null);
  const [selected, setSelected] = useState("dbms");
  const [detail, setDetail] = useState(null);
  const [error, setError] = useState("");

  const loadOverview = async () => {
    try {
      const res = await api.get("/core");
      setOverview(res.data);
    } catch {
      setError("Could not load Core Subjects. Please login again.");
    }
  };

  const loadDetail = async (sid) => {
    try {
      const res = await api.get("/core/" + sid);
      setDetail(res.data);
    } catch {
      setError("Could not load this subject.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/core")
      .then((res) => {
        if (!ignore) setOverview(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load Core Subjects. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, []);

  useEffect(() => {
    let ignore = false;
    api
      .get("/core/" + selected)
      .then((res) => {
        if (!ignore) setDetail(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load this subject.");
      });
    return () => {
      ignore = true;
    };
  }, [selected]);

  const toggleTopic = async (topicId) => {
    try {
      await api.post("/core/" + selected + "/topic", { topic_id: topicId });
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not update this topic.");
    }
  };

  const answer = async (questionId, choice) => {
    try {
      await api.post("/core/" + selected + "/answer", {
        question_id: questionId,
        choice: choice,
      });
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not save your answer.");
    }
  };

  const resetQuiz = async () => {
    try {
      await api.post("/core/" + selected + "/reset");
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not reset the quiz.");
    }
  };

  if (error) {
    return (
      <AppLayout>
        <p className="core-error">{error}</p>
      </AppLayout>
    );
  }

  if (!overview) {
    return (
      <AppLayout>
        <p className="core-sub">Loading...</p>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="core-wrapper">
        <h1 className="core-title">Core Subjects</h1>
        <p className="core-sub">
          Tick the topics you finish and test yourself with a quick quiz.
          Overall topics completed: {overview.percent}%
        </p>

        <div className="core-top">
          {overview.subjects.map((s) => (
            <div
              key={s.id}
              className={
                s.id === selected ? "core-card core-sub-card active" : "core-card core-sub-card"
              }
              onClick={() => setSelected(s.id)}
            >
              <div className="core-card-head">
                <span
                  className="core-icon"
                  style={{ background: s.color + "33", borderColor: s.color }}
                >
                  {s.icon}
                </span>
                <strong>{s.title}</strong>
              </div>
              <p className="core-sub">
                Topics: {s.topics_done}/{s.topics_total}
              </p>
              <p className="core-sub">
                Quiz: {s.attempted}/{s.quiz_total} · Accuracy {s.accuracy}%
              </p>
              <div className="core-bar">
                <div
                  className="core-bar-fill"
                  style={{ width: s.progress + "%", background: s.color }}
                />
              </div>
            </div>
          ))}
        </div>

        {detail && (
          <div className="core-bottom">
            <div className="core-card">
              <h3 className="core-h3">
                {detail.subject.icon} {detail.subject.title} Topics
              </h3>
              <div className="core-topics">
                {detail.topics.map((t, index) => (
                  <div
                    key={t.id}
                    className={t.done ? "core-topic done" : "core-topic"}
                    onClick={() => toggleTopic(t.id)}
                  >
                    <span className={t.done ? "core-box checked" : "core-box"}>
                      {t.done ? "✔" : ""}
                    </span>
                    <span className="core-topic-title">
                      {index + 1}. {t.title}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="core-card">
              <div className="core-q-head">
                <h3 className="core-h3">Quick Quiz</h3>
                <button className="btn core-reset" onClick={resetQuiz}>
                  ↻ Reset
                </button>
              </div>

              <div className="core-questions">
                {detail.questions.map((q, index) => (
                  <div key={q.id}>
                    <p className="core-q-text">
                      {index + 1}. {q.text}
                    </p>

                    <div className="core-options">
                      {q.options.map((opt, i) => {
                        let cls = "core-option";
                        if (q.answered) {
                          if (i === q.correct_index) cls += " right";
                          else if (i === q.choice) cls += " wrong";
                        }
                        return (
                          <button
                            key={i}
                            className={cls}
                            disabled={q.answered}
                            onClick={() => answer(q.id, i)}
                          >
                            <span className="core-letter">
                              {String.fromCharCode(65 + i)}
                            </span>
                            {opt}
                          </button>
                        );
                      })}
                    </div>

                    {q.answered && (
                      <p
                        className={
                          q.is_correct ? "core-result ok" : "core-result bad"
                        }
                      >
                        {q.is_correct ? "✔ Correct! " : "✘ Wrong. "}
                        {q.explanation}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}

export default CoreSubjects;