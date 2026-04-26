"""
Growth prediction endpoints — returns ML-generated grid-cell probabilities.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from data.cities_data import CITIES
from ml.growth_predictor import predict_growth_grid, ensure_trained

router = APIRouter()


@router.get("/{city_id}/grid")
def growth_grid(city_id: str, resolution_m: int = 1000):
    """
    Returns growth probability for each grid cell.
    resolution_m: cell size in metres (500–2000 recommended for MVP).
    """
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    resolution_m = max(500, min(2000, resolution_m))
    cells = predict_growth_grid(city_id, resolution_m)
    return {
        "city_id": city_id,
        "resolution_m": resolution_m,
        "cell_count": len(cells),
        "cells": cells,
        "legend": {
            "low":    [0.00, 0.30],
            "medium": [0.30, 0.60],
            "high":   [0.60, 0.80],
            "very_high": [0.80, 1.00],
        },
    }


@router.get("/{city_id}/hotspots")
def hotspots(city_id: str, top_n: int = 20, resolution_m: int = 1000):
    """Returns the top-N highest-growth-probability cells."""
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    cells = predict_growth_grid(city_id, resolution_m)
    ranked = sorted(cells, key=lambda c: c["growth_prob_2030"], reverse=True)[:top_n]
    return {"city_id": city_id, "hotspots": ranked}


@router.get("/{city_id}/forecast-summary")
def forecast_summary(city_id: str):
    """City-level 5-year forecast summary."""
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    cells = predict_growth_grid(city_id, 1000)
    total = len(cells)
    high = sum(1 for c in cells if c["growth_prob_2030"] >= 0.6)
    medium = sum(1 for c in cells if 0.3 <= c["growth_prob_2030"] < 0.6)
    low = sum(1 for c in cells if c["growth_prob_2030"] < 0.3)

    current_buildup = city["built_up_km2"][-1]
    high_growth_km2 = high * 1.0   # 1 km² per cell
    expected_new_km2 = round(high_growth_km2 * 0.65, 1)   # ~65% of high-prob cells will urbanise

    return {
        "city_id": city_id,
        "forecast_horizon": "2025–2030",
        "current_built_up_km2": current_buildup,
        "expected_new_built_up_km2": expected_new_km2,
        "expected_built_up_2030_km2": round(current_buildup + expected_new_km2, 1),
        "grid_summary": {
            "total_cells": total,
            "high_prob_cells": high,
            "medium_prob_cells": medium,
            "low_prob_cells": low,
        },
        "model": "GradientBoostingClassifier (sklearn)",
        "key_features": [
            "Distance from CBD",
            "Distance from nearest growth corridor",
            "2025 built-up probability",
            "NDVI",
            "Night-light intensity",
            "Highway/transit access proxy",
        ],
        "disclaimer": "Predictions are generated from satellite-derived synthetic features. "
                      "Connect Earth Engine for production-grade rasters.",
    }
