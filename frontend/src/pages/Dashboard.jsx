import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from "recharts";
import api from "../api/axios";

const STATUS_COLORS = { pending: "#f59e0b", approved: "#3b82f6", rejected: "#ef4444", fulfilled: "#10b981" };

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [utilization, setUtilization] = useState([]);
  const [statusCounts, setStatusCounts] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [summaryRes, utilRes, statusRes, alertsRes] = await Promise.all([
          api.get("/dashboard/summary"),
          api.get("/dashboard/utilization"),
          api.get("/dashboard/allocations/status-counts"),
          api.get("/dashboard/alerts"),
        ]);
        setSummary(summaryRes.data);
        setUtilization(utilRes.data);
        setStatusCounts(statusRes.data);
        setAlerts(alertsRes.data);
      } catch (err) {
        setError("Failed to load dashboard data");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <div style={{ padding: 24 }}>Loading dashboard...</div>;
  if (error) return <div style={{ padding: 24, color: "#b91c1c" }}>{error}</div>;

  const pieData = statusCounts
    ? Object.entries(statusCounts).map(([status, count]) => ({ name: status, value: count }))
    : [];

  return (
    <div style={{ padding: 24 }}>
      <h2>Dashboard</h2>

      <div style={styles.cardRow}>
        <SummaryCard label="Patients Admitted" value={summary.patients_admitted} />
        <SummaryCard label="Total Resources" value={summary.total_resources} />
        <SummaryCard label="Pending Requests" value={summary.pending_allocation_requests} highlight={summary.pending_allocation_requests > 0} />
        <SummaryCard label="Active Alerts" value={summary.active_alerts} highlight={summary.active_alerts > 0} danger />
      </div>

      <div style={styles.chartRow}>
        <div style={styles.chartBox}>
          <h3>Avg Utilization by Department</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={utilization}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="department_name" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Bar dataKey="avg_utilization_pct" fill="#2563eb" name="Utilization %" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={styles.chartBox}>
          <h3>Allocation Requests by Status</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label>
                {pieData.map((entry, idx) => (
                  <Cell key={idx} fill={STATUS_COLORS[entry.name] || "#94a3b8"} />
                ))}
              </Pie>
              <Legend />
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={styles.alertsBox}>
        <h3>Active Alerts</h3>
        {alerts.length === 0 ? (
          <p style={{ color: "#64748b" }}>No active alerts.</p>
        ) : (
          <ul style={{ paddingLeft: 18 }}>
            {alerts.map((a) => (
              <li key={a.id} style={{ color: a.severity === "critical" ? "#b91c1c" : "#b45309", marginBottom: 6 }}>
                <strong>{a.severity.toUpperCase()}</strong> — {a.message}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function SummaryCard({ label, value, highlight, danger }) {
  return (
    <div style={{ ...styles.card, borderLeft: `4px solid ${highlight ? (danger ? "#ef4444" : "#f59e0b") : "#2563eb"}` }}>
      <div style={styles.cardValue}>{value}</div>
      <div style={styles.cardLabel}>{label}</div>
    </div>
  );
}

const styles = {
  cardRow: { display: "flex", gap: 16, marginBottom: 24 },
  card: { flex: 1, background: "#fff", padding: 16, borderRadius: 8, boxShadow: "0 1px 3px rgba(0,0,0,0.1)" },
  cardValue: { fontSize: 28, fontWeight: 700 },
  cardLabel: { fontSize: 13, color: "#64748b", marginTop: 4 },
  chartRow: { display: "flex", gap: 16, marginBottom: 24, flexWrap: "wrap" },
  chartBox: { flex: 1, minWidth: 380, background: "#fff", padding: 16, borderRadius: 8, boxShadow: "0 1px 3px rgba(0,0,0,0.1)" },
  alertsBox: { background: "#fff", padding: 16, borderRadius: 8, boxShadow: "0 1px 3px rgba(0,0,0,0.1)" },
};