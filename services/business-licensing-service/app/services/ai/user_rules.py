# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/user_rules.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, logging, sqlalchemy.orm, app.models.user_workflow_rule_db, app.services.ai.flow_router
# Imports (VI): typing, logging, sqlalchemy.orm, app.models.user_workflow_rule_db, app.services.ai.flow_router
# Functions (EN): get_user_rules_service
# Functions (VI): get_user_rules_service
# Classes (EN): UserRulesService
# Classes (VI): UserRulesService
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/user_rules.py
Purpose: User-taught workflow rule manager - Query and apply user rules
EN: Service to query and apply user-defined UC override rules
VI: Dịch vụ để truy vấn và áp dụng các quy tắc ghi đè UC do người dùng định nghĩa

PHASE 13 - USER-TAUGHT WORKFLOW:
- Query database for matching user rules
- Apply rules to override automatic UC detection
- Track rule usage and enforce limits
"""

from typing import Optional, List
import logging
from sqlalchemy.orm import Session

from app.models.user_workflow_rule_db import UserWorkflowRule
from app.services.ai.flow_router import UCType

logger = logging.getLogger(__name__)


# ============================================================================
# USER RULES SERVICE
# ============================================================================

class UserRulesService:
    """
    Service to manage user-taught workflow rules.
    
    EN: Queries database for matching user rules, applies them to override UC detection.
    VI: Truy vấn cơ sở dữ liệu để tìm các quy tắc phù hợp, áp dụng chúng.
    """
    
    def __init__(self, db_session: Session):
        """
        Initialize service with database session.
        
        Args:
            db_session: SQLAlchemy session for database queries
        """
        self.db = db_session
    
    def get_matching_rule(self, request_data: dict) -> Optional[UserWorkflowRule]:
        """
        Find first matching user rule for the given request.
        
        EN: Queries all active rules and returns the first one that matches request conditions.
        VI: Truy vấn tất cả các quy tắc hoạt động và trả về quy tắc đầu tiên phù hợp.
        
        Args:
            request_data: API request payload (dict-like)
        
        Returns:
            UserWorkflowRule if match found, None otherwise
        """
        
        # Query all active rules
        rules: List[UserWorkflowRule] = self.db.query(UserWorkflowRule)\
            .filter(UserWorkflowRule.is_active == True)\
            .order_by(UserWorkflowRule.created_at.desc())\
            .all()
        
        logger.info(f"Checking {len(rules)} active user rules for match")
        
        # Find first matching rule
        for rule in rules:
            if rule.matches_request(request_data):
                logger.info(
                    f"User rule matched: {rule.rule_name}",
                    extra={"rule_id": rule.id, "user_id": rule.user_id}
                )
                
                # Check if usage limit exceeded
                if rule.is_usage_exceeded():
                    logger.warning(
                        f"User rule usage limit exceeded: {rule.rule_name}",
                        extra={"rule_id": rule.id, "usage": rule.current_usage_count}
                    )
                    continue  # Skip this rule and try next
                
                return rule
        
        logger.debug("No matching user rules found")
        return None
    
    def apply_rule(self, rule: UserWorkflowRule) -> None:
        """
        Apply rule by incrementing usage counter.
        
        EN: Updates rule usage count and audit timestamps.
        VI: Cập nhật số lượng sử dụng quy tắc.
        
        Args:
            rule: UserWorkflowRule to apply
        """
        rule.increment_usage()
        self.db.commit()
        
        logger.info(
            f"Applied user rule: {rule.rule_name}",
            extra={
                "rule_id": rule.id,
                "user_id": rule.user_id,
                "usage_count": rule.current_usage_count
            }
        )
    
    def get_user_rules(self, user_id: str) -> List[UserWorkflowRule]:
        """
        Get all rules for a specific user.
        
        Args:
            user_id: User identifier
        
        Returns:
            List of UserWorkflowRule objects for the user
        """
        return self.db.query(UserWorkflowRule)\
            .filter(UserWorkflowRule.user_id == user_id)\
            .order_by(UserWorkflowRule.created_at.desc())\
            .all()
    
    def create_rule(
        self,
        user_id: str,
        rule_name: str,
        target_uc: UCType,
        condition_registration_id: Optional[str] = None,
        condition_enterprise_name: Optional[str] = None,
        condition_enterprise_type: Optional[str] = None,
        description: Optional[str] = None,
        max_usage_count: Optional[int] = None,
    ) -> UserWorkflowRule:
        """
        Create new user workflow rule.
        
        EN: Creates and stores new rule in database.
        VI: Tạo và lưu trữ quy tắc mới.
        
        Args:
            user_id: User who created the rule
            rule_name: Human-readable rule name
            target_uc: UC type to route to
            condition_registration_id: Optional registration ID condition
            condition_enterprise_name: Optional enterprise name condition
            condition_enterprise_type: Optional enterprise type condition
            description: Optional rule description
            max_usage_count: Optional limit on rule applications
        
        Returns:
            Created UserWorkflowRule object
        """
        
        rule = UserWorkflowRule(
            user_id=user_id,
            rule_name=rule_name,
            target_uc=target_uc,
            condition_registration_id=condition_registration_id,
            condition_enterprise_name=condition_enterprise_name,
            condition_enterprise_type=condition_enterprise_type,
            description=description,
            max_usage_count=max_usage_count,
        )
        
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        
        logger.info(
            f"Created user workflow rule: {rule_name}",
            extra={"rule_id": rule.id, "user_id": user_id, "target_uc": target_uc.value}
        )
        
        return rule
    
    def delete_rule(self, rule_id: str) -> bool:
        """
        Delete a user workflow rule.
        
        Args:
            rule_id: ID of rule to delete
        
        Returns:
            True if deleted, False if not found
        """
        rule = self.db.query(UserWorkflowRule)\
            .filter(UserWorkflowRule.id == rule_id)\
            .first()
        
        if not rule:
            logger.warning(f"Rule not found for deletion: {rule_id}")
            return False
        
        self.db.delete(rule)
        self.db.commit()
        
        logger.info(
            f"Deleted user workflow rule: {rule.rule_name}",
            extra={"rule_id": rule_id, "user_id": rule.user_id}
        )
        
        return True
    
    def toggle_rule(self, rule_id: str, is_active: bool) -> bool:
        """
        Enable or disable a user workflow rule.
        
        Args:
            rule_id: ID of rule to toggle
            is_active: True to enable, False to disable
        
        Returns:
            True if toggled, False if not found
        """
        rule = self.db.query(UserWorkflowRule)\
            .filter(UserWorkflowRule.id == rule_id)\
            .first()
        
        if not rule:
            logger.warning(f"Rule not found for toggle: {rule_id}")
            return False
        
        rule.is_active = is_active
        self.db.commit()
        
        logger.info(
            f"Toggled user workflow rule: {rule.rule_name}",
            extra={"rule_id": rule_id, "is_active": is_active}
        )
        
        return True


# ============================================================================
# DEPENDENCY INJECTION
# ============================================================================

def get_user_rules_service(db: Session) -> UserRulesService:
    """
    Dependency injection function for UserRulesService.
    
    EN: Provides UserRulesService instance with database session
    VI: Cung cấp phiên bản UserRulesService
    """
    return UserRulesService(db)

