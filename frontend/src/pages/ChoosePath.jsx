import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";
import "./CareerPaths.css";
import "./ChoosePath.css";

function ChoosePath() {
  const [catalog, setCatalog] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [savingId, setSavingId] = useState("");
  const navigate = useNavigate();
  const userName = localStorage.getItem("userName") || "there";

  useEffect(() => {
    const loadCatalog = async () => {
      try {
        const res = await api.get("/careers/catalog");
        setCatalog(res.data.paths);
      } catch {
        setMessage("Could not load career paths. Please try again.");
      }
      setLoading(false);
    };
    loadCatalog();
  }, []);

  const choosePath = async (id) => {
    setSavingId(id);
    setMessage("");
    try {
      await api.put("/active-path", { path_id: id });
      navigate("/dashboard");
    } catch {
      setMessage("Could not save your choice. Please try again.");
      setSavingId("");
    }
  };

  return (
    <div className="chp-page">
      <div className="chp-header">
        <h1 className="chp-title">Welcome, {userName}! 👋</h1>
        <p className="chp-sub">
          Which career do you want to prepare for? Your subjects, companies and
          mock interviews will be set up for it. You can switch anytime.
        </p>
      </div>

      {message && <p className="cp-message chp-center">{message}</p>}
      {loading && <p className="cp-sub chp-center">Loading...</p>}

      <div className="cp-grid chp-grid">
        {catalog.map((p) => (
          <div key={p.id} className="cp-card">
            <div
              className="cp-icon"
              style={{ background: p.color + "33", borderColor: p.color }}
            >
              {p.icon}
            </div>
            <h3>{p.title}</h3>
            <p>{p.description}</p>
            <small>{p.total_modules} modules</small>
            <button
              className="btn btn-primary cp-btn"
              disabled={savingId !== ""}
              onClick={() => choosePath(p.id)}
            >
              {savingId === p.id ? "Saving..." : "Choose this path"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ChoosePath;
