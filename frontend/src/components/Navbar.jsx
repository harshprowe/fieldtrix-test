/**
 * Navbar — role-aware navigation with organization context.
 * Menu items that require permissions the user doesn't have are simply not rendered.
 * Displays current organization to help users identify cross-org data isolation.
 */
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useOrgName } from "../hooks/useOrgName";
import RoleGuard from "./RoleGuard";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { orgName, loading: orgLoading } = useOrgName(user?.org_id);
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <nav style={styles.nav}>
      <span style={styles.brand}>Fieldtrix</span>

      <div style={styles.links}>
        <Link to="/dashboard" style={styles.link}>Dashboard</Link>

        {/* Visible to levels 1-3 */}
        <RoleGuard maxLevel={3}>
          <Link to="/users" style={styles.link}>Users</Link>
        </RoleGuard>

        {/* Visible to levels 1-3 */}
        <RoleGuard maxLevel={3}>
          <Link to="/audit" style={styles.link}>Audit Log</Link>
        </RoleGuard>

        {/* Visible only to NSH (level 1) */}
        <RoleGuard maxLevel={1}>
          <Link to="/settings" style={styles.link}>Settings</Link>
        </RoleGuard>
      </div>

      <div style={styles.right}>
        {/* Organization context badge */}
        {orgName && (
          <span style={styles.orgBadge} title={`Organization: ${orgName}`}>
            🏢 {orgName}
          </span>
        )}
        
        <span style={styles.userInfo}>
          {user?.full_name} &nbsp;
          <span style={styles.badge}>{user?.role?.name}</span>
        </span>
        <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
      </div>
    </nav>
  );
}

const styles = {
  nav:       { display: "flex", alignItems: "center", padding: "0 24px", height: 56, background: "#1a1a2e", color: "#fff", gap: 24 },
  brand:     { fontWeight: 700, fontSize: 20, marginRight: 16, letterSpacing: 1 },
  links:     { display: "flex", gap: 16, flex: 1 },
  link:      { color: "#ccd6f6", fontSize: 14, padding: "4px 8px", borderRadius: 4, transition: "background .2s" },
  right:     { display: "flex", alignItems: "center", gap: 16 },
  orgBadge:  { background: "#16213e", padding: "4px 12px", borderRadius: 6, fontSize: 12, color: "#00d4ff", border: "1px solid #00d4ff", fontWeight: 500 },
  userInfo:  { fontSize: 13, color: "#a8b2d8" },
  badge:     { background: "#0f3460", padding: "2px 8px", borderRadius: 10, fontSize: 11 },
  logoutBtn: { background: "#e94560", color: "#fff", border: "none", padding: "6px 14px", borderRadius: 6, cursor: "pointer", fontSize: 13 },
};
