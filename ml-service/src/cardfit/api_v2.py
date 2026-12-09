"""Same-origin V2 research service: runtime fictional decisions and source monitor."""
import os
import re
from datetime import datetime, timezone
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .customer_journeys import report
from .live_sources import SourceCache
from .product_compare import CompareInput, compare, REVIEWED_ON, REVIEW_BY
from .card_directory import directory_cache

def create_app(source_cache=None, static_dir=None, catalog_cache=None):
    app = FastAPI(title="CardFit AI research API", version="2.0", docs_url=None, redoc_url=None, openapi_url=None)
    cache = source_cache if source_cache is not None else SourceCache()

    directory = catalog_cache if catalog_cache is not None else directory_cache()

    @app.get('/api/v2/catalog')
    def catalog():
        return JSONResponse(directory.get(), headers={'Cache-Control':'no-store'})

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        # Do not echo submitted financial values or unexpected fields.
        return JSONResponse({"detail": "Invalid input. Check numeric ranges and required assumptions."},
                            status_code=422, headers={"Cache-Control": "no-store"})

    @app.post("/api/v2/compare")
    def compare_products(data: CompareInput):
        return JSONResponse(compare(data), headers={"Cache-Control": "no-store"})

    @app.get("/api/v2/health")
    def health():
        today = datetime.now(timezone.utc).date()
        revision = os.getenv("RENDER_GIT_COMMIT", "")
        return JSONResponse({
            "status": "ok", "mode": "research_demo", "real_card_recommendations": False,
            "calculation_mode": "deterministic_two_stage", "ml_serving": False,
            "terms_reviewed_on": REVIEWED_ON.isoformat(), "review_by": REVIEW_BY.isoformat(),
            "terms_window_open": REVIEWED_ON <= today <= REVIEW_BY,
            "release_revision": revision if re.fullmatch(r"[0-9a-f]{40}", revision) else None
        }, headers={"Cache-Control": "no-store"})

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
