# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/models/user_workflow_rule_db.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sqlalchemy, sqlalchemy.orm, datetime, typing, uuid, app.core.db.database, app.services.ai.flow_router
# Imports (VI): sqlalchemy, sqlalchemy.orm, datetime, typing, uuid, app.core.db.database, app.services.ai.flow_router
# Functions (EN): none
# Functions (VI): none
# Classes (EN): UserWorkflowRule
# Classes (VI): UserWorkflowRule
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/models/user_workflow_rule_db.py
Purpose: User-taught Workflow Rule models - Allow users to override UC detection
EN: SQLAlchemy models for storing user-defined UC override rules
VI: Mô hình SQLAlchemy để lưu trữ các quy tắc ghi đè UC do người dùng định nghĩa

PHASE 13 - USER-TAUGHT WORKFLOW:
- Allow users to define rules that override automatic UC detection
- Rules must respect legal constraints (no registration override, etc.)
- Rules are stored in database and queried at routing time
"""

from sqlalchemy import Column, String, Text, DateTime, Boolean, Integer, Enum as SQLEnum
from sqlalchemy.orm import declarative_base
from datetime import datetime
from typing import Optional
import uuid

from app.core.db.database import Base
from app.services.ai.flow_router import UCType

# ============================================================================
# USER WORKFLOW RULE DATABASE MODEL
# ============================================================================

class UserWorkflowRule(Base):
    """
    User-defined workflow override rule.
    
    EN: Allows users to override automatic UC detection for specific conditions.
        Rules are checked at request time to reroute flow to different UC.
    VI: Cho phép người dùng ghi đè phát hiện UC tự động cho các điều kiện cụ thể.
        Các quy tắc được kiểm tra tại thời điểm yêu cầu để định tuyến lại luồng.
    """
    
    __tablename__ = "user_workflow_rules"
    
    # ========== PRIMARY KEY ==========
    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True
    )
    
    # ========== RULE DEFINITION ==========
    user_id = Column(
        String(255),
        nullable=False,
        index=True,
        doc="User who created this rule (from authentication context)"
    )
    
    rule_name = Column(
        String(255),
        nullable=False,
        doc="Human-readable rule name (e.g., 'Always amendment for enterprise X')"
    )
    
    description = Column(
        Text,
        nullable=True,
        doc="Detailed explanation of the rule (EN + VI optional)"
    )
    
    # ========== MATCHING CONDITION ==========
    # Rule is applied if ALL condition fields are present in request
    condition_registration_id = Column(
        String(13),
        nullable=True,
        doc="Match if request.registration_id equals this value"
    )
    
    condition_enterprise_name = Column(
        String(255),
        nullable=True,
        doc="Match if request.enterprise_name contains/equals this value"
    )
    
    condition_enterprise_type = Column(
        String(100),
        nullable=True,
        doc="Match if request.enterprise_type equals this value (LLC, JSC, etc.)"
    )
    
    condition_any_field = Column(
        Text,
        nullable=True,
        doc="JSON: {field_name: expected_value} for custom conditions"
    )
    
    # ========== OVERRIDE TARGET ==========
    target_uc = Column(
        SQLEnum(UCType),
        nullable=False,
        doc="Override automatic UC detection and route to this UC type"
    )
    
    # ========== LEGAL CONSTRAINTS ==========
    constraint = Column(
        String(500),
        nullable=True,
        doc="Legal constraint that prevents this override (if any)"
    )
    
    # ========== CONTROL FLAGS ==========
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        doc="Enable/disable this rule without deleting"
    )
    
    max_usage_count = Column(
        Integer,
        nullable=True,
        doc="Maximum times this rule can be applied (null = unlimited)"
    )
    
    current_usage_count = Column(
        Integer,
        default=0,
        nullable=False,
        doc="Current application count (for audit)"
    )
    
    # ========== AUDIT TIMESTAMPS ==========
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Rule creation timestamp"
    )
    
    created_by = Column(
        String(255),
        nullable=True,
        doc="Admin/system user who created the rule (for approval tracking)"
    )
    
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        doc="Last update timestamp"
    )
    
    approved_at = Column(
        DateTime,
        nullable=True,
        doc="Rule approval timestamp (if approval required)"
    )
    
    # ========== METHODS ==========
    
    def matches_request(self, request_data: dict) -> bool:
        """
        Check if this rule matches the given request.
        
        EN: Returns True if all condition fields in request match rule conditions.
        VI: Trả về True nếu tất cả các trường điều kiện trong yêu cầu phù hợp.
        """
        if not self.is_active:
            return False
        
        # Check registration_id condition
        if self.condition_registration_id:
            if request_data.get("registration_id") != self.condition_registration_id:
                return False
        
        # Check enterprise_name condition
        if self.condition_enterprise_name:
            if self.condition_enterprise_name not in request_data.get("enterprise_name", ""):
                return False
        
        # Check enterprise_type condition
        if self.condition_enterprise_type:
            if request_data.get("enterprise_type") != self.condition_enterprise_type:
                return False
        
        # All conditions matched
        return True
    
    def increment_usage(self) -> int:
        """Increment usage counter and return current count"""
        self.current_usage_count += 1
        return self.current_usage_count
    
    def is_usage_exceeded(self) -> bool:
        """Check if max usage limit is exceeded"""
        if self.max_usage_count is None:
            return False
        return self.current_usage_count >= self.max_usage_count
    
    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "rule_name": self.rule_name,
            "description": self.description,
            "condition_registration_id": self.condition_registration_id,
            "condition_enterprise_name": self.condition_enterprise_name,
            "condition_enterprise_type": self.condition_enterprise_type,
            "target_uc": self.target_uc.value,
            "is_active": self.is_active,
            "max_usage_count": self.max_usage_count,
            "current_usage_count": self.current_usage_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
        }
