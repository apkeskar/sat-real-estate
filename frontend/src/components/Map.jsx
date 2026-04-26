import React, { useEffect, useRef, useMemo } from "react";
import {
  MapContainer, TileLayer, CircleMarker, Polygon,
  Popup, useMap, LayerGroup,
} from "react-leaflet";
import L from "leaflet";

// Fix Leaflet default icon path in Vite
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

function growthColor(prob) {
  if (prob >= 0.80) return "#f85149";
  if (prob >= 0.60) return "#ef8c3e";
  if (prob >= 0.40) return "#ffd166";
  if (prob >= 0.20) return "#74c69d";
  return "#2d6a4f";
}

function nightLightColor(val) {
  const norm = Math.min(1, val / 150);
  const r = Math.floor(norm * 255);
  const g = Math.floor(norm * 200);
  return `rgb(${r},${g},0)`;
}

function scoreColor(s) {
  if (s >= 8.5) return "#3fb950";
  if (s >= 7.5) return "#58a6ff";
  if (s >= 6.5) return "#d29922";
  return "#f85149";
}

// Fly to city when cityId changes
function FlyToCity({ center }) {
  const map = useMap();
  useEffect(() => {
    if (center) map.flyTo(center, 11, { duration: 1.4 });
  }, [center, map]);
  return null;
}

export default function Map({ city, layers, growthGrid, submarkets, reraProjects }) {
  const center = city?.center ?? [20.5937, 78.9629];

  const gridCells = useMemo(() => {
    if (!growthGrid?.cells || !layers.growth_grid) return [];
    return growthGrid.cells.filter((c) => c.growth_prob_2030 > 0.15);
  }, [growthGrid, layers.growth_grid]);

  const res_deg = growthGrid?.resolution_m
    ? growthGrid.resolution_m / 111_000
    : 0.009;

  return (
    <MapContainer
      center={center}
      zoom={11}
      style={{ width: "100%", height: "100%" }}
      zoomControl={true}
    >
      <TileLayer
        attribution='&copy; <a href="https://carto.com/">CartoDB</a>'
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        subdomains="abcd"
        maxZoom={19}
      />

      {city && <FlyToCity center={city.center} />}

      {/* Growth grid heatmap */}
      {layers.growth_grid && gridCells.map((cell, i) => {
        const lat = cell.lat;
        const lng = cell.lng;
        const half = res_deg / 2;
        const positions = [
          [lat - half, lng - half],
          [lat - half, lng + half],
          [lat + half, lng + half],
          [lat + half, lng - half],
        ];
        return (
          <Polygon
            key={`gc-${i}`}
            positions={positions}
            pathOptions={{
              fillColor: growthColor(cell.growth_prob_2030),
              fillOpacity: 0.45,
              color: "transparent",
              weight: 0,
            }}
          >
            <Popup>
              <div style={{ minWidth: 160 }}>
                <strong style={{ fontSize: 12 }}>Growth Prediction</strong>
                <div style={{ fontSize: 11, marginTop: 6, lineHeight: 1.6 }}>
                  <div>Growth prob 2030: <strong style={{ color: growthColor(cell.growth_prob_2030) }}>{(cell.growth_prob_2030 * 100).toFixed(0)}%</strong></div>
                  <div>Built-up 2025: {(cell.buildup_2025 * 100).toFixed(0)}%</div>
                  <div>Night light: {cell.night_light.toFixed(1)} nW</div>
                  <div>NDVI: {cell.ndvi.toFixed(3)}</div>
                </div>
              </div>
            </Popup>
          </Polygon>
        );
      })}

      {/* Night-light overlay */}
      {layers.night_lights && gridCells.map((cell, i) => {
        if (cell.night_light < 20) return null;
        const lat = cell.lat;
        const lng = cell.lng;
        const half = res_deg / 2;
        const positions = [
          [lat - half, lng - half], [lat - half, lng + half],
          [lat + half, lng + half], [lat + half, lng - half],
        ];
        return (
          <Polygon
            key={`nl-${i}`}
            positions={positions}
            pathOptions={{
              fillColor: nightLightColor(cell.night_light),
              fillOpacity: 0.30,
              color: "transparent",
              weight: 0,
            }}
          />
        );
      })}

      {/* Growth corridors */}
      {layers.corridors && city?.growth_corridors?.map((c) => (
        <CircleMarker
          key={c.name}
          center={[c.lat, c.lng]}
          radius={10 + c.strength * 10}
          pathOptions={{
            color: "#58a6ff",
            fillColor: "#58a6ff",
            fillOpacity: 0.25,
            weight: 2,
          }}
        >
          <Popup>
            <div>
              <strong style={{ fontSize: 12 }}>{c.name}</strong>
              <div style={{ fontSize: 11, marginTop: 4 }}>
                Growth corridor strength: <strong>{(c.strength * 10).toFixed(1)}/10</strong>
              </div>
            </div>
          </Popup>
        </CircleMarker>
      ))}

      {/* Submarkets */}
      {layers.submarkets && submarkets?.map((sm) => {
        if (!sm.polygon) return null;
        const positions = sm.polygon.map((p) => [p[0], p[1]]);
        const color = scoreColor(sm.investment_score);
        return (
          <Polygon
            key={sm.id}
            positions={positions}
            pathOptions={{
              color,
              fillColor: color,
              fillOpacity: 0.18,
              weight: 2,
            }}
          >
            <Popup>
              <div style={{ minWidth: 200 }}>
                <strong style={{ fontSize: 13 }}>{sm.name}</strong>
                <div style={{ fontSize: 10, color: "#8b949e", marginBottom: 6 }}>{sm.zone} · {sm.tier}</div>
                <div style={{ fontSize: 11, lineHeight: 1.8 }}>
                  <div>Score: <strong style={{ color }}>{sm.investment_score}/10</strong></div>
                  <div>Price: ₹{sm.current_price_sqft?.toLocaleString()}/sqft</div>
                  <div>5-yr growth: <strong style={{ color: "#3fb950" }}>+{sm.price_5yr_pct}%</strong></div>
                  <div>Land 5-yr: <strong style={{ color: "#3fb950" }}>+{sm.land_5yr_pct}%</strong></div>
                  <div>Recommendation: <strong>{sm.recommendation}</strong></div>
                </div>
                {sm.key_drivers?.[0] && (
                  <div style={{ fontSize: 10, marginTop: 6, padding: "4px 6px", background: "rgba(63,185,80,0.1)", borderRadius: 4, color: "#3fb950" }}>
                    ▲ {sm.key_drivers[0]}
                  </div>
                )}
              </div>
            </Popup>
          </Polygon>
        );
      })}

      {/* RERA projects */}
      {layers.rera && reraProjects?.map((p, i) => (
        <CircleMarker
          key={`rera-${i}`}
          center={[p.lat, p.lng]}
          radius={5}
          pathOptions={{
            color: "#3fb950",
            fillColor: "#3fb950",
            fillOpacity: 0.8,
            weight: 1,
          }}
        >
          <Popup>
            <div style={{ minWidth: 180 }}>
              <strong style={{ fontSize: 12 }}>{p.name}</strong>
              <div style={{ fontSize: 10, color: "#8b949e" }}>{p.promoter}</div>
              <div style={{ fontSize: 11, marginTop: 6, lineHeight: 1.7 }}>
                <div>Type: {p.type}</div>
                <div>Units: {p.units?.toLocaleString()}</div>
                <div>Status: <strong>{p.status}</strong></div>
                <div>Completion: {p.completion_date}</div>
                <div style={{ fontSize: 9, color: "#8b949e" }}>RERA: {p.rera_id}</div>
              </div>
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
