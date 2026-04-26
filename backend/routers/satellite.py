"""
Satellite-derived layer endpoints.

In production these would proxy Google Earth Engine tile URLs or serve
precomputed COG rasters. For MVP we return computed metrics and layer metadata.
"""

import math
from fastapi import APIRouter, HTTPException
from data.cities_data import CITIES, YEARS

router = APIRouter()


def _buildup_growth_rate(city, year_idx: int) -> float:
    if year_idx < 1:
        return 0.0
    delta = city["built_up_km2"][year_idx] - city["built_up_km2"][year_idx - 1]
    return round(delta / city["built_up_km2"][year_idx - 1] * 100, 2)


@router.get("/{city_id}/layers")
def satellite_layers_meta(city_id: str):
    """Returns metadata for available map layers (tile URLs when Earth Engine is wired)."""
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    return {
        "city_id": city_id,
        "available_layers": [
            {
                "id": "buildup",
                "name": "Built-up Area (GHSL)",
                "source": "Global Human Settlement Layer",
                "years": list(range(2005, 2026)),
                "color_ramp": ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"],
                "description": "Annual built-up extent derived from Landsat/Sentinel-2",
            },
            {
                "id": "ndvi",
                "name": "Vegetation Index (NDVI)",
                "source": "Landsat 8 / Sentinel-2",
                "years": list(range(2005, 2026)),
                "color_ramp": ["#d73027", "#fc8d59", "#fee08b", "#91cf60", "#1a9850"],
                "description": "Post-monsoon NDVI composite (Oct–Nov window)",
            },
            {
                "id": "night_lights",
                "name": "Night-time Light (VIIRS)",
                "source": "NASA VIIRS / DMSP-OLS",
                "years": list(range(2013, 2026)),
                "color_ramp": ["#000000", "#1a1a2e", "#16213e", "#f5a623", "#ffffff"],
                "description": "Annual composite — proxy for economic activity",
            },
            {
                "id": "growth_hotspot",
                "name": "Predicted Growth Hotspots",
                "source": "ML Model (Gradient Boosting)",
                "years": [2030],
                "color_ramp": ["#2d6a4f", "#74c69d", "#ffd166", "#ef8c3e", "#c1121f"],
                "description": "Probability a 1 km² cell becomes urban by 2030",
            },
            {
                "id": "land_cover",
                "name": "Land Cover (Dynamic World)",
                "source": "Google / Sentinel-2",
                "years": list(range(2016, 2026)),
                "color_ramp": ["#397d49", "#8ebe94", "#88b053", "#e49635", "#c4281c"],
                "description": "Near-real-time 10 m land-cover classification",
            },
        ],
        "earth_engine_ready": False,
        "earth_engine_note": "Set EE_PROJECT and EE_KEY_FILE in .env to enable live tiles",
    }


@router.get("/{city_id}/metrics/{year}")
def satellite_metrics_for_year(city_id: str, year: int):
    """Returns scalar metrics for a specific year."""
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    if year not in YEARS:
        raise HTTPException(status_code=400, detail=f"Year must be in {YEARS[0]}–{YEARS[-1]}")

    idx = YEARS.index(year)
    prev_idx = max(0, idx - 5)
    prev_year = YEARS[prev_idx]

    def pct_change(series, i, j):
        if series[j] == 0:
            return 0.0
        return round((series[i] - series[j]) / series[j] * 100, 2)

    return {
        "city_id": city_id,
        "year": year,
        "built_up_km2": city["built_up_km2"][idx],
        "built_up_growth_pct_yoy": _buildup_growth_rate(city, idx),
        "built_up_growth_pct_5yr": pct_change(city["built_up_km2"], idx, prev_idx),
        "ndvi_mean": city["ndvi_mean"][idx],
        "ndvi_change_5yr": round(city["ndvi_mean"][idx] - city["ndvi_mean"][prev_idx], 4),
        "night_light": city["night_light"][idx],
        "night_light_growth_pct_5yr": pct_change(city["night_light"], idx, prev_idx),
        "price_index": city["price_index"][idx],
        "price_growth_pct_5yr": pct_change(city["price_index"], idx, prev_idx),
        "nhb_residex": city["nhb_residex"][idx],
        "nhb_residex_note": "NHB RESIDEX city-level index (2017=100 rebased to 2005=100 for this display)",
    }


@router.get("/{city_id}/growth-corridors")
def growth_corridors(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return {"city_id": city_id, "corridors": city["growth_corridors"]}
