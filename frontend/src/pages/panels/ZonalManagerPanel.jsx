/**
 * L2 — Zonal Manager Dashboard
 * Focus: Zone KPIs, regional manager rankings, cross-region comparison, zone reporting
 */
import { useState } from "react";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";
import { LineChartComponent, MultiLineChartComponent, BarChartComponent, PieChartComponent, MultiBarChartComponent } from "../../components/Charts";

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
  { name: "Sep", revenue: 58.1 },
  { name: "Oct", revenue: 63.4 },
  { name: "Nov", revenue: 69.2 },
  { name: "Dec", revenue: 74.5 },
];

// Chart data
const MOM_TREND_DETAILED = [
  { name: "Sep", revenue: 58.1, target: 70, orders: 196 },
  { name: "Oct", revenue: 63.4, target: 70, orders: 218 },
  { name: "Nov", revenue: 69.2, target: 70, orders: 235 },
  { name: "Dec", revenue: 74.5, target: 70, orders: 248 },
];

const REGION_PERFORMANCE = [
  { name: "Mumbai", revenue: 24.2, target: 28, orders: 88 },
  { name: "Pune", revenue: 18.5, target: 28, orders: 62 },
  { name: "Nashik", revenue: 17.3, target: 28, orders: 58 },
  { name: "Aurangabad", revenue: 14.5, target: 28, orders: 40 },
];

const REGION_DISTRIBUTION = [
  { name: "Mumbai", value: 88 },
  { name: "Pune", value: 62 },
  { name: "Nashik", value: 58 },
  { name: "Aurangabad", value: 40 },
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

      {/* Zone spotlights with charts */}
      <div style={s.twoCol}>
        <Card>
          <MultiLineChartComponent 
            data={MOM_TREND_DETAILED} 
            lines={["revenue", "target"]} 
            title="📈 Zone Monthly Trend"
            subtitle="Revenue vs target (₹ Lakhs)"
            height={280}
          />
        </Card>

        <Card>
          <PieChartComponent 
            data={REGION_DISTRIBUTION} 
            title="🎯 Orders by Region"
            subtitle="MTD order distribution"
            height={280}
          />
        </Card>
      </div>

      {/* Regional Comparison Charts */}
      <div style={s.twoCol}>
        <Card>
          <MultiBarChartComponent 
            data={REGION_PERFORMANCE} 
            bars={["revenue", "target"]} 
            title="📊 Region Performance Comparison"
            subtitle="Revenue vs target (₹ Lakhs)"
            height={280}
          />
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
