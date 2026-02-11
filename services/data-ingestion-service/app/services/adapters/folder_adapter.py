# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/folder_adapter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, asyncio, pathlib, typing, datetime, logging, app.services.adapters.base_adapter, app.core.config
# Imports (VI): os, asyncio, pathlib, typing, datetime, logging, app.services.adapters.base_adapter, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): FolderAdapter
# Classes (VI): FolderAdapter
# Variables (EN): logger, SUPPORTED_EXTENSIONS, MIME_TYPE_MAP
# Variables (VI): logger, SUPPORTED_EXTENSIONS, MIME_TYPE_MAP
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/services/adapters/folder_adapter.py
Purpose: Folder watcher adapter for file system ingestion
EN: Monitors folder for new files and yields them for ingestion
VI: Giám sát thư mục để lấy các tệp mới
"""

import os
import asyncio
from pathlib import Path
from typing import AsyncIterator
from datetime import datetime
import logging

from app.services.adapters.base_adapter import BaseAdapter, IngestionSource
from app.core.config import settings


logger = logging.getLogger(__name__)

# Supported file extensions
SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls",
    ".csv", ".json", ".xml", ".html", ".png", ".jpg",
    ".jpeg", ".tiff", ".pptx", ".ppt"
}

MIME_TYPE_MAP = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".txt": "text/plain",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".xls": "application/vnd.ms-excel",
    ".csv": "text/csv",
    ".json": "application/json",
    ".xml": "application/xml",
    ".html": "text/html",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".tiff": "image/tiff",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
}


class FolderAdapter(BaseAdapter):
    """
    EN: File system folder watcher adapter
    
    Features:
    - Recursive folder scanning
    - Async file reading with chunking
    - File type filtering
    - File size tracking
    
    VI: Bộ điều hợp giám sát thư mục
    """

    def __init__(self, user_id: str, folder_path: str, recursive: bool = True):
        super().__init__(user_id)
        self.source_type = "folder"
        self.folder_path = Path(folder_path)
        self.recursive = recursive

        # Ensure folder exists
        if not self.folder_path.exists():
            self.folder_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created folder: {self.folder_path}")

    async def fetch_sources(self) -> AsyncIterator[IngestionSource]:
        """
        EN: Scan folder and yield files as IngestionSource objects
        VI: Quét thư mục và mang lại các tệp
        """
        pattern = "**/*" if self.recursive else "*"

        for file_path in self.folder_path.glob(pattern):
            # Skip directories
            if not file_path.is_file():
                continue

            # Skip unsupported file types
            ext = file_path.suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                logger.debug(f"Skipping unsupported file: {file_path}")
                continue

            try:
                # Read file with async I/O
                file_size = file_path.stat().st_size
                if file_size == 0:
                    logger.warning(f"Skipping empty file: {file_path}")
                    continue

                # Read file in chunks for memory efficiency
                extracted_text = ""
                loop = asyncio.get_event_loop()
                
                def read_file_sync():
                    text = ""
                    with open(file_path, "rb") as f:
                        while chunk := f.read(settings.CHUNK_SIZE):
                            # For text-based files, accumulate text
                            if ext in [".txt", ".csv", ".json", ".xml", ".html"]:
                                try:
                                    text += chunk.decode("utf-8", errors="ignore")
                                except Exception:
                                    pass
                    return text

                extracted_text = await loop.run_in_executor(None, read_file_sync)

                # Get MIME type
                mime_type = MIME_TYPE_MAP.get(ext, "application/octet-stream")

                # Create IngestionSource
                source = IngestionSource(
                    source_type="folder",
                    source_path=str(file_path),
                    filename=file_path.name,
                    content_type=mime_type,
                    file_size=file_size,
                    extracted_text=extracted_text[:2000],  # Limit to 2KB for preview
                    metadata={
                        "folder_path": str(self.folder_path),
                        "relative_path": str(file_path.relative_to(self.folder_path)),
                        "file_modified": file_path.stat().st_mtime,
                    }
                )

                self.total_files += 1
                self.total_bytes += file_size
                logger.info(f"Yielding file: {file_path.name} ({file_size} bytes)")

                yield source

            except Exception as e:
                error_msg = f"Error reading file {file_path}: {str(e)}"
                logger.error(error_msg)
                self.errors.append(error_msg)
                continue

