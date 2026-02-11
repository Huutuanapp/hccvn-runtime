# ============================================
# File: hccvn-runtime/services/policy-service/app/api/metrics.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, prometheus_client
# Imports (VI): fastapi, prometheus_client
# Functions (EN): metrics
# Functions (VI): metrics
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router
# Variables (VI): router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/api/metrics.py
from fastapi import APIRouter, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

router = APIRouter()


@router.get("/metrics")
def metrics() -> Response:
    # Expose default Prometheus metrics collected by the process
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)