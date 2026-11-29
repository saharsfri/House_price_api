# ---------- Stage 1: shared base with dependencies ----------
FROM python:3.11-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# ---------- Stage 2: train the model ----------
FROM base AS trainer
COPY ml/ ml/
RUN python -m ml.train --output-dir models

# ---------- Stage 3: small runtime image ----------
FROM base AS runtime
RUN useradd --create-home --uid 1001 appuser
COPY --chown=appuser:appuser app/ app/
COPY --from=trainer --chown=appuser:appuser /app/models/ models/
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
