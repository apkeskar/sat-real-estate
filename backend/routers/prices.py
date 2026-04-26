"""
Price data endpoints — submarket price trends and city-level NHB RESIDEX.
"""

from fastapi import APIRouter, HTTPException
from data.cities_data import CITIES, YEARS
from data.pune_submarkets import PUNE_SUBMARKETS

router = APIRouter()


@router.get("/{city_id}/submarkets")
def city_submarkets(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    if city_id == "pune":
        return {"city_id": city_id, "submarkets": PUNE_SUBMARKETS}

    # Generic growth corridors as pseudo-submarkets for non-Pune cities
    corridors = city["growth_corridors"]
    idx = YEARS.index(2025)
    price_base = city["price_index"][idx]

    out = []
    for i, c in enumerate(corridors):
        mult = 0.8 + c["strength"] * 0.5
        score = round(c["strength"] * 10 * 0.95, 1)
        out.append({
            "id": c["name"].lower().replace(" ", "_").replace("-", "_"),
            "name": c["name"],
            "center": [c["lat"], c["lng"]],
            "current_price_sqft": round(price_base * mult * 50),
            "price_5yr_pct": round(c["strength"] * 55),
            "development_score": round(c["strength"] * 9.8, 1),
            "investment_score": score,
            "recommendation": "Strong Buy" if score >= 8.5 else "Buy" if score >= 7.0 else "Hold",
        })
    return {"city_id": city_id, "submarkets": out}


@router.get("/{city_id}/nhb-residex")
def nhb_residex(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    series = [{"year": y, "index": v} for y, v in zip(YEARS, city["nhb_residex"])]
    latest = city["nhb_residex"][-1]
    prev_year = city["nhb_residex"][-2]
    yoy = round((latest - prev_year) / prev_year * 100, 2)

    return {
        "city_id": city_id,
        "source": "NHB RESIDEX (rebased 2005=100)",
        "latest_year": 2025,
        "latest_index": latest,
        "yoy_change_pct": yoy,
        "series": series,
    }


@router.get("/pune/submarket/{submarket_id}/price-history")
def pune_submarket_price_history(submarket_id: str):
    sm = next((s for s in PUNE_SUBMARKETS if s["id"] == submarket_id), None)
    if not sm:
        raise HTTPException(status_code=404, detail="Submarket not found")

    # Generate realistic price history from 2015-2025
    import math
    base = sm["current_price_sqft"]
    growth_5yr = sm["price_5yr_pct"] / 100
    annual_rate = (1 + growth_5yr) ** (1 / 5) - 1
    n_years = 11
    prices = []
    for i in range(n_years - 1, -1, -1):
        yr_price = base / ((1 + annual_rate) ** i)
        prices.append(round(yr_price))

    history = [{"year": 2015 + i, "price_sqft": prices[i]} for i in range(n_years)]
    return {
        "submarket_id": submarket_id,
        "name": sm["name"],
        "history": history,
        "current_price_sqft": sm["current_price_sqft"],
        "price_1yr_pct": sm["price_1yr_pct"],
        "price_3yr_pct": sm["price_3yr_pct"],
        "price_5yr_pct": sm["price_5yr_pct"],
    }
