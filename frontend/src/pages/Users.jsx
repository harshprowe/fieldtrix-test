import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import RoleGuard from "../components/RoleGuard";
import { useAuth } from "../context/AuthContext";
import { apiListUsers, apiDeleteUser } from "../api/users";

export default function UsersPage() {
  const { can }              = useAuth();
  const [users, setUsers]    = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]    = useState("");

  const load = () => {
    setLoading(true);
    apiListUsers()
      .then(({ data }) => setUsers(data.data.users))
      .catch((e) => setError(e.response?.data?.message || "Failed to load users."))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const deactivate = async (id) => {
    if (!window.confirm("Deactivate this user?")) return;
    try {
      await apiDeleteUser(id);
      load();
    } catch (e) {
      alert(e.response?.data?.message || "Failed.");
    }
  };

  return (
    <>
      <Navbar />
      <main style={styles.main}>
        <div style={styles.header}>
          <h2>Users</h2>
          <RoleGuard permission="user:create">
            <button style={styles.btn}>+ Invite User</button>
          </RoleGuard>
        </div>

        {error   && <p style={styles.error}>{error}</p>}
        {loading && <p>Loading…</p>}

        {!loading && (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  {["Name", "Email", "Role", "Status", "Actions"].map((h) => (
                    <th key={h} style={styles.th}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} style={styles.tr}>
                    <td style={styles.td}>{u.full_name}</td>
                    <td style={styles.td}>{u.email}</td>
                    <td style={styles.td}>
                      <span style={styles.roleBadge}>{u.role?.name}</span>
                    </td>
                    <td style={styles.td}>
                      <span style={{ ...styles.statusBadge, background: u.is_active ? "#dcfce7" : "#fee2e2", color: u.is_active ? "#16a34a" : "#dc2626" }}>
                        {u.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td style={styles.td}>
                      <RoleGuard permission="user:delete">
                        {u.is_active && (
                          <button onClick={() => deactivate(u.id)} style={styles.dangerBtn}>
                            Deactivate
                          </button>
                        )}
                      </RoleGuard>
                    </td>
                  </tr>
                ))}
                {users.length === 0 && (
                  <tr><td colSpan={5} style={{ ...styles.td, textAlign: "center", color: "#aaa" }}>No users found.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </>
  );
}

const styles = {
  main:       { maxWidth: 1100, margin: "32px auto", padding: "0 24px" },
  header:     { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 },
  btn:        { background: "#1a1a2e", color: "#fff", border: "none", padding: "9px 18px", borderRadius: 8, cursor: "pointer", fontSize: 14 },
  error:      { color: "#dc2626", marginBottom: 12 },
  tableWrap:  { overflowX: "auto", background: "#fff", borderRadius: 12, boxShadow: "0 2px 12px rgba(0,0,0,.07)" },
  table:      { width: "100%", borderCollapse: "collapse" },
  th:         { padding: "12px 16px", textAlign: "left", fontSize: 12, fontWeight: 600, color: "#888", textTransform: "uppercase", borderBottom: "1px solid #f0f0f0" },
  tr:         { borderBottom: "1px solid #f8f8f8" },
  td:         { padding: "12px 16px", fontSize: 14 },
  roleBadge:  { background: "#eff6ff", color: "#1d4ed8", padding: "2px 8px", borderRadius: 8, fontSize: 12 },
  statusBadge:{ padding: "2px 8px", borderRadius: 8, fontSize: 12 },
  dangerBtn:  { background: "#fee2e2", color: "#dc2626", border: "none", padding: "5px 10px", borderRadius: 6, cursor: "pointer", fontSize: 12 },
};
