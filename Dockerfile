# ── Stage 1: Build React frontend ───────────────────────────────────────────
FROM node:20-slim AS frontend-builder

WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ── Stage 2: Python backend + serve built frontend ──────────────────────────
FROM python:3.11-slim

# Install system deps for qrcode/pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpng-dev libjpeg-dev zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy backend source
COPY backend/ ./backend/

# Copy built React app into Flask static folder
COPY --from=frontend-builder /app/frontend/dist ./backend/static/

# Install Python dependencies
RUN pip install --no-cache-dir \
    flask \
    flask-cors \
    scikit-learn \
    numpy \
    pandas \
    qrcode \
    Pillow \
    PyJWT \
    bcrypt \
    pymongo \
    gunicorn

# Expose port 7860 (required by HF Spaces)
EXPOSE 7860

# Start the app with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "--workers", "1", "--threads", "4", "--timeout", "120", "backend.app:app"]
