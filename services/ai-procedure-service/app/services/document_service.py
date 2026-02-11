# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/document_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, pathlib, sqlalchemy.orm, app.models.document, app.services.storage_service
# Imports (VI): typing, pathlib, sqlalchemy.orm, app.models.document, app.services.storage_service
# Functions (EN): none
# Functions (VI): none
# Classes (EN): DocumentService
# Classes (VI): DocumentService
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/document_service.py

Purpose (EN):
Service layer for storing document metadata and payload paths for AI analysis.

Purpose (VI):
Lớp dịch vụ lưu trữ siêu dữ liệu tài liệu và đường dẫn payload cho phân tích AI.

Status: NEW FILE
"""

# Import (EN): typing for optional values
# Import (VI): typing cho giá trị tùy chọn
from typing import Optional
from pathlib import Path

# Import (EN): Session for database operations
# Import (VI): Session cho thao tác cơ sở dữ liệu
from sqlalchemy.orm import Session

# Import (EN): Document model represents stored documents
# Import (VI): Mô hình Document biểu diễn tài liệu đã lưu
from app.models.document import Document

# Import (EN): StorageService handles filesystem writes
# Import (VI): StorageService xử lý ghi hệ thống tệp
from app.services.storage_service import StorageService


class DocumentService:
    """
    EN:
    - Purpose: Persist document metadata and file path for later AI analysis
    - Inputs: db session, file content (bytes), filename, procedure_hint
    - Outputs: Document ORM instance
    - Side Effects: Writes file to disk and inserts DB row

    VI:
    - Mục đích: Lưu siêu dữ liệu tài liệu và đường dẫn tệp để phân tích AI
    - Đầu vào: phiên db, nội dung tệp (bytes), tên tệp, gợi ý thủ tục
    - Đầu ra: Instance Document ORM
    - Tác dụng phụ: Ghi tệp xuống đĩa và chèn bản ghi DB
    """

    def __init__(self, storage_service: Optional[StorageService] = None) -> None:
        self.storage = storage_service or StorageService()

    def store_document(
        self,
        db: Session,
        filename: str,
        content: bytes,
        procedure_hint: Optional[str] = None,
    ) -> Document:
        """
        EN:
        - Purpose: Save file to disk and register metadata in DB
        - Inputs: db session, filename, bytes content, optional procedure_hint
        - Outputs: Document ORM object with persisted path
        - Side Effects: Writes file to filesystem; commits DB transaction

        VI:
        - Mục đích: Lưu tệp xuống đĩa và đăng ký siêu dữ liệu vào DB
        - Đầu vào: phiên db, tên tệp, nội dung bytes, procedure_hint tùy chọn
        - Đầu ra: Đối tượng ORM Document với đường dẫn đã lưu
        - Tác dụng phụ: Ghi tệp hệ thống; commit giao dịch DB
        """
        saved_path = self.storage.save(filename, content)
        suffix = Path(filename).suffix.lower().lstrip(".")
        file_ext = suffix if suffix else None
        file_type = "application/octet-stream"
        file_size = len(content) if isinstance(content, (bytes, bytearray)) else None
        document = Document(
            filename=filename,
            file_path=str(saved_path),
            file_size=file_size,
            file_type=file_type,
            file_extension=file_ext,
            procedure_hint=procedure_hint,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    def get_document(self, db: Session, document_id: str) -> Optional[Document]:
        """
        EN: Retrieve a stored document by id.
        VI: Truy xuất tài liệu đã lưu theo id.
        """
        return db.query(Document).filter(Document.id == document_id).first()


__all__ = ["DocumentService"]