import { useEffect, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

export default function Resources() {
  const [resources, setResources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ department_id: "", type: "bed", name: "", total_capacity: "", threshold_min: "" });
  const [error, setError] = useState("");
  const { user } = useAuth();

  const canManage = user.role === "admin" || user.role === "manager";

  const load = async () => {
    setLoading(true);
    const res = await api.get("/resources");
    setResources(res.data);
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/resources", {
        department_id: Number(form.department_id),
        type: form.type,
        name: form.name,
        total_capacity: Number(form.total_capacity),
        threshold_min: Number(form.threshold_min) || 0,
      });
      setForm({ department_id: "", type: "bed", name: "", total_capacity: "", threshold_min: "" });
      setShowForm(false);
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to create resource");
    }
  };

  if (loading) return <div style={{ padding: 24 }}>Loading resources...</div>;

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>Resources</h2>
        {canManage && (
          <button onClick={() => setShowForm(!showForm)} style={styles.addBtn}>
            {showForm ? "Cancel" : "+ Add Resource"}
          </button>
        )}
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={styles.form}>
          {error && <div style={styles.error}>{error}</div>}
          <input placeholder="Department ID" value={form.department_id} onChange={(e) => setForm({ ...form, department_id: e.target.value })} style={styles.input} required />
          <select value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })} style={styles.input}>
            <option value="bed">Bed</option>
            <option value="staff">Staff</option>
            <option value="equipment">Equipment</option>
            <option value="ambulance">Ambulance</option>
          </select>
          <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} style={styles.input} required />
          <input placeholder="Total Capacity" type="number" value={form.total_capacity} onChange={(e) => setForm({ ...form, total_capacity: e.target.value })} style={styles.input} required />
          <input placeholder="Alert Threshold" type="number" value={form.threshold_min} onChange={(e) => setForm({ ...form, threshold_min: e.target.value })} style={styles.input} />
          <button type="submit" style={styles.submitBtn}>Create</button>
        </form>
      )}

      <table style={styles.table}>
        <thead>
          <tr>
            <th>Name</th><th>Type</th><th>Dept ID</th><th>Total</th><th>Available</th><th>Utilization %</th>
          </tr>
        </thead>
        <tbody>
          {resources.map((r) => (
            <tr key={r.id}>
              <td>{r.name}</td>
              <td>{r.type}</td>
              <td>{r.department_id}</td>
              <td>{r.total_capacity}</td>
              <td style={{ color: r.available_capacity <= r.threshold_min ? "#b91c1c" : "inherit", fontWeight: r.available_capacity <= r.threshold_min ? 700 : 400 }}>
                {r.available_capacity}
              </td>
              <td>{r.utilization_pct}%</td>
            </tr>
          ))}
        </tbody>
      </table>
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