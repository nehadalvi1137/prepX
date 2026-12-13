import { useState, useEffect } from "react";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Profile.css";

function PasswordInput({ value, onChange }) {
  const [show, setShow] = useState(false);

  return (
    <div className="pf-pw-wrap">
      <input
        className="pf-input"
        type={show ? "text" : "password"}
        value={value}
        onChange={onChange}
      />
      <button
        type="button"
        className="pf-eye"
        onClick={() => setShow(!show)}
        title={show ? "Hide password" : "Show password"}
      >
        {show ? "🙈 Hide" : "👁 Show"}
      </button>
    </div>
  );
}

function Profile() {
  const [data, setData] = useState(null);
  const [name, setName] = useState("");
  const [nameMsg, setNameMsg] = useState({ type: "", text: "" });

  const [currentPw, setCurrentPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [pwMsg, setPwMsg] = useState({ type: "", text: "" });

  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/profile")
      .then((res) => {
        setData(res.data);
        setName(res.data.name);
      })
      .catch(() => setError("Could not load profile. Please login again."));
  }, []);

  const saveName = async () => {
    setNameMsg({ type: "", text: "" });
    try {
      const res = await api.put("/profile/name", { name: name });
      localStorage.setItem("userName", res.data.name);
      setData({ ...data, name: res.data.name });
      setNameMsg({
        type: "ok",
        text: "Name updated. Refresh to see it in the top bar.",
      });
    } catch (err) {
      setNameMsg({
        type: "bad",
        text: err.response?.data?.message || "Could not update name.",
      });
    }
  };

  const changePassword = async () => {
    setPwMsg({ type: "", text: "" });
    try {
      await api.post("/profile/password", {
        current_password: currentPw,
        new_password: newPw,
      });
      setCurrentPw("");
      setNewPw("");
      setPwMsg({ type: "ok", text: "Password changed successfully." });
    } catch (err) {
      setPwMsg({
        type: "bad",
        text: err.response?.data?.message || "Could not change password.",
      });
    }
  };

  if (error) {
    return (
      <AppLayout>
        <p className="pf-bad">{error}</p>
      </AppLayout>
    );
  }

  if (!data) {
    return (
      <AppLayout>
        <p className="pf-sub">Loading...</p>
      </AppLayout>
    );
  }

  const stats = [
    { icon: "🧭", label: "Career Paths", value: data.paths },
    { icon: "📅", label: "Active Days", value: data.active_days },
    { icon: "🔥", label: "Current Streak", value: data.current_streak },
    { icon: "🏆", label: "Longest Streak", value: data.longest_streak },
  ];

  return (
    <AppLayout>
      <div className="pf-wrapper">
        <h1 className="pf-title">Profile</h1>

        <div className="pf-card pf-head">
          <span className="pf-avatar">{data.name.charAt(0).toUpperCase()}</span>
          <div>
            <h2>{data.name}</h2>
            <p className="pf-sub">{data.email}</p>
          </div>
        </div>

        <div className="pf-stats">
          {stats.map((s) => (
            <div className="pf-card pf-stat" key={s.label}>
              <span className="pf-stat-icon">{s.icon}</span>
              <div>
                <p className="pf-sub">{s.label}</p>
                <strong>{s.value}</strong>
              </div>
            </div>
          ))}
        </div>

        <div className="pf-two">
          <div className="pf-card">
            <h3 className="pf-h3">Edit Name</h3>
            <label className="pf-label">Full name</label>
            <input
              className="pf-input"
              type="text"
              maxLength={50}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <label className="pf-label">Email (cannot be changed)</label>
            <input className="pf-input" type="text" value={data.email} disabled />
            {nameMsg.text && (
              <p className={nameMsg.type === "ok" ? "pf-ok" : "pf-bad"}>
                {nameMsg.text}
              </p>
            )}
            <button className="btn btn-primary" onClick={saveName}>
              Save Name
            </button>
          </div>

          <div className="pf-card">
            <h3 className="pf-h3">Change Password</h3>
            <label className="pf-label">Current password</label>
            <PasswordInput
              value={currentPw}
              onChange={(e) => setCurrentPw(e.target.value)}
            />
            <label className="pf-label">New password (min 8, letters + numbers)</label>
            <PasswordInput
              value={newPw}
              onChange={(e) => setNewPw(e.target.value)}
            />
            {pwMsg.text && (
              <p className={pwMsg.type === "ok" ? "pf-ok" : "pf-bad"}>
                {pwMsg.text}
              </p>
            )}
            <button className="btn btn-primary" onClick={changePassword}>
              Change Password
            </button>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

export default Profile;