# ====================================================================================
# HCCVN-AI Data Ingestion Service - Production Dockerfile
# ====================================================================================
# EN: Multi-stage Docker build for data-ingestion-service
# VI: Xây dựng Docker nhiều giai đoạn cho dịch vụ nhập dữ liệu
#
# Features:
# - Python 3.11 slim base image
# - Non-root user (appuser) for security
# - Health checks configured
# - Optimized layer caching
# ====================================================================================

# Stage 1: Builder
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt


# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy Python dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p /app/logs

# Set ownership
RUN chown -R appuser:appuser /app

# Set environment
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8082

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import http.client; c=http.client.HTTPConnection('localhost',8082,timeout=5); c.request('GET','/ready'); r=c.getresponse(); exit(0 if 200<=r.status<400 else 1)" || exit 1
CMD ["python", "entrypoint.py"]
