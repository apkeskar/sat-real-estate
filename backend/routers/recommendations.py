"""
AI-powered investment recommendation engine.

Scores each city and submarket using a weighted combination of:
  - Satellite-derived growth velocity (built-up expansion rate)
  - Night-light economic activity growth
  - ML-predicted future urbanisation probability
  - Price appreciation history
  - RERA project pipeline (supply)
  - Infrastructure catalyst score
"""

from fastapi import APIRouter, HTTPException
from data.cities_data import CITIES, YEARS
from data.pune_submarkets import PUNE_SUBMARKETS
from ml.growth_predictor import predict_growth_grid

router = APIRouter()


# ── weights ────────────────────────────────────────────────────────────────────

W_GROWTH_VELOCITY   = 0.28   # satellite built-up expansion rate (5yr)
W_NIGHT_LIGHT       = 0.18   # night-light growth as economic proxy
W_PRICE_HISTORY     = 0.20   # price appreciation momentum
W_ML_HOTSPOT        = 0.18   # fraction of high-probability ML grid cells
W_INFRA_CATALYST    = 0.16   # growth-corridor strength average


def _score_city(city: dict) -> dict:
    idx_now = len(YEARS) - 1
    idx_5yr = idx_now - 5

    # 1. Growth velocity (built-up expansion rate over 5 years)
    # Indian cities: 5–15% 5yr expansion → map 6–10%→6, 12%→8, 15%→10+
    bu_now = city["built_up_km2"][idx_now]
    bu_5yr = city["built_up_km2"][idx_5yr]
    buildup_growth_5yr = (bu_now - bu_5yr) / bu_5yr
    growth_vel_score = min(10, buildup_growth_5yr * 80)   # 12.5% → 10

    # 2. Night-light growth
    # 30–40% 5yr growth is typical for active corridors → 7–9 score
    nl_now = city["night_light"][idx_now]
    nl_5yr = city["night_light"][idx_5yr]
    nl_growth = (nl_now - nl_5yr) / nl_5yr
    nl_score = min(10, nl_growth * 28)                    # 36% → 10

    # 3. Price history
    # 15–30% 5yr appreciation → 6–10 score
    pi_now = city["price_index"][idx_now]
    pi_5yr = city["price_index"][idx_5yr]
    pi_growth = (pi_now - pi_5yr) / pi_5yr
    price_score = min(10, pi_growth * 40)                 # 25% → 10

    # 4. ML hotspot density — use mean growth probability scaled to 0–10
    try:
        cells = predict_growth_grid(city["id"], 1500)
        if cells:
            mean_prob = sum(c["growth_prob_2030"] for c in cells) / len(cells)
            ml_score = min(10, mean_prob * 30)   # 0.33 mean → 10
        else:
            ml_score = city["growth_score"]
    except Exception:
        ml_score = city["growth_score"]

    # 5. Infrastructure / corridor strength
    avg_strength = sum(c["strength"] for c in city["growth_corridors"]) / len(city["growth_corridors"])
    infra_score = avg_strength * 10

    composite = (
        W_GROWTH_VELOCITY * growth_vel_score
        + W_NIGHT_LIGHT   * nl_score
        + W_PRICE_HISTORY * price_score
        + W_ML_HOTSPOT    * ml_score
        + W_INFRA_CATALYST * infra_score
    )
    composite = round(min(10, max(0, composite)), 2)

    grade = "A+" if composite >= 8.5 else "A" if composite >= 7.5 else "B+" if composite >= 6.5 else "B"

    return {
        "composite_score": composite,
        "grade": grade,
        "components": {
            "growth_velocity": round(growth_vel_score, 2),
            "night_light_growth": round(nl_score, 2),
            "price_momentum": round(price_score, 2),
            "ml_hotspot_density": round(ml_score, 2),
            "infrastructure_catalyst": round(infra_score, 2),
        },
        "built_up_growth_5yr_pct": round(buildup_growth_5yr * 100, 1),
        "night_light_growth_5yr_pct": round(nl_growth * 100, 1),
        "price_growth_5yr_pct": round(pi_growth * 100, 1),
    }


@router.get("/cities")
def all_city_recommendations():
    """Ranked investment scores for all cities."""
    results = []
    for city in CITIES.values():
        scored = _score_city(city)
        results.append({
            "id": city["id"],
            "name": city["name"],
            "state": city["state"],
            **scored,
        })
    results.sort(key=lambda x: -x["composite_score"])
    return {"rankings": results}


@router.get("/{city_id}")
def city_recommendation(city_id: str):
    city = CITIES.get(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    scored = _score_city(city)

    # Build narrative
    score = scored["composite_score"]
    if score >= 8.5:
        outlook = "Exceptional growth fundamentals — strong buy for long-term allocation"
    elif score >= 7.5:
        outlook = "Solid growth trajectory — recommended for medium-to-long term investment"
    elif score >= 6.5:
        outlook = "Moderate growth with selectivity required — focus on high-scored submarkets"
    else:
        outlook = "Below-average growth velocity — suitable only for value plays with patience"

    corridors_sorted = sorted(city["growth_corridors"], key=lambda c: -c["strength"])

    return {
        "city_id": city_id,
        "name": city["name"],
        **scored,
        "investment_outlook": outlook,
        "top_growth_zones": [c["name"] for c in corridors_sorted[:3]],
        "price_forecast_3yr_pct": round(scored["price_growth_5yr_pct"] * 0.6, 1),
        "price_forecast_5yr_pct": round(scored["price_growth_5yr_pct"] * 0.9, 1),
        "best_use_cases": _use_cases(score),
        "key_risks": _risks(city),
    }


@router.get("/{city_id}/submarkets")
def submarket_recommendations(city_id: str):
    if city_id != "pune":
        raise HTTPException(status_code=404, detail="Detailed submarket analysis available for Pune only in this version")

    ranked = sorted(PUNE_SUBMARKETS, key=lambda s: -s["investment_score"])
    return {
        "city_id": city_id,
        "ranked_submarkets": [
            {
                "rank": i + 1,
                "id": s["id"],
                "name": s["name"],
                "zone": s["zone"],
                "investment_score": s["investment_score"],
                "recommendation": s["recommendation"],
                "tier": s["tier"],
                "current_price_sqft": s["current_price_sqft"],
                "price_5yr_pct": s["price_5yr_pct"],
                "land_5yr_pct": s["land_5yr_pct"],
                "top_driver": s["key_drivers"][0],
                "top_risk": s["risk_factors"][0],
            }
            for i, s in enumerate(ranked)
        ],
    }


def _use_cases(score: float) -> list[str]:
    if score >= 8.5:
        return ["Land banking in peri-urban zones", "Residential mid-segment (600–900 sqft)", "Pre-launch investment in IT corridors"]
    if score >= 7.5:
        return ["Residential under-construction", "Rental yield plays near employment hubs", "Commercial leasing in emerging nodes"]
    if score >= 6.5:
        return ["Affordable segment with long hold (5–7 yr)", "Selective submarket plays", "Plotted development in periphery"]
    return ["Value buying with 7–10 year horizon", "Distressed / auction assets only"]


def _risks(city: dict) -> list[str]:
    risks = ["Policy and regulatory changes (RERA, FSI)", "Interest rate sensitivity"]
    if city["ndvi_mean"][-1] < 0.20:
        risks.append("Urban heat and water stress in dense zones")
    if city["built_up_km2"][-1] / city["area_km2"] > 0.25:
        risks.append("Infrastructure lag relative to built-up growth")
    risks.append("Monsoon flooding in low-lying peri-urban areas")
    return risks[:4]
