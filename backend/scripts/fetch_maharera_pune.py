"""
MahaRERA Pune project scraper.

Fetches projects from the MahaRERA public search endpoint and writes
a JSON cache to data/rera_cache.json.

Run:  python fetch_maharera_pune.py

MahaRERA public search docs:
  https://maharera.mahaonline.gov.in/
  District code for Pune: 30

Note: MahaRERA has rate limiting. This script uses conservative delays.
"""

import json
import time
import pathlib
import sys

try:
    import httpx
except ImportError:
    print("Install httpx first: pip install httpx")
    sys.exit(1)

CACHE_FILE = pathlib.Path(__file__).parent.parent / "data" / "rera_cache.json"
BASE_URL = "https://maharera.mahaonline.gov.in"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SatRealEstateBot/1.0)",
    "Accept": "application/json, text/plain, */*",
    "Referer": f"{BASE_URL}/",
}


def fetch_page(client: httpx.Client, district_code: int = 30, page: int = 1, per_page: int = 100) -> dict:
    """
    MahaRERA project list endpoint (public, no auth required).
    Returns the JSON response for one page.
    """
    params = {
        "DistrictCode": district_code,
        "PageNo": page,
        "PageSize": per_page,
        "ProjectType": "",
        "ProjectStatus": "",
    }
    resp = client.get(f"{BASE_URL}/Promoter/GetProjectList", params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.json()


def normalize_project(raw: dict) -> dict:
    """Flatten a MahaRERA project record to our schema."""
    lat_raw = raw.get("RegistrationLatitude") or raw.get("Latitude") or 0
    lng_raw = raw.get("RegistrationLongitude") or raw.get("Longitude") or 0
    try:
        lat = float(lat_raw)
        lng = float(lng_raw)
    except (TypeError, ValueError):
        lat, lng = 18.5204, 73.8567  # fallback: Pune centre

    return {
        "rera_id": raw.get("RegistrationNo", ""),
        "name": raw.get("ProjectName", ""),
        "promoter": raw.get("PromoterName", ""),
        "district": raw.get("DistrictName", "Pune"),
        "taluka": raw.get("TalukaName", ""),
        "submarket": raw.get("TalukaName", ""),
        "lat": lat,
        "lng": lng,
        "type": raw.get("ProjectType", "Residential"),
        "units": int(raw.get("TotalNoOfProposedUnit", 0) or 0),
        "area_sqft": int(raw.get("AverageUnitSizeInSqFt", 0) or 0),
        "status": raw.get("ProjectStatus", ""),
        "completion_date": raw.get("ProjectEndDate", ""),
    }


def main():
    print("Fetching MahaRERA Pune projects…")
    all_projects = []
    try:
        with httpx.Client(follow_redirects=True) as client:
            for page in range(1, 11):   # max 10 pages = 1000 projects
                print(f"  Page {page}…", end=" ")
                try:
                    data = fetch_page(client, page=page)
                    items = data.get("Data") or data.get("data") or []
                    if not items:
                        print("no more data.")
                        break
                    for item in items:
                        all_projects.append(normalize_project(item))
                    print(f"{len(items)} projects")
                    time.sleep(1.5)   # be polite
                except Exception as e:
                    print(f"error: {e}")
                    break
    except Exception as e:
        print(f"Connection error: {e}")
        print("Saving whatever was collected so far…")

    if all_projects:
        CACHE_FILE.parent.mkdir(exist_ok=True)
        with open(CACHE_FILE, "w") as f:
            json.dump({"fetched_at": time.time(), "projects": all_projects}, f, indent=2)
        print(f"\nSaved {len(all_projects)} projects → {CACHE_FILE}")
    else:
        print("\nNo projects collected. The demo data will be used instead.")


if __name__ == "__main__":
    main()
