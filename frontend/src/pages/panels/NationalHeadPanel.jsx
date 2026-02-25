/**
 * L1 — National Sales Head Dashboard
 * Focus: Org-wide overview, zone rankings, quick admin access, strategic KPIs
 */
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";

const ORG_STATS = [
  { label: "Total Zones",     value: "3",       color: "#3b82f6" },
  { label: "Field Team",      value: "192",     color: "#10b981" },
  { label: "Org Revenue MTD", value: "₹2.14Cr", color: "#8b5cf6" },
  { label: "National Orders", value: "742",     color: "#f59e0b" },
];

const ZONES = [
  { name: "West Zone",  head: "Mohan Khanna",  revenue: "₹74.5L", target: "₹90L", pct: 83, regions: 4, reps: 64 },
  { name: "North Zone", head: "Anita Bose",    revenue: "₹81.2L", target: "₹90L", pct: 90, regions: 4, reps: 72 },
  { name: "South Zone", head: "Ranjit Pillai", revenue: "₹58.7L", target: "₹90L", pct: 65, regions: 3, reps: 56 },
];

const QUARTERLY = [
  { q: "Q1",  value: 5.2 },
  { q: "Q2",  value: 6.1 },
  { q: "Q3",  value: 5.8 },
  { q: "Q4*", value: 6.4 },
];

const QUICK_LINKS = [
  { label: "User Management",    icon: "👥", path: "/users",        color: "#3b82f6" },
  { label: "Role & Permissions", icon: "🔐", path: "/roles",        color: "#8b5cf6" },
  { label: "Audit Logs",         icon: "📋", path: "/audit",        color: "#f59e0b" },
  { label: "Organizations",      icon: "🏢", path: "/organizations", color: "#10b981" },
];

export default function NationalHeadPanel() {
  const navigate = useNavigate();
  const [announcementSent, setAnnouncementSent] = useState(false);
  const [announcement, setAnnouncement] = useState("");

  const handleAnnouncement = () => {
    if (!announcement.trim()) return;
    setAnnouncementSent(true);
    setAnnouncement("");
    setTimeout(() => setAnnouncementSent(false), 3000);
  };

  const topZone = [...ZONES].sort((a, b) => b.pct - a.pct)[0];

  return (
    <div>
      <StatRow stats={ORG_STATS} />

      {announcementSent && (
        <div style={s.toast}>📢 Announcement broadcast to all zones</div>
      )}

      {/* Top-level highlights */}
      <div style={s.twoCol}>
        <Card>
          <SectionTitle icon="🌍" title="National Revenue Overview" sub="Current FY quarterly trend (₹ Cr)" />
          <div style={{ display: "flex", alignItems: "flex-end", gap: 16, padding: "16px 8px", height: 120 }}>
            {QUARTERLY.map((q, i) => {
              const height = Math.round((q.value / 7) * 100);
              const isLatest = i === QUARTERLY.length - 1;
              return (
                <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center" }}>
                  <span style={{ fontSize: 11, fontWeight: isLatest ? 800 : 400, marginBottom: 4 }}>
                    ₹{q.value}Cr
                  </span>
                  <div style={{
                    width: "100%", height: `${height}px`,
                    background: isLatest ? "#8b5cf6" : "#c4b5fd",
                    borderRadius: "4px 4px 0 0",
                  }} />
                  <span style={{ fontSize: 12, marginTop: 4, color: "#6b7280" }}>{q.q}</span>
                </div>
              );
            })}
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8, marginTop: 12 }}>
            {[
              { l: "YTD Revenue",   v: "₹23.5Cr"  },
              { l: "Annual Target", v: "₹28Cr"    },
              { l: "Target %",      v: "84%"       },
            ].map((item, i) => (
              <div key={i} style={{ background: "#f5f3ff", borderRadius: 8, padding: "10px 12px", textAlign: "center" }}>
                <p style={{ fontSize: 11, color: "#888", margin: 0 }}>{item.l}</p>
                <p style={{ fontSize: 17, fontWeight: 800, margin: "4px 0 0" }}>{item.v}</p>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <SectionTitle icon="⚡" title="Quick Admin Access" />
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            {QUICK_LINKS.map((link, i) => (
              <button
                key={i}
                onClick={() => navigate(link.path)}
                style={{
                  display: "flex", flexDirection: "column", alignItems: "center",
                  padding: "18px 8px", borderRadius: 10,
                  background: link.color + "12", border: `1.5px solid ${link.color}30`,
                  cursor: "pointer", gap: 6,
                }}>
                <span style={{ fontSize: 24 }}>{link.icon}</span>
                <span style={{ fontSize: 12, fontWeight: 600, color: "#1a1a2e" }}>{link.label}</span>
              </button>
            ))}
          </div>
        </Card>
      </div>

      {/* Zone Rankings */}
      <Card style={{ marginTop: 20 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <SectionTitle icon="🗺️" title="Zone Performance Rankings" sub="Current month vs national target" />
          <Badge color="#8b5cf6">Best: {topZone.name} ({topZone.pct}%)</Badge>
        </div>
        {[...ZONES].sort((a, b) => b.pct - a.pct).map((z, i) => (
          <RankItem
            key={i}
            rank={i + 1}
            name={z.name}
            sub={`ZM: ${z.head} • ${z.regions} Regions • ${z.reps} Reps`}
            value={z.revenue}
            extra={
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <div style={{ ...s.bar, flex: 1 }}>
                  <div style={{
                    ...s.barFill,
                    width: `${z.pct}%`,
                    background: z.pct >= 80 ? "#10b981" : z.pct >= 60 ? "#f59e0b" : "#ef4444",
                  }} />
                </div>
                <Badge color={z.pct >= 80 ? "#10b981" : z.pct >= 60 ? "#f59e0b" : "#ef4444"}>
                  {z.pct}% of target
                </Badge>
              </div>
            }
          />
        ))}
      </Card>

      {/* Broadcast announcement */}
      <Card style={{ marginTop: 20 }}>
        <SectionTitle icon="📢" title="Broadcast Announcement" sub="Sent to all zonal, regional and area managers" />
        <div style={s.formBox}>
          <label style={s.formLabel}>Message</label>
          <textarea
            style={s.textarea}
            rows={3}
            placeholder="e.g. Q4 push: All teams to prioritize renewals this week..."
            value={announcement}
            onChange={e => setAnnouncement(e.target.value)}
          />
          <ActionBtn color="#8b5cf6" onClick={handleAnnouncement}>Send to All Zones</ActionBtn>
        </div>
      </Card>
    </div>
  );
}
