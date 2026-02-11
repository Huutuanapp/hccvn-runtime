# ====================================================================================
# HCCVN-AI Authentication Service - Production Dockerfile
# ====================================================================================
# Purpose: Production-ready containerized authentication service
# Base: Python 3.11 slim (minimal footprint)
# Security: Non-root user, minimal attack surface
# ====================================================================================

# ========== BUILD STAGE ==========
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies system-wide for runtime copy
RUN pip install --no-cache-dir -r requirements.txt


# ========== RUNTIME STAGE ==========
FROM python:3.11-slim

# Metadata
LABEL maintainer="HCCVN-AI Team"
LABEL description="Authentication Service for HCCVN-AI Government Platform"
LABEL version="1.0.0"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Create app directory
WORKDIR /app

# Copy Python packages from builder
COPY --from=builder /usr/local /usr/local

# Copy application code
COPY app/ app/

# Create non-root user
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import http.client; c=http.client.HTTPConnection('localhost',8001,timeout=5); c.request('GET','/health'); r=c.getresponse(); exit(0 if 200<=r.status<400 else 1)" || exit 1

# Run application
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8001} --workers 2"]
