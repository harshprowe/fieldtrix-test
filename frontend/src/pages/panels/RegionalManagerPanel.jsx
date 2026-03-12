/**
 * L3 — Regional Manager Dashboard
 * Focus: Area-wise performance, underperforming areas, region KPIs, alerts
 */
import { useState } from "react";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";
import { LineChartComponent, BarChartComponent, PieChartComponent, MultiBarChartComponent } from "../../components/Charts";

const REGION_STATS = [
  { label: "Area Managers",  value: "4",      color: "#3b82f6" },
  { label: "Field Reps",     value: "16",     color: "#10b981" },
  { label: "Region Revenue", value: "₹18.4L", color: "#8b5cf6" },
  { label: "MTD Orders",     value: "62",     color: "#f59e0b" },
];

const AREA_PERFORMANCE = [
  { area: "Mumbai Central",  manager: "Rahul Desai",   revenue: "₹5.8L", target: "₹7L", orders: 22, calls: 86, pct: 83 },
  { area: "Thane District",  manager: "Sneha Kothari", revenue: "₹4.2L", target: "₹7L", orders: 18, calls: 72, pct: 60 },
  { area: "Navi Mumbai",     manager: "Kiran Rao",     revenue: "₹5.1L", target: "₹7L", orders: 14, calls: 65, pct: 73 },
  { area: "Kalyan Zone",     manager: "Amit Joshi",    revenue: "₹3.3L", target: "₹7L", orders: 8,  calls: 48, pct: 47 },
];

const ALERTS = [
  { type: "underperformance", area: "Kalyan Zone",   msg: "Only 47% of monthly target achieved, 2 weeks remaining." },
  { type: "absence",          area: "Thane District", msg: "3 field reps absent today with no advance approval." },
  { type: "goal",             area: "Mumbai Central", msg: "On track to exceed monthly revenue goal by ~18%." },
];

const ALERT_COLORS = { underperformance: "#ef4444", absence: "#f59e0b", goal: "#10b981" };
const ALERT_ICONS  = { underperformance: "🔴", absence: "🟡", goal: "🟢" };

// Chart data
const AREA_REVENUE_TREND = [
  { name: "Week 1", revenue: 1.2, target: 1.75 },
  { name: "Week 2", revenue: 1.8, target: 1.75 },
  { name: "Week 3", revenue: 2.1, target: 1.75 },
  { name: "Week 4", revenue: 4.5, target: 1.75 },
];

const AREA_COMPARISON = [
  { name: "Mumbai", revenue: 5.8, target: 7, orders: 22 },
  { name: "Thane", revenue: 4.2, target: 7, orders: 18 },
  { name: "Navi Mumbai", revenue: 5.1, target: 7, orders: 14 },
  { name: "Kalyan", revenue: 3.3, target: 7, orders: 8 },
];

const ACTIVITY_DISTRIBUTION = [
  { name: "Calls", value: 86 },
  { name: "Visits", value: 45 },
  { name: "Proposals", value: 28 },
  { name: "Orders", value: 22 },
];

const CALL_VISIT_RATIO = [
  { name: "Mumbai", calls: 86, visits: 22 },
  { name: "Thane", calls: 72, visits: 18 },
  { name: "N.Mumbai", calls: 65, visits: 14 },
  { name: "Kalyan", calls: 48, visits: 8 },
];

export default function RegionalManagerPanel() {
  const [showReportForm, setShowReportForm] = useState(false);
  const [reportSent, setReportSent] = useState(false);

  const handleReport = () => {
    setShowReportForm(false);
    setReportSent(true);
    setTimeout(() => setReportSent(false), 2500);
  };

  return (
    <div>
      <StatRow stats={REGION_STATS} />

      {reportSent && <div style={s.toast}>✅ Region report submitted to Zonal Manager</div>}

      {/* Chart-based insights */}
      <div style={s.twoCol}>
        <Card>
          <LineChartComponent 
            data={AREA_REVENUE_TREND} 
            dataKey="revenue" 
            title="📈 Region Revenue Trend"
            subtitle="Weekly performance vs target (₹ Lakhs)"
            height={280}
          />
        </Card>

        <Card>
          <PieChartComponent 
            data={ACTIVITY_DISTRIBUTION} 
            title="🎯 Activity Breakdown"
            subtitle="MTD activity distribution"
            height={280}
          />
        </Card>
      </div>

      {/* Area Comparison & Call/Visit Analysis */}
      <div style={s.twoCol}>
        <Card>
          <MultiBarChartComponent 
            data={AREA_COMPARISON} 
            bars={["revenue", "target"]} 
            title="📊 Area Performance vs Target"
            subtitle="Revenue comparison (₹ Lakhs)"
            height={280}
          />
        </Card>

        <Card>
          <MultiBarChartComponent 
            data={CALL_VISIT_RATIO} 
            bars={["calls", "visits"]} 
            title="📞 Calls vs Visits by Area"
            subtitle="Activity intensity check"
            height={280}
          />
        </Card>
      </div>

      {/* Area Rankings + Alerts */}
      <div style={s.twoCol}>
        <Card>
          <SectionTitle icon="🗺️" title="Area Performance Rankings" sub="Ranked by % of monthly target" />
          {[...AREA_PERFORMANCE]
            .sort((a, b) => b.pct - a.pct)
            .map((area, i) => (
              <RankItem
                key={i}
                rank={i + 1}
                name={area.area}
                sub={`Mgr: ${area.manager}`}
                value={area.revenue}
                extra={
                  <div style={s.bar}>
                    <div style={{
                      ...s.barFill,
                      width: `${area.pct}%`,
                      background: area.pct >= 75 ? "#10b981" : area.pct >= 55 ? "#f59e0b" : "#ef4444",
                    }} />
                  </div>
                }
              />
            ))}
        </Card>

        <Card>
          <SectionTitle icon="🔔" title="Alerts & Highlights" sub="Requires attention" />
          {ALERTS.map((alert, i) => (
            <div key={i} style={{
              background: ALERT_COLORS[alert.type] + "15",
              border: `1px solid ${ALERT_COLORS[alert.type]}40`,
              borderRadius: 8, padding: "10px 14px", marginBottom: 10,
            }}>
              <span style={{ fontSize: 14, fontWeight: 600, color: ALERT_COLORS[alert.type] }}>
                {ALERT_ICONS[alert.type]} {alert.area}
              </span>
              <p style={{ fontSize: 13, color: "#374151", margin: "4px 0 0" }}>{alert.msg}</p>
            </div>
          ))}
          <ActionBtn color="#8b5cf6" onClick={() => setShowReportForm(!showReportForm)} style={{ marginTop: 8 }}>
            Submit Region Report
          </ActionBtn>
        </Card>
      </div>

      {/* Detailed Area Table */}
      <Card style={{ marginTop: 20 }}>
        <SectionTitle icon="📊" title="Area-wise Detailed Metrics" />
        <table style={s.table}>
          <thead>
            <tr style={s.thead}>
              {["Area", "Area Manager", "Revenue (MTD)", "Target", "% Achieved", "Orders", "Total Calls"].map(h => (
                <th key={h} style={s.th}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {AREA_PERFORMANCE.map((row, i) => (
              <tr key={i} style={i % 2 === 0 ? s.trEven : {}}>
                <td style={{ ...s.td, fontWeight: 600 }}>{row.area}</td>
                <td style={s.td}>{row.manager}</td>
                <td style={{ ...s.td, color: "#10b981", fontWeight: 700 }}>{row.revenue}</td>
                <td style={s.td}>{row.target}</td>
                <td style={s.td}>
                  <Badge color={row.pct >= 75 ? "#10b981" : row.pct >= 55 ? "#f59e0b" : "#ef4444"}>
                    {row.pct}%
                  </Badge>
                </td>
                <td style={s.td}>{row.orders}</td>
                <td style={s.td}>{row.calls}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      {/* Report form */}
      {showReportForm && (
        <Card style={{ marginTop: 20 }}>
          <SectionTitle icon="📝" title="Submit Region EOD Report" />
          <div style={s.formBox}>
            {[
              { label: "Highlights", ph: "Key achievements/closures today..." },
              { label: "Concerns",   ph: "Underperformance / issues..." },
              { label: "Plan for Tomorrow", ph: "Priority focus areas..." },
            ].map((f, i) => (
              <div key={i}>
                <label style={s.formLabel}>{f.label}</label>
                <textarea style={s.textarea} placeholder={f.ph} rows={2} />
              </div>
            ))}
            <ActionBtn onClick={handleReport}>Submit Report</ActionBtn>
          </div>
        </Card>
      )}
    </div>
  );
}
