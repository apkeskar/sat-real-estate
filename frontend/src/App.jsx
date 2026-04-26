import React, { useState, useEffect, useCallback } from "react";
import Map from "./components/Map.jsx";
import CitySelector from "./components/CitySelector.jsx";
import LayerControls, { DEFAULT_LAYERS } from "./components/LayerControls.jsx";
import TimeSlider from "./components/TimeSlider.jsx";
import Charts from "./components/Charts.jsx";
import SubmarketTable from "./components/SubmarketTable.jsx";
import InvestmentPanel from "./components/InvestmentPanel.jsx";
import {
  getCities, getCityDetail, getCityTimeSeries,
  getGrowthGrid, getSubmarkets, getPuneProjects, getReraRefresh,
  getSatelliteMetrics,
} from "./api/client.js";

// ── Metric bar at the top of right panel ──────────────────────────────────────

function MetricBadge({ label, value, delta, suffix = "" }) {
  const isPos = delta > 0;
  return (
    <div className="metric-cell">
      <div className="metric-label">{label}</div>
      <div className="metric-value" style={{ fontSize: 15 }}>{value}{suffix}</div>
      {delta !== undefined && (
        <div className={`metric-delta ${isPos ? "delta-up" : "delta-down"}`}>
          {isPos ? "+" : ""}{delta}%
        </div>
      )}
    </div>
  );
}

// ── Status strip ──────────────────────────────────────────────────────────────

function StatusStrip({ cityId, year, metrics, loading }) {
  if (loading) return <div className="loading-row" style={{ padding: "6px 16px" }}><div className="spinner" /> Loading satellite data…</div>;
  if (!metrics) return null;
  return (
    <div style={{ display: "flex", gap: 4, padding: "4px 16px", background: "var(--bg-2)", borderBottom: "1px solid var(--border)", flexWrap: "wrap" }}>
      <div style={{ fontSize: 10, color: "var(--text-1)", padding: "4px 0", flexBasis: "100%", fontWeight: 600 }}>
        {cityId?.toUpperCase()} · {year} Satellite Snapshot
      </div>
      <div style={{ display: "flex", gap: 24, fontSize: 11 }}>
        <span>Built-up: <strong>{metrics.built_up_km2} km²</strong> <span style={{ color: "var(--green)" }}>(+{metrics.built_up_growth_pct_5yr}% 5yr)</span></span>
        <span>NDVI: <strong>{metrics.ndvi_mean?.toFixed(3)}</strong> <span style={{ color: "var(--red)" }}>({metrics.ndvi_change_5yr > 0 ? "+" : ""}{metrics.ndvi_change_5yr?.toFixed(3)} 5yr)</span></span>
        <span>Night Light: <strong>{metrics.night_light?.toFixed(1)} nW</strong> <span style={{ color: "var(--green)" }}>(+{metrics.night_light_growth_pct_5yr}% 5yr)</span></span>
        <span>Price Index: <strong>{metrics.price_index?.toFixed(0)}</strong> <span style={{ color: "var(--green)" }}>(+{metrics.price_growth_pct_5yr}% 5yr)</span></span>
      </div>
    </div>
  );
}

// ── Main App ──────────────────────────────────────────────────────────────────

export default function App() {
  const [cities, setCities] = useState([]);
  const [selectedCity, setSelectedCity] = useState("pune");
  const [cityDetail, setCityDetail] = useState(null);
  const [timeSeries, setTimeSeries] = useState(null);
  const [layers, setLayers] = useState(DEFAULT_LAYERS);
  const [year, setYear] = useState(2025);
  const [growthGrid, setGrowthGrid] = useState(null);
  const [submarkets, setSubmarkets] = useState(null);
  const [reraProjects, setReraProjects] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [metricsLoading, setMetricsLoading] = useState(false);
  const [rightTab, setRightTab] = useState("invest");
  const [reraRefreshing, setReraRefreshing] = useState(false);

  // Initial city list
  useEffect(() => {
    getCities().then(setCities).catch(() => {});
  }, []);

  // City change
  useEffect(() => {
    if (!selectedCity) return;
    setCityDetail(null);
    setTimeSeries(null);
    setGrowthGrid(null);
    setSubmarkets(null);
    setReraProjects(null);

    getCityDetail(selectedCity).then(setCityDetail).catch(() => {});
    getCityTimeSeries(selectedCity).then(setTimeSeries).catch(() => {});

    // Growth grid is expensive – load with lower resolution for non-Pune
    const res = selectedCity === "pune" ? 1000 : 1500;
    getGrowthGrid(selectedCity, res).then(setGrowthGrid).catch(() => {});
    getSubmarkets(selectedCity).then((d) => setSubmarkets(d.submarkets)).catch(() => {});

    if (selectedCity === "pune") {
      getPuneProjects().then((d) => setReraProjects(d.projects)).catch(() => {});
    }
  }, [selectedCity]);

  // Year change → fetch satellite metrics
  useEffect(() => {
    if (!selectedCity) return;
    setMetrics(null);
    setMetricsLoading(true);
    getSatelliteMetrics(selectedCity, year)
      .then(setMetrics)
      .catch(() => {})
      .finally(() => setMetricsLoading(false));
  }, [selectedCity, year]);

  const handleLayerChange = useCallback((id, val) => {
    setLayers((prev) => ({ ...prev, [id]: val }));
  }, []);

  const handleReraRefresh = async () => {
    setReraRefreshing(true);
    try {
      await getReraRefresh();
      setTimeout(() => {
        getPuneProjects().then((d) => setReraProjects(d.projects)).catch(() => {});
        setReraRefreshing(false);
      }, 8000);
    } catch {
      setReraRefreshing(false);
    }
  };

  const currentCity = cities.find((c) => c.id === selectedCity);

  return (
    <div className="app">
      {/* ── Top bar ── */}
      <div className="topbar">
        <div className="topbar-brand">
          🛰 Urban Growth Intelligence <span>· India</span>
        </div>
        <div className="topbar-spacer" />
        <div style={{ fontSize: 10, color: "var(--text-1)" }}>
          Satellite · ML Growth Predictions · Real Estate Investment Scoring
        </div>
        {selectedCity === "pune" && (
          <button
            className={`btn ${reraRefreshing ? "" : "btn-primary"}`}
            onClick={handleReraRefresh}
            disabled={reraRefreshing}
            style={{ marginLeft: 8 }}
          >
            {reraRefreshing ? <><span className="spinner" /> Refreshing…</> : "⟳ Refresh RERA"}
          </button>
        )}
      </div>

      {/* ── Satellite status strip ── */}
      <StatusStrip cityId={selectedCity} year={year} metrics={metrics} loading={metricsLoading} />

      {/* ── Main layout ── */}
      <div className="main-area">
        {/* Left sidebar */}
        <div className="sidebar">
          <div className="sidebar-scroll">
            <CitySelector cities={cities} selected={selectedCity} onChange={setSelectedCity} />
            <TimeSlider year={year} onChange={setYear} />
            <LayerControls enabled={layers} onChange={handleLayerChange} />
            <Charts timeSeries={timeSeries} />
            <SubmarketTable
              submarkets={submarkets}
              onSelect={(sm) => {
                // Could fly to submarket on the map
                if (sm.center) window.dispatchEvent(new CustomEvent("flyTo", { detail: sm.center }));
              }}
            />
          </div>
        </div>

        {/* Map */}
        <div className="map-area">
          <Map
            city={cityDetail}
            layers={layers}
            growthGrid={growthGrid}
            submarkets={submarkets}
            reraProjects={reraProjects}
          />

          {/* Legend overlay */}
          {layers.growth_grid && (
            <div style={{
              position: "absolute", bottom: 24, right: 12, zIndex: 1000,
              background: "var(--bg-2)", border: "1px solid var(--border)",
              borderRadius: 8, padding: "10px 14px", fontSize: 11,
            }}>
              <div style={{ fontWeight: 600, marginBottom: 8, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px", fontSize: 10 }}>
                Growth Probability (2030)
              </div>
              {[["≥ 80%", "#f85149"], ["60–80%", "#ef8c3e"], ["40–60%", "#ffd166"], ["20–40%", "#74c69d"], ["< 20%", "#2d6a4f"]].map(([l, c]) => (
                <div key={l} style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                  <div style={{ width: 12, height: 12, borderRadius: 2, background: c, opacity: 0.7 }} />
                  <span style={{ color: "var(--text-1)" }}>{l}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right panel */}
        <div className="right-panel">
          <div style={{ padding: "10px 12px", borderBottom: "1px solid var(--border)", fontSize: 12, fontWeight: 600, color: "var(--text-1)", textTransform: "uppercase", letterSpacing: "0.5px" }}>
            {currentCity?.name ?? "—"} · Investment Analysis
          </div>

          <div className="tabs">
            {[["invest", "Score"], ["submarkets", "Submarkets"], ["rera", "RERA"]].map(([id, label]) => (
              <div
                key={id}
                className={`tab ${rightTab === id ? "active" : ""}`}
                onClick={() => setRightTab(id)}
              >
                {label}
              </div>
            ))}
          </div>

          {rightTab === "invest" && (
            <InvestmentPanel cityId={selectedCity} />
          )}

          {rightTab === "submarkets" && (
            <div style={{ flex: 1, overflow: "hidden auto", padding: 12 }}>
              <SubmarketTable
                submarkets={submarkets}
                onSelect={() => {}}
              />
            </div>
          )}

          {rightTab === "rera" && (
            <div style={{ flex: 1, overflow: "hidden auto", padding: 12 }}>
              {selectedCity !== "pune" ? (
                <div style={{ fontSize: 12, color: "var(--text-1)", padding: 12 }}>
                  RERA detail available for Pune in this version.<br />
                  Select Pune to view MahaRERA project data.
                </div>
              ) : reraProjects ? (
                <>
                  <div style={{ marginBottom: 10, fontSize: 11, color: "var(--text-1)" }}>
                    {reraProjects.length} active RERA projects shown.
                    Enable <strong>RERA Projects</strong> layer on the map to see them.
                  </div>
                  {reraProjects.slice(0, 12).map((p) => (
                    <div key={p.rera_id} className="card" style={{ marginBottom: 8 }}>
                      <div className="card-body" style={{ padding: "8px 10px" }}>
                        <div style={{ fontSize: 12, fontWeight: 600 }}>{p.name}</div>
                        <div style={{ fontSize: 10, color: "var(--text-1)" }}>{p.promoter}</div>
                        <div style={{ display: "flex", gap: 12, marginTop: 4, fontSize: 10 }}>
                          <span>{p.units} units</span>
                          <span style={{ color: p.status === "Completed" ? "var(--green)" : "var(--orange)" }}>{p.status}</span>
                          <span>{p.completion_date}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </>
              ) : (
                <div className="loading-row"><div className="spinner" /> Loading RERA data…</div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
