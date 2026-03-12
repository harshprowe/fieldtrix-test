/**
 * Reusable Chart Components using Recharts
 * Provides: LineChart, BarChart, PieChart, AreaChart with consistent styling
 */
import {
  BarChart as RechartBar,
  Bar,
  LineChart as RechartLine,
  Line,
  PieChart as RechartPie,
  Pie,
  Cell,
  AreaChart as RechartArea,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from "recharts";

// Color palette for charts
export const CHART_COLORS = {
  primary: "#3b82f6",
  success: "#10b981",
  warning: "#f59e0b",
  danger: "#ef4444",
  purple: "#8b5cf6",
  cyan: "#06b6d4",
  pink: "#ec4899",
  indigo: "#6366f1",
  teal: "#14b8a6",
};

const COLORS_ARRAY = [
  CHART_COLORS.primary,
  CHART_COLORS.success,
  CHART_COLORS.warning,
  CHART_COLORS.purple,
  CHART_COLORS.cyan,
  CHART_COLORS.pink,
  CHART_COLORS.indigo,
  CHART_COLORS.teal,
];

// Custom tooltip styling
const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div style={{
        background: "#fff",
        border: "1px solid #e5e7eb",
        borderRadius: 6,
        padding: "8px 12px",
        boxShadow: "0 4px 12px rgba(0,0,0,0.15)",
      }}>
        <p style={{ margin: 0, fontSize: 12, fontWeight: 600, color: "#1a1a2e" }}>{label}</p>
        {payload.map((entry, i) => (
          <p key={i} style={{ margin: "2px 0 0", fontSize: 12, color: entry.color || "#6b7280" }}>
            {entry.name}: <strong>{entry.value}</strong>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

/**
 * Line Chart Component
 * Usage: <LineChartComponent data={data} dataKey="revenue" title="Monthly Revenue" />
 */
export function LineChartComponent({ data = [], dataKey = "value", title = "", subtitle = "", height = 300 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartLine data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="name" stroke="#9ca3af" style={{ fontSize: 12 }} />
          <YAxis stroke="#9ca3af" style={{ fontSize: 12 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
          <Line
            type="monotone"
            dataKey={dataKey}
            stroke={CHART_COLORS.primary}
            strokeWidth={3}
            dot={{ fill: CHART_COLORS.primary, r: 5 }}
            activeDot={{ r: 7 }}
            name={dataKey.charAt(0).toUpperCase() + dataKey.slice(1)}
          />
        </RechartLine>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Multi-line Chart Component
 * Usage: <MultiLineChartComponent data={data} lines={["revenue", "target"]} />
 */
export function MultiLineChartComponent({ data = [], lines = [], title = "", subtitle = "", height = 300 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartLine data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="name" stroke="#9ca3af" style={{ fontSize: 12 }} />
          <YAxis stroke="#9ca3af" style={{ fontSize: 12 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
          {lines.map((line, idx) => (
            <Line
              key={line}
              type="monotone"
              dataKey={line}
              stroke={COLORS_ARRAY[idx % COLORS_ARRAY.length]}
              strokeWidth={2.5}
              dot={{ r: 4 }}
              activeDot={{ r: 6 }}
              name={line.charAt(0).toUpperCase() + line.slice(1)}
            />
          ))}
        </RechartLine>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Area Chart Component
 * Usage: <AreaChartComponent data={data} dataKey="revenue" title="Revenue Trend" />
 */
export function AreaChartComponent({ data = [], dataKey = "value", title = "", subtitle = "", height = 300 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartArea data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="name" stroke="#9ca3af" style={{ fontSize: 12 }} />
          <YAxis stroke="#9ca3af" style={{ fontSize: 12 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
          <Area
            type="monotone"
            dataKey={dataKey}
            fill={CHART_COLORS.primary}
            stroke={CHART_COLORS.primary}
            strokeWidth={2}
            name={dataKey.charAt(0).toUpperCase() + dataKey.slice(1)}
          />
        </RechartArea>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Bar Chart Component
 * Usage: <BarChartComponent data={data} dataKey="revenue" title="Revenue by Region" />
 */
export function BarChartComponent({ data = [], dataKey = "value", title = "", subtitle = "", height = 300, horizontal = false }) {
  const layout = horizontal ? "vertical" : "horizontal";
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartBar data={data} layout={layout} margin={{ top: 5, right: 30, left: horizontal ? 100 : 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis type={horizontal ? "number" : "category"} dataKey={horizontal ? undefined : "name"} stroke="#9ca3af" style={{ fontSize: 12 }} />
          <YAxis type={horizontal ? "category" : "number"} dataKey={horizontal ? "name" : undefined} stroke="#9ca3af" style={{ fontSize: 12 }} width={horizontal ? 90 : "auto"} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
          <Bar dataKey={dataKey} fill={CHART_COLORS.primary} radius={[8, 8, 0, 0]} name={dataKey.charAt(0).toUpperCase() + dataKey.slice(1)} />
        </RechartBar>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Multi-Bar Chart Component
 * Usage: <MultiBarChartComponent data={data} bars={["revenue", "target"]} />
 */
export function MultiBarChartComponent({ data = [], bars = [], title = "", subtitle = "", height = 300 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartBar data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="name" stroke="#9ca3af" style={{ fontSize: 12 }} />
          <YAxis stroke="#9ca3af" style={{ fontSize: 12 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
          {bars.map((bar, idx) => (
            <Bar
              key={bar}
              dataKey={bar}
              fill={COLORS_ARRAY[idx % COLORS_ARRAY.length]}
              radius={[8, 8, 0, 0]}
              name={bar.charAt(0).toUpperCase() + bar.slice(1)}
            />
          ))}
        </RechartBar>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Pie Chart Component
 * Usage: <PieChartComponent data={data} title="Zone Distribution" />
 */
export function PieChartComponent({ data = [], title = "", subtitle = "", height = 300 }) {
  console.debug("PieChartComponent - data:", data, "title:", title);
  
  if (!data || data.length === 0) {
    return <div style={{ width: "100%", height, background: "#f3f4f6", borderRadius: 8, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <p style={{ color: "#9ca3af" }}>No data available</p>
    </div>;
  }
  
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartPie>
          <Pie 
            data={data} 
            nameKey="name" 
            dataKey="value" 
            cx="50%" 
            cy="50%" 
            labelLine={false} 
            label={({ name, value }) => `${name}: ${value}`}
          >
            {data && data.length > 0 && data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS_ARRAY[index % COLORS_ARRAY.length]} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
        </RechartPie>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Donut Chart Component
 * Usage: <DonutChartComponent data={data} title="Activity Distribution" />
 */
export function DonutChartComponent({ data = [], title = "", subtitle = "", height = 300, innerRadius = 60, outerRadius = 100 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RechartPie>
          <Pie 
            data={data} 
            nameKey="name" 
            dataKey="value" 
            cx="50%" 
            cy="50%" 
            innerRadius={innerRadius} 
            outerRadius={outerRadius} 
            labelLine={false} 
            label={({ name, value }) => `${name}: ${value}`}
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS_ARRAY[index % COLORS_ARRAY.length]} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
        </RechartPie>
      </ResponsiveContainer>
    </div>
  );
}

/**
 * Radar Chart Component
 * Usage: <RadarChartComponent data={data} keys={["calls", "visits", "orders"]} title="Performance Radar" />
 */
export function RadarChartComponent({ data = [], keys = [], title = "", subtitle = "", height = 300 }) {
  return (
    <div style={{ width: "100%" }}>
      {title && (
        <div style={{ marginBottom: 12 }}>
          <h4 style={{ margin: 0, fontSize: 14, fontWeight: 700, color: "#1a1a2e" }}>{title}</h4>
          {subtitle && <p style={{ margin: "2px 0 0", fontSize: 12, color: "#9ca3af" }}>{subtitle}</p>}
        </div>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <RadarChart data={data} margin={{ top: 20, right: 80, bottom: 20, left: 80 }}>
          <PolarGrid stroke="#f3f4f6" />
          <PolarAngleAxis dataKey="subject" stroke="#9ca3af" style={{ fontSize: 12 }} />
          <PolarRadiusAxis stroke="#9ca3af" style={{ fontSize: 12 }} />
          <Radar name={keys[0]} dataKey={keys[0]} stroke={CHART_COLORS.primary} fill={CHART_COLORS.primary} fillOpacity={0.5} />
          {keys.length > 1 && <Radar name={keys[1]} dataKey={keys[1]} stroke={CHART_COLORS.success} fill={CHART_COLORS.success} fillOpacity={0.3} />}
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
