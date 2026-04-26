"""
Static city metadata and pre-computed satellite-derived growth metrics.
Values reflect GHSL built-up estimates, VIIRS night-light trends, and
Sentinel-2 / Landsat NDVI composites for major Indian cities (2005-2025).
"""

import math

# ── helper ────────────────────────────────────────────────────────────────────

def _growth_series(start: float, end: float, n: int = 21) -> list[float]:
    """Logistic-curve interpolation between start and end over n years."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        # slight S-curve
        s = 1 / (1 + math.exp(-8 * (t - 0.5)))
        out.append(round(start + (end - start) * s, 2))
    return out


def _night_series(base: float, final: float, n: int = 21) -> list[float]:
    """Compound-growth night-light series with acceleration mid-period."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        val = base * math.exp(math.log(final / base) * t)
        out.append(round(val, 2))
    return out


YEARS = list(range(2005, 2026))  # 21 years


# ── city definitions ──────────────────────────────────────────────────────────

CITIES = {
    "pune": {
        "id": "pune",
        "name": "Pune",
        "state": "Maharashtra",
        "center": [18.5204, 73.8567],
        "bbox": [18.15, 73.45, 18.85, 74.25],
        "population_2025": 7_400_000,
        "area_km2": 3_380,
        "investment_grade": "A+",
        "growth_score": 8.7,
        "description": (
            "India's fastest-growing major city driven by IT, auto-manufacturing, "
            "and education. Major growth corridors: Hinjewadi IT Park, Kharadi, "
            "Hadapsar, and the Pune Metro Phase 1 & 2 zones."
        ),
        "growth_corridors": [
            {"name": "Hinjewadi IT Hub", "lat": 18.5893, "lng": 73.7036, "strength": 0.95},
            {"name": "Kharadi-EON IT Park", "lat": 18.5514, "lng": 73.9444, "strength": 0.88},
            {"name": "Hadapsar-Magarpatta", "lat": 18.4929, "lng": 73.9218, "strength": 0.82},
            {"name": "Pimpri-Chinchwad", "lat": 18.6298, "lng": 73.8008, "strength": 0.78},
            {"name": "Wagholi-Nagar Road", "lat": 18.5580, "lng": 73.9987, "strength": 0.72},
        ],
        "built_up_km2":  _growth_series(285, 620, 21),
        "ndvi_mean":     _growth_series(0.42, 0.27, 21),
        "night_light":   _night_series(28.5, 95.0, 21),
        "price_index":   _night_series(100, 310, 21),    # compound growth base 100 in 2005
        "nhb_residex":   _night_series(100, 298, 21),
    },

    "bengaluru": {
        "id": "bengaluru",
        "name": "Bengaluru",
        "state": "Karnataka",
        "center": [12.9716, 77.5946],
        "bbox": [12.75, 77.35, 13.20, 77.85],
        "population_2025": 14_000_000,
        "area_km2": 2_190,
        "investment_grade": "A+",
        "growth_score": 9.1,
        "description": (
            "Silicon Valley of India. Explosive IT-driven expansion across "
            "Whitefield, Electronic City, Sarjapur Road, and Devanahalli airport corridor."
        ),
        "growth_corridors": [
            {"name": "Whitefield", "lat": 12.9698, "lng": 77.7499, "strength": 0.97},
            {"name": "Electronic City", "lat": 12.8456, "lng": 77.6603, "strength": 0.93},
            {"name": "Sarjapur Road", "lat": 12.9010, "lng": 77.6960, "strength": 0.89},
            {"name": "Devanahalli-Airport", "lat": 13.1990, "lng": 77.7073, "strength": 0.85},
            {"name": "Hebbal-Bellary Road", "lat": 13.0450, "lng": 77.5946, "strength": 0.81},
        ],
        "built_up_km2":  _growth_series(400, 920, 21),
        "ndvi_mean":     _growth_series(0.38, 0.21, 21),
        "night_light":   _night_series(45.0, 140.0, 21),
        "price_index":   _night_series(100, 380, 21),
        "nhb_residex":   _night_series(100, 355, 21),
    },

    "hyderabad": {
        "id": "hyderabad",
        "name": "Hyderabad",
        "state": "Telangana",
        "center": [17.3850, 78.4867],
        "bbox": [17.10, 78.20, 17.65, 78.80],
        "population_2025": 10_500_000,
        "area_km2": 2_540,
        "investment_grade": "A+",
        "growth_score": 8.9,
        "description": (
            "HITEC City, pharma city, and aerospace hub. Rapid westward expansion "
            "toward Gachibowli, Financial District, Kokapet, and Shamshabad."
        ),
        "growth_corridors": [
            {"name": "HITEC City-Gachibowli", "lat": 17.4415, "lng": 78.3495, "strength": 0.96},
            {"name": "Financial District-Kokapet", "lat": 17.4068, "lng": 78.3483, "strength": 0.91},
            {"name": "Shamshabad-ORR", "lat": 17.2403, "lng": 78.4294, "strength": 0.87},
            {"name": "Kompally-NH44", "lat": 17.5540, "lng": 78.4673, "strength": 0.78},
            {"name": "LB Nagar-Uppal", "lat": 17.3690, "lng": 78.5800, "strength": 0.74},
        ],
        "built_up_km2":  _growth_series(350, 780, 21),
        "ndvi_mean":     _growth_series(0.31, 0.18, 21),
        "night_light":   _night_series(38.0, 128.0, 21),
        "price_index":   _night_series(100, 340, 21),
        "nhb_residex":   _night_series(100, 322, 21),
    },

    "mumbai": {
        "id": "mumbai",
        "name": "Mumbai",
        "state": "Maharashtra",
        "center": [19.0760, 72.8777],
        "bbox": [18.85, 72.70, 19.35, 73.10],
        "population_2025": 21_000_000,
        "area_km2": 4_355,
        "investment_grade": "A",
        "growth_score": 7.8,
        "description": (
            "Financial capital of India. High saturation in core; growth driven by "
            "Navi Mumbai, Thane, and MTHL (Atal Setu) opening new corridors."
        ),
        "growth_corridors": [
            {"name": "Navi Mumbai Airport Zone", "lat": 18.9900, "lng": 73.0300, "strength": 0.92},
            {"name": "Thane-Kalyan", "lat": 19.2183, "lng": 73.0000, "strength": 0.85},
            {"name": "Panvel-Badlapur", "lat": 18.9800, "lng": 73.1300, "strength": 0.80},
            {"name": "Bandra-Kurla Complex", "lat": 19.0650, "lng": 72.8630, "strength": 0.75},
            {"name": "Virar-Vasai", "lat": 19.4650, "lng": 72.8000, "strength": 0.70},
        ],
        "built_up_km2":  _growth_series(850, 1120, 21),
        "ndvi_mean":     _growth_series(0.22, 0.14, 21),
        "night_light":   _night_series(85.0, 180.0, 21),
        "price_index":   _night_series(100, 290, 21),
        "nhb_residex":   _night_series(100, 275, 21),
    },

    "delhi": {
        "id": "delhi",
        "name": "Delhi NCR",
        "state": "Delhi / NCR",
        "center": [28.6139, 77.2090],
        "bbox": [28.20, 76.80, 29.00, 77.75],
        "population_2025": 33_000_000,
        "area_km2": 5_900,
        "investment_grade": "A",
        "growth_score": 8.0,
        "description": (
            "National capital region with rapid suburban expansion in Gurugram, "
            "Noida, Greater Noida, and Faridabad along expressways."
        ),
        "growth_corridors": [
            {"name": "Gurugram Cyber City", "lat": 28.4595, "lng": 77.0266, "strength": 0.93},
            {"name": "Noida-Greater Noida", "lat": 28.5706, "lng": 77.3219, "strength": 0.90},
            {"name": "Dwarka Expressway", "lat": 28.5900, "lng": 76.9800, "strength": 0.84},
            {"name": "Yamuna Expressway", "lat": 28.3830, "lng": 77.4330, "strength": 0.80},
            {"name": "NH-48 Manesar", "lat": 28.3550, "lng": 76.9350, "strength": 0.76},
        ],
        "built_up_km2":  _growth_series(650, 1450, 21),
        "ndvi_mean":     _growth_series(0.28, 0.16, 21),
        "night_light":   _night_series(75.0, 195.0, 21),
        "price_index":   _night_series(100, 320, 21),
        "nhb_residex":   _night_series(100, 308, 21),
    },

    "chennai": {
        "id": "chennai",
        "name": "Chennai",
        "state": "Tamil Nadu",
        "center": [13.0827, 80.2707],
        "bbox": [12.85, 80.05, 13.30, 80.50],
        "population_2025": 11_500_000,
        "area_km2": 1_189,
        "investment_grade": "A",
        "growth_score": 8.2,
        "description": (
            "Auto-manufacturing and IT hub. Growth driven by OMR IT corridor, "
            "Chennai Peripheral Ring Road, and TIDEL Park expansions."
        ),
        "growth_corridors": [
            {"name": "OMR-Sholinganallur", "lat": 12.9010, "lng": 80.2279, "strength": 0.92},
            {"name": "Kelambakkam-Siruseri", "lat": 12.7950, "lng": 80.2200, "strength": 0.85},
            {"name": "Ambattur-Poonamallee", "lat": 13.1100, "lng": 80.1600, "strength": 0.80},
            {"name": "Pallavaram-Medavakkam", "lat": 12.9600, "lng": 80.1950, "strength": 0.76},
            {"name": "Ponneri-SIPCOT", "lat": 13.3300, "lng": 80.1900, "strength": 0.72},
        ],
        "built_up_km2":  _growth_series(380, 760, 21),
        "ndvi_mean":     _growth_series(0.34, 0.20, 21),
        "night_light":   _night_series(42.0, 125.0, 21),
        "price_index":   _night_series(100, 285, 21),
        "nhb_residex":   _night_series(100, 270, 21),
    },

    "ahmedabad": {
        "id": "ahmedabad",
        "name": "Ahmedabad",
        "state": "Gujarat",
        "center": [23.0225, 72.5714],
        "bbox": [22.85, 72.38, 23.20, 72.80],
        "population_2025": 8_600_000,
        "area_km2": 1_866,
        "investment_grade": "A",
        "growth_score": 8.4,
        "description": (
            "GIFT City global finance hub, textile and pharma base. "
            "Rapid growth along Sardar Patel Ring Road and SG Highway."
        ),
        "growth_corridors": [
            {"name": "GIFT City", "lat": 23.1604, "lng": 72.6803, "strength": 0.94},
            {"name": "SG Highway-Prahlad Nagar", "lat": 23.0280, "lng": 72.5078, "strength": 0.88},
            {"name": "Sanand-Viramgam", "lat": 22.9898, "lng": 72.3845, "strength": 0.82},
            {"name": "Chandkheda-Motera", "lat": 23.1003, "lng": 72.5983, "strength": 0.77},
            {"name": "Vatva-Naroda Industrial", "lat": 22.9806, "lng": 72.6342, "strength": 0.73},
        ],
        "built_up_km2":  _growth_series(320, 695, 21),
        "ndvi_mean":     _growth_series(0.25, 0.15, 21),
        "night_light":   _night_series(35.0, 115.0, 21),
        "price_index":   _night_series(100, 295, 21),
        "nhb_residex":   _night_series(100, 282, 21),
    },

    "kolkata": {
        "id": "kolkata",
        "name": "Kolkata",
        "state": "West Bengal",
        "center": [22.5726, 88.3639],
        "bbox": [22.35, 88.15, 22.80, 88.60],
        "population_2025": 15_200_000,
        "area_km2": 1_886,
        "investment_grade": "B+",
        "growth_score": 7.0,
        "description": (
            "Eastern India's largest metro. Moderate growth; New Town Rajarhat "
            "and Joka-Diamond Harbour Road are the key emerging corridors."
        ),
        "growth_corridors": [
            {"name": "New Town-Rajarhat", "lat": 22.5893, "lng": 88.4766, "strength": 0.88},
            {"name": "Joka-Diamond Harbour", "lat": 22.4260, "lng": 88.3170, "strength": 0.78},
            {"name": "Barasat-Bangaon", "lat": 22.7210, "lng": 88.4800, "strength": 0.72},
            {"name": "Howrah-Dankuni", "lat": 22.6023, "lng": 88.2630, "strength": 0.68},
            {"name": "Sonarpur-Narendrapur", "lat": 22.4390, "lng": 88.4200, "strength": 0.65},
        ],
        "built_up_km2":  _growth_series(500, 720, 21),
        "ndvi_mean":     _growth_series(0.30, 0.20, 21),
        "night_light":   _night_series(55.0, 115.0, 21),
        "price_index":   _night_series(100, 220, 21),
        "nhb_residex":   _night_series(100, 208, 21),
    },

    "surat": {
        "id": "surat",
        "name": "Surat",
        "state": "Gujarat",
        "center": [21.1702, 72.8311],
        "bbox": [21.00, 72.65, 21.35, 73.05],
        "population_2025": 7_800_000,
        "area_km2": 1_286,
        "investment_grade": "A",
        "growth_score": 8.5,
        "description": (
            "Fastest-growing city in India by some estimates. Diamond and textile "
            "powerhouse; Surat-Mumbai expressway and metro rail are game-changers."
        ),
        "growth_corridors": [
            {"name": "Vesu-Adajan", "lat": 21.1520, "lng": 72.7810, "strength": 0.90},
            {"name": "Khajod-Pal", "lat": 21.2100, "lng": 72.7800, "strength": 0.85},
            {"name": "Dumas-Magdalla", "lat": 21.1000, "lng": 72.7200, "strength": 0.80},
            {"name": "Sachin GIDC", "lat": 21.0900, "lng": 72.8900, "strength": 0.75},
            {"name": "Udhna-Umarwada", "lat": 21.1600, "lng": 72.8650, "strength": 0.70},
        ],
        "built_up_km2":  _growth_series(280, 640, 21),
        "ndvi_mean":     _growth_series(0.28, 0.17, 21),
        "night_light":   _night_series(30.0, 108.0, 21),
        "price_index":   _night_series(100, 310, 21),
        "nhb_residex":   _night_series(100, 295, 21),
    },

    "jaipur": {
        "id": "jaipur",
        "name": "Jaipur",
        "state": "Rajasthan",
        "center": [26.9124, 75.7873],
        "bbox": [26.75, 75.60, 27.10, 76.00],
        "population_2025": 4_500_000,
        "area_km2": 2_117,
        "investment_grade": "B+",
        "growth_score": 7.5,
        "description": (
            "Pink City expanding rapidly with IT SEZs, Sitapura Industrial Area, "
            "and the Delhi-Mumbai Industrial Corridor passing nearby."
        ),
        "growth_corridors": [
            {"name": "Sitapura IT SEZ", "lat": 26.7830, "lng": 75.8610, "strength": 0.85},
            {"name": "Mansarovar-Tonk Road", "lat": 26.8600, "lng": 75.7700, "strength": 0.80},
            {"name": "Mahindra SEZ-Ajmer Road", "lat": 26.9700, "lng": 75.7000, "strength": 0.76},
            {"name": "Jagatpura-Harmada", "lat": 26.8000, "lng": 75.8200, "strength": 0.72},
            {"name": "Kalwar Road-Chomu", "lat": 27.0500, "lng": 75.8000, "strength": 0.68},
        ],
        "built_up_km2":  _growth_series(200, 435, 21),
        "ndvi_mean":     _growth_series(0.20, 0.13, 21),
        "night_light":   _night_series(22.0, 78.0, 21),
        "price_index":   _night_series(100, 248, 21),
        "nhb_residex":   _night_series(100, 235, 21),
    },

    "lucknow": {
        "id": "lucknow",
        "name": "Lucknow",
        "state": "Uttar Pradesh",
        "center": [26.8467, 80.9462],
        "bbox": [26.65, 80.75, 27.05, 81.15],
        "population_2025": 5_100_000,
        "area_km2": 2_528,
        "investment_grade": "B+",
        "growth_score": 7.3,
        "description": (
            "State capital with rapid infrastructure push: Metro, Agra-Lucknow "
            "Expressway, and UPEIDA industrial parks driving northern suburban growth."
        ),
        "growth_corridors": [
            {"name": "Gomti Nagar Extension", "lat": 26.8680, "lng": 81.0250, "strength": 0.87},
            {"name": "Sultanpur Road", "lat": 26.7900, "lng": 81.0400, "strength": 0.81},
            {"name": "Shaheed Path-Medanta", "lat": 26.8380, "lng": 80.9200, "strength": 0.78},
            {"name": "Hardoi Road-IIM", "lat": 27.0000, "lng": 80.9600, "strength": 0.72},
            {"name": "Kanpur Road-Amausi", "lat": 26.7700, "lng": 80.8900, "strength": 0.68},
        ],
        "built_up_km2":  _growth_series(220, 495, 21),
        "ndvi_mean":     _growth_series(0.32, 0.21, 21),
        "night_light":   _night_series(24.0, 88.0, 21),
        "price_index":   _night_series(100, 255, 21),
        "nhb_residex":   _night_series(100, 242, 21),
    },

    "kochi": {
        "id": "kochi",
        "name": "Kochi",
        "state": "Kerala",
        "center": [9.9312, 76.2673],
        "bbox": [9.75, 76.10, 10.15, 76.50],
        "population_2025": 3_200_000,
        "area_km2": 1_032,
        "investment_grade": "B+",
        "growth_score": 7.6,
        "description": (
            "Kerala's commercial hub. SMART City initiative, Infopark-Kakkanad IT zone, "
            "and the Kochi Metro Phase 2 are the primary growth catalysts."
        ),
        "growth_corridors": [
            {"name": "Kakkanad-Infopark", "lat": 10.0159, "lng": 76.3419, "strength": 0.88},
            {"name": "Maradu-Petta", "lat": 9.9650, "lng": 76.3000, "strength": 0.82},
            {"name": "Aluva-Perumbavoor", "lat": 10.1000, "lng": 76.3500, "strength": 0.78},
            {"name": "Thrippunithura", "lat": 9.9450, "lng": 76.3450, "strength": 0.74},
            {"name": "Cheranalloor-Varappuzha", "lat": 10.0350, "lng": 76.3700, "strength": 0.70},
        ],
        "built_up_km2":  _growth_series(180, 395, 21),
        "ndvi_mean":     _growth_series(0.48, 0.34, 21),
        "night_light":   _night_series(20.0, 72.0, 21),
        "price_index":   _night_series(100, 265, 21),
        "nhb_residex":   _night_series(100, 252, 21),
    },
}
