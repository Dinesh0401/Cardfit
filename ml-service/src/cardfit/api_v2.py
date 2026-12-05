"""Same-origin V2 research service: runtime fictional decisions and source monitor."""
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .customer_journeys import report
from .live_sources import SourceCache

def create_app(source_cache=None, static_dir=None):
    app = FastAPI(title="CardFit AI research API", version="2.0", docs_url=None, redoc_url=None, openapi_url=None)
    cache = source_cache if source_cache is not None else SourceCache()

    @app.get("/api/v2/health")
    def health():
        return {"status": "ok", "mode": "research_demo", "real_card_recommendations": False}

    @app.get("/api/v2/journeys")
    def journeys():
        return JSONResponse(report(), headers={"Cache-Control": "no-store"})

    @app.get("/api/v2/sources")
    def sources():
        return JSONResponse(cache.get(), headers={"Cache-Control": "no-store"})

    if static_dir is not None:
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")
    return app

app = create_app(static_dir=os.environ.get("CARDFIT_STATIC_DIR"))
