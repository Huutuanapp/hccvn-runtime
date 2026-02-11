# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/storage_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pathlib, typing, app.core.config
# Imports (VI): pathlib, typing, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): StorageService
# Classes (VI): StorageService
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/storage_service.py

Purpose (EN):
Local filesystem storage helper for saving and retrieving uploaded documents in development environments.

Purpose (VI):
Trình hỗ trợ lưu trữ hệ thống tệp cục bộ để lưu và truy xuất tài liệu tải lên trong môi trường phát triển.

Status: NEW FILE
"""

# Import (EN): pathlib.Path for filesystem-safe path operations
# Import (VI): pathlib.Path cho thao tác đường dẫn an toàn
from pathlib import Path

# Import (EN): typing for explicit signatures
# Import (VI): typing để chữ ký rõ ràng
from typing import Optional

# Import (EN): settings supply storage directories and limits
# Import (VI): settings cung cấp thư mục lưu trữ và giới hạn
from app.core.config import settings


class StorageService:
    """
    EN:
    - Purpose: Manage local storage operations for uploaded documents
    - Inputs: filename (str), content (bytes)
    - Outputs: Stored file path
    - Side Effects: Writes files to disk

    VI:
    - Mục đích: Quản lý thao tác lưu trữ cục bộ cho tài liệu tải lên
    - Đầu vào: filename (str), content (bytes)
    - Đầu ra: Đường dẫn tệp đã lưu
    - Tác dụng phụ: Ghi tệp xuống đĩa
    """

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = base_dir or settings.UPLOAD_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, filename: str, content: bytes) -> Path:
        """
        EN:
        - Purpose: Persist uploaded bytes to the configured directory
        - Inputs: filename, content bytes
        - Outputs: Path to saved file
        - Side Effects: Writes bytes to disk

        VI:
        - Mục đích: Lưu byte tải lên vào thư mục cấu hình
        - Đầu vào: tên tệp, nội dung dạng bytes
        - Đầu ra: Đường dẫn tệp đã lưu
        - Tác dụng phụ: Ghi dữ liệu xuống đĩa
        """
        target = self.base_dir / filename
        target.write_bytes(content)
        return target

    def resolve(self, filename: str) -> Path:
        """
        EN: Build absolute path to a stored file.
        VI: Xây dựng đường dẫn tuyệt đối tới tệp đã lưu.
        """
        return self.base_dir / filename


__all__ = ["StorageService"]