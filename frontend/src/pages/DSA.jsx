import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./DSA.css";

function DSA() {
  const [overview, setOverview] = useState(null);
  const [selected, setSelected] = useState("arrays");
  const [detail, setDetail] = useState(null);
  const [error, setError] = useState("");

  const loadOverview = async () => {
    try {
      const res = await api.get("/dsa");
      setOverview(res.data);
    } catch {
      setError("Could not load DSA data. Please login again.");
    }
  };

  const loadDetail = async (topicId) => {
    try {
      const res = await api.get("/dsa/" + topicId);
      setDetail(res.data);
    } catch {
      setError("Could not load this topic.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/dsa")
      .then((res) => {
        if (!ignore) setOverview(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load DSA data. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, []);

  useEffect(() => {
    let ignore = false;
    api
      .get("/dsa/" + selected)
      .then((res) => {
        if (!ignore) setDetail(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load this topic.");
      });
    return () => {
      ignore = true;
    };
  }, [selected]);

  const toggle = async (questionId, field) => {
    try {
      await api.post("/dsa/" + selected + "/toggle", {
        question_id: questionId,
        field: field,
      });
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not update this question.");
    }
  };

  const startPracticing = () => {
    if (!overview) return;
    const next = overview.topics.find((t) => t.solved < t.total);
    if (next) setSelected(next.id);
  };

  if (error) {
    return (
      <AppLayout>
        <p className="dsa-error">{error}</p>
      </AppLayout>
    );
  }

  if (!overview) {
    return (
      <AppLayout>
        <p className="dsa-sub">Loading...</p>
      </AppLayout>
    );
  }

  const levels = overview.levels;

  return (
    <AppLayout>
      <div className="dsa-wrapper">
        <h1 className="dsa-title">DSA Preparation</h1>
        <p className="dsa-sub">
          Pick a topic, solve questions and mark the ones you want to revise.
        </p>

        <div className="dsa-top">
          <div className="dsa-card">
            <h3 className="dsa-card-title">Topics</h3>
            <div className="dsa-topics">
              {overview.topics.map((t) => (
                <div
                  key={t.id}
                  className={
                    t.id === selected ? "dsa-topic active" : "dsa-topic"
                  }
                  onClick={() => setSelected(t.id)}
                >
                  <span className="dsa-topic-icon">{t.icon}</span>
                  <span className="dsa-topic-name">{t.title}</span>
                  <div className="dsa-mini-bar">
                    <div
                      className="dsa-mini-fill"
                      style={{ width: (t.solved * 100) / t.total + "%" }}
                    />
                  </div>
                  <span className="dsa-topic-count">
                    {t.solved}/{t.total}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="dsa-card dsa-progress">
            <h3 className="dsa-card-title">Topic Progress</h3>
            <div
              className="dsa-donut"
              style={{
                background: `conic-gradient(#7c3aed ${overview.percent * 3.6}deg, rgba(255,255,255,0.08) 0deg)`,
              }}
            >
              <div className="dsa-donut-inner">{overview.percent}%</div>
            </div>

            <div className="dsa-counts">
              <div>
                <small>Solved</small>
                <strong className="green">{overview.solved}</strong>
              </div>
              <div>
                <small>Unsolved</small>
                <strong className="orange">{overview.unsolved}</strong>
              </div>
              <div>
                <small>Revision</small>
                <strong className="purple">{overview.revision_count}</strong>
              </div>
            </div>

            <div className="dsa-levels">
              <span className="lvl easy">
                Easy {levels.Easy.solved}/{levels.Easy.total}
              </span>
              <span className="lvl medium">
                Medium {levels.Medium.solved}/{levels.Medium.total}
              </span>
              <span className="lvl hard">
                Hard {levels.Hard.solved}/{levels.Hard.total}
              </span>
            </div>

            <button className="btn btn-primary" onClick={startPracticing}>
              Start Practicing
            </button>
          </div>
        </div>

        {detail && (
          <div className="dsa-card">
            <h3 className="dsa-card-title">
              {detail.topic.icon} {detail.topic.title} · {detail.solved}/
              {detail.total} solved
            </h3>

            <div className="dsa-questions">
              {detail.questions.map((q) => (
                <div
                  key={q.id}
                  className={q.solved ? "dsa-q done" : "dsa-q"}
                >
                  <span
                    className={q.solved ? "dsa-box checked" : "dsa-box"}
                    onClick={() => toggle(q.id, "solved")}
                    title="Mark as solved"
                  >
                    {q.solved ? "✔" : ""}
                  </span>

                  <span className="dsa-q-title">{q.title}</span>

                  <span className={"lvl " + q.difficulty.toLowerCase()}>
                    {q.difficulty}
                  </span>

                  <button
                    className={
                      q.revision ? "dsa-rev on" : "dsa-rev"
                    }
                    onClick={() => toggle(q.id, "revision")}
                    title="Mark for revision"
                  >
                    {q.revision ? "★ Revision" : "☆ Revision"}
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}

export default DSA;