import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="navbar">
      <Link to="/" className="logo">PREPX</Link>
      <div className="nav-links">
        <a href="/">Home</a>
        <a href="/#features">Features</a>
        <a href="/#careers">Career Paths</a>
        <a href="/#how-it-works">How It Works</a>
        <a href="/#sdg4">SDG 4</a>
      </div>
      <div className="nav-buttons">
        <Link to="/login" className="btn">Login</Link>
        <Link to="/register" className="btn btn-primary">Get Started</Link>
      </div>
    </nav>
  );
}

export default Navbar;