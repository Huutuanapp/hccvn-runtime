# ============================================
# File: hccvn-runtime/services/policy-service/app/services/engine/policy_engine.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.services.engine.policy_context, app.services.engine.policy_result
# Imports (VI): typing, app.services.engine.policy_context, app.services.engine.policy_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): PolicyEngine
# Classes (VI): PolicyEngine
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File Path: services/policy-service/app/services/engine/policy_engine.py
"""
RBAC/ABAC Policy Engine (evaluate-only).
"""
from typing import Dict, Any, List
from app.services.engine.policy_context import PolicyContext
from app.services.engine.policy_result import PolicyResult

class PolicyEngine:
    def __init__(self, rules: Dict[str, Any], version: str):
        self.rules = rules
        self.version = version

    def _match_role(self, roles: List[str], allowed_roles: List[str]) -> bool:
        return any(r in allowed_roles for r in roles)

    def evaluate(self, ctx: PolicyContext) -> PolicyResult:
        """
        Rule format:
        rules:
          - resource: "/api/route"
            actions: ["POST"]
            roles: ["admin"]
            when:
              env: "production"
        """
        for rule in self.rules.get("rules", []):
            rule_resource = rule.get("resource")
            if rule_resource != "*" and rule_resource != ctx.resource:
                continue
            if ctx.action not in rule.get("actions", []):
                continue
            if not self._match_role(ctx.roles, rule.get("roles", [])):
                continue

            # ABAC conditions
            when = rule.get("when", {})
            if any(ctx.attributes.get(k) != v for k, v in when.items()):
                continue

            return PolicyResult(
                decision="allow",
                reason=f"matched rule for roles={rule.get('roles')}",
                policy_version=self.version,
            )

        authenticated_roles = {"admin", "user", "service", "system"}
        if ctx.roles and any(r in authenticated_roles for r in ctx.roles):
            return PolicyResult(
                decision="allow",
                reason="default_authenticated_rule",
                policy_version=self.version,
            )

        return PolicyResult(
            decision="deny",
            reason="no_matching_rule",
            policy_version=self.version,
        )

