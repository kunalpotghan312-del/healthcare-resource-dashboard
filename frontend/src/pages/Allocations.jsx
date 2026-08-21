import { useEffect, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const STATUS_BADGE = {
  pending: { bg: "#fef3c7", color: "#92400e" },
  approved: { bg: "#dbeafe", color: "#1e40af" },
  rejected: { bg: "#fee2e2", color: "#991b1b" },
  fulfilled: { bg: "#d1fae5", color: "#065f46" },
};

export default function Allocations() {
  const [allocations, setAllocations] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ patient_id: "", resource_id: "", quantity: 1, justification: "" });
  const [error, setError] = useState("");
  const { user } = useAuth();
  const canDecide = user.role === "admin" || user.role === "manager";

  const load = async () => {
    setLoading(true);
    const params = statusFilter ? { status: statusFilter } : {};
    const res = await api.get("/allocations", { params });
    setAllocations(res.data);
    setLoading(false);
  };

  useEffect(() => { load(); }, [statusFilter]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/allocations", {
        patient_id: Number(form.patient_id),
        resource_id: Number(form.resource_id),
        quantity: Number(form.quantity),
        justification: form.justification,
      });
      setForm({ patient_id: "", resource_id: "", quantity: 1, justification: "" });
      setShowForm(false);
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to create allocation request");
    }
  };

  const handleDecision = async (id, action) => {
    try {
      await api.patch(`/allocations/${id}/${action}`, {});
      load();
    } catch (err) {
      alert(err.response?.data?.error || `Failed to ${action}`);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>Allocation Requests</h2>
        <button onClick={() => setShowForm(!showForm)} style={styles.addBtn}>
          {showForm ? "Cancel" : "+ New Request"}
        </button>
      </div>

      <div style={{ margin: "12px 0" }}>
        <label>Filter: </label>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} style={styles.input}>
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="fulfilled">Fulfilled</option>
        </select>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={styles.form}>
          {error && <div style={styles.error}>{error}</div>}
          <input placeholder="Patient ID" value={form.patient_id} onChange={(e) => setForm({ ...form, patient_id: e.target.value })} style={styles.input} required />
          <input placeholder="Resource ID" value={form.resource_id} onChange={(e) => setForm({ ...form, resource_id: e.target.value })} style={styles.input} required />
          <input placeholder="Quantity" type="number" min="1" value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} style={styles.input} required />
          <input placeholder="Justification" value={form.justification} onChange={(e) => setForm({ ...form, justification: e.target.value })} style={{ ...styles.input, minWidth: 220 }} />
          <button type="submit" style={styles.submitBtn}>Submit Request</button>
        </form>
      )}

      {loading ? <p>Loading...</p> : (
        <table style={styles.table}>
          <thead>
            <tr>
              <th>ID</th><th>Patient</th><th>Resource</th><th>Qty</th><th>Status</th><th>Requested</th>
              {canDecide && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {allocations.map((a) => {
              const badge = STATUS_BADGE[a.status] || {};
              return (
                <tr key={a.id}>
                  <td>{a.id}</td>
                  <td>{a.patient_id}</td>
                  <td>{a.resource_id}</td>
                  <td>{a.quantity}</td>
                  <td>
                    <span style={{ background: badge.bg, color: badge.color, padding: "2px 8px", borderRadius: 12, fontSize: 12 }}>
                      {a.status}
                    </span>
                  </td>
                  <td>{new Date(a.requested_at).toLocaleString()}</td>
                  {canDecide && (
                    <td style={{ display: "flex", gap: 6 }}>
                      {a.status === "pending" && (
                        <>
                          <button onClick={() => handleDecision(a.id, "approve")} style={styles.approveBtn}>Approve</button>
                          <button onClick={() => handleDecision(a.id, "reject")} style={styles.rejectBtn}>Reject</button>
                        </>
                      )}
                      {a.status === "approved" && (
                        <button onClick={() => handleDecision(a.id, "release")} style={styles.releaseBtn}>Release</button>
                      )}
                    </td>
                  )}
                </tr>
              );
            })}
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
  approveBtn: { background: "#16a34a", color: "#fff", border: "none", padding: "4px 8px", borderRadius: 4, cursor: "pointer", fontSize: 12 },
  rejectBtn: { background: "#dc2626", color: "#fff", border: "none", padding: "4px 8px", borderRadius: 4, cursor: "pointer", fontSize: 12 },
  releaseBtn: { background: "#7c3aed", color: "#fff", border: "none", padding: "4px 8px", borderRadius: 4, cursor: "pointer", fontSize: 12 },
};