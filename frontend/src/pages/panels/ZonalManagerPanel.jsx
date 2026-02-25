/**
 * L2 — Zonal Manager Dashboard
 * Focus: Zone KPIs, regional manager rankings, cross-region comparison, zone reporting
 */
import { useState } from "react";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";

const ZONE_STATS = [
  { label: "Regions",        value: "4",      color: "#3b82f6" },
  { label: "Total Field Rep", value: "64",    color: "#10b981" },
  { label: "Zone Revenue",   value: "₹74.5L", color: "#8b5cf6" },
  { label: "MTD Orders",     value: "248",    color: "#f59e0b" },
];

const REGIONS = [
  { name: "Mumbai Region",  manager: "Deepak Verma",  revenue: "₹24.2L", target: "₹28L", orders: 88, pct: 86 },
  { name: "Pune Region",    manager: "Kavita Shah",   revenue: "₹18.5L", target: "₹28L", orders: 62, pct: 66 },
  { name: "Nashik Region",  manager: "Suresh Patil",  revenue: "₹17.3L", target: "₹28L", orders: 58, pct: 62 },
  { name: "Aurangabad Region", manager: "Meena Jain", revenue: "₹14.5L", target: "₹28L", orders: 40, pct: 52 },
];

const MOM_TREND = [
  { month: "Sep", revenue: 58.1 },
  { month: "Oct", revenue: 63.4 },
  { month: "Nov", revenue: 69.2 },
  { month: "Dec", revenue: 74.5 },
];

export default function ZonalManagerPanel() {
  const [selectedRegion, setSelectedRegion] = useState(null);
  const [reportSent, setReportSent] = useState(false);

  const top = [...REGIONS].sort((a, b) => b.pct - a.pct)[0];
  const bottom = [...REGIONS].sort((a, b) => a.pct - b.pct)[0];

  return (
    <div>
      <StatRow stats={ZONE_STATS} />

      {reportSent && <div style={s.toast}>✅ Zonal summary report submitted to National Head</div>}

      {/* Zone spotlights */}
      <div style={s.twoCol}>
        <Card>
          <SectionTitle icon="📈" title="Zone Month-on-Month Trend" sub="Revenue in ₹ Lakhs" />
          <div style={{ display: "flex", alignItems: "flex-end", gap: 12, padding: "16px 8px", height: 120 }}>
            {MOM_TREND.map((m, i) => {
              const height = Math.round((m.revenue / 80) * 100);
              const isLatest = i === MOM_TREND.length - 1;
              return (
                <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center" }}>
                  <span style={{ fontSize: 11, fontWeight: isLatest ? 800 : 400, marginBottom: 4 }}>
                    ₹{m.revenue}L
                  </span>
                  <div style={{
                    width: "100%", height: `${height}px`,
                    background: isLatest ? "#3b82f6" : "#bfdbfe",
                    borderRadius: "4px 4px 0 0",
                    transition: "height 0.3s ease",
                  }} />
                  <span style={{ fontSize: 12, marginTop: 4, color: "#6b7280" }}>{m.month}</span>
                </div>
              );
            })}
          </div>
          <p style={{ fontSize: 12, color: "#9ca3af", margin: "8px 0 0" }}>
            Growth: +7.6% vs last month
          </p>
        </Card>

        <Card>
          <SectionTitle icon="🏆" title="Best Region" sub={`${top.name}`} />
          <div style={{ padding: "8px 0 12px" }}>
            <p style={{ fontSize: 14, color: "#6b7280", margin: "0 0 4px" }}>Regional Manager</p>
            <p style={{ fontSize: 16, fontWeight: 700, margin: 0 }}>{top.manager}</p>
            <Badge color="#10b981" style={{ marginTop: 6 }}>🥇 Leading Zone</Badge>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginTop: 14 }}>
              {[
                { l: "Revenue MTD", v: top.revenue },
                { l: "Target %",    v: `${top.pct}%` },
                { l: "Orders",      v: top.orders   },
                { l: "Target",      v: top.target   },
              ].map((item, i) => (
                <div key={i} style={{ background: "#f0fdf4", borderRadius: 8, padding: "8px 12px" }}>
                  <p style={{ fontSize: 11, color: "#888", margin: 0 }}>{item.l}</p>
                  <p style={{ fontSize: 16, fontWeight: 700, margin: "2px 0 0" }}>{item.v}</p>
                </div>
              ))}
            </div>
          </div>

          <div style={{ borderTop: "1px solid #f3f4f6", paddingTop: 12, marginTop: 4 }}>
            <p style={{ fontSize: 13, color: "#ef4444", fontWeight: 600, margin: "0 0 4px" }}>
              ⚠️ Needs Focus: {bottom.name}
            </p>
            <p style={{ fontSize: 12, color: "#9ca3af", margin: 0 }}>
              {bottom.manager} — {bottom.pct}% of target ({bottom.revenue} / {bottom.target})
            </p>
          </div>
        </Card>
      </div>

      {/* Regional Rankings table */}
      <Card style={{ marginTop: 20 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <SectionTitle icon="📋" title="Regional Performance Rankings" />
          <ActionBtn color="#8b5cf6" onClick={() => { setReportSent(true); setTimeout(() => setReportSent(false), 2500); }}>
            Submit Zone Report
          </ActionBtn>
        </div>
        {[...REGIONS].sort((a, b) => b.pct - a.pct).map((r, i) => (
          <RankItem
            key={i}
            rank={i + 1}
            name={r.name}
            sub={`RM: ${r.manager} • Orders: ${r.orders}`}
            value={r.revenue}
            extra={
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <div style={{ ...s.bar, flex: 1 }}>
                  <div style={{
                    ...s.barFill,
                    width: `${r.pct}%`,
                    background: r.pct >= 75 ? "#10b981" : r.pct >= 55 ? "#f59e0b" : "#ef4444",
                  }} />
                </div>
                <Badge color={r.pct >= 75 ? "#10b981" : r.pct >= 55 ? "#f59e0b" : "#ef4444"}>
                  {r.pct}%
                </Badge>
              </div>
            }
            onClick={() => setSelectedRegion(selectedRegion === r.name ? null : r.name)}
          />
        ))}
      </Card>
    </div>
  );
}
