import React, { useState } from "react";
import {
  AreaChart, Area, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend,
} from "recharts";

const tooltipStyle = {
  backgroundColor: "#21262d",
  border: "1px solid #30363d",
  borderRadius: 6,
  color: "#e6edf3",
  fontSize: 11,
};

const TABS = ["Built-up", "NDVI", "Night Light", "Price"];

export default function Charts({ timeSeries }) {
  const [tab, setTab] = useState(0);

  if (!timeSeries) {
    return (
      <div className="card">
        <div className="card-header"><span>📈</span> Trends</div>
        <div className="loading-row"><div className="spinner" /> Loading…</div>
      </div>
    );
  }

  const data = timeSeries.series;

  return (
    <div className="card">
      <div className="card-header"><span>📈</span> 20-Year Satellite Trends</div>
      <div className="tabs">
        {TABS.map((t, i) => (
          <div key={t} className={`tab ${tab === i ? "active" : ""}`} onClick={() => setTab(i)}>{t}</div>
        ))}
      </div>

      {tab === 0 && (
        <div className="chart-wrap" style={{ padding: "8px 4px 0" }}>
          <ResponsiveContainer>
            <AreaChart data={data} margin={{ top: 4, right: 8, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="bu" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#58a6ff" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#58a6ff" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
              <XAxis dataKey="year" tick={{ fill: "#8b949e", fontSize: 9 }} interval={4} />
              <YAxis tick={{ fill: "#8b949e", fontSize: 9 }} />
              <Tooltip contentStyle={tooltipStyle} formatter={(v) => [`${v} km²`, "Built-up"]} />
              <Area type="monotone" dataKey="built_up_km2" stroke="#58a6ff" fill="url(#bu)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {tab === 1 && (
        <div className="chart-wrap" style={{ padding: "8px 4px 0" }}>
          <ResponsiveContainer>
            <AreaChart data={data} margin={{ top: 4, right: 8, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="ndvi" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3fb950" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3fb950" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
              <XAxis dataKey="year" tick={{ fill: "#8b949e", fontSize: 9 }} interval={4} />
              <YAxis tick={{ fill: "#8b949e", fontSize: 9 }} domain={[0, 0.6]} />
              <Tooltip contentStyle={tooltipStyle} formatter={(v) => [v.toFixed(3), "NDVI"]} />
              <Area type="monotone" dataKey="ndvi_mean" stroke="#3fb950" fill="url(#ndvi)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {tab === 2 && (
        <div className="chart-wrap" style={{ padding: "8px 4px 0" }}>
          <ResponsiveContainer>
            <AreaChart data={data} margin={{ top: 4, right: 8, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="nl" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#d29922" stopOpacity={0.4} />
                  <stop offset="95%" stopColor="#d29922" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
              <XAxis dataKey="year" tick={{ fill: "#8b949e", fontSize: 9 }} interval={4} />
              <YAxis tick={{ fill: "#8b949e", fontSize: 9 }} />
              <Tooltip contentStyle={tooltipStyle} formatter={(v) => [`${v.toFixed(1)} nW`, "Night Light"]} />
              <Area type="monotone" dataKey="night_light" stroke="#d29922" fill="url(#nl)" strokeWidth={2} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {tab === 3 && (
        <div className="chart-wrap" style={{ padding: "8px 4px 0" }}>
          <ResponsiveContainer>
            <LineChart data={data} margin={{ top: 4, right: 8, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
              <XAxis dataKey="year" tick={{ fill: "#8b949e", fontSize: 9 }} interval={4} />
              <YAxis tick={{ fill: "#8b949e", fontSize: 9 }} />
              <Tooltip contentStyle={tooltipStyle} />
              <Line type="monotone" dataKey="price_index" stroke="#bc8cff" strokeWidth={2} dot={false} name="Price Index" />
              <Line type="monotone" dataKey="nhb_residex" stroke="#f85149" strokeWidth={1.5} dot={false} strokeDasharray="4 2" name="NHB RESIDEX" />
              <Legend wrapperStyle={{ fontSize: 10, color: "#8b949e" }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
