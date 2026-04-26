"""
Google Earth Engine layer generation scripts.

Prerequisites:
  pip install earthengine-api
  earthengine authenticate   (or use service account via .env)

Set in .env:
  EE_PROJECT=your-gee-project-id
  EE_KEY_FILE=path/to/service-account.json

Usage (run once to pre-export rasters):
  python earth_engine_layers.py --city pune --year 2024 --layer buildup

These exports go to Google Cloud Storage and are then served as COG tiles.
"""

import os
import sys
import argparse

try:
    import ee
    EE_AVAILABLE = True
except ImportError:
    EE_AVAILABLE = False


# ── city bounding boxes ────────────────────────────────────────────────────────

CITY_BBOX = {
    "pune":       [73.45, 18.15, 74.25, 18.85],
    "bengaluru":  [77.35, 12.75, 77.85, 13.20],
    "hyderabad":  [78.20, 17.10, 78.80, 17.65],
    "mumbai":     [72.70, 18.85, 73.10, 19.35],
    "delhi":      [76.80, 28.20, 77.75, 29.00],
    "chennai":    [80.05, 12.85, 80.50, 13.30],
    "ahmedabad":  [72.38, 22.85, 72.80, 23.20],
}


def init_ee():
    key_file = os.getenv("EE_KEY_FILE")
    project = os.getenv("EE_PROJECT")
    if key_file and os.path.exists(key_file):
        creds = ee.ServiceAccountCredentials(None, key_file)
        ee.Initialize(creds, project=project)
    else:
        ee.Authenticate()
        ee.Initialize(project=project)


# ── GHSL built-up ──────────────────────────────────────────────────────────────

def get_ghsl_buildup(bbox: list, year: int) -> "ee.Image":
    """Global Human Settlement Layer – built-up fraction at 100 m."""
    ghsl_epoch = max(1975, min(2030, round(year / 5) * 5))
    img = (
        ee.ImageCollection("JRC/GHSL/P2023A/GHS_BUILT_S")
        .filter(ee.Filter.eq("epoch", ghsl_epoch))
        .first()
        .select("built_surface")
    )
    return img.clip(ee.Geometry.Rectangle(bbox))


# ── Landsat NDVI composite ──────────────────────────────────────────────────────

def get_landsat_ndvi(bbox: list, year: int) -> "ee.Image":
    """Post-monsoon NDVI composite (Oct–Dec window) from Landsat."""
    collection_id = "LANDSAT/LC08/C02/T1_L2" if year >= 2013 else "LANDSAT/LE07/C02/T1_L2"
    start = f"{year}-10-01"
    end   = f"{year}-12-31"
    region = ee.Geometry.Rectangle(bbox)

    def mask_clouds(img):
        qa = img.select("QA_PIXEL")
        mask = qa.bitwiseAnd(1 << 3).eq(0).And(qa.bitwiseAnd(1 << 5).eq(0))
        return img.updateMask(mask)

    col = (
        ee.ImageCollection(collection_id)
        .filterBounds(region)
        .filterDate(start, end)
        .map(mask_clouds)
    )
    median = col.median()
    if year >= 2013:
        ndvi = median.normalizedDifference(["SR_B5", "SR_B4"]).rename("NDVI")
    else:
        ndvi = median.normalizedDifference(["SR_B4", "SR_B3"]).rename("NDVI")
    return ndvi.clip(region)


# ── VIIRS night lights ─────────────────────────────────────────────────────────

def get_viirs_night_lights(bbox: list, year: int) -> "ee.Image":
    """Annual VIIRS DNB night-light composite."""
    start = f"{year}-01-01"
    end   = f"{year}-12-31"
    region = ee.Geometry.Rectangle(bbox)
    img = (
        ee.ImageCollection("NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG")
        .filterBounds(region)
        .filterDate(start, end)
        .select("avg_rad")
        .median()
        .rename("night_light")
    )
    return img.clip(region)


# ── Dynamic World land cover ───────────────────────────────────────────────────

def get_dynamic_world(bbox: list, year: int) -> "ee.Image":
    """Dynamic World land cover mode composite (2016+)."""
    if year < 2016:
        raise ValueError("Dynamic World is available from 2016 onward")
    start = f"{year}-01-01"
    end   = f"{year}-12-31"
    region = ee.Geometry.Rectangle(bbox)
    mode = (
        ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
        .filterBounds(region)
        .filterDate(start, end)
        .select("label")
        .reduce(ee.Reducer.mode())
        .rename("land_cover")
    )
    return mode.clip(region)


# ── export helper ──────────────────────────────────────────────────────────────

def export_to_gcs(image: "ee.Image", city: str, layer: str, year: int, bucket: str, scale: int = 100):
    task = ee.batch.Export.image.toCloudStorage(
        image=image,
        description=f"{city}_{layer}_{year}",
        bucket=bucket,
        fileNamePrefix=f"tiles/{city}/{layer}/{year}",
        scale=scale,
        region=image.geometry(),
        fileFormat="GeoTIFF",
        formatOptions={"cloudOptimized": True},
    )
    task.start()
    print(f"Export task started: {city}/{layer}/{year} → gs://{bucket}/tiles/{city}/{layer}/{year}.tif")
    return task


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    if not EE_AVAILABLE:
        print("earthengine-api not installed. Run: pip install earthengine-api")
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Export Earth Engine layers to GCS")
    parser.add_argument("--city", default="pune", choices=list(CITY_BBOX.keys()))
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--layer", default="buildup", choices=["buildup", "ndvi", "night_lights", "dynamic_world"])
    parser.add_argument("--bucket", default="sat-real-estate-tiles")
    parser.add_argument("--scale", type=int, default=100)
    args = parser.parse_args()

    init_ee()
    bbox = CITY_BBOX[args.city]

    if args.layer == "buildup":
        img = get_ghsl_buildup(bbox, args.year)
    elif args.layer == "ndvi":
        img = get_landsat_ndvi(bbox, args.year)
    elif args.layer == "night_lights":
        img = get_viirs_night_lights(bbox, args.year)
    elif args.layer == "dynamic_world":
        img = get_dynamic_world(bbox, args.year)

    export_to_gcs(img, args.city, args.layer, args.year, args.bucket, args.scale)


if __name__ == "__main__":
    main()
