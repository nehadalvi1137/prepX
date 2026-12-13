import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Resume.css";

const TEMPLATES = [
  { id: "classic", label: "Classic" },
  { id: "modern", label: "Modern" },
  { id: "minimal", label: "Minimal" },
];

const EMPTY_EDU = { institute: "", degree: "", start: "", end: "", score: "" };
const EMPTY_PROJECT = { name: "", tech: "", link: "", description: "" };
const EMPTY_CERT = { name: "", issuer: "", year: "" };
const LIMITS = { education: 5, projects: 6, certifications: 8 };

const EMPTY_RESUME = {
  template: "classic",
  personal: { full_name: "", email: "", phone: "", location: "", linkedin: "", github: "", summary: "" },
  education: [],
  skills: "",
  projects: [],
  certifications: [],
};

// The server stores skills as a list; the form edits them as one comma-separated text.
const fromServer = (r) => ({ ...r, skills: (r.skills || []).join(", ") });
const toPayload = (r) => ({
  ...r,
  skills: r.skills
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean),
});

// Only real web links become clickable.
const safeHref = (text) => {
  const t = (text || "").trim();
  if (/^https?:\/\//i.test(t)) return t;
  if (/^(www\.|linkedin\.com|github\.com)/i.test(t)) return "https://" + t;
  return "";
};

function LinkText({ text }) {
  const href = safeHref(text);
  return href ? (
    <a href={href} target="_blank" rel="noreferrer">
      {text}
    </a>
  ) : (
    <span>{text}</span>
  );
}

function Field({ label, children }) {
  return (
    <label className="rs-field">
      <span>{label}</span>
      {children}
    </label>
  );
}

function Resume() {
  const [resume, setResume] = useState(EMPTY_RESUME);
  const [savedJson, setSavedJson] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get("/resume");
        const loaded = fromServer(res.data.resume);
        setResume(loaded);
        setSavedJson(res.data.saved ? JSON.stringify(loaded) : "");
      } catch {
        setError("Could not load your resume. Please login again.");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const unsaved = JSON.stringify(resume) !== savedJson;
  const p = resume.personal;

  const setPersonal = (field, value) =>
    setResume((r) => ({ ...r, personal: { ...r.personal, [field]: value } }));

  const setRow = (section, index, field, value) =>
    setResume((r) => ({
      ...r,
      [section]: r[section].map((row, i) => (i === index ? { ...row, [field]: value } : row)),
    }));

  const addRow = (section, emptyRow) =>
    setResume((r) =>
      r[section].length >= LIMITS[section] ? r : { ...r, [section]: [...r[section], { ...emptyRow }] }
    );

  const removeRow = (section, index) =>
    setResume((r) => ({ ...r, [section]: r[section].filter((_, i) => i !== index) }));

  const handleSave = async () => {
    setError("");
    setMessage("");
    setSaving(true);
    try {
      const res = await api.put("/resume", toPayload(resume));
      const saved = fromServer(res.data.resume);
      setResume(saved);
      setSavedJson(JSON.stringify(saved));
      setMessage("Resume saved.");
    } catch (err) {
      setError(err?.response?.data?.message || "Could not save the resume.");
    } finally {
      setSaving(false);
    }
  };

  // "Download PDF" opens the browser print window. Choose "Save as PDF" there.
  const handleDownload = () => {
    const previous = document.title;
    const name = (p.full_name || "My").trim().replace(/\s+/g, "_");
    document.title = name + "_Resume";
    const restore = () => {
      document.title = previous;
      window.removeEventListener("afterprint", restore);
    };
    window.addEventListener("afterprint", restore);
    window.print();
  };

  const skillList = resume.skills
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const contacts = [p.email, p.phone, p.location].filter(Boolean);
  const links = [p.linkedin, p.github].filter(Boolean);
  const nothingYet =
    !p.full_name &&
    !p.summary &&
    contacts.length === 0 &&
    links.length === 0 &&
    resume.education.length === 0 &&
    skillList.length === 0 &&
    resume.projects.length === 0 &&
    resume.certifications.length === 0;

  if (loading) {
    return (
      <AppLayout>
        <p className="rs-muted">Loading your resume...</p>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="rs-wrapper">
        <div className="rs-top rs-noprint">
          <div>
            <h1 className="rs-title">Resume Builder</h1>
            <p className="rs-muted">Fill the form, watch the preview, save, then download as PDF.</p>
          </div>
          <div className="rs-actions">
            {unsaved && <span className="rs-unsaved">Unsaved changes</span>}
            <button type="button" className="rs-btn" onClick={handleSave} disabled={saving}>
              {saving ? "Saving..." : "Save"}
            </button>
            <button type="button" className="rs-btn primary" onClick={handleDownload}>
              Download PDF
            </button>
          </div>
        </div>

        {error && <p className="rs-error rs-noprint">{error}</p>}
        {message && !unsaved && <p className="rs-ok rs-noprint">{message}</p>}
        <p className="rs-hint rs-noprint">
          Tip: in the print window choose <b>Save as PDF</b> and turn off <b>Headers and footers</b>.
        </p>

        <div className="rs-layout">
          <div className="rs-form rs-noprint">
            <div className="rs-card">
              <h2>Template</h2>
              <div className="rs-templates">
                {TEMPLATES.map((t) => (
                  <button
                    type="button"
                    key={t.id}
                    className={"rs-tpl" + (resume.template === t.id ? " active" : "")}
                    onClick={() => setResume({ ...resume, template: t.id })}
                  >
                    {t.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="rs-card">
              <h2>Personal info</h2>
              <div className="rs-grid">
                <Field label="Full name">
                  <input maxLength={80} value={p.full_name} onChange={(e) => setPersonal("full_name", e.target.value)} />
                </Field>
                <Field label="Email">
                  <input type="email" maxLength={100} value={p.email} onChange={(e) => setPersonal("email", e.target.value)} />
                </Field>
                <Field label="Phone">
                  <input maxLength={25} value={p.phone} onChange={(e) => setPersonal("phone", e.target.value)} />
                </Field>
                <Field label="Location">
                  <input maxLength={80} placeholder="City, State" value={p.location} onChange={(e) => setPersonal("location", e.target.value)} />
                </Field>
                <Field label="LinkedIn">
                  <input maxLength={150} placeholder="linkedin.com/in/yourname" value={p.linkedin} onChange={(e) => setPersonal("linkedin", e.target.value)} />
                </Field>
                <Field label="GitHub">
                  <input maxLength={150} placeholder="github.com/yourname" value={p.github} onChange={(e) => setPersonal("github", e.target.value)} />
                </Field>
              </div>
              <Field label={"Summary (" + p.summary.length + "/600)"}>
                <textarea rows={3} maxLength={600} placeholder="2 to 3 lines about you and your goal" value={p.summary} onChange={(e) => setPersonal("summary", e.target.value)} />
              </Field>
            </div>

            <div className="rs-card">
              <div className="rs-card-head">
                <h2>Education</h2>
                <button type="button" className="rs-add" disabled={resume.education.length >= LIMITS.education} onClick={() => addRow("education", EMPTY_EDU)}>
                  + Add
                </button>
              </div>
              {resume.education.length === 0 && <p className="rs-muted">No education added yet.</p>}
              {resume.education.map((row, i) => (
                <div className="rs-row" key={"edu" + i}>
                  <div className="rs-grid">
                    <Field label="College / School">
                      <input maxLength={120} value={row.institute} onChange={(e) => setRow("education", i, "institute", e.target.value)} />
                    </Field>
                    <Field label="Degree">
                      <input maxLength={100} placeholder="B.Tech in Computer Science" value={row.degree} onChange={(e) => setRow("education", i, "degree", e.target.value)} />
                    </Field>
                    <Field label="Start year">
                      <input maxLength={15} placeholder="2022" value={row.start} onChange={(e) => setRow("education", i, "start", e.target.value)} />
                    </Field>
                    <Field label="End year">
                      <input maxLength={15} placeholder="2026" value={row.end} onChange={(e) => setRow("education", i, "end", e.target.value)} />
                    </Field>
                    <Field label="CGPA / Percentage">
                      <input maxLength={30} placeholder="8.2 CGPA" value={row.score} onChange={(e) => setRow("education", i, "score", e.target.value)} />
                    </Field>
                  </div>
                  <button type="button" className="rs-remove" onClick={() => removeRow("education", i)}>
                    Remove
                  </button>
                </div>
              ))}
            </div>

            <div className="rs-card">
              <h2>Skills</h2>
              <Field label="Separate with commas">
                <textarea rows={2} placeholder="Python, React, SQL, Git" value={resume.skills} onChange={(e) => setResume({ ...resume, skills: e.target.value })} />
              </Field>
            </div>

            <div className="rs-card">
              <div className="rs-card-head">
                <h2>Projects</h2>
                <button type="button" className="rs-add" disabled={resume.projects.length >= LIMITS.projects} onClick={() => addRow("projects", EMPTY_PROJECT)}>
                  + Add
                </button>
              </div>
              {resume.projects.length === 0 && <p className="rs-muted">No projects added yet.</p>}
              {resume.projects.map((row, i) => (
                <div className="rs-row" key={"pr" + i}>
                  <div className="rs-grid">
                    <Field label="Project name">
                      <input maxLength={100} value={row.name} onChange={(e) => setRow("projects", i, "name", e.target.value)} />
                    </Field>
                    <Field label="Tech used">
                      <input maxLength={150} placeholder="React, Flask, MongoDB" value={row.tech} onChange={(e) => setRow("projects", i, "tech", e.target.value)} />
                    </Field>
                    <Field label="Link (optional)">
                      <input maxLength={150} placeholder="github.com/you/project" value={row.link} onChange={(e) => setRow("projects", i, "link", e.target.value)} />
                    </Field>
                  </div>
                  <Field label={"Description (" + row.description.length + "/500)"}>
                    <textarea rows={3} maxLength={500} placeholder="What it does and what you built. One point per line." value={row.description} onChange={(e) => setRow("projects", i, "description", e.target.value)} />
                  </Field>
                  <button type="button" className="rs-remove" onClick={() => removeRow("projects", i)}>
                    Remove
                  </button>
                </div>
              ))}
            </div>

            <div className="rs-card">
              <div className="rs-card-head">
                <h2>Certifications</h2>
                <button type="button" className="rs-add" disabled={resume.certifications.length >= LIMITS.certifications} onClick={() => addRow("certifications", EMPTY_CERT)}>
                  + Add
                </button>
              </div>
              {resume.certifications.length === 0 && <p className="rs-muted">No certifications added yet.</p>}
              {resume.certifications.map((row, i) => (
                <div className="rs-row" key={"ce" + i}>
                  <div className="rs-grid">
                    <Field label="Certificate">
                      <input maxLength={120} value={row.name} onChange={(e) => setRow("certifications", i, "name", e.target.value)} />
                    </Field>
                    <Field label="Issued by">
                      <input maxLength={100} value={row.issuer} onChange={(e) => setRow("certifications", i, "issuer", e.target.value)} />
                    </Field>
                    <Field label="Year">
                      <input maxLength={10} placeholder="2025" value={row.year} onChange={(e) => setRow("certifications", i, "year", e.target.value)} />
                    </Field>
                  </div>
                  <button type="button" className="rs-remove" onClick={() => removeRow("certifications", i)}>
                    Remove
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="rs-paper-wrap">
            <div className={"rs-paper " + resume.template}>
              {nothingYet ? (
                <p className="rp-placeholder">Your resume preview will appear here as you type.</p>
              ) : (
                <>
                  <header className="rp-head">
                    <h1>{p.full_name || "Your Name"}</h1>
                    {contacts.length > 0 && <p className="rp-contact">{contacts.join("  |  ")}</p>}
                    {links.length > 0 && (
                      <p className="rp-contact">
                        {links.map((l, i) => (
                          <span key={l + i}>
                            {i > 0 && "  |  "}
                            <LinkText text={l} />
                          </span>
                        ))}
                      </p>
                    )}
                  </header>

                  {p.summary && (
                    <section>
                      <h2>Summary</h2>
                      <p>{p.summary}</p>
                    </section>
                  )}

                  {resume.education.length > 0 && (
                    <section>
                      <h2>Education</h2>
                      {resume.education.map((e, i) => (
                        <div className="rp-item" key={"e" + i}>
                          <div className="rp-line">
                            <strong>{e.degree || e.institute}</strong>
                            <span>{[e.start, e.end].filter(Boolean).join(" - ")}</span>
                          </div>
                          <div className="rp-sub">
                            {[e.degree ? e.institute : "", e.score].filter(Boolean).join("  |  ")}
                          </div>
                        </div>
                      ))}
                    </section>
                  )}

                  {skillList.length > 0 && (
                    <section>
                      <h2>Skills</h2>
                      <p>{skillList.join("  •  ")}</p>
                    </section>
                  )}

                  {resume.projects.length > 0 && (
                    <section>
                      <h2>Projects</h2>
                      {resume.projects.map((pr, i) => (
                        <div className="rp-item" key={"p" + i}>
                          <div className="rp-line">
                            <strong>{pr.name || "Project"}</strong>
                            {pr.link && <LinkText text={pr.link} />}
                          </div>
                          {pr.tech && <div className="rp-sub">{pr.tech}</div>}
                          {pr.description && <p className="rp-desc">{pr.description}</p>}
                        </div>
                      ))}
                    </section>
                  )}

                  {resume.certifications.length > 0 && (
                    <section>
                      <h2>Certifications</h2>
                      {resume.certifications.map((c, i) => (
                        <div className="rp-item" key={"c" + i}>
                          <div className="rp-line">
                            <strong>{c.name}</strong>
                            <span>{c.year}</span>
                          </div>
                          {c.issuer && <div className="rp-sub">{c.issuer}</div>}
                        </div>
                      ))}
                    </section>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

export default Resume;
