import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import heroImg from "../assets/hero.png";
import "./Landing.css";
import "./Home.css";

const stats = [
  { value: "6", label: "Career Paths" },
  { value: "25", label: "Core Subjects" },
  { value: "22", label: "Company Guides" },
  { value: "450+", label: "Practice Questions" },
];

const features = [
  {
    icon: "🧭",
    color: "#10b981",
    title: "Multiple Career Paths",
    text: "Choose from various career paths like Cyber Security, Full Stack, Data/AI and more.",
  },
  {
    icon: "💻",
    color: "#ef4444",
    title: "DSA Preparation",
    text: "Practice real questions, track progress and master data structures and algorithms.",
  },
  {
    icon: "🏢",
    color: "#3b82f6",
    title: "Company Preparation",
    text: "Get company insights, interview rounds, important topics and practice real questions.",
  },
  {
    icon: "🤖",
    color: "#a855f7",
    title: "AI Mentor",
    text: "Get personalized guidance, doubt solving and smart recommendations.",
  },
  {
    icon: "📊",
    color: "#06b6d4",
    title: "Analytics & Tracking",
    text: "Track your progress with detailed analytics and performance insights.",
  },
];

const sdgPoints = [
  {
    icon: "📚",
    color: "#3b82f6",
    title: "Skill Development",
    text: "DSA, aptitude and core-subject practice with instant feedback and explanations.",
  },
  {
    icon: "🧭",
    color: "#10b981",
    title: "Career Guidance",
    text: "Six guided career paths with roadmaps, and an AI Mentor for doubts and advice.",
  },
  {
    icon: "🎤",
    color: "#f59e0b",
    title: "Interview Readiness",
    text: "Mock interviews, company preparation guides, a resume builder and a job tracker.",
  },
  {
    icon: "📊",
    color: "#a855f7",
    title: "Self-Paced Progress",
    text: "A study planner, daily streaks and analytics help learners stay consistent.",
  },
];

const careers = [
  {
    icon: "🛡️",
    color: "#10b981",
    title: "Cyber Security",
    text: "Learn security basics, tools, ethical hacking and more.",
  },
  {
    icon: "🌐",
    color: "#3b82f6",
    title: "Full Stack Development",
    text: "Master frontend, backend, databases and modern tools.",
  },
  {
    icon: "🧠",
    color: "#f59e0b",
    title: "Data / AI",
    text: "Data analysis, machine learning, AI and real-world projects.",
  },
  {
    icon: "➕",
    color: "#a855f7",
    title: "More Paths",
    text: "Cloud, DevOps, Mobile App and more coming soon.",
  },
];

const steps = [
  {
    title: "Sign Up",
    text: "Create your free account and complete your profile.",
  },
  {
    title: "Choose Your Path",
    text: "Select your career path and set your goals.",
  },
  {
    title: "Learn & Practice",
    text: "Follow your roadmap and practice with real questions.",
  },
  {
    title: "Get Career Ready",
    text: "Track your progress, fix weak areas and prepare for interviews.",
  },
];

function Landing() {
  return (
    <div>
      <Navbar />

      <section className="home-hero">
        <div>
          <p className="home-eyebrow">Placement Preparation &amp; Skill Development Platform</p>
          <h1 className="home-title">
            Learn Smarter.
            <span>Be Career Ready.</span>
          </h1>
          <p className="home-desc">
            PREPX is an all-in-one platform for placement preparation and skill
            development. Practice DSA and aptitude, learn core subjects, track
            your progress and get AI-powered career guidance, all for free.
          </p>

          <div className="home-buttons">
            <Link to="/register" className="btn btn-primary">
              Get Started →
            </Link>
            <Link to="/how-it-works" className="btn">
              How It Works
            </Link>
          </div>

          <div className="home-stats">
            {stats.map((item) => (
              <div key={item.label}>
                <h3>{item.value}</h3>
                <p>{item.label}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="hero-image-wrap">
          <img
            className="hero-img"
            src={heroImg}
            alt="PREPX on a laptop with DSA, Aptitude, Core Subjects, Company Prep and AI Mentor badges"
          />
        </div>
      </section>

      <section className="home-section" id="features">
        <h2 className="home-heading">Everything You Need for Placements</h2>
        <p className="home-sub">
          From learning to landing — PREPX covers your complete placement
          journey.
        </p>

        <div className="feature-grid">
          {features.map((f) => (
            <div className="feature-card" key={f.title}>
              <div
                className="feature-icon"
                style={{ background: f.color + "33", borderColor: f.color }}
              >
                {f.icon}
              </div>
              <h3>{f.title}</h3>
              <p>{f.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="home-section" id="careers">
        <h2 className="home-heading">Popular Career Paths</h2>
        <p className="home-sub">
          Explore different career paths and choose what fits your goals.
        </p>

        <div className="career-grid">
          {careers.map((c) => (
            <div className="feature-card" key={c.title}>
              <div
                className="feature-icon"
                style={{ background: c.color + "33", borderColor: c.color }}
              >
                {c.icon}
              </div>
              <h3>{c.title}</h3>
              <p>{c.text}</p>
              <Link to="/register" className="explore-btn">
                Explore →
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section className="home-section" id="sdg4">
        <h2 className="home-heading">Supporting SDG 4: Quality Education</h2>
        <p className="home-sub">
          Many students have no structured, affordable way to build job-ready
          skills. PREPX brings learning, practice and guidance into one free
          platform that supports UN Sustainable Development Goal 4, in
          particular target 4.4 (relevant skills for employment).
        </p>
        <div className="feature-grid">
          {sdgPoints.map((f) => (
            <div className="feature-card" key={f.title}>
              <div
                className="feature-icon"
                style={{ background: f.color + "33", borderColor: f.color }}
              >
                {f.icon}
              </div>
              <h3>{f.title}</h3>
              <p>{f.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="home-section how-wrap" id="how-it-works">
        <div>
          <h2 className="home-heading">How PREPX Works</h2>
          <p className="home-sub">Your path to success in 4 simple steps.</p>

          <div className="steps-grid">
            {steps.map((s, i) => (
              <div className="step" key={s.title}>
                <div className="step-num">{i + 1}</div>
                <h3>{s.title}</h3>
                <p>{s.text}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="cta-banner">
          <div>
            <h2>Ready to start your preparation?</h2>
            <p>
              Build your skills step by step, with practice, tracking and an AI
              Mentor in one place.
            </p>
            <Link to="/register" className="btn btn-primary">
              Get Started →
            </Link>
            <small>✔ Free to use · No credit card required</small>
          </div>
          <div className="cta-rocket">🚀</div>
        </div>
      </section>

      <footer className="home-footer">
        <div className="footer-top">
          <div>
            <div className="logo">PREPX</div>
            <p>Learn smarter. Be career ready.</p>
          </div>
          <div className="footer-links">
            <a href="/#features">Features</a>
            <a href="/#careers">Career Paths</a>
            <a href="/#how-it-works">How It Works</a>
            <a href="/#sdg4">SDG 4</a>
            <Link to="/login">Login</Link>
            <Link to="/register">Get Started</Link>
          </div>
        </div>
        <p className="footer-copy">
          © 2026 PREPX. Built for students, by a student.
        </p>
      </footer>
    </div>
  );
}

export default Landing;