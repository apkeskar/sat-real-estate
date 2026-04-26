"""
RERA integration router.

MahaRERA public search: https://maharera.mahaonline.gov.in/
The fetch_maharera_pune.py script populates the JSON cache below.
"""

import json
import os
import time
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, HTTPException

router = APIRouter()

CACHE_FILE = Path(__file__).parent.parent / "data" / "rera_cache.json"

# ── demo data (used until real cache is populated) ─────────────────────────────

DEMO_PROJECTS = [
    {"name": "Godrej Park Greens", "promoter": "Godrej Properties", "district": "Pune",
     "taluka": "Haveli", "submarket": "Wagholi", "lat": 18.561, "lng": 73.995,
     "type": "Residential", "units": 860, "area_sqft": 750, "status": "Under Construction",
     "completion_date": "Dec-2026", "rera_id": "P52100047821"},
    {"name": "Kolte Patil 24K Opula", "promoter": "Kolte-Patil Developers", "district": "Pune",
     "taluka": "Mulshi", "submarket": "Hinjewadi", "lat": 18.591, "lng": 73.704,
     "type": "Residential", "units": 540, "area_sqft": 900, "status": "Under Construction",
     "completion_date": "Jun-2026", "rera_id": "P52100039211"},
    {"name": "Lodha Belmondo", "promoter": "Lodha Group", "district": "Pune",
     "taluka": "Mulshi", "submarket": "Hinjewadi", "lat": 18.596, "lng": 73.699,
     "type": "Residential", "units": 1200, "area_sqft": 1050, "status": "Partially Completed",
     "completion_date": "Mar-2025", "rera_id": "P52100028914"},
    {"name": "Marvel Realtors Fria", "promoter": "Marvel Realtors", "district": "Pune",
     "taluka": "Haveli", "submarket": "Kharadi", "lat": 18.553, "lng": 73.942,
     "type": "Residential", "units": 320, "area_sqft": 870, "status": "Under Construction",
     "completion_date": "Dec-2025", "rera_id": "P52100051203"},
    {"name": "Kumar Prospera", "promoter": "Kumar Properties", "district": "Pune",
     "taluka": "Haveli", "submarket": "Hadapsar", "lat": 18.495, "lng": 73.930,
     "type": "Residential", "units": 480, "area_sqft": 720, "status": "Under Construction",
     "completion_date": "Sep-2026", "rera_id": "P52100043876"},
    {"name": "Rohan Ekam", "promoter": "Rohan Builders", "district": "Pune",
     "taluka": "Haveli", "submarket": "Balewadi–Sus Road", "lat": 18.580, "lng": 73.775,
     "type": "Residential", "units": 280, "area_sqft": 920, "status": "Under Construction",
     "completion_date": "Mar-2027", "rera_id": "P52100058341"},
    {"name": "Mahindra Antheia", "promoter": "Mahindra Lifespaces", "district": "Pune",
     "taluka": "Haveli", "submarket": "Pimpri-Chinchwad", "lat": 18.623, "lng": 73.803,
     "type": "Residential", "units": 640, "area_sqft": 800, "status": "Under Construction",
     "completion_date": "Jun-2027", "rera_id": "P52100062198"},
    {"name": "Puranik Abitante Frio", "promoter": "Puranik Builders", "district": "Pune",
     "taluka": "Haveli", "submarket": "Talegaon–Chakan", "lat": 18.723, "lng": 73.783,
     "type": "Residential", "units": 880, "area_sqft": 640, "status": "Under Construction",
     "completion_date": "Dec-2026", "rera_id": "P52100055672"},
    {"name": "Gera Imperium Rise", "promoter": "Gera Developments", "district": "Pune",
     "taluka": "Haveli", "submarket": "Kharadi", "lat": 18.548, "lng": 73.948,
     "type": "Commercial", "units": 180, "area_sqft": 1800, "status": "Completed",
     "completion_date": "Dec-2024", "rera_id": "P52100041102"},
    {"name": "Skyline Heights", "promoter": "Skyline Builders", "district": "Pune",
     "taluka": "Haveli", "submarket": "Undri–NIBM Road", "lat": 18.462, "lng": 73.901,
     "type": "Residential", "units": 560, "area_sqft": 680, "status": "Under Construction",
     "completion_date": "Jun-2026", "rera_id": "P52100049783"},
]


def _load_cache():
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return None


def _save_cache(data: list):
    with open(CACHE_FILE, "w") as f:
        json.dump({"fetched_at": time.time(), "projects": data}, f)


@router.get("/pune/projects")
def pune_projects():
    """Return MahaRERA projects for Pune (cache → demo fallback)."""
    cached = _load_cache()
    if cached:
        return {
            "source": "MahaRERA (cached)",
            "fetched_at": cached.get("fetched_at"),
            "count": len(cached["projects"]),
            "projects": cached["projects"],
        }
    return {
        "source": "demo",
        "note": "Run scripts/fetch_maharera_pune.py to populate live data",
        "count": len(DEMO_PROJECTS),
        "projects": DEMO_PROJECTS,
    }


@router.post("/pune/refresh")
def refresh_pune_rera(background_tasks: BackgroundTasks):
    """Trigger a background MahaRERA scrape."""
    def _scrape():
        try:
            import subprocess, sys
            scripts_dir = Path(__file__).parent.parent / "scripts"
            subprocess.run([sys.executable, str(scripts_dir / "fetch_maharera_pune.py")], timeout=120)
        except Exception:
            pass

    background_tasks.add_task(_scrape)
    return {"status": "refresh queued", "note": "Check /api/rera/pune/projects in ~60 s"}


@router.get("/pune/summary")
def pune_rera_summary():
    cached = _load_cache()
    projects = cached["projects"] if cached else DEMO_PROJECTS

    by_submarket: dict[str, dict] = {}
    for p in projects:
        sm = p.get("submarket", "Unknown")
        if sm not in by_submarket:
            by_submarket[sm] = {"count": 0, "units": 0, "types": set()}
        by_submarket[sm]["count"] += 1
        by_submarket[sm]["units"] += p.get("units", 0)
        by_submarket[sm]["types"].add(p.get("type", "Unknown"))

    return {
        "total_projects": len(projects),
        "total_units": sum(p.get("units", 0) for p in projects),
        "by_submarket": {
            sm: {**d, "types": list(d["types"])}
            for sm, d in sorted(by_submarket.items(), key=lambda x: -x[1]["units"])
        },
    }
