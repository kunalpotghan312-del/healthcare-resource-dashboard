import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <form onSubmit={handleSubmit} style={styles.form}>
        <h2>Healthcare Resource Dashboard</h2>
        <p style={{ color: "#64748b", marginBottom: 20 }}>Sign in to continue</p>
        {error && <div style={styles.error}>{error}</div>}
        <label style={styles.label}>Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          style={styles.input}
          required
        />
        <label style={styles.label}>Password</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={styles.input}
          required
        />
        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Signing in..." : "Sign In"}
        </button>
      </form>
    </div>
  );
}

const styles = {
  container: { display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", background: "#f1f5f9" },
  form: { background: "#fff", padding: 32, borderRadius: 8, width: 340, boxShadow: "0 2px 8px rgba(0,0,0,0.08)" },
  label: { display: "block", fontSize: 13, marginBottom: 4, marginTop: 12, color: "#334155" },
  input: { width: "100%", padding: 8, border: "1px solid #cbd5e1", borderRadius: 4, boxSizing: "border-box" },
  button: { width: "100%", marginTop: 20, padding: 10, background: "#2563eb", color: "#fff", border: "none", borderRadius: 4, cursor: "pointer" },
  error: { background: "#fee2e2", color: "#b91c1c", padding: 8, borderRadius: 4, marginBottom: 12, fontSize: 14 },
};