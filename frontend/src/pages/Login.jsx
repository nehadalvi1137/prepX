import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import Navbar from "../components/Navbar";
import PasswordField from "../components/PasswordField";
import "./Auth.css";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await api.post("/login", { email, password });
      localStorage.setItem("token", response.data.token);
      localStorage.setItem("userName", response.data.user.name);

      // First time (no career chosen yet) -> choose a career path, otherwise dashboard.
      let nextPage = "/dashboard";
      try {
        const res = await api.get("/active-path");
        if (!res.data.active_path) {
          nextPage = "/choose-path";
        }
      } catch {
        nextPage = "/dashboard";
      }
      navigate(nextPage);
    } catch (error) {
      setMessage(error.response?.data?.message || "Something went wrong");
    }
  };

  return (
    <div>
      <Navbar />
      <div className="auth-wrapper">
        <form className="auth-card" onSubmit={handleSubmit}>
          <h1>Welcome back</h1>
          <p className="auth-sub">Login to continue your preparation.</p>

          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <PasswordField
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <button type="submit" className="btn btn-primary auth-button">
            Login
          </button>

          {message && <p className="auth-message">{message}</p>}

          <p className="auth-switch">
            New to PREPX? <Link to="/register">Create an account</Link>
          </p>
        </form>
      </div>
    </div>
  );
}

export default Login;