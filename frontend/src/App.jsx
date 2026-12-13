import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Landing from "./pages/Landing";
const Features = lazy(() => import("./pages/Features"));
const Careers = lazy(() => import("./pages/Careers"));
const HowItWorks = lazy(() => import("./pages/HowItWorks"));
import Register from "./pages/Register";
import Login from "./pages/Login";
const Dashboard = lazy(() => import("./pages/Dashboard"));
const CareerPaths = lazy(() => import("./pages/CareerPaths"));
const ChoosePath = lazy(() => import("./pages/ChoosePath"));
const Roadmap = lazy(() => import("./pages/Roadmap"));
const DSA = lazy(() => import("./pages/DSA"));
const Aptitude = lazy(() => import("./pages/Aptitude"));
const CoreSubjects = lazy(() => import("./pages/CoreSubjects"));
const Companies = lazy(() => import("./pages/Companies"));
const MockInterviews = lazy(() => import("./pages/MockInterviews"));
const Analytics = lazy(() => import("./pages/Analytics"));
const Planner = lazy(() => import("./pages/Planner"));
const Resume = lazy(() => import("./pages/Resume"));
const JobTracker = lazy(() => import("./pages/JobTracker"));
const AIMentor = lazy(() => import("./pages/AIMentor"));
const Profile = lazy(() => import("./pages/Profile"));
import ProtectedRoute from "./components/ProtectedRoute";

function PageLoading() {
  return (
    <div style={{ padding: "40px", textAlign: "center", color: "var(--muted)" }}>
      Loading...
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Suspense fallback={<PageLoading />}>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/features" element={<Features />} />
          <Route path="/careers" element={<Careers />} />
          <Route path="/how-it-works" element={<HowItWorks />} />
          <Route path="/register" element={<Register />} />
          <Route path="/login" element={<Login />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/choose-path"
            element={
              <ProtectedRoute>
                <ChoosePath />
              </ProtectedRoute>
            }
          />
          <Route
            path="/career-paths"
            element={
              <ProtectedRoute>
                <CareerPaths />
              </ProtectedRoute>
            }
          />
          <Route
            path="/roadmap/:pathId"
            element={
              <ProtectedRoute>
                <Roadmap />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dsa"
            element={
              <ProtectedRoute>
                <DSA />
              </ProtectedRoute>
            }
          />
          <Route
            path="/aptitude"
            element={
              <ProtectedRoute>
                <Aptitude />
              </ProtectedRoute>
            }
          />
          <Route
            path="/core"
            element={
              <ProtectedRoute>
                <CoreSubjects />
              </ProtectedRoute>
            }
          />
          <Route
            path="/companies"
            element={
              <ProtectedRoute>
                <Companies />
              </ProtectedRoute>
            }
          />
          <Route
            path="/mock"
            element={
              <ProtectedRoute>
                <MockInterviews />
              </ProtectedRoute>
            }
          />
          <Route
            path="/mock/:sessionId"
            element={
              <ProtectedRoute>
                <MockInterviews />
              </ProtectedRoute>
            }
          />
          <Route
            path="/tracker"
            element={
              <ProtectedRoute>
                <JobTracker />
              </ProtectedRoute>
            }
          />
          <Route
            path="/resume"
            element={
              <ProtectedRoute>
                <Resume />
              </ProtectedRoute>
            }
          />
          <Route
            path="/planner"
            element={
              <ProtectedRoute>
                <Planner />
              </ProtectedRoute>
            }
          />
          <Route
            path="/analytics"
            element={
              <ProtectedRoute>
                <Analytics />
              </ProtectedRoute>
            }
          />
          <Route
            path="/mentor"
            element={
              <ProtectedRoute>
                <AIMentor />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}

export default App;