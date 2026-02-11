# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/audit_client.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, logging, typing, uuid, datetime, app.core.config
# Imports (VI): httpx, logging, typing, uuid, datetime, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): AuditClient
# Classes (VI): AuditClient
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
File: services/business-licensing-service/app/core/audit_client.py
Purpose: HTTP client for audit-service integration (Phase 10)
Description: Async HTTP client for posting audit decisions to audit-service
EN: Client for posting registration/amendment decisions to audit trail
VI: Client gửi quyết định đăng ký/sửa đổi tới audit trail
"""

import httpx
import logging
from typing import Optional, Dict, Any, List
from uuid import uuid4
from datetime import datetime

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class AuditClient:
    """
    Async HTTP client for audit-service.
    
    Posts registration and amendment decisions for compliance tracking.
    Fail-open: audit failures do not block business logic.
    """
    
    def __init__(self, settings):
        """Initialize audit client with configuration."""
        self.base_url = settings.AUDIT_SERVICE_URL
        self.enabled = settings.AUDIT_SERVICE_ENABLED
        self.timeout = httpx.Timeout(5.0)  # 5-second timeout
    
    async def log_registration_decision(
        self,
        trace_id: str,
        registration_id: str,
        enterprise_name: str,
        validation_passed: bool,
        validation_errors: Optional[List[Dict[str, Any]]] = None,
        policy_issues: Optional[List[Dict[str, Any]]] = None,
        compliance_score: Optional[float] = None,
        local_errors: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Log a business registration decision to audit trail.
        
        Args:
            trace_id: Request trace ID for correlation
            registration_id: Unique registration identifier
            enterprise_name: Business name
            validation_passed: Whether registration passed all validations
            validation_errors: Combined validation errors (local + policy)
            policy_issues: Validation issues from policy service
            compliance_score: Overall compliance score
            local_errors: Validation errors from local validators (VAL-025/026/027)
        
        Returns:
            Dict with audit decision details
        
        Example:
            {
                "audit_id": "au-12345...",
                "trace_id": "tr-98765...",
                "action": "BUSINESS_REGISTRATION",
                "decision": {
                    "action_type": "REGISTER",
                    "allowed": true,
                    "reason": "All validations passed",
                    "compliance_score": 95.0
                },
                "created_at": "2026-01-26T10:14:00Z"
            }
        """
        if not self.enabled:
            logger.info(f"[{trace_id}] Audit logging disabled (AUDIT_SERVICE_ENABLED=False)")
            return {"status": "disabled"}
        
        try:
            payload = {
                "trace_id": trace_id,
                "source_service": "business-licensing-service",
                "action": "BUSINESS_REGISTRATION",
                "input_data": {
                    "registration_id": registration_id,
                    "enterprise_name": enterprise_name,
                    "submission_timestamp": datetime.utcnow().isoformat(),
                },
                "decision": {
                    "action_type": "REGISTER" if validation_passed else "REJECT",
                    "allowed": validation_passed,
                    "reason": "All validations passed" if validation_passed else "Validation errors found",
                    "compliance_score": compliance_score or 0.0,
                    "validation_error_count": len(validation_errors or []),
                    "policy_issue_count": len(policy_issues or []),
                    "local_error_count": len(local_errors or []),
                    "error_codes": [
                        err.get("rule") for err in (validation_errors or [])
                        if err.get("rule")
                    ],
                    "policy_codes": [
                        issue.get("code") for issue in (policy_issues or [])
                        if issue.get("code")
                    ],
                },
                "explanation": self._build_decision_explanation(
                    validation_passed,
                    validation_errors,
                    policy_issues,
                    local_errors,
                ),
            }
            
            logger.info(
                f"[{trace_id}] Posting registration decision to audit-service",
                extra={
                    "registration_id": registration_id,
                    "action": "BUSINESS_REGISTRATION",
                    "decision": payload["decision"]["action_type"],
                }
            )
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/audit/",
                    json=payload,
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    logger.info(
                        f"[{trace_id}] Audit decision logged successfully",
                        extra={
                            "audit_id": result.get("id"),
                            "registration_id": registration_id,
                        }
                    )
                    return result
                else:
                    logger.warning(
                        f"[{trace_id}] Audit service returned {response.status_code}",
                        extra={
                            "registration_id": registration_id,
                            "response_text": response.text[:200],
                        }
                    )
                    return {"status": "error", "code": response.status_code}
        
        except Exception as e:
            logger.warning(
                f"[{trace_id}] Failed to log audit decision: {str(e)}",
                extra={
                    "registration_id": registration_id,
                    "error": str(e),
                }
            )
            # Fail-open: continue despite audit service failure
            return {"status": "error", "exception": str(e)}
    
    async def log_amendment_decision(
        self,
        trace_id: str,
        amendment_id: str,
        registration_id: str,
        amendment_type: str,
        validation_passed: bool,
        validation_errors: Optional[List[Dict[str, Any]]] = None,
        policy_issues: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Log a business amendment decision to audit trail.
        
        Args:
            trace_id: Request trace ID
            amendment_id: Unique amendment identifier
            registration_id: Existing registration ID being amended
            amendment_type: Type of amendment (GENERAL_INFO, OWNER_CHANGE, etc.)
            validation_passed: Whether amendment passed validations
            validation_errors: Combined validation errors
            policy_issues: Issues from policy service
        
        Returns:
            Dict with audit decision details
        """
        if not self.enabled:
            logger.info(f"[{trace_id}] Audit logging disabled")
            return {"status": "disabled"}
        
        try:
            payload = {
                "trace_id": trace_id,
                "source_service": "business-licensing-service",
                "action": "BUSINESS_AMENDMENT",
                "input_data": {
                    "amendment_id": amendment_id,
                    "registration_id": registration_id,
                    "amendment_type": amendment_type,
                    "submission_timestamp": datetime.utcnow().isoformat(),
                },
                "decision": {
                    "action_type": "APPROVE" if validation_passed else "REJECT",
                    "allowed": validation_passed,
                    "reason": "All validations passed" if validation_passed else "Validation errors found",
                    "amendment_type": amendment_type,
                    "validation_error_count": len(validation_errors or []),
                    "policy_issue_count": len(policy_issues or []),
                    "error_codes": [
                        err.get("rule") for err in (validation_errors or [])
                        if err.get("rule")
                    ],
                },
                "explanation": self._build_amendment_explanation(
                    amendment_type,
                    validation_passed,
                    validation_errors,
                    policy_issues,
                ),
            }
            
            logger.info(
                f"[{trace_id}] Posting amendment decision to audit-service",
                extra={
                    "amendment_id": amendment_id,
                    "registration_id": registration_id,
                    "amendment_type": amendment_type,
                }
            )
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/audit/",
                    json=payload,
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    logger.info(
                        f"[{trace_id}] Amendment audit logged successfully",
                        extra={
                            "audit_id": result.get("id"),
                            "amendment_id": amendment_id,
                        }
                    )
                    return result
                else:
                    logger.warning(
                        f"[{trace_id}] Audit service returned {response.status_code}"
                    )
                    return {"status": "error", "code": response.status_code}
        
        except Exception as e:
            logger.warning(f"[{trace_id}] Failed to log amendment audit: {str(e)}")
            return {"status": "error", "exception": str(e)}
    
    @staticmethod
    def _build_decision_explanation(
        validation_passed: bool,
        validation_errors: Optional[List[Dict[str, Any]]],
        policy_issues: Optional[List[Dict[str, Any]]],
        local_errors: Optional[List[Dict[str, Any]]],
    ) -> str:
        """Build human-readable explanation of registration decision."""
        if validation_passed:
            return "Registration approved: all validation rules passed (VAL-025, VAL-026, VAL-027, policy validation)"
        
        issues = []
        if local_errors:
            local_codes = set(e.get("rule") for e in local_errors if e.get("rule"))
            if local_codes:
                issues.append(f"Local validation failures: {', '.join(sorted(local_codes))}")
        
        if policy_issues:
            policy_codes = set(i.get("code") for i in policy_issues if i.get("code"))
            if policy_codes:
                issues.append(f"Policy validation failures: {', '.join(sorted(policy_codes))}")
        
        return "Registration rejected: " + "; ".join(issues) if issues else "Registration rejected"
    
    @staticmethod
    def _build_amendment_explanation(
        amendment_type: str,
        validation_passed: bool,
        validation_errors: Optional[List[Dict[str, Any]]],
        policy_issues: Optional[List[Dict[str, Any]]],
    ) -> str:
        """Build human-readable explanation of amendment decision."""
        if validation_passed:
            return f"Amendment ({amendment_type}) approved: all validation rules passed"
        
        issues = []
        if validation_errors:
            error_codes = set(e.get("rule") for e in validation_errors if e.get("rule"))
            if error_codes:
                issues.append(f"Validation failures: {', '.join(sorted(error_codes))}")
        
        if policy_issues:
            policy_codes = set(i.get("code") for i in policy_issues if i.get("code"))
            if policy_codes:
                issues.append(f"Policy failures: {', '.join(sorted(policy_codes))}")
        
        return f"Amendment ({amendment_type}) rejected: " + "; ".join(issues) if issues else f"Amendment ({amendment_type}) rejected"