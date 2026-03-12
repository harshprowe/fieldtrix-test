/**
 * L5 — Territory Sales Officer Dashboard
 * Focus: Own daily schedule, booking appointments, recording activities
 */
import { useState, useEffect } from "react";
import { useAuth } from "../../context/AuthContext";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card } from "./shared";
import { MultiLineChartComponent, MultiBarChartComponent, PieChartComponent } from "../../components/Charts";
import { 
  getRepStats, 
  getRepWeeklyActivity, 
  getRepMonthlyPerformance, 
  getRepActivityBreakdown, 
  getRepTodaySchedule,
  getRepRecentActivities,
  getRepMonthlyPerformanceDetailed
} from "../../api/analytics";

const STATUS_COLORS = { Completed: "#10b981", Upcoming: "#3b82f6", Cancelled: "#ef4444" };

export default function SalesRepDashboard() {
  const { user } = useAuth();
  const [logForm, setLogForm]   = useState(false);
  const [apptForm, setApptForm] = useState(false);
  const [logData, setLogData]   = useState({ type: "call", note: "", customer: "" });
  const [saved, setSaved]       = useState(null);
  
  // API Data State
  const [loading, setLoading] = useState(true);
  const [myStats, setMyStats] = useState([]);
  const [weeklyActivity, setWeeklyActivity] = useState([]);
  const [monthlyPerformance, setMonthlyPerformance] = useState([]);
  const [activityBreakdown, setActivityBreakdown] = useState([]);
  const [todaySchedule, setTodaySchedule] = useState([]);
  const [recentActivities, setRecentActivities] = useState([]);
  const [performanceDetailed, setPerformanceDetailed] = useState(null);

  // Fetch org-specific data on mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        const [statsRes, weeklyRes, monthlyRes, breakdownRes, scheduleRes, activitiesRes, perfDetailedRes] = await Promise.all([
          getRepStats(),
          getRepWeeklyActivity(),
          getRepMonthlyPerformance(),
          getRepActivityBreakdown(),
          getRepTodaySchedule(),
          getRepRecentActivities(),
          getRepMonthlyPerformanceDetailed()
        ]);
        
        // Transform stats to display format
        const stats = [
          { label: "Calls Today", value: statsRes.data.calls_today.toString(), color: "#3b82f6" },
          { label: "Visits Today", value: statsRes.data.visits_today.toString(), color: "#10b981" },
          { label: "Proposals Sent", value: statsRes.data.proposals_sent.toString(), color: "#8b5cf6" },
          { label: "Orders This Week", value: statsRes.data.orders_this_week.toString(), color: "#f59e0b" },
        ];
        
        setMyStats(stats);
        setWeeklyActivity(weeklyRes.data);
        setMonthlyPerformance(monthlyRes.data);
        setActivityBreakdown(breakdownRes.data);
        
        // Add status to schedule items
        const scheduleWithStatus = scheduleRes.data.map((item, idx) => ({
          ...item,
          status: idx < 2 ? "Completed" : "Upcoming"
        }));
        setTodaySchedule(scheduleWithStatus);
        
        setRecentActivities(activitiesRes.data);
        setPerformanceDetailed(perfDetailedRes.data);
        
      } catch (error) {
        console.error("Failed to load rep data:", error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  const handleLogSave = () => {
    setSaved(`Activity "${logData.type}" for "${logData.customer || "Unknown"}" recorded!`);
    setLogForm(false);
    setLogData({ type: "call", note: "", customer: "" });
    setTimeout(() => setSaved(null), 4000);
  };
  
  if (loading) {
    return (
      <div style={{ textAlign: "center", padding: "40px", color: "#6b7280" }}>
        Loading your dashboard...
      </div>
    );
  }

  return (
    <div>
      {/* Stats Row */}
      <StatRow stats={myStats} />

      {saved && <div style={s.toast}>{saved}</div>}

      {/* Charts Row */}
      <div style={s.twoCol}>
        <Card>
          <MultiLineChartComponent 
            data={weeklyActivity} 
            lines={["calls", "visits"]} 
            title="📞 Weekly Activity Trend"
            subtitle="Calls and visits logged daily"
            height={250}
          />
        </Card>

        <Card>
          <MultiBarChartComponent 
            data={monthlyPerformance} 
            bars={["revenue", "target"]} 
            title="📈 Weekly Revenue vs Target"
            subtitle="Target achievement tracking"
            height={250}
          />
        </Card>
      </div>

      {/* Activity Pie Chart */}
      <div style={s.twoCol}>
        <Card>
          <PieChartComponent 
            data={activityBreakdown} 
            title="🎯 Activity Distribution This Week"
            subtitle="Breakdown of all logged activities"
            height={250}
          />
        </Card>

        <Card style={{ display: "flex", flexDirection: "column", justifyContent: "center" }}>
          <SectionTitle icon="🎯" title="Performance Summary" sub="This month snapshot" />
          {[
            { label: "Revenue Achieved", value: "₹4.2L", target: "₹4L", pct: 105 },
            { label: "Calls Made", value: "84", target: "100", pct: 84 },
            { label: "Orders Closed", value: "11", target: "12", pct: 92 },
          ].map((item, i) => (
            <div key={i} style={{ marginBottom: 12 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, marginBottom: 3 }}>
                <span style={{ fontWeight: 500 }}>{item.label}</span>
                <span style={{ color: "#6b7280" }}>{item.value}/{item.target}</span>
              </div>
              <div style={s.bar}>
                <div style={{ ...s.barFill, width: `${Math.min(item.pct, 100)}%`, background: item.pct >= 100 ? "#10b981" : item.pct >= 90 ? "#f59e0b" : "#ef4444" }} />
              </div>
            </div>
          ))}
        </Card>
      </div>

      <div style={s.twoCol}>
        {/* Today's Schedule */}
        <Card>
          <SectionTitle icon="📅" title="Today's Schedule" />
          <table style={s.table}>
            <thead>
              <tr style={s.thead}>
                <th style={s.th}>Time</th>
                <th style={s.th}>Client</th>
                <th style={s.th}>Type</th>
                <th style={s.th}>Location</th>
                <th style={s.th}>Status</th>
              </tr>
            </thead>
            <tbody>
              {todaySchedule.map((row, i) => (
                <tr key={i} style={i % 2 === 0 ? s.trEven : {}}>
                  <td style={s.td}>{row.time}</td>
                  <td style={{ ...s.td, fontWeight: 600 }}>{row.client}</td>
                  <td style={s.td}>{row.type}</td>
                  <td style={s.td}>{row.location}</td>
                  <td style={s.td}>
                    <Badge color={STATUS_COLORS[row.status]}>{row.status}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div style={{ marginTop: 14 }}>
            <ActionBtn onClick={() => setApptForm(f => !f)} color="#3b82f6">
              + Book New Appointment
            </ActionBtn>
          </div>

          {apptForm && (
            <div style={s.formBox}>
              <p style={s.formTitle}>Book Appointment</p>
              <input style={s.input} placeholder="Client name" />
              <input style={s.input} placeholder="Date (e.g. 2026-03-01)" />
              <input style={s.input} placeholder="Time (e.g. 10:00 AM)" />
              <select style={s.input}>
                <option>Visit</option><option>Call</option>
                <option>Meeting</option><option>Follow-up</option>
              </select>
              <input style={s.input} placeholder="Location" />
              <div style={s.formBtns}>
                <ActionBtn color="#10b981" onClick={() => { setApptForm(false); setSaved("Appointment booked!"); setTimeout(() => setSaved(null), 3000); }}>Save</ActionBtn>
                <ActionBtn color="#6b7280" onClick={() => setApptForm(false)}>Cancel</ActionBtn>
              </div>
            </div>
          )}
        </Card>

        {/* Activity Log */}
        <Card>
          <SectionTitle icon="📋" title="Record Activity" />
          <p style={s.hint}>Log calls, visits, or meetings you've completed today.</p>

          <button style={s.expandBtn} onClick={() => setLogForm(f => !f)}>
            {logForm ? "↑ Collapse" : "↓ Log New Activity"}
          </button>

          {logForm && (
            <div style={s.formBox}>
              <select style={s.input} value={logData.type} onChange={e => setLogData(d => ({ ...d, type: e.target.value }))}>
                <option value="call">📞 Phone Call</option>
                <option value="visit">🚗 Field Visit</option>
                <option value="meeting">🤝 Meeting</option>
                <option value="proposal">📄 Proposal Sent</option>
                <option value="order">💰 Order Placed</option>
              </select>
              <input style={s.input} placeholder="Customer / Company name" value={logData.customer}
                onChange={e => setLogData(d => ({ ...d, customer: e.target.value }))} />
              <input style={s.input} placeholder="Duration (minutes)" type="number" />
              <input style={s.input} placeholder="Amount (if order, e.g. 25000)" type="number" />
              <textarea style={s.textarea} placeholder="Notes / outcome..." value={logData.note}
                onChange={e => setLogData(d => ({ ...d, note: e.target.value }))} />
              <div style={s.formBtns}>
                <ActionBtn color="#10b981" onClick={handleLogSave}>Save Activity</ActionBtn>
                <ActionBtn color="#6b7280" onClick={() => setLogForm(false)}>Cancel</ActionBtn>
              </div>
            </div>
          )}

          <div style={{ marginTop: 20 }}>
            <p style={s.formTitle}>Today's Activity Log</p>
            {recentActivities.map((row, i) => (
              <div key={i} style={s.logRow}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontWeight: 600 }}>{row.type} — {row.client}</span>
                  <span style={s.timeLabel}>{row.time}</span>
                </div>
                <p style={s.noteText}>{row.note}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* My Performance */}
      {performanceDetailed && (
        <Card style={{ marginTop: 20 }}>
          <SectionTitle icon="📊" title="My Performance This Month" />
          <div style={s.perfGrid}>
            <div style={s.perfItem}>
              <p style={s.perfLabel}>Target vs Achieved</p>
              <p style={s.perfVal}>
                ₹{(performanceDetailed.target_vs_achieved.achieved / 100000).toFixed(1)}L / ₹{(performanceDetailed.target_vs_achieved.target / 100000).toFixed(1)}L
              </p>
              <div style={s.bar}>
                <div style={{ 
                  ...s.barFill, 
                  width: `${performanceDetailed.target_vs_achieved.pct}%`, 
                  background: performanceDetailed.target_vs_achieved.pct >= 90 ? "#10b981" : performanceDetailed.target_vs_achieved.pct >= 70 ? "#f59e0b" : "#ef4444" 
                }} />
              </div>
            </div>

            <div style={s.perfItem}>
              <p style={s.perfLabel}>Calls Made</p>
              <p style={s.perfVal}>{performanceDetailed.calls.made} / {performanceDetailed.calls.target}</p>
              <div style={s.bar}>
                <div style={{ 
                  ...s.barFill, 
                  width: `${performanceDetailed.calls.pct}%`, 
                  background: performanceDetailed.calls.pct >= 90 ? "#10b981" : performanceDetailed.calls.pct >= 70 ? "#f59e0b" : "#ef4444" 
                }} />
              </div>
            </div>

            <div style={s.perfItem}>
              <p style={s.perfLabel}>Visits Completed</p>
              <p style={s.perfVal}>{performanceDetailed.visits.made} / {performanceDetailed.visits.target}</p>
              <div style={s.bar}>
                <div style={{ 
                  ...s.barFill, 
                  width: `${performanceDetailed.visits.pct}%`, 
                  background: performanceDetailed.visits.pct >= 90 ? "#10b981" : performanceDetailed.visits.pct >= 70 ? "#f59e0b" : "#ef4444" 
                }} />
              </div>
            </div>

            <div style={s.perfItem}>
              <p style={s.perfLabel}>Orders Closed</p>
              <p style={s.perfVal}>{performanceDetailed.orders_closed}</p>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}
