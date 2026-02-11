# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/api_upload.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, typing, fastapi, sqlalchemy.orm, db, normalization, audit, settings
# Imports (VI): time, typing, fastapi, sqlalchemy.orm, db, normalization, audit, settings
# Functions (EN): rate_limit, upload_file
# Functions (VI): rate_limit, upload_file
# Classes (EN): none
# Classes (VI): none
# Variables (EN): router, settings, _rate_state
# Variables (VI): router, settings, _rate_state
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import time
from typing import Dict
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Request
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.services.normalization import normalize_and_store, IngestionError
from app.services.audit import audit
from app.core.settings import get_settings

router = APIRouter()
settings = get_settings()

_rate_state: Dict[str, list] = {}


def rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    window = 60  # seconds
    limit = settings.API_RATE_LIMIT_PER_MINUTE
    now = time.time()
    bucket = _rate_state.setdefault(ip, [])
    bucket[:] = [ts for ts in bucket if ts > now - window]
    if len(bucket) >= limit:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    bucket.append(now)


@router.post("/upload")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_session),
):
    rate_limit(request)
    content = await file.read()
    audit("file_received", {"filename": file.filename, "source_type": "api"})
    try:
        record = normalize_and_store(
            db=db,
            content=content,
            filename=file.filename,
            source_type="api",
            owner_identifier=request.headers.get("X-User", "api"),
            source_ref=request.headers.get("X-Request-ID"),
            mime_type=file.content_type,
        )
    except IngestionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": str(record.id), "filename": record.filename, "status": record.status}
