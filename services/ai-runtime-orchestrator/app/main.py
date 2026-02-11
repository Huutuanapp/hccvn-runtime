# ============================================
# File: hccvn-runtime/services/ai-runtime-orchestrator/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): health, ready
# Functions (VI): health, ready
# Classes (EN): none
# Classes (VI): none
# Variables (EN): app
# Variables (VI): app
# ============================================
# File: services/ai-runtime-orchestrator/app/main.py
# EN: Minimal FastAPI entrypoint exposing health/ready endpoints
# VI: Điểm vào FastAPI tối giản cung cấp endpoint health/ready
"""
Minimal FastAPI entrypoint to expose health/ready endpoints
and align backend service contract checks.
"""
from fastapi import FastAPI

app = FastAPI(title="ai-runtime-orchestrator", version="1.0.0")


@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "healthy"}


@app.get("/ready", include_in_schema=False)
async def ready():
    return {"status": "ready"}