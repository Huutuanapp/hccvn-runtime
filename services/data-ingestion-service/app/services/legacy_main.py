# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/legacy_main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): uvicorn, fastapi, sqlalchemy.orm, app.core.db, app.services.normalization, app.services.audit, app.services.adapters.api_upload, app.core.settings
# Imports (VI): uvicorn, fastapi, sqlalchemy.orm, app.core.db, app.services.normalization, app.services.audit, app.services.adapters.api_upload, app.core.settings
# Functions (EN): manual_upload
# Functions (VI): manual_upload
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, app
# Variables (VI): settings, app
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Request
from sqlalchemy.orm import Session

from app.core.db import get_session, Base, engine
from app.services.normalization import normalize_and_store, IngestionError
from app.services.audit import audit
from app.services.adapters.api_upload import router as api_router
from app.core.settings import get_settings

settings = get_settings()
app = FastAPI(title="HCCVN-AI Data Ingestion Service")

# Create tables (idempotent)
Base.metadata.create_all(bind=engine)


@app.post("/manual-upload")
async def manual_upload(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_session),
):
    audit("file_received", {"filename": file.filename, "source_type": "manual"})
    content = await file.read()
    try:
        record = normalize_and_store(
            db=db,
            content=content,
            filename=file.filename,
            source_type="manual",
            owner_identifier=request.headers.get("X-User", "manual"),
            source_ref=request.headers.get("X-Request-ID"),
            mime_type=file.content_type,
        )
    except IngestionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": str(record.id), "filename": record.filename, "status": record.status}


app.include_router(api_router, prefix="/api")


if __name__ == "__main__":
    uvicorn.run("app.legacy_main:app", host="0.0.0.0", port=8081, reload=True)

