import React from "react";

export default function TimeSlider({ year, onChange }) {
  return (
    <div className="card">
      <div className="card-header"><span>📅</span> Satellite Year</div>
      <div className="card-body">
        <div className="slider-wrap">
          <div className="slider-label">
            <span>2005</span>
            <span style={{ color: "var(--accent)", fontWeight: 700, fontSize: 13 }}>{year}</span>
            <span>2025</span>
          </div>
          <input
            type="range"
            min={2005}
            max={2025}
            value={year}
            onChange={(e) => onChange(Number(e.target.value))}
          />
        </div>
      </div>
    </div>
  );
}
