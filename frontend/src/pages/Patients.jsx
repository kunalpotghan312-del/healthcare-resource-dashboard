import { useEffect, useState } from "react";
import api from "../api/axios";

export default function Patients() {
  const [patients, setPatients] = useState([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", age: "", gender: "male", department_id: "", condition_severity: "moderate" });
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    const params = filter ? { status: filter } : {};
    const res = await api.get("/patients", { params });
    setPatients(res.data);
    setLoading(false);
  };

  useEffect(() => { load(); }, [filter]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/patients", {
        name: form.name,
        age: Number(form.age),
        gender: form.gender,
        department_id: Number(form.department_id),
        condition_severity: form.condition_severity,
      });
      setForm({ name: "", age: "", gender: "male", department_id: "", condition_severity: "moderate" });
      setShowForm(false);
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to create patient");
    }
  };

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>Patients</h2>
        <button onClick={() => setShowForm(!showForm)} style={styles.addBtn}>
          {showForm ? "Cancel" : "+ Add Patient"}
        </button>
      </div>

      <div style={{ margin: "12px 0" }}>
        <label>Filter: </label>
        <select value={filter} onChange={(e) => setFilter(e.target.value)} style={styles.input}>
          <option value="">All</option>
          <option value="admitted">Admitted</option>
          <option value="discharged">Discharged</option>
        </select>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={styles.form}>
          {error && <div style={styles.error}>{error}</div>}
          <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} style={styles.input} required />
          <input placeholder="Age" type="number" value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} style={styles.input} required />
          <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })} style={styles.input}>
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>
          <input placeholder="Department ID" value={form.department_id} onChange={(e) => setForm({ ...form, department_id: e.target.value })} style={styles.input} required />
          <select value={form.condition_severity} onChange={(e) => setForm({ ...form, condition_severity: e.target.value })} style={styles.input}>
            <option value="low">Low</option>
            <option value="moderate">Moderate</option>
            <option value="critical">Critical</option>
          </select>
          <button type="submit" style={styles.submitBtn}>Create</button>
        </form>
      )}

      {loading ? <p>Loading...</p> : (
        <table style={styles.table}>
          <thead>
            <tr><th>Name</th><th>Age</th><th>Gender</th><th>Dept ID</th><th>Status</th><th>Severity</th></tr>
          </thead>
          <tbody>
            {patients.map((p) => (
              <tr key={p.id}>
                <td>{p.name}</td>
                <td>{p.age}</td>
                <td>{p.gender}</td>
                <td>{p.department_id}</td>
                <td>{p.status}</td>
                <td style={{ color: p.condition_severity === "critical" ? "#b91c1c" : "inherit" }}>{p.condition_severity}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

const styles = {
  addBtn: { background: "#2563eb", color: "#fff", border: "none", padding: "8px 14px", borderRadius: 4, cursor: "pointer" },
  form: { background: "#fff", padding: 16, borderRadius: 8, margin: "16px 0", display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" },
  input: { padding: 8, border: "1px solid #cbd5e1", borderRadius: 4 },
  submitBtn: { background: "#16a34a", color: "#fff", border: "none", padding: "8px 14px", borderRadius: 4, cursor: "pointer" },
  error: { width: "100%", background: "#fee2e2", color: "#b91c1c", padding: 8, borderRadius: 4 },
  table: { width: "100%", borderCollapse: "collapse", marginTop: 16, background: "#fff" },
};