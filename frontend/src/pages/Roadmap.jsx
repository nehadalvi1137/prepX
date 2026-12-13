import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Roadmap.css";

function Roadmap() {
  const { pathId } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  const loadRoadmap = async () => {
    try {
      const res = await api.get("/roadmap/" + pathId);
      setData(res.data);
    } catch {
      setError("Could not load this roadmap. Add the path first.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/roadmap/" + pathId)
      .then((res) => {
        if (!ignore) setData(res.data);
      })
      .catch(() => {
        if (!ignore) setError("Could not load this roadmap. Add the path first.");
      });
    return () => {
      ignore = true;
    };
  }, [pathId]);

  const toggle = async (moduleId) => {
    try {
      await api.post("/roadmap/" + pathId + "/toggle", {
        module_id: moduleId,
      });
      loadRoadmap();
    } catch {
      setError("Could not update this module");
    }
  };

  if (error) {
    return (
      <AppLayout>
        <p className="rm-error">{error}</p>
        <Link to="/career-paths" className="rm-back">
          ← Back to Career Paths
        </Link>
      </AppLayout>
    );
  }

  if (!data) {
    return (
      <AppLayout>
        <p className="rm-sub">Loading...</p>
      </AppLayout>
    );
  }

  const { path, modules, modules_done, progress } = data;

  return (
    <AppLayout>
      <div className="rm-wrapper">
        <Link to="/career-paths" className="rm-back">
          ← Back to Career Paths
        </Link>

        <div className="rm-header">
          <div
            className="rm-icon"
            style={{ background: path.color + "33", borderColor: path.color }}
          >
            {path.icon}
          </div>
          <div className="rm-head-text">
            <h1>{path.title} Roadmap</h1>
            <p className="rm-sub">{path.description}</p>
            <div className="rm-bar">
              <div
                className="rm-bar-fill"
                style={{ width: progress + "%", background: path.color }}
              />
            </div>
            <p className="rm-sub">
              {modules_done}/{modules.length} modules completed · {progress}%
            </p>
          </div>
        </div>

        <div className="rm-list">
          {modules.map((m, index) => (
            <div
              key={m.id}
              className={m.done ? "rm-item done" : "rm-item"}
              onClick={() => toggle(m.id)}
            >
              <span className="rm-num">{index + 1}</span>
              <span className="rm-title">{m.title}</span>
              <span className="rm-check">{m.done ? "✔" : ""}</span>
            </div>
          ))}
        </div>
      </div>
    </AppLayout>
  );
}

export default Roadmap;