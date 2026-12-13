import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Companies.css";

function Companies() {
  const [overview, setOverview] = useState(null);
  const [selected, setSelected] = useState("");
  const [detail, setDetail] = useState(null);
  const [openQ, setOpenQ] = useState(null);
  const [error, setError] = useState("");

  const loadOverview = async () => {
    try {
      const res = await api.get("/companies");
      setOverview(res.data);
      // Select the first company of this career path if nothing valid is selected.
      const ids = res.data.companies.map((c) => c.id);
      setSelected((prev) => (ids.includes(prev) ? prev : ids[0] || ""));
    } catch {
      setError("Could not load companies. Please login again.");
    }
  };

  const loadDetail = async (cid) => {
    try {
      const res = await api.get("/companies/" + cid);
      setDetail(res.data);
    } catch {
      setError("Could not load this company.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/companies")
      .then((res) => {
        if (ignore) return;
        setOverview(res.data);
        // Select the first company of this career path if nothing valid is selected.
        const ids = res.data.companies.map((c) => c.id);
        setSelected((prev) => (ids.includes(prev) ? prev : ids[0] || ""));
      })
      .catch(() => {
        if (!ignore) setError("Could not load companies. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, []);

  useEffect(() => {
    if (!selected) return;
    let ignore = false;
    api
      .get("/companies/" + selected)
      .then((res) => {
        if (ignore) return;
        setOpenQ(null);
        setDetail(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load this company.");
      });
    return () => {
      ignore = true;
    };
  }, [selected]);

  const toggleTarget = async () => {
    try {
      await api.post("/companies/" + selected + "/target");
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not update target.");
    }
  };

  const togglePrepare = async (itemId) => {
    try {
      await api.post("/companies/" + selected + "/prepare", {
        item_id: itemId,
      });
      loadDetail(selected);
      loadOverview();
    } catch {
      setError("Could not update this item.");
    }
  };

  if (error) {
    return (
      <AppLayout>
        <p className="co-error">{error}</p>
      </AppLayout>
    );
  }

  if (!overview) {
    return (
      <AppLayout>
        <p className="co-sub">Loading...</p>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="co-wrapper">
        <h1 className="co-title">Company Prep</h1>
        <p className="co-sub">
          Choose your target companies, follow their rounds and prepare the
          important topics.
        </p>

        <div className="co-summary">
          <div className="co-card">
            <p className="co-label">Target Companies</p>
            <h2 className="co-big">{overview.targets}</h2>
          </div>
          <div className="co-card">
            <p className="co-label">Overall Company Prep</p>
            <h2 className="co-big">{overview.overall}%</h2>
            <div className="co-bar">
              <div
                className="co-bar-fill"
                style={{ width: overview.overall + "%" }}
              />
            </div>
          </div>
        </div>

        <div className="co-grid">
          {overview.companies.map((c) => (
            <div
              key={c.id}
              className={
                c.id === selected ? "co-card co-company active" : "co-card co-company"
              }
              onClick={() => setSelected(c.id)}
            >
              <div className="co-company-head">
                <span
                  className="co-icon"
                  style={{ background: c.color + "33", borderColor: c.color }}
                >
                  {c.icon}
                </span>
                <strong>{c.title}</strong>
                {c.target && <span className="co-badge">🎯 Target</span>}
              </div>
              <p className="co-sub">{c.rounds_count} rounds</p>
              <div className="co-bar small">
                <div
                  className="co-bar-fill"
                  style={{ width: c.progress + "%", background: c.color }}
                />
              </div>
              <p className="co-sub">
                {c.done}/{c.total} prepared
              </p>
            </div>
          ))}
        </div>

        {detail && (
          <div className="co-detail">
            <div className="co-card co-detail-head">
              <div>
                <h2>
                  {detail.company.icon} {detail.company.title}
                </h2>
                <p className="co-sub">{detail.company.about}</p>
                <p className="co-sub">
                  Prepared: {detail.done}/{detail.total} · {detail.progress}%
                </p>
                {detail.company.verified_on && (
                  <div className="co-note">
                    {detail.company.note && <p>📌 {detail.company.note}</p>}
                    {detail.company.path_note && (
                      <p>🛡️ {detail.company.path_note}</p>
                    )}
                    <p>
                      {detail.company.source_note} Checked on{" "}
                      {detail.company.verified_on}.{" "}
                      {detail.company.official_url && (
                        <a
                          href={detail.company.official_url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Official careers page ↗
                        </a>
                      )}
                    </p>
                  </div>
                )}
              </div>
              <button
                className={detail.target ? "btn" : "btn btn-primary"}
                onClick={toggleTarget}
              >
                {detail.target ? "✔ Target (remove)" : "🎯 Set as Target"}
              </button>
            </div>

            <div className="co-two">
              <div className="co-card">
                <h3 className="co-h3">Interview Rounds</h3>
                <div className="co-list">
                  {detail.rounds.map((r, index) => (
                    <div
                      key={r.id}
                      className={r.done ? "co-item done" : "co-item"}
                      onClick={() => togglePrepare(r.id)}
                    >
                      <span className={r.done ? "co-box checked" : "co-box"}>
                        {r.done ? "✔" : ""}
                      </span>
                      <div>
                        <strong>
                          Round {index + 1}: {r.title}
                        </strong>
                        <p className="co-sub">{r.detail}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="co-card">
                <h3 className="co-h3">Important Topics</h3>
                <div className="co-list">
                  {detail.topics.map((t) => (
                    <div
                      key={t.id}
                      className={t.done ? "co-item done" : "co-item"}
                      onClick={() => togglePrepare(t.id)}
                    >
                      <span className={t.done ? "co-box checked" : "co-box"}>
                        {t.done ? "✔" : ""}
                      </span>
                      <strong>{t.title}</strong>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="co-card">
              <h3 className="co-h3">Common Interview Questions</h3>
              <div className="co-list">
                {detail.questions.map((q, index) => (
                  <div
                    key={index}
                    className="co-q"
                    onClick={() => setOpenQ(openQ === index ? null : index)}
                  >
                    <strong>
                      {index + 1}. {q.question}
                    </strong>
                    {openQ === index && (
                      <p className="co-tip">💡 {q.tip}</p>
                    )}
                    {openQ !== index && (
                      <p className="co-sub">Click to see the answer tip</p>
                    )}
                  </div>
                ))}
              </div>
              <p className="co-note">
                Note: hiring patterns change every year. Always check the
                company's official careers page for the latest process.
              </p>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}

export default Companies;