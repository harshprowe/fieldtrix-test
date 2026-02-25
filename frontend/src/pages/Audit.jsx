import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { apiListAudit } from "../api/users";

export default function AuditPage() {
  const [logs, setLogs]      = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]    = useState("");

  useEffect(() => {
    apiListAudit({ per_page: 50 })
      .then(({ data }) => setLogs(data.data.logs))
      .catch((e) => setError(e.response?.data?.message || "Failed to load audit logs."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <Navbar />
      <main style={styles.main}>
        <h2 style={{ marginBottom: 24 }}>Audit Log</h2>

        {error   && <p style={styles.error}>{error}</p>}
        {loading && <p>Loading…</p>}

        {!loading && (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  {["Timestamp", "Action", "Entity", "Entity ID", "User"].map((h) => (
                    <th key={h} style={styles.th}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} style={styles.tr}>
                    <td style={styles.td}>{new Date(log.created_at).toLocaleString()}</td>
                    <td style={styles.td}>
                      <span style={{ ...styles.actionBadge, ...actionColor(log.action) }}>
                        {log.action}
                      </span>
                    </td>
                    <td style={styles.td}>{log.entity_type}</td>
                    <td style={{ ...styles.td, fontFamily: "monospace", fontSize: 12 }}>{log.entity_id.slice(0, 8)}…</td>
                    <td style={styles.td}>{log.user_id ? log.user_id.slice(0, 8) + "…" : "System"}</td>
                  </tr>
                ))}
                {logs.length === 0 && (
                  <tr><td colSpan={5} style={{ ...styles.td, textAlign: "center", color: "#aaa" }}>No audit records yet.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </>
  );
}

function actionColor(action) {
  const map = { CREATE: { background: "#dcfce7", color: "#15803d" }, UPDATE: { background: "#fef9c3", color: "#854d0e" }, DELETE: { background: "#fee2e2", color: "#dc2626" } };
  return map[action] || {};
}

const styles = {
  main:      { maxWidth: 1100, margin: "32px auto", padding: "0 24px" },
  error:     { color: "#dc2626", marginBottom: 12 },
  tableWrap: { overflowX: "auto", background: "#fff", borderRadius: 12, boxShadow: "0 2px 12px rgba(0,0,0,.07)" },
  table:     { width: "100%", borderCollapse: "collapse" },
  th:        { padding: "12px 16px", textAlign: "left", fontSize: 12, fontWeight: 600, color: "#888", textTransform: "uppercase", borderBottom: "1px solid #f0f0f0" },
  tr:        { borderBottom: "1px solid #f8f8f8" },
  td:        { padding: "12px 16px", fontSize: 14 },
  actionBadge: { padding: "2px 8px", borderRadius: 8, fontSize: 12, fontWeight: 600 },
};
