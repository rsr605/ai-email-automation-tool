# ===================================================================
# AI Email Automation Tool — Multi-stage Dockerfile
# ===================================================================
# Builds the frontend, installs backend deps, runs everything behind
# a single uvicorn server that also serves the static frontend.
# ===================================================================

# ---------- Stage 1: Build frontend ----------
FROM node:20-slim AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --silent
COPY frontend/ .
RUN npm run build

# ---------- Stage 2: Backend + served frontend ----------
FROM python:3.12-slim

# System deps for MySQL client (pymysql/cryptography)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (better layer caching)
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend/ ./backend/

# Copy built frontend into the static directory served by FastAPI
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Environment — override at runtime
ENV PYTHONUNBUFFERED=1
WORKDIR /app/backend

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
