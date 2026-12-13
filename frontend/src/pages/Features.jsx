import Navbar from "../components/Navbar";
import "./Landing.css";

const features = [
  {
    title: "Personalized Roadmap",
    text: "A beginner-to-advanced path for your chosen career, with clear topics and milestones.",
  },
  {
    title: "Daily Streak",
    text: "Build the habit of studying every day and watch your streak grow.",
  },
  {
    title: "DSA Tracker",
    text: "Track solved questions topic by topic, and revise the ones you forget.",
  },
  {
    title: "Aptitude Practice",
    text: "Practice quantitative, logical and verbal questions and watch your accuracy improve.",
  },
  {
    title: "AI Mentor",
    text: "Ask doubts and get hints, explanations and career guidance, any time you need help.",
  },
  {
    title: "Company Preparation",
    text: "Pick your target companies and prepare for their rounds and interview questions.",
  },
];

function Features() {
  return (
    <div>
      <Navbar />
      <section className="section">
        <h2 className="section-title">Everything you need to get career ready</h2>
        <div className="cards">
          {features.map((item) => (
            <div className="card" key={item.title}>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

export default Features;