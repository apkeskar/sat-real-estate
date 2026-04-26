import React, { useEffect, useState } from "react";
import { getCityRecommendation, getForecastSummary } from "../api/client";

function ScoreBar({ label, value, color }) {
  return (
    <div style={{ marginBottom: 8 }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10, color: "var(--text-1)", marginBottom: 3 }}>
        <span>{label}</span>
        <span style={{ color: "var(--text-0)", fontWeight: 600 }}>{value.toFixed(1)}</span>
      </div>
      <div className="score-bar-bg">
        <div
          className="score-bar-fill"
          style={{ width: `${value * 10}%`, background: color }}
        />
      </div>
    </div>
  );
}

function gradeClass(g) {
  return `grade-${g?.replace("+", "plus")}`;
}

function outlookClass(g) {
  return `outlook-${g?.replace("+", "plus")}`;
}

export default function InvestmentPanel({ cityId }) {
  const [rec, setRec] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [tab, setTab] = useState("score");

  useEffect(() => {
    if (!cityId) return;
    setRec(null);
    setForecast(null);
    getCityRecommendation(cityId).then(setRec).catch(() => {});
    getForecastSummary(cityId).then(setForecast).catch(() => {});
  }, [cityId]);

  if (!rec) {
    return (
      <div style={{ flex: 1, overflow: "hidden auto", padding: 12 }}>
        <div className="loading-row"><div className="spinner" /> Analysing…</div>
      </div>
    );
  }

  const comp = rec.components || {};

  return (
    <div style={{ flex: 1, overflow: "hidden auto" }}>
      <div className="tabs" style={{ padding: "0 12px" }}>
        {["score", "forecast", "risks"].map((t) => (
          <div
            key={t}
            className={`tab ${tab === t ? "active" : ""}`}
            style={{ textTransform: "capitalize" }}
            onClick={() => setTab(t)}
          >
            {t}
          </div>
        ))}
      </div>

      <div className="tab-content">
        {tab === "score" && (
          <>
            {/* Overall score */}
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
              <div>
                <div style={{ fontSize: 10, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px" }}>
                  Composite Score
                </div>
                <div style={{ fontSize: 32, fontWeight: 700, lineHeight: 1.1, color: "var(--text-0)" }}>
                  {rec.composite_score}
                </div>
                <div style={{ fontSize: 10, color: "var(--text-1)" }}>out of 10.0</div>
              </div>
              <div style={{ flex: 1 }} />
              <span className={`grade-badge ${gradeClass(rec.grade)}`} style={{ fontSize: 18, padding: "4px 14px" }}>
                {rec.grade}
              </span>
            </div>

            {/* Outlook */}
            <div className={`outlook-banner ${outlookClass(rec.grade)}`}>
              {rec.investment_outlook}
            </div>

            {/* Component bars */}
            <div style={{ marginBottom: 12 }}>
              <ScoreBar label="Satellite Growth Velocity" value={comp.growth_velocity ?? 0} color="#58a6ff" />
              <ScoreBar label="Night-light Economic Activity" value={comp.night_light_growth ?? 0} color="#d29922" />
              <ScoreBar label="Price Appreciation Momentum" value={comp.price_momentum ?? 0} color="#bc8cff" />
              <ScoreBar label="ML Hotspot Density" value={comp.ml_hotspot_density ?? 0} color="#f85149" />
              <ScoreBar label="Infrastructure Catalysts" value={comp.infrastructure_catalyst ?? 0} color="#3fb950" />
            </div>

            {/* Top zones */}
            {rec.top_growth_zones && (
              <div>
                <div style={{ fontSize: 10, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px", marginBottom: 6 }}>
                  Top Growth Zones
                </div>
                {rec.top_growth_zones.map((z) => (
                  <div key={z} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4, fontSize: 12 }}>
                    <span style={{ color: "var(--green)", fontSize: 10 }}>▲</span>
                    <span>{z}</span>
                  </div>
                ))}
              </div>
            )}
          </>
        )}

        {tab === "forecast" && (
          <>
            <div className="metric-grid" style={{ marginBottom: 12 }}>
              <div className="metric-cell">
                <div className="metric-label">3-yr Price ↑</div>
                <div className="metric-value delta-up">+{rec.price_forecast_3yr_pct}%</div>
              </div>
              <div className="metric-cell">
                <div className="metric-label">5-yr Price ↑</div>
                <div className="metric-value delta-up">+{rec.price_forecast_5yr_pct}%</div>
              </div>
            </div>

            {forecast && (
              <>
                <div className="metric-grid" style={{ marginBottom: 12 }}>
                  <div className="metric-cell">
                    <div className="metric-label">2025 Built-up</div>
                    <div className="metric-value" style={{ fontSize: 14 }}>{forecast.current_built_up_km2} km²</div>
                  </div>
                  <div className="metric-cell">
                    <div className="metric-label">New by 2030</div>
                    <div className="metric-value delta-up" style={{ fontSize: 14 }}>+{forecast.expected_new_built_up_km2} km²</div>
                  </div>
                  <div className="metric-cell" style={{ gridColumn: "1 / -1" }}>
                    <div className="metric-label">High-probability growth cells</div>
                    <div className="metric-value" style={{ fontSize: 14 }}>
                      {forecast.grid_summary?.high_prob_cells ?? "–"}{" "}
                      <span style={{ fontSize: 10, color: "var(--text-1)" }}>of {forecast.grid_summary?.total_cells ?? "–"} km² cells</span>
                    </div>
                  </div>
                </div>
                <div style={{ fontSize: 10, color: "var(--text-1)", lineHeight: 1.5, marginBottom: 10 }}>
                  {forecast.disclaimer}
                </div>
              </>
            )}

            {rec.best_use_cases && (
              <div>
                <div style={{ fontSize: 10, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px", marginBottom: 6 }}>
                  Best Use Cases
                </div>
                {rec.best_use_cases.map((u) => (
                  <div key={u} style={{ fontSize: 12, marginBottom: 4, display: "flex", gap: 6 }}>
                    <span style={{ color: "var(--accent)" }}>→</span>
                    <span>{u}</span>
                  </div>
                ))}
              </div>
            )}
          </>
        )}

        {tab === "risks" && (
          <div>
            <div style={{ fontSize: 10, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px", marginBottom: 10 }}>
              Key Risk Factors
            </div>
            {(rec.key_risks || []).map((r) => (
              <div key={r} style={{ display: "flex", gap: 8, marginBottom: 10, fontSize: 12 }}>
                <span style={{ color: "var(--orange)", marginTop: 1, flexShrink: 0 }}>⚠</span>
                <span style={{ lineHeight: 1.5 }}>{r}</span>
              </div>
            ))}
            <div style={{ marginTop: 16, padding: 10, background: "var(--bg-3)", borderRadius: 6, fontSize: 10, color: "var(--text-1)", lineHeight: 1.5 }}>
              <strong style={{ color: "var(--text-0)" }}>Disclaimer:</strong> Predictions are derived from satellite imagery and ML models.
              Always conduct independent due-diligence before investment decisions.
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
