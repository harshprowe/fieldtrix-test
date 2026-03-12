/**
 * L1 — National Sales Head Dashboard
 * Focus: Org-wide overview, zone rankings, quick admin access, strategic KPIs
 */
import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { s, Badge, SectionTitle, StatRow, ActionBtn, Card, RankItem } from "./shared";
import { LineChartComponent, MultiLineChartComponent, BarChartComponent, PieChartComponent, DonutChartComponent } from "../../components/Charts";
import { getUserDistribution, getActivityBreakdown, getDashboardStats, getUsersByRole, getQuarterlyRevenue, getZoneComparison } from "../../api/analytics";

export default function NationalHeadPanel() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [announcementSent, setAnnouncementSent] = useState(false);
  const [announcement, setAnnouncement] = useState("");
  
  // Real data from API
  const [dashboardStats, setDashboardStats] = useState({
    users: 0,
    activities_30d: 0,
    appointments_30d: 0
  });
  const [userDistribution, setUserDistribution] = useState([]);
  const [activityBreakdown, setActivityBreakdown] = useState([]);
  const [teamMembers, setTeamMembers] = useState([]);
  const [quarterlyRevenue, setQuarterlyRevenue] = useState([]);
  const [zoneComparison, setZoneComparison] = useState([]);
  const [loading, setLoading] = useState(true);

  // Fetch organization-specific data
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [stats, userDist, actBreakdown, team, revenue, zones] = await Promise.all([
          getDashboardStats(),
          getUserDistribution(),
          getActivityBreakdown(),
          getUsersByRole(),
          getQuarterlyRevenue(),
          getZoneComparison()
        ]);
        
        setDashboardStats(stats.data);
        setUserDistribution(userDist.data || []);
        setActivityBreakdown(actBreakdown.data || []);
        setTeamMembers(team.data || []);
        setQuarterlyRevenue(revenue.data || []);
        setZoneComparison(zones.data || []);
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  // Dynamic stats based on real data
  const ORG_STATS = [
    { label: "Total Users",     value: dashboardStats.users.toString(),           color: "#3b82f6" },
    { label: "Active Team",     value: teamMembers.length.toString(),             color: "#10b981" },
    { label: "Activities (30d)", value: dashboardStats.activities_30d.toString(), color: "#8b5cf6" },
    { label: "Appointments",    value: dashboardStats.appointments_30d.toString(),color: "#f59e0b" },
  ];

  const ZONES = [
    { name: "West Zone",  head: "Mohan Khanna",  revenue: "₹74.5L", target: "₹90L", pct: 83, regions: 4, reps: 64 },
    { name: "North Zone", head: "Anita Bose",    revenue: "₹81.2L", target: "₹90L", pct: 90, regions: 4, reps: 72 },
    { name: "South Zone", head: "Ranjit Pillai", revenue: "₹58.7L", target: "₹90L", pct: 65, regions: 3, reps: 56 },
  ];

  const QUICK_LINKS = [
    { label: "User Management",    icon: "👥", path: "/users",        color: "#3b82f6" },
    { label: "Role & Permissions", icon: "🔐", path: "/roles",        color: "#8b5cf6" },
    { label: "Audit Logs",         icon: "📋", path: "/audit",        color: "#f59e0b" },
    { label: "Organizations",      icon: "🏢", path: "/organizations", color: "#10b981" },
  ];

  const handleAnnouncement = () => {
    if (!announcement.trim()) return;
    setAnnouncementSent(true);
    setAnnouncement("");
    setTimeout(() => setAnnouncementSent(false), 3000);
  };

  const topZone = [...ZONES].sort((a, b) => b.pct - a.pct)[0];

  if (loading) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#9ca3af" }}>
        <p>Loading dashboard data for {user?.email}...</p>
      </div>
    );
  }

  return (
    <div>
      <StatRow stats={ORG_STATS} />

      {user && (
        <div style={{ 
          background: "#f0fdf4", 
          border: "1px solid #86efac", 
          borderRadius: 8, 
          padding: "10px 14px", 
          marginTop: 16, 
          marginBottom: 16 
        }}>
          <p style={{ margin: 0, fontSize: 13, color: "#15803d" }}>
            <strong>Organization:</strong> {user.org_id} • <strong>Schema:</strong> {dashboardStats.schema || 'public'}
          </p>
        </div>
      )}

      {announcementSent && (
        <div style={s.toast}>📢 Announcement broadcast to all zones</div>
      )}

      {/* Top Charts - Revenue & User Distribution (REAL DATA) */}
      <div style={s.twoCol}>
        <Card>
          <LineChartComponent 
            data={quarterlyRevenue.length > 0 ? quarterlyRevenue : [{ name: "Q1", revenue: 0, target: 0 }]} 
            dataKey="revenue" 
            title="📊 National Revenue Trend"
            subtitle="Quarterly performance vs target (₹ Cr)"
            height={280}
          />
        </Card>

        <Card>
          <PieChartComponent 
            data={userDistribution.length > 0 ? userDistribution : [{ name: "No data", value: 1 }]} 
            title="👥 Team Distribution by Role"
            subtitle={`Total: ${teamMembers.length} users in your organization`}
            height={280}
          />
        </Card>
      </div>

      {/* Zone Comparison & Activity Breakdown (REAL DATA) */}
      <div style={s.twoCol}>
        <Card>
          <BarChartComponent 
            data={zoneComparison.length > 0 ? zoneComparison : [{ name: "No data", revenue: 0 }]} 
            dataKey="revenue" 
            title="📈 Zone Revenue Comparison"
            subtitle="Monthly target vs actual (₹ Lakhs)"
            height={280}
          />
        </Card>

        <Card>
          <DonutChartComponent 
            data={activityBreakdown.length > 0 ? activityBreakdown : [{ name: "No Data", value: 1 }]} 
            title="🎯 Activity Breakdown (30 days)"
            subtitle={`Total: ${dashboardStats.activities_30d} activities`}
            height={280}
          />
        </Card>
      </div>

      {/* Highlights & Quick Links */}
      <div style={s.twoCol}>
        <Card>
          <SectionTitle icon="🌍" title="National Highlights" sub="Current status snapshot" />
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 12 }}>
            {[
              { l: "YTD Revenue",   v: "₹23.5Cr",  color: "#8b5cf6" },
              { l: "Annual Target", v: "₹28Cr",    color: "#3b82f6" },
              { l: "Target %",      v: "84%",      color: "#10b981" },
              { l: "Total Orders",  v: "742",      color: "#f59e0b" },
            ].map((item, i) => (
              <div key={i} style={{ background: "#f5f3ff", borderRadius: 8, padding: "10px 12px", textAlign: "center" }}>
                <p style={{ fontSize: 11, color: "#888", margin: 0 }}>{item.l}</p>
                <p style={{ fontSize: 17, fontWeight: 800, margin: "4px 0 0", color: item.color }}>{item.v}</p>
              </div>
            ))}
          </div>
          <div style={{ borderTop: "1px solid #f3f4f6", paddingTop: 12 }}>
            <p style={{ fontSize: 12, color: "#10b981", fontWeight: 600, margin: 0 }}>✅ North Zone performing best at 90% of target</p>
            <p style={{ fontSize: 12, color: "#ef4444", fontWeight: 600, margin: "4px 0 0" }}>⚠️ South Zone at 65% - needs focus</p>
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
