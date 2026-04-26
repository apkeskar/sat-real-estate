from fastapi import APIRouter, HTTPException
from data.cities_data import CITIES, YEARS

router = APIRouter()


@router.get("")
def list_cities():
    out = []
    for c in CITIES.values():
        out.append({
            "id": c["id"],
            "name": c["name"],
            "state": c["state"],
            "center": c["center"],
            "investment_grade": c["investment_grade"],
            "growth_score": c["growth_score"],
            "population_2025": c["population_2025"],
        })
    return out


@router.get("/{city_id}")
def city_detail(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return {k: v for k, v in city.items() if k not in ("built_up_km2", "ndvi_mean", "night_light", "price_index", "nhb_residex")}


@router.get("/{city_id}/time-series")
def city_time_series(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    series = []
    for i, year in enumerate(YEARS):
        series.append({
            "year": year,
            "built_up_km2": city["built_up_km2"][i],
            "ndvi_mean": city["ndvi_mean"][i],
            "night_light": city["night_light"][i],
            "price_index": city["price_index"][i],
            "nhb_residex": city["nhb_residex"][i],
        })
    return {"city_id": city_id, "years": YEARS, "series": series}
