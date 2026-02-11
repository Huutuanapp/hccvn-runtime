# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/rest_adapter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): asyncio, typing, pathlib, logging, fastapi, app.services.adapters.base_adapter
# Imports (VI): asyncio, typing, pathlib, logging, fastapi, app.services.adapters.base_adapter
# Functions (EN): none
# Functions (VI): none
# Classes (EN): RestAdapter
# Classes (VI): RestAdapter
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/services/adapters/rest_adapter.py
Purpose: REST API upload adapter for multipart file uploads
EN: Handles incoming file uploads via HTTP/multipart requests
VI: Xử lý các tệp tải lên qua yêu cầu HTTP
"""

import asyncio
from typing import AsyncIterator
from pathlib import Path
import logging

from fastapi import UploadFile
from app.services.adapters.base_adapter import BaseAdapter, IngestionSource


logger = logging.getLogger(__name__)


class RestAdapter(BaseAdapter):
    """
    EN: REST API multipart upload adapter
    
    Features:
    - Handle UploadFile objects from FastAPI
    - Async file processing
    - Streaming writes to disk
    - MIME type detection
    
    VI: Bộ điều hợp tải lên multipart REST API
    """

    def __init__(self, user_id: str, upload_dir: str):
        super().__init__(user_id)
        self.source_type = "rest_api"
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def ingest_file(self, upload_file: UploadFile) -> IngestionSource:
        """
        EN: Process single uploaded file
        VI: Xử lý một tệp được tải lên
        """
        filename = upload_file.filename or "unknown"
        mime_type = upload_file.content_type or "application/octet-stream"

        # Store file on disk and read content
        file_path = self.upload_dir / filename
        extracted_text = ""
        total_size = 0

        try:
            # Use async streaming write
            async with open(file_path, "wb") as f:
                while chunk := await upload_file.file.read(8192):
                    await f.write(chunk)
                    total_size += len(chunk)

                    # Extract text from text-based files
                    if mime_type.startswith("text/"):
                        try:
                            extracted_text += chunk.decode("utf-8", errors="ignore")
                        except Exception:
                            pass

            # Rewind file for checksum calculation
            await upload_file.file.seek(0)
            
            # Read all content again for checksum
            file_content = await upload_file.file.read()
            checksum = await self.calculate_checksum(file_content)

            # Create IngestionSource
            source = IngestionSource(
                source_type="rest_api",
                source_path=str(file_path),
                filename=filename,
                content_type=mime_type,
                file_size=total_size,
                extracted_text=extracted_text[:2000],
                metadata={
                    "upload_path": str(file_path),
                    "checksum": checksum,
                }
            )

            self.total_files += 1
            self.total_bytes += total_size
            logger.info(f"Ingested REST upload: {filename} ({total_size} bytes)")

            return source

        except Exception as e:
            error_msg = f"Error processing REST upload {filename}: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            raise

    async def fetch_sources(self):
        """
        EN: Not used for REST adapter (uses ingest_file directly)
        VI: Không sử dụng cho bộ điều hợp REST
        """
        pass

