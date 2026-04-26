import React from "react";

const LAYERS = [
  { id: "growth_grid",  label: "Growth Hotspots (ML)",    color: "#f85149", defaultOn: true },
  { id: "corridors",    label: "Growth Corridors",         color: "#58a6ff", defaultOn: true },
  { id: "submarkets",   label: "Submarkets",               color: "#bc8cff", defaultOn: true },
  { id: "rera",         label: "RERA Projects",            color: "#3fb950", defaultOn: false },
  { id: "night_lights", label: "Night-light Intensity",    color: "#d29922", defaultOn: false },
];

export default function LayerControls({ enabled, onChange }) {
  return (
    <div className="card">
      <div className="card-header"><span>🗺</span> Map Layers</div>
      <div className="card-body" style={{ padding: "8px 12px" }}>
        {LAYERS.map((l) => (
          <div
            key={l.id}
            className="layer-row"
            onClick={() => onChange(l.id, !enabled[l.id])}
          >
            <div className="layer-dot" style={{ background: l.color }} />
            <span className="layer-label">{l.label}</span>
            <div className={`layer-toggle ${enabled[l.id] ? "on" : ""}`} />
          </div>
        ))}
      </div>
    </div>
  );
}

export const DEFAULT_LAYERS = Object.fromEntries(
  LAYERS.map((l) => [l.id, l.defaultOn])
);
