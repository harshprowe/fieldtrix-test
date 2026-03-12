/**
 * L4 — Area Sales Manager Dashboard
 * Focus: Track team, top/worst performer, team locations, today's team activities
 */
import { useState } from "react";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";
import { BarChartComponent, PieChartComponent, MultiBarChartComponent, LineChartComponent } from "../../components/Charts";

const TEAM_REPS = [
  { name: "Arjun Mehta",   territory: "Andheri",   calls: 18, visits: 6, orders: 4, revenue: "₹1.2L", status: "Active" },
  { name: "Priya Sharma",  territory: "Borivali",  calls: 22, visits: 9, orders: 6, revenue: "₹1.8L", status: "Active" },
  { name: "Ravi Patel",    territory: "Thane",     calls: 10, visits: 3, orders: 2, revenue: "₹0.6L", status: "Active" },
  { name: "Neha Gupta",    territory: "Mulund",    calls: 15, visits: 5, orders: 3, revenue: "₹1.0L", status: "Out of field" },
];

const TOP_PERFORMER = TEAM_REPS[1]; // Priya Sharma

const TEAM_LOCATIONS = [
  { name: "Arjun Mehta",  area: "Andheri West",    lastSeen: "10 mins ago", status: "In field"     },
  { name: "Priya Sharma", area: "Borivali Market",  lastSeen: "5 mins ago",  status: "In field"     },
  { name: "Ravi Patel",   area: "Thane Station",    lastSeen: "32 mins ago", status: "In transit"   },
  { name: "Neha Gupta",   area: "Office",           lastSeen: "2 hrs ago",   status: "Out of field" },
];

const STATUS_COLORS = { "In field": "#10b981", "In transit": "#f59e0b", "Out of field": "#ef4444", Active: "#10b981" };

const MY_STATS = [
  { label: "Team Members",       value: "4",      color: "#3b82f6" },
  { label: "Team Calls Today",   value: "12",     color: "#10b981" },
  { label: "Team Revenue MTD",   value: "₹4.6L",  color: "#8b5cf6" },
  { label: "Orders This Week",   value: "15",     color: "#f59e0b" },
];

// Chart data
const TEAM_PERFORMANCE_TREND = [
  { name: "Mon", revenue: 0.8, orders: 3 },
  { name: "Tue", revenue: 0.9, orders: 3 },
  { name: "Wed", revenue: 1.1, orders: 4 },
  { name: "Thu", revenue: 1.2, orders: 4 },
  { name: "Fri", revenue: 0.6, orders: 1 },
];

const TEAM_COMPARISON = [
  { name: "Arjun", revenue: 1.2, calls: 18, orders: 4 },
  { name: "Priya", revenue: 1.8, calls: 22, orders: 6 },
  { name: "Ravi", revenue: 0.6, calls: 10, orders: 2 },
  { name: "Neha", revenue: 1.0, calls: 15, orders: 3 },
];

const TEAM_DISTRIBUTION = [
  { name: "Arjun", value: 4 },
  { name: "Priya", value: 6 },
  { name: "Ravi", value: 2 },
  { name: "Neha", value: 3 },
];

const CALL_VISIT_DATA = [
  { name: "Arjun", calls: 18, visits: 6 },
  { name: "Priya", calls: 22, visits: 9 },
  { name: "Ravi", calls: 10, visits: 3 },
  { name: "Neha", calls: 15, visits: 5 },
];

export default function AreaManagerDashboard() {
  const [tab, setTab] = useState("performance");

  return (
    <div>
      <StatRow stats={MY_STATS} />

      {/* Top Performer Spotlight with Charts */}
      <div style={s.twoCol}>
        <Card>
          <LineChartComponent 
            data={TEAM_PERFORMANCE_TREND} 
            dataKey="revenue" 
            title="📈 Team Revenue Trend"
            subtitle="Daily revenue (₹ Lakhs)"
            height={280}
          />
        </Card>

        <Card>
          <PieChartComponent 
            data={TEAM_DISTRIBUTION} 
            title="🎯 Orders by Team Member"
            subtitle="MTD order distribution"
            height={280}
          />
        </Card>
      </div>

      {/* Team Performance Comparison */}
      <div style={s.twoCol}>
        <Card>
          <MultiBarChartComponent 
            data={TEAM_COMPARISON} 
            bars={["revenue", "calls"]} 
            title="📊 Team Performance Comparison"
            subtitle="Revenue vs calls by rep"
            height={280}
          />
        </Card>

        <Card>
          <MultiBarChartComponent 
            data={CALL_VISIT_DATA} 
            bars={["calls", "visits"]} 
            title="📞 Calls vs Visits"
            subtitle="Activity intensity by team member"
            height={280}
          />
        </Card>
      </div>

      {/* Team Spotlights */}
      <div style={s.twoCol}>
        <Card>
          <SectionTitle icon="🏆" title="Top Performer This Week" sub="Based on revenue and orders" />
          <div style={{ display: "flex", alignItems: "center", gap: 16, padding: "4px 0 12px" }}>
            <div style={{ width: 52, height: 52, borderRadius: "50%", background: "#fef3c7",
                          display: "flex", alignItems: "center", justifyContent: "center",
                          fontSize: 22, flexShrink: 0 }}>👤</div>
            <div>
              <p style={{ fontWeight: 700, fontSize: 16, margin: 0 }}>{TOP_PERFORMER.name}</p>
              <p style={{ fontSize: 12, color: "#9ca3af", margin: "2px 0" }}>Territory: {TOP_PERFORMER.territory}</p>
              <Badge color="#f59e0b">Top Performer 🥇</Badge>
            </div>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8, marginTop: 4 }}>
            {[
              { l: "Revenue", v: TOP_PERFORMER.revenue },
              { l: "Orders",  v: TOP_PERFORMER.orders  },
              { l: "Calls",   v: TOP_PERFORMER.calls   },
            ].map((item, i) => (
              <div key={i} style={{ background: "#f8fafc", borderRadius: 8, padding: "10px 12px", textAlign: "center" }}>
                <p style={{ fontSize: 11, color: "#888", margin: 0 }}>{item.l}</p>
                <p style={{ fontSize: 20, fontWeight: 800, margin: "4px 0 0", color: "#1a1a2e" }}>{item.v}</p>
              </div>
            ))}
          </div>
        </Card>

        {/* Weakest Link Alert */}
        <Card>
          <SectionTitle icon="⚠️" title="Needs Attention" sub="Lowest performer this week" />
          <div style={s.alertBox}>
            <strong>Ravi Patel</strong> (Thane) is at <strong>28%</strong> of weekly target.
            Only 2 orders placed vs target of 7.
          </div>
          <div style={{ background: "#f8fafc", borderRadius: 8, padding: 14 }}>
            {[
              { l: "Revenue", v: "₹0.6L", target: "₹2L",   pct: 30 },
              { l: "Orders",  v: "2",     target: "7",       pct: 29 },
              { l: "Calls",   v: "10",    target: "25",      pct: 40 },
            ].map((item, i) => (
              <div key={i} style={{ marginBottom: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, marginBottom: 3 }}>
                  <span>{item.l}</span>
                  <span style={{ color: "#6b7280" }}>{item.v} / {item.target}</span>
                </div>
                <div style={s.bar}>
                  <div style={{ ...s.barFill, width: `${item.pct}%`, background: "#ef4444" }} />
                </div>
              </div>
            ))}
          </div>
          <ActionBtn color="#ef4444" style={{ marginTop: 12 }}>Schedule 1-on-1</ActionBtn>
        </Card>
      </div>

      {/* Tab switcher: Performance | Locations | Activities */}
      <Card style={{ marginTop: 20 }}>
        <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          {["performance", "locations", "activities"].map(t => (
            <button key={t} onClick={() => setTab(t)}
              style={{ padding: "6px 16px", borderRadius: 6, border: "1px solid #e5e7eb",
                       cursor: "pointer", fontSize: 13, fontWeight: tab === t ? 700 : 400,
                       background: tab === t ? "#1a1a2e" : "#fff",
                       color: tab === t ? "#fff" : "#374151" }}>
              {{ performance: "📊 Team Performance", locations: "📍 Team Locations", activities: "📋 Today's Activities" }[t]}
            </button>
          ))}
        </div>

        {tab === "performance" && (
          <>
            <SectionTitle icon="" title="Team Performance — This Month" />
            <table style={s.table}>
              <thead>
                <tr style={s.thead}>
                  {["Sales Rep", "Territory", "Calls", "Visits", "Orders", "Revenue", "Status"].map(h => (
                    <th key={h} style={s.th}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {TEAM_REPS.sort((a, b) => parseFloat(b.revenue) - parseFloat(a.revenue))
                  .map((rep, i) => (
                  <tr key={i} style={i % 2 === 0 ? s.trEven : {}}>
                    <td style={{ ...s.td, fontWeight: 600 }}>{rep.name}</td>
                    <td style={s.td}>{rep.territory}</td>
                    <td style={s.td}>{rep.calls}</td>
                    <td style={s.td}>{rep.visits}</td>
                    <td style={s.td}>{rep.orders}</td>
                    <td style={{ ...s.td, fontWeight: 700, color: "#10b981" }}>{rep.revenue}</td>
                    <td style={s.td}><Badge color={STATUS_COLORS[rep.status]}>{rep.status}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}

        {tab === "locations" && (
          <>
            <SectionTitle icon="" title="Live Team Locations" sub="GPS last updated" />
            <table style={s.table}>
              <thead>
                <tr style={s.thead}>
                  {["Sales Rep", "Current Location", "Last Seen", "Field Status"].map(h => (
                    <th key={h} style={s.th}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {TEAM_LOCATIONS.map((loc, i) => (
                  <tr key={i} style={i % 2 === 0 ? s.trEven : {}}>
                    <td style={{ ...s.td, fontWeight: 600 }}>{loc.name}</td>
                    <td style={s.td}>📍 {loc.area}</td>
                    <td style={{ ...s.td, color: "#9ca3af" }}>{loc.lastSeen}</td>
                    <td style={s.td}><Badge color={STATUS_COLORS[loc.status]}>{loc.status}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}

        {tab === "activities" && (
          <>
            <SectionTitle icon="" title="Team Activities Today" />
            {[
              { rep: "Priya Sharma",  activity: "Completed visit at Borivali Traders",       time: "10:20 AM", type: "Visit"    },
              { rep: "Arjun Mehta",   activity: "Call with Andheri Electronics — ₹45K quote", time: "11:05 AM", type: "Call"     },
              { rep: "Priya Sharma",  activity: "Order closed — Shah Brothers ₹80K",          time: "12:30 PM", type: "Order"    },
              { rep: "Ravi Patel",    activity: "Visited Thane market — no meeting",           time: "1:15 PM",  type: "Visit"    },
              { rep: "Arjun Mehta",   activity: "Proposal sent to Andheri Tech Park",          time: "2:45 PM",  type: "Proposal" },
            ].map((row, i) => (
              <div key={i} style={s.logRow}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontWeight: 600 }}>{row.rep} <Badge color="#3b82f6">{row.type}</Badge></span>
                  <span style={s.timeLabel}>{row.time}</span>
                </div>
                <p style={s.noteText}>{row.activity}</p>
              </div>
            ))}
          </>
        )}
      </Card>
    </div>
  );
}
