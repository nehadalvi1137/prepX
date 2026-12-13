import { useState, useEffect, useRef } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Planner.css";

const CATEGORIES = ["DSA", "Aptitude", "Core Subjects", "Interview"];
const CATEGORY_CLASS = {
  DSA: "dsa",
  Aptitude: "apt",
  "Core Subjects": "core",
  Interview: "int",
};

// ---------- small date helpers (dates are plain "YYYY-MM-DD" strings) ----------
const pad = (n) => String(n).padStart(2, "0");
const toISO = (d) => d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
const fromISO = (s) => {
  const [y, m, d] = s.split("-").map(Number);
  return new Date(y, m - 1, d);
};
const addDays = (s, n) => {
  const d = fromISO(s);
  d.setDate(d.getDate() + n);
  return toISO(d);
};
const mondayOf = (s) => {
  const d = fromISO(s);
  d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
  return toISO(d);
};
const dayName = (s) => fromISO(s).toLocaleDateString("en-IN", { weekday: "short" });
const dayLabel = (s) =>
  fromISO(s).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "short" });
const rangeLabel = (a, b) =>
  fromISO(a).toLocaleDateString("en-IN", { day: "numeric", month: "short" }) +
  " - " +
  fromISO(b).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });

const emptyForm = (date) => ({ title: "", category: "DSA", date, minutes: "" });

function Planner() {
  const [view, setView] = useState("day");
  const [selected, setSelected] = useState(toISO(new Date()));
  const [today, setToday] = useState(toISO(new Date()));
  const [tasks, setTasks] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [form, setForm] = useState(emptyForm(toISO(new Date())));
  const [editingId, setEditingId] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const formRef = useRef(null);

  const weekStart = mondayOf(selected);
  const weekEnd = addDays(weekStart, 6);
  const weekDays = [0, 1, 2, 3, 4, 5, 6].map((i) => addDays(weekStart, i));

  const showError = (err, fallback) => {
    setError(err?.response?.data?.message || fallback);
  };

  const loadTasks = async () => {
    try {
      const res = await api.get("/planner/tasks", {
        params: { start: weekStart, end: weekEnd },
      });
      setTasks(res.data.tasks);
      setToday(res.data.today);
    } catch (err) {
      showError(err, "Could not load your plan. Please login again.");
    }
  };

  const loadSuggestions = async () => {
    try {
      const res = await api.get("/planner/suggestions");
      setSuggestions(res.data.suggestions);
    } catch {
      setSuggestions([]);
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/planner/tasks", { params: { start: weekStart, end: weekEnd } })
      .then((res) => {
        if (ignore) return;
        setTasks(res.data.tasks);
        setToday(res.data.today);
      })
      .catch((err) => {
        if (!ignore)
          setError(err?.response?.data?.message || "Could not load your plan. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, [weekStart, weekEnd]);

  useEffect(() => {
    let ignore = false;
    api
      .get("/planner/suggestions")
      .then((res) => {
        if (!ignore) setSuggestions(res.data.suggestions);
      })
      .catch(() => {
        if (!ignore) setSuggestions([]);
      });
    return () => {
      ignore = true;
    };
  }, []);

  const tasksOn = (day) => tasks.filter((t) => t.date === day);
  const stats = (list) => {
    const done = list.filter((t) => t.status === "completed").length;
    return { total: list.length, done, percent: list.length ? Math.round((done * 100) / list.length) : 0 };
  };

  const dayTasks = tasksOn(selected);
  const dayStats = stats(dayTasks);
  const weekStats = stats(tasks);

  const goToDate = (day) => {
    setSelected(day);
    if (!editingId) setForm((f) => ({ ...f, date: day }));
  };

  const resetForm = (day) => {
    setEditingId("");
    setForm(emptyForm(day));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const title = form.title.trim();
    if (!title) {
      setError("Please write the task.");
      return;
    }
    const body = {
      title,
      category: form.category,
      date: form.date,
      minutes: form.minutes === "" ? null : Number(form.minutes),
    };
    setSaving(true);
    try {
      if (editingId) {
        await api.put("/planner/tasks/" + editingId, body);
      } else {
        await api.post("/planner/tasks", body);
      }
      setSelected(form.date);
      resetForm(form.date);
      await loadTasks();
      loadSuggestions();
    } catch (err) {
      showError(err, "Could not save the task.");
    } finally {
      setSaving(false);
    }
  };

  const toggleDone = async (task) => {
    try {
      await api.put("/planner/tasks/" + task.id, {
        status: task.status === "completed" ? "pending" : "completed",
      });
      loadTasks();
    } catch (err) {
      showError(err, "Could not update the task.");
    }
  };

  const startEdit = (task) => {
    setEditingId(task.id);
    setForm({
      title: task.title,
      category: task.category,
      date: task.date,
      minutes: task.minutes ? String(task.minutes) : "",
    });
    setError("");
    if (formRef.current) formRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  const removeTask = async (task) => {
    if (!window.confirm('Delete "' + task.title + '"?')) return;
    try {
      await api.delete("/planner/tasks/" + task.id);
      if (editingId === task.id) resetForm(selected);
      loadTasks();
      loadSuggestions();
    } catch (err) {
      showError(err, "Could not delete the task.");
    }
  };

  const addSuggestion = async (s) => {
    setError("");
    try {
      await api.post("/planner/tasks", {
        title: s.title,
        category: s.category,
        date: selected,
        minutes: s.minutes,
      });
      await loadTasks();
      loadSuggestions();
    } catch (err) {
      showError(err, "Could not add the suggestion.");
    }
  };

  const renderTask = (task, compact) => (
    <li key={task.id} className={"pl-task" + (task.status === "completed" ? " done" : "")}>
      <input
        type="checkbox"
        className="pl-check"
        checked={task.status === "completed"}
        onChange={() => toggleDone(task)}
        aria-label={"Mark " + task.title + " as done"}
      />
      <div className="pl-task-body">
        <span className="pl-task-title">{task.title}</span>
        <span className="pl-task-meta">
          <span className={"pl-badge " + CATEGORY_CLASS[task.category]}>{task.category}</span>
          {task.minutes ? <span className="pl-min">{task.minutes} min</span> : null}
        </span>
      </div>
      {!compact && (
        <div className="pl-task-actions">
          <button type="button" className="pl-icon-btn" onClick={() => startEdit(task)}>
            Edit
          </button>
          <button type="button" className="pl-icon-btn danger" onClick={() => removeTask(task)}>
            Delete
          </button>
        </div>
      )}
    </li>
  );

  return (
    <AppLayout>
      <div className="pl-wrapper">
        <div className="pl-head">
          <div>
            <h1 className="pl-title">Study Planner</h1>
            <p className="pl-sub">Plan your day and week, tick tasks when done.</p>
          </div>
          <div className="pl-toggle">
            <button
              type="button"
              className={view === "day" ? "active" : ""}
              onClick={() => setView("day")}
            >
              Daily
            </button>
            <button
              type="button"
              className={view === "week" ? "active" : ""}
              onClick={() => setView("week")}
            >
              Weekly
            </button>
          </div>
        </div>

        {error && <p className="pl-error">{error}</p>}

        <div className="pl-card">
          <div className="pl-weeknav">
            <button type="button" className="pl-nav-btn" onClick={() => goToDate(addDays(selected, -7))}>
              &lt; Prev week
            </button>
            <strong className="pl-range">{rangeLabel(weekStart, weekEnd)}</strong>
            <button type="button" className="pl-nav-btn" onClick={() => goToDate(today)}>
              Today
            </button>
            <button type="button" className="pl-nav-btn" onClick={() => goToDate(addDays(selected, 7))}>
              Next week &gt;
            </button>
          </div>

          <div className="pl-progress-row">
            <span className="pl-label">
              {view === "day" ? "Today's progress" : "This week's progress"}
            </span>
            <span className="pl-label">
              {(view === "day" ? dayStats : weekStats).done} /{" "}
              {(view === "day" ? dayStats : weekStats).total} done
            </span>
          </div>
          <div className="pl-bar">
            <div
              className="pl-bar-fill"
              style={{ width: (view === "day" ? dayStats : weekStats).percent + "%" }}
            />
          </div>
        </div>

        <div className="pl-card" ref={formRef}>
          <h2 className="pl-h2">{editingId ? "Edit task" : "Add a task"}</h2>
          <form className="pl-form" onSubmit={handleSubmit}>
            <input
              className="pl-input pl-input-title"
              type="text"
              maxLength={120}
              placeholder="e.g. Solve 3 array problems"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
            />
            <select
              className="pl-input"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <input
              className="pl-input"
              type="date"
              value={form.date}
              onChange={(e) => setForm({ ...form, date: e.target.value })}
            />
            <input
              className="pl-input pl-input-min"
              type="number"
              min="5"
              max="600"
              placeholder="Minutes"
              value={form.minutes}
              onChange={(e) => setForm({ ...form, minutes: e.target.value })}
            />
            <button type="submit" className="pl-primary" disabled={saving}>
              {editingId ? "Save changes" : "Add task"}
            </button>
            {editingId && (
              <button type="button" className="pl-secondary" onClick={() => resetForm(selected)}>
                Cancel
              </button>
            )}
          </form>
        </div>

        {view === "day" ? (
          <div className="pl-card">
            <div className="pl-strip">
              {weekDays.map((day) => {
                const s = stats(tasksOn(day));
                return (
                  <button
                    type="button"
                    key={day}
                    className={
                      "pl-day-btn" + (day === selected ? " active" : "") + (day === today ? " today" : "")
                    }
                    onClick={() => goToDate(day)}
                  >
                    <span>{dayName(day)}</span>
                    <strong>{fromISO(day).getDate()}</strong>
                    <small>{s.total ? s.done + "/" + s.total : "-"}</small>
                  </button>
                );
              })}
            </div>
            <h2 className="pl-h2">{dayLabel(selected)}</h2>
            {dayTasks.length === 0 ? (
              <p className="pl-empty">No tasks for this day yet. Add one above or use a suggestion.</p>
            ) : (
              <ul className="pl-list">{dayTasks.map((t) => renderTask(t, false))}</ul>
            )}
          </div>
        ) : (
          <div className="pl-week">
            {weekDays.map((day) => {
              const list = tasksOn(day);
              const s = stats(list);
              return (
                <div key={day} className={"pl-week-day" + (day === today ? " today" : "")}>
                  <button type="button" className="pl-week-head" onClick={() => { goToDate(day); setView("day"); }}>
                    <strong>{dayName(day)}</strong>
                    <span>{fromISO(day).getDate()}</span>
                  </button>
                  <div className="pl-bar small">
                    <div className="pl-bar-fill" style={{ width: s.percent + "%" }} />
                  </div>
                  {list.length === 0 ? (
                    <p className="pl-empty small">No tasks</p>
                  ) : (
                    <ul className="pl-list compact">{list.map((t) => renderTask(t, true))}</ul>
                  )}
                </div>
              );
            })}
          </div>
        )}

        <div className="pl-card">
          <h2 className="pl-h2">Suggested for you</h2>
          <p className="pl-sub">Based on your weak or untouched topics. Added to {dayLabel(selected)}.</p>
          {suggestions.length === 0 ? (
            <p className="pl-empty">No suggestions right now. Keep practising and check again later.</p>
          ) : (
            <ul className="pl-list">
              {suggestions.map((s) => (
                <li key={s.title} className="pl-task">
                  <div className="pl-task-body">
                    <span className="pl-task-title">{s.title}</span>
                    <span className="pl-task-meta">
                      <span className={"pl-badge " + CATEGORY_CLASS[s.category]}>{s.category}</span>
                      <span className="pl-min">{s.reason}</span>
                    </span>
                  </div>
                  <div className="pl-task-actions">
                    <button type="button" className="pl-icon-btn" onClick={() => addSuggestion(s)}>
                      + Add
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </AppLayout>
  );
}

export default Planner;
