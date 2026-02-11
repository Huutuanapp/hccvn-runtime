# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/core/metrics.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): prometheus_client, time, typing
# Imports (VI): prometheus_client, time, typing
# Functions (EN): none
# Functions (VI): none
# Classes (EN): HTTPMetricsMiddleware, IngestionMetricsContext, DBQueryMetricsContext
# Classes (VI): HTTPMetricsMiddleware, IngestionMetricsContext, DBQueryMetricsContext
# Variables (EN): ingestion_requests_total, ingestion_bytes_total, ingestion_processing_seconds, db_pool_active_connections, db_pool_overflow_connections, db_pool_queued_requests, db_query_seconds, dedup_cache_hits_total, dedup_cache_misses_total, dedup_lookup_seconds, http_requests_total, http_request_duration_seconds, ingestion_errors_total, http_errors_total, concurrent_uploads_active, async_tasks_pending
# Variables (VI): ingestion_requests_total, ingestion_bytes_total, ingestion_processing_seconds, db_pool_active_connections, db_pool_overflow_connections, db_pool_queued_requests, db_query_seconds, dedup_cache_hits_total, dedup_cache_misses_total, dedup_lookup_seconds, http_requests_total, http_request_duration_seconds, ingestion_errors_total, http_errors_total, concurrent_uploads_active, async_tasks_pending
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/core/metrics.py
Purpose: Prometheus metrics instrumentation for data-ingestion-service
EN: Exposes CRITICAL metrics identified in 100M/day scalability analysis
VI: Công khai các số liệu QUAN TRỌNG được xác định trong phân tích khả năng mở rộng
"""

from prometheus_client import Counter, Histogram, Gauge
import time
from typing import Optional

# =============================================================================
# INGESTION METRICS (Throughput, Success, Failure)
# =============================================================================
ingestion_requests_total = Counter(
    name="ingestion_requests_total",
    documentation="Total number of ingestion requests (success + failure + duplicate)",
    labelnames=["source_type", "status"],  # status: success, duplicate, error
)

ingestion_bytes_total = Counter(
    name="ingestion_bytes_total",
    documentation="Total bytes ingested (GB unit in queries)",
    labelnames=["source_type"],
)

ingestion_processing_seconds = Histogram(
    name="ingestion_processing_seconds",
    documentation="Time spent processing ingestion (checksum + dedup + audit)",
    labelnames=["source_type"],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0),  # P99 target: <5s
)

# =============================================================================
# DATABASE POOL METRICS
# =============================================================================
db_pool_active_connections = Gauge(
    name="db_pool_active_connections",
    documentation="Current number of active database connections (from pool.size limit)",
)

db_pool_overflow_connections = Gauge(
    name="db_pool_overflow_connections",
    documentation="Current number of overflow connections (beyond pool.size)",
)

db_pool_queued_requests = Gauge(
    name="db_pool_queued_requests",
    documentation="Number of requests waiting for a connection (pool saturation signal)",
)

db_query_seconds = Histogram(
    name="db_query_seconds",
    documentation="Time spent executing database queries",
    labelnames=["operation"],  # operation: select, insert, update, delete
    buckets=(0.001, 0.01, 0.1, 0.5, 1.0),
)

# =============================================================================
# DEDUPLICATION METRICS (Cache Effectiveness)
# =============================================================================
dedup_cache_hits_total = Counter(
    name="dedup_cache_hits_total",
    documentation="Total number of duplicate files detected (cache hits from audit table)",
    labelnames=["window_hours"],  # 7-day default = 168 hours
)

dedup_cache_misses_total = Counter(
    name="dedup_cache_misses_total",
    documentation="Total number of unique files (cache misses = new ingestions)",
)

dedup_lookup_seconds = Histogram(
    name="dedup_lookup_seconds",
    documentation="Time spent checking for duplicates (checksum lookup in audit table)",
    buckets=(0.001, 0.01, 0.05, 0.1, 0.5),
)

# =============================================================================
# HTTP ENDPOINT METRICS (API Latency)
# =============================================================================
http_requests_total = Counter(
    name="http_requests_total",
    documentation="Total HTTP requests to data-ingestion-service endpoints",
    labelnames=["method", "endpoint", "status_code"],
)

http_request_duration_seconds = Histogram(
    name="http_request_duration_seconds",
    documentation="HTTP request duration (end-to-end latency including all operations)",
    labelnames=["method", "endpoint"],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0),  # P99 target: <5s
)

# =============================================================================
# ERROR METRICS (Operational Health)
# =============================================================================
ingestion_errors_total = Counter(
    name="ingestion_errors_total",
    documentation="Total errors during ingestion (network, validation, database)",
    labelnames=["error_type"],  # network, validation, database, timeout, other
)

http_errors_total = Counter(
    name="http_errors_total",
    documentation="Total HTTP errors (4xx, 5xx)",
    labelnames=["status_code"],
)

# =============================================================================
# RESOURCE METRICS (Utilization)
# =============================================================================
concurrent_uploads_active = Gauge(
    name="concurrent_uploads_active",
    documentation="Number of concurrent upload operations in progress",
)

async_tasks_pending = Gauge(
    name="async_tasks_pending",
    documentation="Number of async tasks queued (folder watch, email polling)",
)


# =============================================================================
# HELPER: Context Manager for HTTP Request Tracking
# =============================================================================
class HTTPMetricsMiddleware:
    """
    Context manager to track HTTP request metrics (latency, error rate)
    Usage: async with HTTPMetricsMiddleware(method, endpoint):
    """
    
    def __init__(self, method: str, endpoint: str):
        self.method = method
        self.endpoint = endpoint
        self.start_time = None
        self.status_code = 200
    
    async def __aenter__(self):
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        
        # Record latency
        http_request_duration_seconds.labels(
            method=self.method,
            endpoint=self.endpoint
        ).observe(duration)
        
        # Record request count
        status = self.status_code if not exc_type else 500
        http_requests_total.labels(
            method=self.method,
            endpoint=self.endpoint,
            status_code=status
        ).inc()
        
        # Record error if exception occurred
        if exc_type:
            http_errors_total.labels(status_code=status).inc()
        
        return False  # Don't suppress exceptions


# =============================================================================
# HELPER: Context Manager for Ingestion Tracking
# =============================================================================
class IngestionMetricsContext:
    """
    Context manager to track ingestion metrics (throughput, latency, errors)
    Usage: async with IngestionMetricsContext(source_type="rest_api"):
    """
    
    def __init__(self, source_type: str):
        self.source_type = source_type
        self.start_time = None
        self.bytes = 0
        self.status = "success"  # success, duplicate, error
    
    async def __aenter__(self):
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        
        # Record latency
        ingestion_processing_seconds.labels(
            source_type=self.source_type
        ).observe(duration)
        
        # Record request count
        if exc_type:
            self.status = "error"
            ingestion_errors_total.labels(
                error_type=exc_type.__name__
            ).inc()
        
        ingestion_requests_total.labels(
            source_type=self.source_type,
            status=self.status
        ).inc()
        
        # Record bytes if available
        if self.bytes > 0:
            ingestion_bytes_total.labels(
                source_type=self.source_type
            ).inc(self.bytes)
        
        return False  # Don't suppress exceptions


# =============================================================================
# HELPER: Context Manager for Database Query Tracking
# =============================================================================
class DBQueryMetricsContext:
    """
    Context manager to track database query metrics (latency, errors)
    Usage: async with DBQueryMetricsContext("select"):
    """
    
    def __init__(self, operation: str):
        self.operation = operation
        self.start_time = None
    
    async def __aenter__(self):
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        
        # Record latency
        db_query_seconds.labels(
            operation=self.operation
        ).observe(duration)
        
        # Record error
        if exc_type:
            ingestion_errors_total.labels(
                error_type="database"
            ).inc()
        
        return False  # Don't suppress exceptions