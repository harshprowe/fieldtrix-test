import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import Navbar from "../components/Navbar";
import Chatbot from "../components/Chatbot";
import NationalHeadPanel    from "./panels/NationalHeadPanel";
import ZonalManagerPanel    from "./panels/ZonalManagerPanel";
import RegionalManagerPanel from "./panels/RegionalManagerPanel";
import AreaManagerPanel     from "./panels/AreaManagerPanel";
import SalesRepPanel        from "./panels/SalesRepPanel";

const LEVEL_META = {
  1: { label: "National Sales Head",    color: "#8b5cf6", icon: "🏛️" },
  2: { label: "Zonal Manager",          color: "#3b82f6", icon: "🗺️" },
  3: { label: "Regional Manager",       color: "#10b981", icon: "📍" },
  4: { label: "Area Sales Manager",     color: "#f59e0b", icon: "👥" },
  5: { label: "Territory Sales Officer",color: "#ef4444", icon: "🏃" },
};

export default function Dashboard() {
  const { user } = useAuth();
  const level = user?.role?.level;
  const meta  = LEVEL_META[level] ?? {};
  const [activeTab, setActiveTab] = useState("dashboard");

  const PANEL = {
    1: <NationalHeadPanel />,
    2: <ZonalManagerPanel />,
    3: <RegionalManagerPanel />,
    4: <AreaManagerPanel />,
    5: <SalesRepPanel />,
  };

  return (
    <>
      <Navbar />
      <main style={styles.main}>
        {/* Header */}
        <div style={styles.headerRow}>
          <div>
            <h2 style={styles.heading}>
              {meta.icon} &nbsp;Welcome, {user?.first_name}
            </h2>
            <p style={styles.sub}>
              <span style={{ ...styles.roleBadge, background: meta.color + "18", color: meta.color }}>
                {meta.label}
              </span>
              &nbsp;&nbsp;{user?.organization?.name ?? ""}
            </p>
          </div>

          {/* Tab Switcher */}
          <div style={styles.tabs}>
            <button
              style={{
                ...styles.tab,
                ...(activeTab === "dashboard" && styles.tabActive)
              }}
              onClick={() => setActiveTab("dashboard")}
            >
              📊 Dashboard
            </button>
            <button
              style={{
                ...styles.tab,
                ...(activeTab === "chatbot" && styles.tabActive)
              }}
              onClick={() => setActiveTab("chatbot")}
            >
              🤖 AI Assistant
            </button>
          </div>
        </div>

        {/* Content */}
        {activeTab === "dashboard" ? (
          level ? PANEL[level] : (
            <p style={{ color: "#888", marginTop: 32 }}>Loading dashboard…</p>
          )
        ) : (
          <Chatbot />
        )}
      </main>
    </>
  );
}

const styles = {
  main:      { maxWidth: 1160, margin: "32px auto", padding: "0 24px" },
  headerRow: { display: "flex", justifyContent: "space-between", alignItems: "flex-start",
               marginBottom: 28 },
  heading:   { fontSize: 26, fontWeight: 700, margin: 0, color: "#1a1a2e" },
  sub:       { color: "#666", marginTop: 8, display: "flex", alignItems: "center", gap: 8 },
  roleBadge: { padding: "3px 10px", borderRadius: 99, fontSize: 12, fontWeight: 700 },
  tabs:      { display: "flex", gap: 8 },
  tab: {
    padding: "10px 20px",
    fontSize: 14,
    fontWeight: 600,
    background: "#f3f4f6",
    color: "#6b7280",
    border: "1px solid #e5e7eb",
    borderRadius: 8,
    cursor: "pointer",
    transition: "all 0.2s",
    fontFamily: "inherit"
  },
  tabActive: {
    background: "#667eea",
    color: "#fff",
    borderColor: "#667eea"
  }
};
