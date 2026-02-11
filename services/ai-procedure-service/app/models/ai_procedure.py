# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/models/ai_procedure.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.dialects.postgresql, sqlalchemy.orm, datetime, uuid, app.core.db.session
# Imports (VI): sqlalchemy, sqlalchemy.dialects.postgresql, sqlalchemy.orm, datetime, uuid, app.core.db.session
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AIProcedure
# Classes (VI): AIProcedure
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/models/ai_procedure.py

Purpose (EN):
Database model for AI-analyzed business license procedures.
Stores procedure classification, analysis results, and processing status.

Purpose (VI):
Model cơ sở dữ liệu cho thủ tục giấy phép kinh doanh được phân tích bởi AI.
Lưu trữ phân loại thủ tục, kết quả phân tích, và trạng thái xử lý.

Status: NEW FILE
"""

# Import: sqlalchemy types - Database column types
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
# Import: sqlalchemy.orm.relationship - Define relationships between models
from sqlalchemy.orm import relationship
# Import: datetime - Date and time handling
from datetime import datetime
# Import: uuid - Unique identifier generation
import uuid

# Import: app.core.db.session.Base - Base class for all models
from app.core.db.session import Base


class AIProcedure(Base):
    """
    AI Procedure model.
    
    Purpose (EN):
    Represents a business license procedure analyzed by AI.
    Stores classification results, confidence scores, legal requirements,
    and workflow information.
    
    Purpose (VI):
    Đại diện cho thủ tục giấy phép kinh doanh được phân tích bởi AI.
    Lưu trữ kết quả phân loại, điểm tin cậy, yêu cầu pháp lý,
    và thông tin quy trình.
    
    Attributes:
        id (str): Unique identifier (UUID)
        procedure_id (str): Reference to business-licensing-service procedure
        procedure_type (str): Type of procedure (registration, modification, etc.)
        procedure_subtype (str): Subtype classification
        confidence_score (float): AI classification confidence (0-1)
        legal_requirements (dict): Vietnamese legal requirements JSON
        missing_information (dict): Detected missing information
        extracted_data (dict): Data extracted from documents
        workflow_id (str): Reference to workflow template used
        analysis_status (str): Processing status
        created_at (datetime): Creation timestamp
        updated_at (datetime): Last update timestamp
        analyzed_by (str): AI model/version used for analysis
    """
    
    __tablename__ = "ai_procedures"
    
    # Primary key
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Reference to business licensing procedure
    procedure_id = Column(String(36), nullable=True, index=True)
    
    # Classification results
    procedure_type = Column(String(100), nullable=False, index=True)
    procedure_subtype = Column(String(100), nullable=True)
    confidence_score = Column(Float, nullable=False, default=0.0)
    
    # Analysis results (JSON)
    legal_requirements = Column(JSON, nullable=True)
    missing_information = Column(JSON, nullable=True)
    extracted_data = Column(JSON, nullable=True)
    
    # Workflow information
    workflow_id = Column(PG_UUID(as_uuid=True), ForeignKey("workflow_templates.id"), nullable=True)
    
    # Processing status
    analysis_status = Column(
        String(50),
        nullable=False,
        default="pending",
        index=True
    )  # pending, analyzing, completed, failed
    
    # AI model information
    analyzed_by = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships intentionally omitted to avoid mapper conflicts in minimal runnable setup
    
    def __repr__(self) -> str:
        """String representation of AIProcedure."""
        return f"<AIProcedure(id={self.id}, type={self.procedure_type}, confidence={self.confidence_score})>"
    
    def to_dict(self) -> dict:
        """
        Convert model to dictionary.
        
        Purpose (EN):
        Converts the model instance to a dictionary for API responses.
        
        Purpose (VI):
        Chuyển đổi instance model thành dictionary cho API responses.
        
        Returns:
            dict: Dictionary representation of the model
        """
        return {
            "id": self.id,
            "procedure_id": self.procedure_id,
            "procedure_type": self.procedure_type,
            "procedure_subtype": self.procedure_subtype,
            "confidence_score": self.confidence_score,
            "legal_requirements": self.legal_requirements,
            "missing_information": self.missing_information,
            "extracted_data": self.extracted_data,
            "workflow_id": self.workflow_id,
            "analysis_status": self.analysis_status,
            "analyzed_by": self.analyzed_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
