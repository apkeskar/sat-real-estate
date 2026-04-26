import React from "react";

function recoClass(r) {
  if (!r) return "reco-hold";
  const s = r.toLowerCase();
  if (s.includes("strong")) return "reco-strong";
  if (s.includes("buy")) return "reco-buy";
  if (s.includes("hold")) return "reco-hold";
  return "reco-avoid";
}

function scoreColor(s) {
  if (s >= 8.5) return "var(--green)";
  if (s >= 7.5) return "var(--accent)";
  if (s >= 6.5) return "var(--orange)";
  return "var(--red)";
}

export default function SubmarketTable({ submarkets, onSelect }) {
  if (!submarkets) {
    return (
      <div className="card">
        <div className="card-header"><span>🏘</span> Submarkets</div>
        <div className="loading-row"><div className="spinner" /> Loading…</div>
      </div>
    );
  }

  const sorted = [...submarkets].sort((a, b) => b.investment_score - a.investment_score);

  return (
    <div className="card">
      <div className="card-header"><span>🏘</span> Submarket Rankings</div>
      <div style={{ padding: "4px 12px 8px" }}>
        {sorted.map((sm, i) => (
          <div key={sm.id} className="sm-row" onClick={() => onSelect && onSelect(sm)}>
            <span className="sm-rank">{i + 1}</span>
            <div style={{ flex: 1 }}>
              <div className="sm-name">{sm.name}</div>
              <div style={{ fontSize: 10, color: "var(--text-1)" }}>
                ₹{(sm.current_price_sqft || 0).toLocaleString()}/sqft ·{" "}
                <span style={{ color: "var(--green)" }}>+{sm.price_5yr_pct}% 5yr</span>
              </div>
            </div>
            <div>
              <span
                className={`reco-pill ${recoClass(sm.recommendation)}`}
                style={{ fontSize: 9 }}
              >
                {sm.recommendation?.split(" ")[0] || "–"}
              </span>
            </div>
            <div
              className="sm-score-num"
              style={{ color: scoreColor(sm.investment_score) }}
            >
              {sm.investment_score?.toFixed(1)}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
