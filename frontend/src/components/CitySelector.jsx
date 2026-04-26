import React from "react";

export default function CitySelector({ cities, selected, onChange }) {
  return (
    <div className="card">
      <div className="card-header">
        <span>🌆</span> City Explorer
      </div>
      <div className="card-body">
        <select
          className="city-select"
          value={selected}
          onChange={(e) => onChange(e.target.value)}
        >
          {cities.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name} — {c.state}
            </option>
          ))}
        </select>
        {cities.find((c) => c.id === selected) && (() => {
          const c = cities.find((x) => x.id === selected);
          return (
            <div style={{ marginTop: 10 }} className="metric-grid">
              <div className="metric-cell">
                <div className="metric-label">Investment Grade</div>
                <div className="metric-value" style={{ fontSize: 20 }}>
                  <span className={`grade-badge grade-${c.investment_grade.replace("+", "plus")}`}>{c.investment_grade}</span>
                </div>
              </div>
              <div className="metric-cell">
                <div className="metric-label">Growth Score</div>
                <div className="metric-value">{c.growth_score}<span style={{ fontSize: 11, color: "var(--text-1)" }}>/10</span></div>
              </div>
              <div className="metric-cell" style={{ gridColumn: "1 / -1" }}>
                <div className="metric-label">Population 2025</div>
                <div className="metric-value" style={{ fontSize: 14 }}>
                  {(c.population_2025 / 1_000_000).toFixed(1)}M
                </div>
              </div>
            </div>
          );
        })()}
      </div>
    </div>
  );
}
