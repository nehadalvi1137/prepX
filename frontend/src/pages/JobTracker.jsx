import { useState, useEffect, useRef } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./JobTracker.css";

const STATUSES = ["Applied", "Shortlisted", "Interview Scheduled", "Selected", "Rejected"];
const STATUS_CLASS = {
  Applied: "applied",
  Shortlisted: "short",
  "Interview Scheduled": "interview",
  Selected: "selected",
  Rejected: "rejected",
};

const todayLocal = () => {
  const d = new Date();
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
};
const emptyForm = () => ({ company: "", role: "", applied_date: todayLocal(), link: "", status: "Applied", notes: "" });
const niceDate = (s) => {
  const [y, m, d] = s.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
};

function JobTracker() {
  const [jobs, setJobs] = useState([]);
  const [counts, setCounts] = useState({});
  const [filter, setFilter] = useState("All");
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(emptyForm());
  const [editingId, setEditingId] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const formRef = useRef(null);

  const showError = (err, fallback) => setError(err?.response?.data?.message || fallback);

  const load = async () => {
    try {
      const res = await api.get("/jobs");
      setJobs(res.data.jobs);
      setCounts(res.data.counts);
    } catch (err) {
      showError(err, "Could not load your applications. Please login again.");
    }
  };

  useEffect(() => {
    let ignore = false;
    api
      .get("/jobs")
      .then((res) => {
        if (ignore) return;
        setJobs(res.data.jobs);
        setCounts(res.data.counts);
      })
      .catch((err) => {
        if (!ignore)
          setError(err?.response?.data?.message || "Could not load your applications. Please login again.");
      });
    return () => {
      ignore = true;
    };
  }, []);

  const resetForm = () => {
    setEditingId("");
    setForm(emptyForm());
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      if (editingId) {
        await api.put("/jobs/" + editingId, form);
      } else {
        await api.post("/jobs", form);
      }
      resetForm();
      await load();
    } catch (err) {
      showError(err, "Could not save the application.");
    } finally {
      setSaving(false);
    }
  };

  const changeStatus = async (job, status) => {
    setError("");
    try {
      await api.put("/jobs/" + job.id, { status });
      load();
    } catch (err) {
      showError(err, "Could not update the status.");
    }
  };

  const startEdit = (job) => {
    setEditingId(job.id);
    setForm({
      company: job.company,
      role: job.role,
      applied_date: job.applied_date,
      link: job.link,
      status: job.status,
      notes: job.notes,
    });
    setError("");
    if (formRef.current) formRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  const removeJob = async (job) => {
    if (!window.confirm("Delete " + job.company + " - " + job.role + "?")) return;
    try {
      await api.delete("/jobs/" + job.id);
      if (editingId === job.id) resetForm();
      load();
    } catch (err) {
      showError(err, "Could not delete the application.");
    }
  };

  const q = search.trim().toLowerCase();
  const visible = jobs.filter(
    (j) =>
      (filter === "All" || j.status === filter) &&
      (!q || j.company.toLowerCase().includes(q) || j.role.toLowerCase().includes(q))
  );

  return (
    <AppLayout>
      <div className="jt-wrapper">
        <div>
          <h1 className="jt-title">Internship & Job Tracker</h1>
          <p className="jt-sub">Keep every application in one place and update its status.</p>
        </div>

        {error && <p className="jt-error">{error}</p>}

        <div className="jt-chips">
          <button type="button" className={"jt-chip" + (filter === "All" ? " active" : "")} onClick={() => setFilter("All")}>
            All <strong>{jobs.length}</strong>
          </button>
          {STATUSES.map((s) => (
            <button
              type="button"
              key={s}
              className={"jt-chip " + STATUS_CLASS[s] + (filter === s ? " active" : "")}
              onClick={() => setFilter(s)}
            >
              {s} <strong>{counts[s] || 0}</strong>
            </button>
          ))}
        </div>

        <div className="jt-card" ref={formRef}>
          <h2 className="jt-h2">{editingId ? "Edit application" : "Add an application"}</h2>
          <form className="jt-form" onSubmit={handleSubmit}>
            <input className="jt-input" required maxLength={80} placeholder="Company" value={form.company} onChange={(e) => setForm({ ...form, company: e.target.value })} />
            <input className="jt-input" required maxLength={80} placeholder="Role (e.g. SDE Intern)" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} />
            <input className="jt-input" required type="date" value={form.applied_date} onChange={(e) => setForm({ ...form, applied_date: e.target.value })} />
            <select className="jt-input" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
            <input className="jt-input jt-wide" maxLength={300} placeholder="Job link (optional, starts with https://)" value={form.link} onChange={(e) => setForm({ ...form, link: e.target.value })} />
            <input className="jt-input jt-wide" maxLength={300} placeholder="Notes (optional)" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
            <button type="submit" className="jt-primary" disabled={saving}>
              {editingId ? "Save changes" : "Add application"}
            </button>
            {editingId && (
              <button type="button" className="jt-secondary" onClick={resetForm}>
                Cancel
              </button>
            )}
          </form>
        </div>

        <div className="jt-card">
          <div className="jt-list-head">
            <h2 className="jt-h2">Your applications</h2>
            <input className="jt-input jt-search" placeholder="Search company or role" value={search} onChange={(e) => setSearch(e.target.value)} />
          </div>
          {jobs.length === 0 ? (
            <p className="jt-empty">No applications yet. Add your first one above.</p>
          ) : visible.length === 0 ? (
            <p className="jt-empty">Nothing matches this filter.</p>
          ) : (
            <ul className="jt-list">
              {visible.map((job) => (
                <li key={job.id} className="jt-item">
                  <div className="jt-main">
                    <strong className="jt-company">{job.company}</strong>
                    <span className="jt-role">{job.role}</span>
                    <span className="jt-meta">
                      Applied {niceDate(job.applied_date)}
                      {job.link && (
                        <>
                          {"  |  "}
                          <a href={job.link} target="_blank" rel="noreferrer">
                            Open link
                          </a>
                        </>
                      )}
                    </span>
                    {job.notes && <span className="jt-notes">{job.notes}</span>}
                  </div>
                  <div className="jt-side">
                    <select
                      className={"jt-status " + STATUS_CLASS[job.status]}
                      value={job.status}
                      onChange={(e) => changeStatus(job, e.target.value)}
                    >
                      {STATUSES.map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                    <div className="jt-btns">
                      <button type="button" className="jt-mini" onClick={() => startEdit(job)}>
                        Edit
                      </button>
                      <button type="button" className="jt-mini danger" onClick={() => removeJob(job)}>
                        Delete
                      </button>
                    </div>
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

export default JobTracker;
