# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/policy_client.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): httpx, logging, typing, app.core.config
# Imports (VI): httpx, logging, typing, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): PolicyClient
# Classes (VI): PolicyClient
# Variables (EN): logger, settings
# Variables (VI): logger, settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/business-licensing-service/app/core/policy_client.py
"""
Policy Service Client - Calls policy-service for business validation.
Aligned with Decree 168/2025/ND-CP.
"""
import httpx
import logging
from typing import Optional, Dict, Any, List
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class PolicyClient:
    """HTTP client for policy-service validation endpoints."""
    
    def __init__(self, base_url: Optional[str] = None):
        """
        Initialize policy client.
        
        Args:
            base_url: Policy service URL (defaults to POLICY_SERVICE_URL env var)
        """
        self.base_url = base_url or getattr(settings, 'POLICY_SERVICE_URL', 'http://policy:8000')
        self.timeout = 5.0
    
    async def validate_registration(
        self,
        enterprise_name: str,
        enterprise_type: str,
        registered_address: str,
        responsible_person_citizen_id: str,
        submission_method: str,
        business_line_level_4_validated: bool,
        beneficial_owners: Optional[List[Dict[str, Any]]] = None,
        business_lines: Optional[List[str]] = None,
        charter_capital: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Validate registration request against policy rules.
        
        Returns:
            {
                "is_valid": bool,
                "issues": [...],
                "policy_version": str,
                "compliance_score": float
            }
        """
        payload = {
            "enterprise_name": enterprise_name,
            "enterprise_type": enterprise_type,
            "registered_address": registered_address,
            "responsible_person_citizen_id": responsible_person_citizen_id,
            "submission_method": submission_method,
            "business_line_level_4_validated": business_line_level_4_validated,
        }
        
        if beneficial_owners:
            payload["beneficial_owners"] = beneficial_owners
        if business_lines:
            payload["business_lines"] = business_lines
        if charter_capital:
            payload["charter_capital"] = charter_capital
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/business/validate/registration",
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            logger.warning(f"Policy service timeout validating registration")
            # Return permissive default on timeout (fail open)
            return {
                "is_valid": True,
                "issues": [
                    {
                        "code": "POLICY-TIMEOUT",
                        "message": "Policy validation service unavailable",
                        "severity": "INFO",
                    }
                ],
                "policy_version": "unknown",
                "compliance_score": 0.5,
            }
        except Exception as e:
            logger.error(f"Policy service error: {str(e)}")
            # Return permissive default on error (fail open)
            return {
                "is_valid": True,
                "issues": [
                    {
                        "code": "POLICY-ERROR",
                        "message": f"Policy validation error: {str(e)}",
                        "severity": "INFO",
                    }
                ],
                "policy_version": "unknown",
                "compliance_score": 0.5,
            }
    
    async def validate_amendment(
        self,
        registration_id: str,
        amendment_type: str,
        changes: Dict[str, Any],
        submission_method: str,
    ) -> Dict[str, Any]:
        """
        Validate amendment request against policy rules.
        
        Returns:
            {
                "is_valid": bool,
                "issues": [...],
                "policy_version": str,
                "compliance_score": float
            }
        """
        payload = {
            "registration_id": registration_id,
            "amendment_type": amendment_type,
            "changes": changes,
            "submission_method": submission_method,
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/business/validate/amendment",
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            logger.warning(f"Policy service timeout validating amendment")
            return {
                "is_valid": True,
                "issues": [
                    {
                        "code": "POLICY-TIMEOUT",
                        "message": "Policy validation service unavailable",
                        "severity": "INFO",
                    }
                ],
                "policy_version": "unknown",
                "compliance_score": 0.5,
            }
        except Exception as e:
            logger.error(f"Policy service error validating amendment: {str(e)}")
            return {
                "is_valid": True,
                "issues": [
                    {
                        "code": "POLICY-ERROR",
                        "message": f"Policy validation error: {str(e)}",
                        "severity": "INFO",
                    }
                ],
                "policy_version": "unknown",
                "compliance_score": 0.5,
            }
    
    async def get_rules_summary(self) -> Dict[str, Any]:
        """Get summary of active policy rules."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/business/rules/summary",
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Policy service error fetching rules: {str(e)}")
            return {"policy_version": "unknown", "validation_codes": []}