# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/conftest.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): asyncio, pytest
# Imports (VI): asyncio, pytest
# Functions (EN): event_loop_policy
# Functions (VI): event_loop_policy
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/tests/conftest.py
Purpose: Pytest configuration and fixtures
EN: Global test configuration for asyncio and pytest setup
VI: Cấu hình thử nghiệm toàn cục cho asyncio và thiết lập pytest

DEPRECATION FIX:
- Configures asyncio event loop policy for pytest
- Eliminates asyncio deprecation warnings in Python 3.14+
"""

import asyncio
import pytest


@pytest.fixture(scope="session", autouse=True)
def event_loop_policy():
    """
    Configure asyncio event loop policy for pytest session.
    
    Prevents deprecation warnings:
    - "There is no current event loop"
    - Event loop policy deprecations in Python 3.14+
    
    Applied automatically to all test sessions.
    """
    asyncio.set_event_loop_policy(asyncio.DefaultEventLoopPolicy())
    yield
    # Cleanup not required - policy is process-global