from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from routers import cities, satellite, predictions, rera, prices, recommendations

app = FastAPI(
    title="Satellite Real Estate Intelligence API",
    description="Urban growth prediction and real estate investment scoring for Indian cities",
    version="1.0.0",
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cities.router,          prefix="/api/cities",          tags=["Cities"])
app.include_router(satellite.router,       prefix="/api/satellite",       tags=["Satellite"])
app.include_router(predictions.router,     prefix="/api/predictions",     tags=["Predictions"])
app.include_router(rera.router,            prefix="/api/rera",            tags=["RERA"])
app.include_router(prices.router,          prefix="/api/prices",          tags=["Prices"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "sat-real-estate-api"}


# Serve React production build when it exists.
# The SPA catch-all is mounted LAST so all /api/* routes match first.
STATIC_DIR = Path(__file__).parent.parent / "frontend" / "dist"
if STATIC_DIR.exists():
    ASSETS_DIR = STATIC_DIR / "assets"
    if ASSETS_DIR.exists():
        app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/{path:path}", include_in_schema=False)
    def spa_fallback(path: str):
        # Let /api/* bubble up to the routers; serve SPA for everything else
        if path.startswith("api"):
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="API route not found")
        return FileResponse(STATIC_DIR / "index.html")
