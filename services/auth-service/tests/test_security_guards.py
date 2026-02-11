# ============================================
# File: hccvn-runtime/services/auth-service/tests/test_security_guards.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, app.core.config, app.core.guards
# Imports (VI): pytest, app.core.config, app.core.guards
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TestSecurityGuards, TestGuardDecorators, TestGuardIntegration, TestErrorMessages
# Classes (VI): TestSecurityGuards, TestGuardDecorators, TestGuardIntegration, TestErrorMessages
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/tests/test_security_guards.py
Purpose: Test security guard functions and decorators
EN: Verify that guards properly enforce SECURITY_FROZEN constraints
VI: Xác minh rằng các guard thực thi đúng các ràng buộc SECURITY_FROZEN

Tests cover:
1. Feature change guard
2. Schema change guard
3. Profile operation guard
4. AI operation guard
5. Decorator functionality
"""

import pytest
from app.core.config import get_settings
from app.core.guards import (
    SecurityGuards,
    FrozenModeError,
    guard_frozen_mode,
    guard_schema_modification,
    guard_profile_access,
    guard_ai_access,
)


class TestSecurityGuards:
    """Test suite for security guards."""
    
    def test_feature_change_guard_when_frozen(self):
        """Test that feature change guard raises when frozen."""
        settings = get_settings()
        
        # Since AUTH_SERVICE_MODE is SECURITY_FROZEN by default
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            with pytest.raises(FrozenModeError) as exc_info:
                SecurityGuards.guard_feature_changes()
            
            assert "frozen" in str(exc_info.value).lower()
            assert "feature changes" in str(exc_info.value).lower()
    
    def test_schema_change_guard_when_frozen(self):
        """Test that schema change guard raises when frozen."""
        settings = get_settings()
        
        # Since ALLOW_SCHEMA_CHANGES is False by default
        if not settings.ALLOW_SCHEMA_CHANGES:
            with pytest.raises(FrozenModeError) as exc_info:
                SecurityGuards.guard_schema_changes()
            
            assert "schema" in str(exc_info.value).lower()
    
    def test_profile_operations_guard_when_frozen(self):
        """Test that profile operation guard raises when frozen."""
        settings = get_settings()
        
        # Since ALLOW_PROFILE_FIELDS is False by default
        if not settings.ALLOW_PROFILE_FIELDS:
            with pytest.raises(FrozenModeError) as exc_info:
                SecurityGuards.guard_profile_operations()
            
            assert "profile" in str(exc_info.value).lower()
    
    def test_ai_operations_guard_when_frozen(self):
        """Test that AI operation guard raises when frozen."""
        settings = get_settings()
        
        # Since ALLOW_AI_LOGIC is False by default
        if not settings.ALLOW_AI_LOGIC:
            with pytest.raises(FrozenModeError) as exc_info:
                SecurityGuards.guard_ai_operations()
            
            assert "ai" in str(exc_info.value).lower() or "ml" in str(exc_info.value).lower()
    
    def test_guard_all_validates_all_constraints(self):
        """Test that guard_all() validates all constraints."""
        settings = get_settings()
        
        # If in frozen mode with defaults, should raise on first guard
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            with pytest.raises(FrozenModeError):
                SecurityGuards.guard_all()
    
    def test_frozen_mode_error_message_clarity(self):
        """Test that error messages are clear and actionable."""
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            try:
                SecurityGuards.guard_feature_changes()
            except FrozenModeError as e:
                error_message = str(e)
                
                # Verify error message contains helpful information
                assert "frozen" in error_message.lower()
                assert "feature changes" in error_message.lower()
                assert "solution" in error_message.lower()
                assert "user-service" in error_message.lower()


class TestGuardDecorators:
    """Test suite for guard decorators."""
    
    def test_guard_frozen_mode_decorator(self):
        """Test that @guard_frozen_mode decorator works."""
        
        @guard_frozen_mode
        def test_function():
            return "success"
        
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            # Should raise FrozenModeError
            with pytest.raises(FrozenModeError):
                test_function()
        else:
            # Should execute normally
            result = test_function()
            assert result == "success"
    
    def test_guard_schema_modification_decorator(self):
        """Test that @guard_schema_modification decorator works."""
        
        @guard_schema_modification
        def test_migration():
            return "migration successful"
        
        settings = get_settings()
        
        if not settings.ALLOW_SCHEMA_CHANGES:
            with pytest.raises(FrozenModeError):
                test_migration()
        else:
            result = test_migration()
            assert result == "migration successful"
    
    def test_guard_profile_access_decorator(self):
        """Test that @guard_profile_access decorator works."""
        
        @guard_profile_access
        def get_user_profile(user_id):
            return {"user_id": user_id, "profile": "data"}
        
        settings = get_settings()
        
        if not settings.ALLOW_PROFILE_FIELDS:
            with pytest.raises(FrozenModeError):
                get_user_profile("123")
        else:
            result = get_user_profile("123")
            assert result["user_id"] == "123"
    
    def test_guard_ai_access_decorator(self):
        """Test that @guard_ai_access decorator works."""
        
        @guard_ai_access
        def run_inference(data):
            return {"prediction": "result"}
        
        settings = get_settings()
        
        if not settings.ALLOW_AI_LOGIC:
            with pytest.raises(FrozenModeError):
                run_inference({"input": "data"})
        else:
            result = run_inference({"input": "data"})
            assert "prediction" in result
    
    def test_decorator_preserves_function_metadata(self):
        """Test that decorators preserve function metadata."""
        
        @guard_frozen_mode
        def documented_function():
            """This is a documented function."""
            return "result"
        
        # Verify function name and docstring are preserved
        assert documented_function.__name__ == "documented_function"
        assert "documented function" in documented_function.__doc__


class TestGuardIntegration:
    """Integration tests for security guards."""
    
    def test_multiple_guards_in_sequence(self):
        """Test that multiple guards can be checked in sequence."""
        settings = get_settings()
        
        guard_checks = [
            (SecurityGuards.guard_feature_changes, "feature changes"),
            (SecurityGuards.guard_schema_changes, "schema changes"),
            (SecurityGuards.guard_profile_operations, "profile operations"),
            (SecurityGuards.guard_ai_operations, "AI operations"),
        ]
        
        for guard_func, operation_name in guard_checks:
            if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
                with pytest.raises(FrozenModeError) as exc_info:
                    guard_func()
                
                assert "frozen" in str(exc_info.value).lower()
    
    def test_guard_usage_in_real_scenario(self):
        """Test guards in a realistic usage scenario."""
        
        def add_new_endpoint():
            """Simulate adding a new endpoint."""
            # Step 1: Check if frozen
            SecurityGuards.guard_feature_changes()
            
            # Step 2: Check schema (if it modifies schema)
            SecurityGuards.guard_schema_changes()
            
            # Step 3: Execute endpoint creation
            return "endpoint created"
        
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            # Should fail on first guard
            with pytest.raises(FrozenModeError):
                add_new_endpoint()
        else:
            # Should succeed
            result = add_new_endpoint()
            assert "created" in result


class TestErrorMessages:
    """Test that error messages are helpful and actionable."""
    
    def test_feature_change_error_message(self):
        """Test feature change error message quality."""
        settings = get_settings()
        
        if settings.AUTH_SERVICE_MODE == "SECURITY_FROZEN":
            try:
                SecurityGuards.guard_feature_changes()
            except FrozenModeError as e:
                message = str(e)
                
                # Verify message structure
                assert "Auth-service is frozen" in message
                assert "Feature changes are not allowed" in message
                assert "user-service" in message
                assert "data-ingestion-service" in message
                assert "ai-procedure-service" in message
    
    def test_schema_change_error_message(self):
        """Test schema change error message quality."""
        settings = get_settings()
        
        if not settings.ALLOW_SCHEMA_CHANGES:
            try:
                SecurityGuards.guard_schema_changes()
            except FrozenModeError as e:
                message = str(e)
                
                # Verify message structure
                assert "schema modifications" in message.lower()
                assert "frozen" in message.lower()
                assert "ALLOW_SCHEMA_CHANGES" in message
    
    def test_all_errors_have_solutions(self):
        """Test that all error messages include solutions."""
        settings = get_settings()
        
        guards = [
            SecurityGuards.guard_feature_changes,
            SecurityGuards.guard_schema_changes,
            SecurityGuards.guard_profile_operations,
            SecurityGuards.guard_ai_operations,
        ]
        
        for guard in guards:
            try:
                guard()
            except FrozenModeError as e:
                message = str(e)
                
                # All errors should suggest solutions
                assert any(keyword in message.lower() 
                          for keyword in ["solution", "use", "instead", "route"])


# ========== RUN TESTS ==========
if __name__ == "__main__":
    pytest.main([__file__, "-v"])