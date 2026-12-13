import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./CareerPaths.css";

function CareerPaths() {
  const [catalog, setCatalog] = useState([]);
  const [mine, setMine] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      const [cat, my] = await Promise.all([
        api.get("/careers/catalog"),
        api.get("/my-paths"),
      ]);
      setCatalog(cat.data.paths);
      setMine(my.data.paths.map((p) => p.id));
    } catch {
      setMessage("Could not load career paths. Please login again.");
    }
    setLoading(false);
  };

  useEffect(() => {
    let ignore = false;
    Promise.all([api.get("/careers/catalog"), api.get("/my-paths")])
      .then(([cat, my]) => {
        if (ignore) return;
        setCatalog(cat.data.paths);
        setMine(my.data.paths.map((p) => p.id));
      })
      .catch(() => {
        if (!ignore) setMessage("Could not load career paths. Please login again.");
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });
    return () => {
      ignore = true;
    };
  }, []);

  const addPath = async (id) => {
    try {
      await api.post("/my-paths", { path_id: id });
      setMessage("Path added to your list");
      loadData();
    } catch {
      setMessage("Could not add this path");
    }
  };

  const removePath = async (id) => {
    try {
      await api.delete("/my-paths/" + id);
      setMessage("Path removed from your list");
      loadData();
    } catch {
      setMessage("Could not remove this path");
    }
  };

  return (
    <AppLayout>
      <div className="cp-wrapper">
        <h1 className="cp-title">Career Paths</h1>
        <p className="cp-sub">
          Choose your career path(s) and start your journey. You can add more
          anytime.
        </p>

        {message && <p className="cp-message">{message}</p>}
        {loading && <p className="cp-sub">Loading...</p>}

        <div className="cp-grid">
          {catalog.map((p) => {
            const selected = mine.includes(p.id);
            return (
              <div
                key={p.id}
                className={selected ? "cp-card selected" : "cp-card"}
              >
                {selected && <span className="cp-check">✔</span>}
                <div
                  className="cp-icon"
                  style={{
                    background: p.color + "33",
                    borderColor: p.color,
                  }}
                >
                  {p.icon}
                </div>
                <h3>{p.title}</h3>
                <p>{p.description}</p>
                <small>{p.total_modules} modules</small>

                {selected ? (
                  <>
                    <Link
                      to={"/roadmap/" + p.id}
                      className="btn btn-primary cp-btn"
                    >
                      Open Roadmap →
                    </Link>
                    <button
                      className="btn cp-btn cp-btn-small"
                      onClick={() => removePath(p.id)}
                    >
                      Remove
                    </button>
                  </>
                ) : (
                  <button
                    className="btn btn-primary cp-btn"
                    onClick={() => addPath(p.id)}
                  >
                    + Add Path
                  </button>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </AppLayout>
  );
}

export default CareerPaths;