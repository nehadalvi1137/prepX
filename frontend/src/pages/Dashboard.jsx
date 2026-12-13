import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Dashboard.css";

const AREA_STYLE = [
  { label: "DSA", title: "DSA", icon: "💻", color: "#10b981" },
  { label: "Aptitude", title: "Aptitude", icon: "🧮", color: "#f59e0b" },
  { label: "Core Subjects", title: "Core Subjects", icon: "📚", color: "#a855f7" },
  { label: "Company Prep", title: "Company Prep", icon: "🏢", color: "#3b82f6" },
];

function getGreeting() {
  const hour = new Date().getHours();
  if (hour < 12) return "Good Morning";
  if (hour < 17) return "Good Afternoon";
  return "Good Evening";
}

function streakMessage(s) {
  if (s.today_done) return "Today's streak is secured. Great work! 🎉";
  if (s.current > 0) return "Complete one task today to keep your streak alive.";
  return "Complete one task today to start your streak.";
}

function Dashboard() {
  const [user, setUser] = useState(null);
  const [paths, setPaths] = useState([]);
  const [activePathId, setActivePathId] = useState("");
  const [streak, setStreak] = useState({
    current: 0,
    longest: 0,
    today_done: false,
    week: [],
  });
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/me")
      .then((response) => {
        setUser(response.data);
      })
      .catch(() => {
        setError("Please login first");
      });

    api
      .get("/my-paths")
      .then((response) => {
        setPaths(response.data.paths);
      })
      .catch(() => {
        setPaths([]);
      });

    api
      .get("/active-path")
      .then((response) => {
        setActivePathId(response.data.active_path || "");
      })
      .catch(() => {});

    api
      .get("/streak")
      .then((response) => {
        setStreak(response.data);
      })
      .catch(() => {});

    api
      .get("/analytics")
      .then((response) => {
        setStats(response.data);
      })
      .catch(() => {});
  }, []);

  if (error) {
    return (
      <div className="dashboard-wrapper">
        <p>{error}</p>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="dashboard-wrapper">
        <p>Loading...</p>
      </div>
    );
  }

  const areas = stats ? stats.areas : [];
  const tasks = stats ? stats.tasks : [];

  const progressCards = AREA_STYLE.map((style) => {
    const found = areas.find((a) => a.label === style.label);
    return { ...style, value: found ? found.value : 0 };
  });

  const overall =
    areas.length === 0
      ? 0
      : Math.round(areas.reduce((sum, a) => sum + a.value, 0) / areas.length);

  // Show the career the student chose (active path); otherwise the first unfinished one.
  const nextPath =
    paths.find((p) => p.id === activePathId) ||
    paths.find((p) => p.progress < 100);

  return (
    <AppLayout>
      <div className="dashboard-wrapper">
        <div className="dash-top">
          <div>
            <h1 className="dash-greeting">
              {getGreeting()}, {user.name}! 👋
            </h1>
            <p className="dash-sub">Keep going! You're doing great.</p>
          </div>

          <div className="streak-badge">
            <span className="streak-fire">🔥</span>
            <div>
              <small>Current Streak</small>
              <strong>
                {streak.current} {streak.current === 1 ? "Day" : "Days"}
              </strong>
            </div>
          </div>
        </div>

        <div className="dash-row">
          <div className="dash-card">
            <p className="dash-label">Overall Progress</p>
            <h2 className="dash-big">{overall}%</h2>
            <div className="bar">
              <div className="bar-fill" style={{ width: overall + "%" }} />
            </div>
          </div>

          <div className="dash-card next-task">
            <p className="dash-label">Next Task</p>
            <div className="next-task-body">
              {nextPath ? (
                <>
                  <div>
                    <h3>
                      {nextPath.icon} {nextPath.title}
                    </h3>
                    <p className="dash-sub">
                      Continue your roadmap · {nextPath.modules_done}/
                      {nextPath.total_modules} modules done
                    </p>
                  </div>
                  <Link
                    to={"/roadmap/" + nextPath.id}
                    className="btn btn-primary"
                  >
                    Continue →
                  </Link>
                </>
              ) : (
                <>
                  <div>
                    <h3>🧭 Choose your first path</h3>
                    <p className="dash-sub">
                      Pick a career path to start your roadmap.
                    </p>
                  </div>
                  <Link to="/career-paths" className="btn btn-primary">
                    Choose →
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>

        <div className="dash-card streak-card">
          <div className="streak-stats">
            <div>
              <p className="dash-label">Current streak</p>
              <h3>🔥 {streak.current}</h3>
            </div>
            <div>
              <p className="dash-label">Longest streak</p>
              <h3>🏆 {streak.longest}</h3>
            </div>
          </div>

          <div className="streak-week">
            {streak.week.map((d) => (
              <div className="week-day" key={d.date}>
                <span className={d.active ? "week-dot on" : "week-dot"}>
                  {d.active ? "✔" : ""}
                </span>
                <small>{d.day}</small>
              </div>
            ))}
          </div>

          <p className="streak-msg">{streakMessage(streak)}</p>
        </div>

        <div className="progress-grid">
          {progressCards.map((card) => (
            <div className="dash-card" key={card.title}>
              <div className="progress-head">
                <span
                  className="mini-icon"
                  style={{
                    background: card.color + "33",
                    borderColor: card.color,
                  }}
                >
                  {card.icon}
                </span>
                <div>
                  <p className="dash-label">{card.title}</p>
                  <strong>{card.value}%</strong>
                </div>
              </div>
              <div className="bar small">
                <div
                  className="bar-fill"
                  style={{
                    width: card.value + "%",
                    background: card.color,
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        <div className="dash-bottom">
          <div className="dash-card">
            <h3 className="dash-title">My Career Paths</h3>
            <div className="path-grid">
              {paths.map((p, index) => (
                <Link
                  to={"/roadmap/" + p.id}
                  key={p.id}
                  className={index === 0 ? "path-card active" : "path-card"}
                >
                  <span
                    className="mini-icon"
                    style={{
                      background: p.color + "33",
                      borderColor: p.color,
                    }}
                  >
                    {p.icon}
                  </span>
                  <div className="path-info">
                    <strong>{p.title}</strong>
                    <p className="dash-sub">
                      {p.modules_done > 0 ? "In Progress" : "Planning"} ·{" "}
                      {p.modules_done}/{p.total_modules} modules
                    </p>
                    <div className="bar small">
                      <div
                        className="bar-fill"
                        style={{ width: p.progress + "%", background: p.color }}
                      />
                    </div>
                  </div>
                </Link>
              ))}

              <Link to="/career-paths" className="path-card add-more">
                <span className="mini-icon">＋</span>
                <strong>
                  {paths.length === 0 ? "Choose a Path" : "Add More"}
                </strong>
              </Link>
            </div>
          </div>

          <div className="dash-card">
            <h3 className="dash-title">Today's Tasks</h3>
            {tasks.length === 0 ? (
              <p className="dash-sub">You're all caught up! 🎉</p>
            ) : (
              <ol className="task-list">
                {tasks.map((t) => (
                  <li key={t.name}>
                    <Link to={t.link} className="task-link">
                      <span>{t.name}</span>
                      <small>{t.time}</small>
                    </Link>
                  </li>
                ))}
              </ol>
            )}
            <Link to="/analytics" className="view-all">
              View Analytics →
            </Link>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

export default Dashboard;