import Navbar from "../components/Navbar";
import "./Landing.css";

const steps = [
  {
    icon: "1️⃣",
    title: "Register once",
    text: "Create your free PREPX account in under a minute.",
  },
  {
    icon: "2️⃣",
    title: "Choose your career paths",
    text: "Pick one or more paths, like Full Stack, Cyber Security or Data Science.",
  },
  {
    icon: "3️⃣",
    title: "Follow your roadmap",
    text: "Get a beginner-to-advanced plan with clear topics and milestones.",
  },
  {
    icon: "4️⃣",
    title: "Study every day",
    text: "Practice daily, keep your streak alive, and ask the AI Mentor when you are stuck.",
  },
  {
    icon: "5️⃣",
    title: "Get career ready",
    text: "Track your progress, fix weak areas and practice for your target companies.",
  },
];

function HowItWorks() {
  return (
    <div>
      <Navbar />
      <section className="section">
        <h2 className="section-title">How PREPX works</h2>
        <div className="cards">
          {steps.map((item) => (
            <div className="card" key={item.title}>
              <div className="career-icon">{item.icon}</div>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

export default HowItWorks;