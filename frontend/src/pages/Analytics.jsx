import { useState, useEffect } from "react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";
import { Bar, Line, Doughnut } from "react-chartjs-2";
import api from "../api";
import AppLayout from "../components/AppLayout";
import "./Analytics.css";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler
);

ChartJS.defaults.color = "#9aa3c7";
ChartJS.defaults.borderColor = "rgba(255,255,255,0.08)";

const COLORS = ["#7c3aed", "#3b82f6", "#10b981", "#f59e0b", "#ec4899"];

const percentOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: { y: { min: 0, max: 100, ticks: { callback: (v) => v + "%" } } },
};

const countOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: { y: { min: 0, ticks: { precision: 0 } } },
};

function Analytics() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/analytics")
      .then((res) => setData(res.data))
      .catch(() => setError("Could not load analytics. Please login again."));
  }, []);

  if (error) {
    return (
      <AppLayout>
        <p className="an-error">{error}</p>
      </AppLayout>
    );
  }

  if (!data) {
    return (
      <AppLayout>
        <p className="an-sub">Loading...</p>
      </AppLayout>
    );
  }

  const s = data.summary;
  const levelTotal = data.dsa_levels.reduce((sum, l) => sum + l.solved, 0);

  const summaryCards = [
    { label: "DSA Solved", value: s.dsa_solved, icon: "💻" },
    { label: "Aptitude Attempted", value: s.questions_attempted, icon: "🧮" },
    { label: "Interviews Done", value: s.interviews_done, icon: "🎤" },
    { label: "Active Days", value: s.active_days, icon: "📅" },
    { label: "Current Streak", value: s.current_streak, icon: "🔥" },
    { label: "Longest Streak", value: s.longest_streak, icon: "🏆" },
  ];

  const areasData = {
    labels: data.areas.map((a) => a.label),
    datasets: [
      {
        data: data.areas.map((a) => a.value),
        backgroundColor: COLORS,
        borderRadius: 8,
      },
    ],
  };

  const dailyData = {
    labels: data.daily.map((d) => d.label),
    datasets: [
      {
        data: data.daily.map((d) => d.count),
        borderColor: "#7c3aed",
        backgroundColor: "rgba(124,58,237,0.25)",
        fill: true,
        tension: 0.35,
        pointBackgroundColor: "#a78bfa",
      },
    ],
  };

  const levelsData = {
    labels: data.dsa_levels.map((l) => l.label),
    datasets: [
      {
        data: data.dsa_levels.map((l) => l.solved),
        backgroundColor: ["#10b981", "#f59e0b", "#ef4444"],
        borderWidth: 0,
      },
    ],
  };

  const aptData = {
    labels: data.aptitude.map((a) => a.label),
    datasets: [
      {
        data: data.aptitude.map((a) => a.accuracy),
        backgroundColor: ["#f59e0b", "#a855f7", "#3b82f6"],
        borderRadius: 8,
      },
    ],
  };

  const coreData = {
    labels: data.core.map((c) => c.label),
    datasets: [
      {
        data: data.core.map((c) => c.progress),
        backgroundColor: ["#3b82f6", "#10b981", "#f59e0b", "#a855f7"],
        borderRadius: 8,
      },
    ],
  };

  const mockData = {
    labels: data.mock.map((m) => m.label),
    datasets: [
      {
        data: data.mock.map((m) => m.score),
        borderColor: "#10b981",
        backgroundColor: "rgba(16,185,129,0.2)",
        fill: true,
        tension: 0.3,
        pointBackgroundColor: "#34d399",
      },
    ],
  };

  return (
    <AppLayout>
      <div className="an-wrapper">
        <h1 className="an-title">Analytics</h1>
        <p className="an-sub">
          Your complete preparation progress in one place.
        </p>

        <div className="an-summary">
          {summaryCards.map((c) => (
            <div className="an-card an-stat" key={c.label}>
              <span className="an-stat-icon">{c.icon}</span>
              <div>
                <p className="an-sub">{c.label}</p>
                <strong>{c.value}</strong>
              </div>
            </div>
          ))}
        </div>

        {data.paths && data.paths.length > 0 && (
          <div className="an-card an-paths-card">
            <h3 className="an-h3">My Career Paths</h3>
            <p className="an-sub">
              The charts below include all the career paths you chose.
            </p>
            <div className="an-paths">
              {data.paths.map((p) => (
                <div
                  className="an-path"
                  key={p.id}
                  style={{ borderColor: p.color }}
                >
                  <strong>
                    {p.icon} {p.title}
                  </strong>
                  <p className="an-sub">
                    Core subjects:{" "}
                    {p.core_subjects ? p.core_progress + "%" : "coming soon"}
                  </p>
                  <p className="an-sub">
                    Interviews: {p.interviews} · Average {p.average_score}%
                  </p>
                  <p className="an-sub">
                    Company prep:{" "}
                    {p.targets ? p.company_prep + "%" : "no target set"}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="an-two">
          <div className="an-card">
            <h3 className="an-h3">Overall Progress by Area</h3>
            <div className="an-chart">
              <Bar data={areasData} options={percentOptions} />
            </div>
          </div>

          <div className="an-card">
            <h3 className="an-h3">Daily Activity (last 14 days)</h3>
            <div className="an-chart">
              <Line data={dailyData} options={countOptions} />
            </div>
          </div>
        </div>

        <div className="an-three">
          <div className="an-card">
            <h3 className="an-h3">DSA Solved by Difficulty</h3>
            <div className="an-chart small">
              {levelTotal === 0 ? (
                <p className="an-empty">Solve a DSA question to see this chart.</p>
              ) : (
                <Doughnut
                  data={levelsData}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: "bottom" } },
                  }}
                />
              )}
            </div>
          </div>

          <div className="an-card">
            <h3 className="an-h3">Aptitude Accuracy</h3>
            <div className="an-chart small">
              <Bar data={aptData} options={percentOptions} />
            </div>
          </div>

          <div className="an-card">
            <h3 className="an-h3">Core Subjects Progress</h3>
            <div className="an-chart small">
              <Bar data={coreData} options={percentOptions} />
            </div>
          </div>
        </div>

        <div className="an-card">
          <h3 className="an-h3">Mock Interview Scores</h3>
          <div className="an-chart">
            {data.mock.length === 0 ? (
              <p className="an-empty">
                Complete a mock interview to see your scores here.
              </p>
            ) : (
              <Line data={mockData} options={percentOptions} />
            )}
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

export default Analytics;