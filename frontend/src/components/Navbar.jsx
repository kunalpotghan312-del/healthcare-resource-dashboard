import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  if (!user) return null;

  return (
    <nav style={styles.nav}>
      <div style={styles.left}>
        <span style={styles.brand}>Healthcare Resource Dashboard</span>
        <Link to="/" style={styles.link}>Dashboard</Link>
        <Link to="/resources" style={styles.link}>Resources</Link>
        <Link to="/patients" style={styles.link}>Patients</Link>
        <Link to="/allocations" style={styles.link}>Allocations</Link>
      </div>
      <div style={styles.right}>
        <span style={styles.user}>{user.name} ({user.role})</span>
        <button onClick={handleLogout} style={styles.button}>Logout</button>
      </div>
    </nav>
  );
}

const styles = {
  nav: { display: "flex", justifyContent: "space-between", alignItems: "center", padding: "12px 24px", background: "#1e293b", color: "#fff" },
  left: { display: "flex", alignItems: "center", gap: 20 },
  brand: { fontWeight: 700, marginRight: 12 },
  link: { color: "#cbd5e1", textDecoration: "none" },
  right: { display: "flex", alignItems: "center", gap: 12 },
  user: { fontSize: 14 },
  button: { background: "#dc2626", color: "#fff", border: "none", padding: "6px 12px", borderRadius: 4, cursor: "pointer" },
};