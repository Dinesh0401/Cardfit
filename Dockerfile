FROM node:22-bookworm-slim AS frontend
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
COPY frontend/package*.json frontend/
RUN cd frontend && npm ci
COPY frontend/ frontend/
COPY ml-service/src/cardfit/ ml-service/src/cardfit/
RUN cd frontend && npm run build

FROM python:3.11-slim
WORKDIR /app
COPY ml-service/requirements-v2.txt .
RUN pip install --no-cache-dir -r requirements-v2.txt
COPY ml-service/src/cardfit/ cardfit/
COPY --from=frontend /app/frontend/build/ /app/static/
ENV CARDFIT_STATIC_DIR=/app/static PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --system --uid 10001 --no-create-home cardfit
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/v2/health', timeout=2)"
CMD ["uvicorn", "cardfit.api_v2:app", "--host", "0.0.0.0", "--port", "8080"]
