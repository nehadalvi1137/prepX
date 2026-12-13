import Navbar from "../components/Navbar";
import "./Landing.css";

const careers = [
  {
    icon: "💻",
    title: "Full Stack Development",
    text: "Build complete web apps, from the screen to the database.",
  },
  {
    icon: "🔒",
    title: "Cyber Security",
    text: "Learn to find weaknesses and protect systems and data.",
  },
  {
    icon: "🤖",
    title: "Data Science / AI",
    text: "Work with data, models and machine learning.",
  },
  {
    icon: "📊",
    title: "Data Analysis",
    text: "Turn raw data into insights, reports and charts.",
  },
  {
    icon: "☁️",
    title: "Cloud / DevOps",
    text: "Deploy, scale and automate applications in the cloud.",
  },
  {
    icon: "📱",
    title: "Mobile App Development",
    text: "Build Android and iOS apps that people use every day.",
  },
  {
    icon: "🎨",
    title: "UI/UX Design (coming soon)",
    text: "Design products that look great and are easy to use.",
  },
  {
    icon: "🧪",
    title: "Software Testing / QA (coming soon)",
    text: "Find bugs early and make sure software works as promised.",
  },
  {
    icon: "⛓️",
    title: "Blockchain (coming soon)",
    text: "Learn smart contracts and how decentralized apps work.",
  },
  {
    icon: "🎮",
    title: "Game Development (coming soon)",
    text: "Create games with graphics, physics and gameplay logic.",
  },
];

function Careers() {
  return (
    <div>
      <Navbar />
      <section className="section">
        <h2 className="section-title">Choose your career path</h2>
        <div className="cards">
          {careers.map((item) => (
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

export default Careers;