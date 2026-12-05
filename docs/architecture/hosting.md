# Public hosting and operations

The public CardFit AI service is hosted at https://cardfit-ai.onrender.com. User-provided live output on 5 Dec 2026 confirms the five-card interaction. The repository's tested release is af14598; exact active Render commit must be checked in its dashboard, not inferred from GitHub. The existing Blueprint tracks develop; main is canonical and develop is synchronized for deployment. Free instances can spin down. No paid AI key or database is required.

## Local run
```bash
docker build -t cardfit-ai .
docker run --rm -p 8080:8080 cardfit-ai
```
Open http://localhost:8080. For a direct local Python runtime, build React with Node 22 and Python available, install ml-service/requirements-v2.txt, set PYTHONPATH to ml-service/src and CARDFIT_STATIC_DIR to the absolute frontend/build path, then run python -m uvicorn cardfit.api_v2:app --host 127.0.0.1 --port 8080.

## Endpoints
| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/v2/health | Health; research mode and no real recommendation flag |
| POST | /api/v2/compare | Conditional five-card estimates and shortlist |
| GET | /api/v2/catalog | Discovered issuer links and capture status |
| GET | /api/v2/sources | Public product-page observations |
| GET | /api/v2/journeys | Five fictional examples |

## Deploy or recover
Render dashboard > cardfit-ai > Manual Deploy > Deploy latest commit. Verify service is Live, expected commit, homepage, comparison, Browse cards, health and catalog endpoints. If bank fetch fails, saved directory still displays. If terms expire, comparison stops until manually reviewed. If Render is asleep, allow cold start and retry. Do not alter Blueprint branch or delete develop until migration is coordinated. The GitHub Actions daily schedules run on the default branch; their artifacts do not automatically replace the saved browser list. GitHub Pages can serve only a static build, not this Python API.
