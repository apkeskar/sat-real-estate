"""
Urban growth prediction model.

Uses gradient-boosted trees trained on synthetic features that mirror
real satellite-derived inputs (built-up probability, NDVI, night-light,
distance to growth attractors). Replace `_generate_training_data` with
real Earth Engine / GHSL extracts for production.
"""

import math
import random
from functools import lru_cache

import numpy as np

try:
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


# ── synthetic training-data generation ────────────────────────────────────────

def _dist(lat1, lng1, lat2, lng2) -> float:
    """Haversine distance in km."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def _generate_training_data(city: dict, n_samples: int = 4000) -> tuple:
    """
    Generate (X, y) training pairs for one city.
    Features: [dist_center, dist_nearest_corridor, existing_buildup,
               ndvi, night_light, slope_proxy, highway_access]
    Label: 1 if cell urbanised in next 5 years, else 0.
    """
    rng = random.Random(42)
    clat, clng = city["center"]
    corridors = city["growth_corridors"]

    rows, labels = [], []
    for _ in range(n_samples):
        bbox = city["bbox"]  # [lat_min, lng_min, lat_max, lng_max]
        lat = rng.uniform(bbox[0], bbox[2])
        lng = rng.uniform(bbox[1], bbox[3])

        d_center = _dist(lat, lng, clat, clng)
        d_corr = min(_dist(lat, lng, c["lat"], c["lng"]) for c in corridors)
        corr_strength = max(
            c["strength"] * max(0, 1 - _dist(lat, lng, c["lat"], c["lng"]) / 8)
            for c in corridors
        )

        # existing urbanisation probability (denser near centre / corridors)
        buildup = min(1.0, max(0.0, 0.9 - d_center / 12 + corr_strength * 0.3 + rng.gauss(0, 0.1)))
        ndvi = max(0.0, 0.5 - buildup * 0.4 + rng.gauss(0, 0.05))
        night_light = buildup * 80 + corr_strength * 30 + rng.gauss(0, 5)
        slope_proxy = abs(rng.gauss(0, 0.15))      # flat land = low slope
        highway_access = max(0, 1 - d_corr / 15)   # proxy

        # label: probability of urbanising in next 5 years
        p = (
            0.35 * corr_strength
            + 0.20 * (1 - d_center / 20)
            + 0.15 * (1 - buildup)       # room to grow
            + 0.15 * highway_access
            + 0.10 * (night_light / 100)
            - 0.15 * slope_proxy
            + rng.gauss(0, 0.08)
        )
        p = max(0, min(1, p))
        label = 1 if buildup < 0.85 and rng.random() < p else 0

        rows.append([d_center, d_corr, buildup, ndvi, night_light, slope_proxy, highway_access])
        labels.append(label)

    return np.array(rows, dtype=float), np.array(labels, dtype=int)


# ── model registry ─────────────────────────────────────────────────────────────

_models: dict[str, tuple] = {}   # city_id -> (scaler, clf)


def _train_city(city: dict):
    if not SKLEARN_AVAILABLE:
        return
    X, y = _generate_training_data(city)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    clf = GradientBoostingClassifier(n_estimators=120, max_depth=4, learning_rate=0.08, random_state=42)
    clf.fit(X_scaled, y)
    _models[city["id"]] = (scaler, clf)


def ensure_trained(city: dict):
    if city["id"] not in _models:
        _train_city(city)


# ── grid prediction ────────────────────────────────────────────────────────────

@lru_cache(maxsize=24)
def predict_growth_grid(city_id: str, grid_size_m: int = 1000) -> list[dict]:
    """
    Return a list of grid-cell dicts with growth prediction.
    Falls back to a deterministic formula when sklearn is unavailable.
    """
    from data.cities_data import CITIES
    city = CITIES[city_id]
    ensure_trained(city)

    bbox = city["bbox"]  # [lat_min, lng_min, lat_max, lng_max]
    clat, clng = city["center"]
    corridors = city["growth_corridors"]

    # cell size in degrees
    lat_step = grid_size_m / 111_000
    lng_step = grid_size_m / (111_000 * math.cos(math.radians(clat)))

    cells = []
    lat = bbox[0]
    while lat < bbox[2]:
        lng = bbox[1]
        while lng < bbox[3]:
            cell_lat = lat + lat_step / 2
            cell_lng = lng + lng_step / 2

            d_center = _dist(cell_lat, cell_lng, clat, clng)
            d_corr = min(_dist(cell_lat, cell_lng, c["lat"], c["lng"]) for c in corridors)
            corr_strength = max(
                c["strength"] * max(0, 1 - _dist(cell_lat, cell_lng, c["lat"], c["lng"]) / 8)
                for c in corridors
            )

            buildup = min(1.0, max(0.0, 0.9 - d_center / 12 + corr_strength * 0.3))
            ndvi = max(0.0, 0.5 - buildup * 0.4)
            night_light = buildup * 80 + corr_strength * 30
            slope_proxy = 0.05
            highway_access = max(0, 1 - d_corr / 15)

            feat = np.array([[d_center, d_corr, buildup, ndvi, night_light, slope_proxy, highway_access]])

            if SKLEARN_AVAILABLE and city_id in _models:
                scaler, clf = _models[city_id]
                prob = float(clf.predict_proba(scaler.transform(feat))[0, 1])
            else:
                prob = max(0, min(1,
                    0.35 * corr_strength
                    + 0.20 * (1 - d_center / 20)
                    + 0.15 * (1 - buildup)
                    + 0.15 * highway_access
                    + 0.10 * (night_light / 100)
                    - 0.15 * slope_proxy
                ))

            # suppress already-saturated cells
            if buildup > 0.92:
                growth_prob = 0.0
            elif buildup < 0.05:
                growth_prob = prob * 0.3  # very remote
            else:
                growth_prob = prob

            cells.append({
                "lat": round(cell_lat, 5),
                "lng": round(cell_lng, 5),
                "buildup_2025": round(buildup, 3),
                "growth_prob_2030": round(growth_prob, 3),
                "ndvi": round(ndvi, 3),
                "night_light": round(night_light, 1),
            })
            lng += lng_step
        lat += lat_step

    return cells
