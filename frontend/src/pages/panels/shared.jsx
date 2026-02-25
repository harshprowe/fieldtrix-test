/**
 * Shared styles, components, and helpers used across all role panels.
 */

// ── Shared inline style tokens ──────────────────────────────────────────────
export const s = {
  // layout
  twoCol:    { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, marginTop: 20,
               "@media(max-width:768px)": { gridTemplateColumns: "1fr" } },
  threeCol:  { display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 20, marginTop: 20 },
  oneCol:    { marginTop: 20 },

  // table
  table:     { width: "100%", borderCollapse: "collapse", fontSize: 13 },
  thead:     { background: "#f8fafc" },
  th:        { padding: "8px 12px", textAlign: "left", fontSize: 11, fontWeight: 700,
               color: "#888", textTransform: "uppercase", letterSpacing: .5,
               borderBottom: "1px solid #eee" },
  td:        { padding: "10px 12px", borderBottom: "1px solid #f3f4f6" },
  trEven:    { background: "#fafafa" },

  // form
  formBox:   { background: "#f8fafc", border: "1px solid #e5e7eb", borderRadius: 8,
               padding: 16, marginTop: 12 },
  formTitle: { fontWeight: 700, fontSize: 14, marginBottom: 10, color: "#374151" },
  input:     { display: "block", width: "100%", padding: "8px 12px", marginBottom: 8,
               border: "1px solid #d1d5db", borderRadius: 6, fontSize: 13,
               outline: "none", boxSizing: "border-box" },
  textarea:  { display: "block", width: "100%", padding: "8px 12px", marginBottom: 8,
               border: "1px solid #d1d5db", borderRadius: 6, fontSize: 13,
               outline: "none", boxSizing: "border-box", minHeight: 72, resize: "vertical" },
  formBtns:  { display: "flex", gap: 8, marginTop: 4 },

  // misc
  hint:      { fontSize: 13, color: "#6b7280", marginBottom: 12 },
  expandBtn: { background: "none", border: "1px solid #d1d5db", padding: "6px 14px",
               borderRadius: 6, cursor: "pointer", fontSize: 13, color: "#374151" },
  logRow:    { background: "#f9fafb", borderRadius: 8, padding: "10px 14px",
               marginBottom: 8, border: "1px solid #f3f4f6" },
  timeLabel: { fontSize: 12, color: "#9ca3af" },
  noteText:  { fontSize: 12, color: "#6b7280", margin: "4px 0 0" },
  toast:     { background: "#10b981", color: "#fff", padding: "10px 16px",
               borderRadius: 8, marginBottom: 16, fontWeight: 600, fontSize: 13 },

  // performance bar
  perfGrid:  { display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 16 },
  perfItem:  { background: "#f8fafc", borderRadius: 8, padding: 14 },
  perfLabel: { fontSize: 12, color: "#888", marginBottom: 4 },
  perfVal:   { fontSize: 18, fontWeight: 700, color: "#1a1a2e", marginBottom: 6 },
  bar:       { height: 6, background: "#e5e7eb", borderRadius: 99 },
  barFill:   { height: 6, borderRadius: 99, transition: "width .4s" },

  // rank table row
  rankRow:   { display: "flex", alignItems: "center", padding: "10px 0",
               borderBottom: "1px solid #f3f4f6" },
  rankNum:   { width: 28, height: 28, borderRadius: "50%", background: "#f3f4f6",
               display: "flex", alignItems: "center", justifyContent: "center",
               fontSize: 12, fontWeight: 700, color: "#6b7280", flexShrink: 0 },
  rankName:  { flex: 1, marginLeft: 12, fontWeight: 600, fontSize: 14, color: "#1a1a2e" },
  rankVal:   { fontSize: 13, fontWeight: 700, color: "#10b981" },
  rankSub:   { fontSize: 11, color: "#9ca3af" },

  // alert box
  alertBox:  { background: "#fef3c7", border: "1px solid #fbbf24", borderRadius: 8,
               padding: "10px 14px", marginBottom: 12, fontSize: 13, color: "#92400e" },

  // form label
  formLabel: { display: "block", fontSize: 12, fontWeight: 600, color: "#374151",
               marginBottom: 4, marginTop: 10 },
};

// ── Reusable Components ──────────────────────────────────────────────────────

/** A white rounded card */
export function Card({ children, style }) {
  return (
    <div style={{ background: "#fff", borderRadius: 12, padding: "20px 22px",
                  boxShadow: "0 2px 12px rgba(0,0,0,.07)", ...style }}>
      {children}
    </div>
  );
}

/** Section heading with icon */
export function SectionTitle({ icon, title, sub }) {
  return (
    <div style={{ marginBottom: 14 }}>
      <h3 style={{ fontSize: 15, fontWeight: 700, margin: 0, color: "#1a1a2e" }}>
        {icon && <span style={{ marginRight: 6 }}>{icon}</span>}{title}
      </h3>
      {sub && <p style={{ fontSize: 12, color: "#9ca3af", margin: "2px 0 0" }}>{sub}</p>}
    </div>
  );
}

/** Coloured pill badge */
export function Badge({ color = "#6b7280", children }) {
  return (
    <span style={{ background: color + "20", color, padding: "3px 8px",
                   borderRadius: 99, fontSize: 11, fontWeight: 700 }}>
      {children}
    </span>
  );
}

/** Top stat number bar */
export function StatRow({ stats }) {
  return (
    <div style={{ display: "grid",
                  gridTemplateColumns: `repeat(${stats.length}, 1fr)`, gap: 16, marginBottom: 24 }}>
      {stats.map((s, i) => (
        <div key={i} style={{ background: "#fff", borderRadius: 12, padding: "18px 20px",
                              boxShadow: "0 2px 12px rgba(0,0,0,.07)",
                              borderTop: `4px solid ${s.color}` }}>
          <p style={{ fontSize: 11, fontWeight: 700, color: "#888",
                      textTransform: "uppercase", letterSpacing: .5, margin: 0 }}>{s.label}</p>
          <p style={{ fontSize: 28, fontWeight: 800, margin: "6px 0 0", color: s.color }}>{s.value}</p>
          {s.sub && <p style={{ fontSize: 11, color: "#9ca3af", margin: "2px 0 0" }}>{s.sub}</p>}
        </div>
      ))}
    </div>
  );
}

/** Coloured action button */
export function ActionBtn({ children, onClick, color = "#3b82f6", style }) {
  return (
    <button onClick={onClick} style={{ background: color, color: "#fff", border: "none",
      borderRadius: 7, padding: "8px 16px", cursor: "pointer",
      fontSize: 13, fontWeight: 600, ...style }}>
      {children}
    </button>
  );
}

/** Ranked list item */
export function RankItem({ rank, name, sub, value, extra, onClick }) {
  const medalColors = { 1: "#f59e0b", 2: "#6b7280", 3: "#b45309" };
  return (
    <div
      style={{ ...s.rankRow, cursor: onClick ? "pointer" : "default" }}
      onClick={onClick}
    >
      <div style={{ ...s.rankNum, background: rank <= 3 ? medalColors[rank] + "20" : "#f3f4f6",
                    color: rank <= 3 ? medalColors[rank] : "#6b7280" }}>
        {rank <= 3 ? ["🥇","🥈","🥉"][rank-1] : rank}
      </div>
      <div style={{ flex: 1, marginLeft: 12 }}>
        <span style={{ display: "block", fontWeight: 600, fontSize: 14, color: "#1a1a2e" }}>{name}</span>
        {sub && <span style={{ fontSize: 11, color: "#9ca3af", fontWeight: 400 }}>{sub}</span>}
        {extra && <div style={{ marginTop: 6 }}>{extra}</div>}
      </div>
      <span style={{ ...s.rankVal, flexShrink: 0, marginLeft: 12 }}>{value}</span>
    </div>
  );
}
