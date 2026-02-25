/**
 * L5 — Territory Sales Officer Dashboard
 * Focus: Own daily schedule, booking appointments, recording activities
 */
import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card } from "./shared";

const TODAY_SCHEDULE = [
  { time: "09:00 AM", client: "Rajan Textiles",      type: "Visit",    location: "Andheri West",    status: "Completed" },
  { time: "11:30 AM", client: "Metro Distributors",  type: "Call",     location: "Phone",           status: "Completed" },
  { time: "02:00 PM", client: "Patel & Sons",        type: "Meeting",  location: "Thane",           status: "Upcoming"  },
  { time: "04:30 PM", client: "Sunrise Agencies",    type: "Follow-up",location: "Phone",           status: "Upcoming"  },
];

const MY_STATS = [
  { label: "Calls Today",     value: "6",     color: "#3b82f6" },
  { label: "Visits Today",    value: "2",     color: "#10b981" },
  { label: "Proposals Sent",  value: "1",     color: "#8b5cf6" },
  { label: "Orders This Week",value: "3",     color: "#f59e0b" },
];

const STATUS_COLORS = { Completed: "#10b981", Upcoming: "#3b82f6", Cancelled: "#ef4444" };

export default function SalesRepDashboard() {
  const { user } = useAuth();
  const [logForm, setLogForm]   = useState(false);
  const [apptForm, setApptForm] = useState(false);
  const [logData, setLogData]   = useState({ type: "call", note: "", customer: "" });
  const [saved, setSaved]       = useState(null);

  const handleLogSave = () => {
    setSaved(`Activity "${logData.type}" for "${logData.customer || "Unknown"}" recorded!`);
    setLogForm(false);
    setLogData({ type: "call", note: "", customer: "" });
    setTimeout(() => setSaved(null), 4000);
  };

  return (
    <div>
      {/* Stats Row */}
      <StatRow stats={MY_STATS} />

      {saved && <div style={s.toast}>{saved}</div>}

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
              {TODAY_SCHEDULE.map((row, i) => (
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
            {[
              { type: "📞 Call",     client: "Rajan Textiles",     time: "9:15 AM",  note: "Discussed bulk order Q2" },
              { type: "🚗 Visit",    client: "Metro Distributors", time: "11:10 AM", note: "Demo completed, follow-up next week" },
              { type: "📄 Proposal", client: "Sunrise Agencies",   time: "12:30 PM", note: "Sent product catalog with pricing" },
            ].map((row, i) => (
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
      <Card style={{ marginTop: 20 }}>
        <SectionTitle icon="📊" title="My Performance This Month" />
        <div style={s.perfGrid}>
          {[
            { label: "Target vs Achieved",  value: "₹3.2L / ₹4L",   pct: 80 },
            { label: "Calls Made",          value: "84 / 100",        pct: 84 },
            { label: "Visits Completed",    value: "21 / 25",         pct: 84 },
            { label: "Orders Closed",       value: "11",              pct: null },
          ].map((item, i) => (
            <div key={i} style={s.perfItem}>
              <p style={s.perfLabel}>{item.label}</p>
              <p style={s.perfVal}>{item.value}</p>
              {item.pct !== null && (
                <div style={s.bar}>
                  <div style={{ ...s.barFill, width: `${item.pct}%`, background: item.pct >= 90 ? "#10b981" : item.pct >= 70 ? "#f59e0b" : "#ef4444" }} />
                </div>
              )}
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
