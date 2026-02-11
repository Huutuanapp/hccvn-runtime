# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/base_adapter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): asyncio, hashlib, abc, typing, dataclasses, datetime, logging
# Imports (VI): asyncio, hashlib, abc, typing, dataclasses, datetime, logging
# Functions (EN): none
# Functions (VI): none
# Classes (EN): IngestionSource, BaseAdapter
# Classes (VI): IngestionSource, BaseAdapter
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/services/adapters/base_adapter.py
Purpose: Abstract base class for ingestion adapters
EN: Defines interface for folder, email, and REST API adapters
VI: Định nghĩa giao diện cho các bộ điều hợp nhập dữ liệu
"""

import asyncio
import hashlib
from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
from dataclasses import dataclass
from datetime import datetime
import logging


logger = logging.getLogger(__name__)


@dataclass
class IngestionSource:
    """
    EN: Represents a single source document for ingestion
    VI: Biểu diễn một tài liệu nguồn để nhập
    """
    source_type: str  # folder | email | rest_api
    source_path: str  # file path or email ID
    filename: str
    content_type: str
    file_size: int
    detected_language: Optional[str] = None
    confidence_score: Optional[float] = None
    extracted_text: Optional[str] = None
    metadata: Optional[dict] = None


class BaseAdapter(ABC):
    """
    EN: Abstract base adapter for all ingestion sources
    
    Responsibilities:
    - Yield IngestionSource objects from source
    - Support async streaming for high throughput
    - Track processing metrics
    - Handle errors gracefully
    
    VI: Bộ điều hợp cơ sở trừu tượng cho tất cả các nguồn nhập
    """

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.source_type = "unknown"
        self.total_files = 0
        self.total_bytes = 0
        self.errors = []

    async def calculate_checksum(self, data: bytes) -> str:
        """
        EN: Calculate SHA256 checksum for deduplication
        VI: Tính toán SHA256 checksum để khử trùng lặp
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: hashlib.sha256(data).hexdigest()
        )

    @abstractmethod
    async def fetch_sources(self) -> AsyncIterator[IngestionSource]:
        """
        EN: Generator yielding IngestionSource objects from source
        VI: Bộ tạo mang lại các đối tượng IngestionSource
        """
        pass

    async def get_stats(self) -> dict:
        """
        EN: Return ingestion statistics
        VI: Trả về thống kê nhập dữ liệu
        """
        return {
            "source_type": self.source_type,
            "total_files": self.total_files,
            "total_bytes": self.total_bytes,
            "errors": len(self.errors),
            "error_details": self.errors[:10],  # Last 10 errors
        }
