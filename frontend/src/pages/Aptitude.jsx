import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Aptitude.css";

function Aptitude() {
  const [overview, setOverview] = useState(null);
  const [selected, setSelected] = useState("quant");
  const [detail, setDetail] = useState(null);
  const [error, setError] = useState("");

  const loadOverview = async () => {
    try {
      const res = await api.get("/aptitude");
      setOverview(res.data);
    } catch {
      setError("Could not load Aptitude data. Please login again.");
    }
  };

  const loadDetail = async (catId) => {
    try {
      const res = await api.get("/aptitude/" + catId);
      setDetail(res.data);
    } catch {
      setError("Could not load this category.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/aptitude")
      .then((res) => {
        if (!ignore) setOverview(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load Aptitude data. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, []);

  useEffect(() => {
    let ignore = false;
    api
      .get("/aptitude/" + selected)
      .then((res) => {
        if (!ignore) setDetail(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load this category.");
      });
    return () => {
      ignore = true;
    };
  }, [selected]);

  const answer = async (questionId, choice) => {
    try {
      await api.post("/aptitude/" + selected + "/answer", {
        question_id: questionId,
        choice: choice,
      });
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not save your answer.");
    }
  };

  const resetCategory = async () => {
    try {
      await api.post("/aptitude/" + selected + "/reset");
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not reset this category.");
    }
  };

  if (error) {
    return (
      <AppLayout>
        <p className="apt-error">{error}</p>
      </AppLayout>
    );
  }

  if (!overview) {
    return (
      <AppLayout>
        <p className="apt-sub">Loading...</p>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="apt-wrapper">
        <h1 className="apt-title">Aptitude Practice</h1>
        <p className="apt-sub">
          Answer questions, learn from the explanations and improve your
          accuracy.
        </p>

        <div className="apt-top">
          <div className="apt-card apt-accuracy">
            <p className="apt-label">Overall Accuracy</p>
            <h2 className="apt-big">{overview.accuracy}%</h2>
            <div className="apt-bar">
              <div
                className="apt-bar-fill"
                style={{ width: overview.accuracy + "%" }}
              />
            </div>
            <p className="apt-sub">
              {overview.correct} correct out of {overview.attempted} attempted
            </p>
          </div>

          {overview.categories.map((c) => (
            <div
              key={c.id}
              className={
                c.id === selected ? "apt-card apt-cat active" : "apt-card apt-cat"
              }
              onClick={() => setSelected(c.id)}
            >
              <div className="apt-cat-head">
                <span
                  className="apt-icon"
                  style={{
                    background: c.color + "33",
                    borderColor: c.color,
                  }}
                >
                  {c.icon}
                </span>
                <strong>{c.title}</strong>
              </div>
              <p className="apt-sub">
                {c.attempted}/{c.total} attempted
              </p>
              <p className="apt-sub">Accuracy: {c.accuracy}%</p>
              <div className="apt-bar small">
                <div
                  className="apt-bar-fill"
                  style={{
                    width: (c.attempted * 100) / c.total + "%",
                    background: c.color,
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        {detail && (
          <div className="apt-card">
            <div className="apt-q-head">
              <h3>{detail.category.title}</h3>
              <button className="btn apt-reset" onClick={resetCategory}>
                ↻ Reset
              </button>
            </div>

            <div className="apt-questions">
              {detail.questions.map((q, index) => (
                <div className="apt-q" key={q.id}>
                  <p className="apt-q-text">
                    {index + 1}. {q.text}
                  </p>

                  <div className="apt-options">
                    {q.options.map((opt, i) => {
                      let cls = "apt-option";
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
                          <span className="apt-letter">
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
                        q.is_correct ? "apt-result ok" : "apt-result bad"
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
        )}
      </div>
    </AppLayout>
  );
}

export default Aptitude;