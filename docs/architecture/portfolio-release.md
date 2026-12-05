# Portfolio release scope — 2026-12-05
Owner requested completion without real customer interviews. This is a portfolio engineering demo, not a validated production financial product. Interviews and formal scientific novelty validation are explicitly out of scope for release, not marked completed. No real customer evidence is fabricated. Human research and independently approved issuer policies may be separate future work.

## Runtime integration
GET /api/v2/health, /api/v2/journeys (runtime Python fictional decisions), /api/v2/sources (server-side official public HTML source observations, one-hour cache). No user-submitted URLs or financial profiles. Four fixed HTTPS URLs, no redirects or access-control bypass. HTTP errors, wrong product marker, oversized responses and unknown values are surfaced. Fee observations are narrow text matches, not complete fee schedules. A successful fetch or document hash does not establish accuracy, policy coverage or issuer approval. No real card rank, no automatic policy admission. HTML hashes can change due to presentation or scripts, not necessarily policy changes. No full document is exposed. Respect issuer access restrictions; if unavailable show unavailable.

Build React with npm ci and npm run build in frontend; from root run:
```sh
pip install -r ml-service/requirements-v2.txt
CARDFIT_STATIC_DIR="$PWD/frontend/build" PYTHONPATH=ml-service/src uvicorn cardfit.api_v2:app --host 127.0.0.1 --port 8080
```
Or docker build -t cardfit-demo . && docker run --rm -p 8080:8080 cardfit-demo.
The React UI uses the runtime API at same origin. If absent, use explicitly labeled static fictional report; no live source claim. Legacy Spring gateway and V1 ML API remain archived implementations, not used by default V2 deployment. Source monitor requests issuer pages from the server only; no API keys, no external LLM.

CI: deterministic mock transport tests and browser acceptance; separate real network capture workflow publishes observations including failures. Scheduled Actions runs only from the default branch after merge; research branch push/manual runs are supported. Public hosting not configured by this change. Final release requires clean build, browser and API checks and a running deployment. No model promotion, compliance certification or real-card recommendations.

## Verified first live capture
GitHub Actions run [47504536833](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47504536833) completed on 2026-12-05. HDFC Millennia, Amazon Pay ICICI and Axis ACE returned FETCHED_UNREVIEWED; CASHBACK SBI Card returned UNAVAILABLE. The JSON observations were uploaded as an artifact. These results represent source availability, not validation of product terms. No workaround for issuer access restrictions is attempted.

The container smoke workflow builds the production image and verifies a non-root user, health endpoint, actual Python journey endpoint and static frontend. It does not deploy publicly or require live issuer network access to pass. Browser and live-source integrations are separately tested.
