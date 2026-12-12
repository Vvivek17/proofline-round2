# Proofline — single-service image (frontend + API on one origin).
# Works on Render, Fly.io, Railway, Cloud Run or any container host.
FROM python:3.12-slim

# Node is only needed at build time to compile the static frontend bundle.
RUN apt-get update && apt-get install -y --no-install-recommends curl nodejs npm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY . .

# Static export so the API can serve the UI from the same origin.
RUN cd frontend && npm ci --no-audit --no-fund && NEXT_EXPORT=1 npm run build

ENV APP_ENV=production
ENV DEMO_ENABLED=true
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD curl -fsS http://127.0.0.1:${PORT:-8000}/api/health || exit 1

# Shell form so $PORT from the platform is honoured.
CMD uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}
