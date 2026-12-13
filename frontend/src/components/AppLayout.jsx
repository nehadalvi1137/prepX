import { useState, useEffect } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import api from "../api";
import "./AppLayout.css";

const menu = [
  { icon: "🏠", label: "Dashboard", path: "/dashboard" },
    { icon: "🧭", label: "Career Paths", path: "/career-paths" },
    { icon: "💻", label: "DSA", path: "/dsa" },
    { icon: "🧮", label: "Aptitude", path: "/aptitude" },
    { icon: "📚", label: "Core Subjects", path: "/core" },
    { icon: "🏢", label: "Companies", path: "/companies" },
    { icon: "🎤", label: "Mock Interviews", path: "/mock" },
    { icon: "📅", label: "Study Planner", path: "/planner" },
    { icon: "📄", label: "Resume Builder", path: "/resume" },
    { icon: "💼", label: "Job Tracker", path: "/tracker" },
    { icon: "📊", label: "Analytics", path: "/analytics" },
    { icon: "🤖", label: "AI Mentor", path: "/mentor" },
    { icon: "👤", label: "Profile", path: "/profile" },
];

function AppLayout({ children }) {
  const navigate = useNavigate();
  const userName = localStorage.getItem("userName") || "Student";
  const [catalog, setCatalog] = useState([]);
  const [activePath, setActivePath] = useState("");
  const [query, setQuery] = useState("");

  // Load the career list and the user's current (active) career path.
  useEffect(() => {
    const loadPaths = async () => {
      try {
        const [cat, active] = await Promise.all([
          api.get("/careers/catalog"),
          api.get("/active-path"),
        ]);
        setCatalog(cat.data.paths);
        setActivePath(active.data.active_path || "");
      } catch {
        setCatalog([]);
      }
    };
    loadPaths();
  }, []);

  // Switch career path: save it, then reload so every page uses the new path.
  const handleSwitchPath = async (e) => {
    const newPath = e.target.value;
    if (!newPath || newPath === activePath) return;
    try {
      await api.put("/active-path", { path_id: newPath });
      window.location.reload();
    } catch {
      alert("Could not switch career path. Please try again.");
    }
  };

  // Quick jump: type part of a page name (for example "dsa") and press Enter.
  const handleSearch = (e) => {
    if (e.key !== "Enter") return;
    const q = query.trim().toLowerCase();
    if (!q) return;
    const match = menu.find((item) => item.label.toLowerCase().includes(q));
    if (match) {
      setQuery("");
      navigate(match.path);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("userName");
    navigate("/login");
  };

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="logo sidebar-logo">🚀 PREPX</div>

        <nav className="sidebar-menu">
          {menu.map((item) =>
            item.path ? (
              <NavLink
                key={item.label}
                to={item.path}
                className={({ isActive }) =>
                  isActive ? "sidebar-item active" : "sidebar-item"
                }
              >
                <span className="side-label">
                  <span className="side-icon">{item.icon}</span>
                  {item.label}
                </span>
              </NavLink>
            ) : (
              <span key={item.label} className="sidebar-item disabled">
                <span className="side-label">
                  <span className="side-icon">{item.icon}</span>
                  {item.label}
                </span>
                <small>Soon</small>
              </span>
            )
          )}
        </nav>

        <button className="btn sidebar-logout" onClick={handleLogout}>
          ⎋ Logout
        </button>
      </aside>

      <div className="app-main">
        <header className="topbar">
          <input
            className="topbar-search"
            type="text"
            placeholder="🔍  Jump to a page (e.g. DSA, Planner)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleSearch}
            aria-label="Jump to a page"
          />
          <div className="topbar-right">
            {catalog.length > 0 && (
              <select
                className="topbar-path"
                value={activePath}
                onChange={handleSwitchPath}
                title="Switch career path"
              >
                {!activePath && <option value="">Choose career...</option>}
                {catalog.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.icon} {p.title}
                  </option>
                ))}
              </select>
            )}
            <div className="topbar-user">
              <span className="avatar">{userName.charAt(0).toUpperCase()}</span>
              <span>Hi, {userName}</span>
            </div>
          </div>
        </header>

        <main className="app-content">{children}</main>
      </div>
    </div>
  );
}

export default AppLayout;