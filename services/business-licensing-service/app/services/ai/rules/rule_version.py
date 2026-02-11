# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/ai/rules/rule_version.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): enum, dataclasses, datetime, typing, logging
# Imports (VI): enum, dataclasses, datetime, typing, logging
# Functions (EN): get_version_info, list_all_versions, list_active_versions, is_version_supported, get_latest_version, compare_versions
# Functions (VI): get_version_info, list_all_versions, list_active_versions, is_version_supported, get_latest_version, compare_versions
# Classes (EN): RuleVersion, RuleVersionInfo
# Classes (VI): RuleVersion, RuleVersionInfo
# Variables (EN): logger, KNOWN_RULE_VERSIONS, DEFAULT_RULE_VERSION, MINIMUM_RULE_VERSION
# Variables (VI): logger, KNOWN_RULE_VERSIONS, DEFAULT_RULE_VERSION, MINIMUM_RULE_VERSION
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/ai/rules/rule_version.py
Purpose: Rule versioning infrastructure - Version tracking and management
EN: Defines rule versions and version comparison logic
VI: Định nghĩa các phiên bản quy tắc và logic so sánh phiên bản

PHASE 5.1 - RULE GOVERNANCE & VERSIONING:
- Track rule versions for governance and rollback
- Support multiple rule versions simultaneously
- Version comparison and selection logic
- Immutable version definitions
"""

from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# RULE VERSION ENUM
# ============================================================================

class RuleVersion(str, Enum):
    """
    Enumeration of available rule versions.
    
    EN: Each version represents a set of UC detection rules for a specific period.
    VI: Mỗi phiên bản đại diện cho một tập hợp các quy tắc phát hiện UC cho một thời kỳ cụ thể.
    
    Versioning scheme: V{major}_{YYYY} (e.g., V1_2024, V2_2025)
    Major: Breaking changes or significant rule updates
    Year: Release year for regulatory/legislative updates
    """
    V1_2024 = "V1_2024"  # Initial rule set (2024)
    V2_2025 = "V2_2025"  # Enhanced rules with new UC variants (2025+)


# ============================================================================
# RULE VERSION METADATA
# ============================================================================

@dataclass(frozen=True)  # Immutable for versioning reliability
class RuleVersionInfo:
    """
    Immutable metadata for a specific rule version.
    
    EN: Contains version information, effective dates, and status.
    VI: Chứa thông tin phiên bản, ngày hiệu lực, và trạng thái.
    """
    
    version: RuleVersion
    """Rule version identifier"""
    
    major: int
    """Major version number (breaking changes)"""
    
    minor: int
    """Minor version number (feature additions)"""
    
    year: int
    """Release year for regulatory tracking"""
    
    effective_date: datetime
    """When this rule version became effective"""
    
    sunset_date: Optional[datetime] = None
    """When this rule version expires (None = still active)"""
    
    description: str = ""
    """Human-readable description of this version"""
    
    description_vi: str = ""
    """Vietnamese translation of description"""
    
    status: str = "ACTIVE"  # ACTIVE, DEPRECATED, SUNSET
    """Current status of this rule version"""
    
    def is_active(self) -> bool:
        """Check if this version is currently active"""
        now = datetime.now(timezone.utc)
        
        # Check if effective date has passed
        if self.effective_date and now < self.effective_date:
            return False
        
        # Check if sunset date has passed
        if self.sunset_date and now >= self.sunset_date:
            return False
        
        # Check status
        return self.status == "ACTIVE"
    
    def is_deprecated(self) -> bool:
        """Check if this version is deprecated"""
        return self.status == "DEPRECATED"
    
    def is_sunset(self) -> bool:
        """Check if this version has reached sunset"""
        if self.sunset_date:
            return datetime.now(timezone.utc) >= self.sunset_date
        return False
    
    def version_tuple(self) -> tuple:
        """Return version as comparable tuple (major, minor, year)"""
        return (self.major, self.minor, self.year)
    
    def __lt__(self, other: 'RuleVersionInfo') -> bool:
        """Version comparison for ordering"""
        if not isinstance(other, RuleVersionInfo):
            return NotImplemented
        return self.version_tuple() < other.version_tuple()
    
    def __le__(self, other: 'RuleVersionInfo') -> bool:
        """Version less-than-or-equal comparison"""
        if not isinstance(other, RuleVersionInfo):
            return NotImplemented
        return self.version_tuple() <= other.version_tuple()
    
    def __gt__(self, other: 'RuleVersionInfo') -> bool:
        """Version greater-than comparison"""
        if not isinstance(other, RuleVersionInfo):
            return NotImplemented
        return self.version_tuple() > other.version_tuple()
    
    def __ge__(self, other: 'RuleVersionInfo') -> bool:
        """Version greater-than-or-equal comparison"""
        if not isinstance(other, RuleVersionInfo):
            return NotImplemented
        return self.version_tuple() >= other.version_tuple()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "version": self.version.value,
            "major": self.major,
            "minor": self.minor,
            "year": self.year,
            "effective_date": self.effective_date.isoformat() if self.effective_date else None,
            "sunset_date": self.sunset_date.isoformat() if self.sunset_date else None,
            "description": self.description,
            "description_vi": self.description_vi,
            "status": self.status,
            "is_active": self.is_active(),
            "is_deprecated": self.is_deprecated(),
            "is_sunset": self.is_sunset(),
        }


# ============================================================================
# VERSION REGISTRY CONSTANTS
# ============================================================================

# Define all known rule versions with metadata
KNOWN_RULE_VERSIONS = {
    RuleVersion.V1_2024: RuleVersionInfo(
        version=RuleVersion.V1_2024,
        major=1,
        minor=0,
        year=2024,
        effective_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
        sunset_date=None,  # Still active
        description="Initial rule set for UC detection (2024)",
        description_vi="Tập hợp quy tắc ban đầu để phát hiện UC (2024)",
        status="ACTIVE",
    ),
    RuleVersion.V2_2025: RuleVersionInfo(
        version=RuleVersion.V2_2025,
        major=2,
        minor=0,
        year=2025,
        effective_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
        sunset_date=None,  # Still active
        description="Enhanced rules with improved UC detection (2025+)",
        description_vi="Quy tắc nâng cao với phát hiện UC cải tiến (2025+)",
        status="ACTIVE",
    ),
}

# Default version (latest active version)
DEFAULT_RULE_VERSION = RuleVersion.V2_2025

# Minimum supported version (for backward compatibility)
MINIMUM_RULE_VERSION = RuleVersion.V1_2024


# ============================================================================
# VERSION MANAGEMENT FUNCTIONS
# ============================================================================

def get_version_info(version: RuleVersion) -> Optional[RuleVersionInfo]:
    """
    Get metadata for a specific rule version.
    
    Args:
        version: RuleVersion enum value
    
    Returns:
        RuleVersionInfo if found, None otherwise
    """
    return KNOWN_RULE_VERSIONS.get(version)


def list_all_versions() -> list:
    """Get list of all known rule versions"""
    return list(KNOWN_RULE_VERSIONS.keys())


def list_active_versions() -> list:
    """Get list of currently active rule versions"""
    return [v for v in KNOWN_RULE_VERSIONS.values() if v.is_active()]


def is_version_supported(version: RuleVersion) -> bool:
    """Check if a specific version is supported"""
    if version not in KNOWN_RULE_VERSIONS:
        return False
    
    info = KNOWN_RULE_VERSIONS[version]
    
    # Support if: not sunset AND (active OR deprecated but still supported)
    if info.is_sunset():
        return False
    
    # Version is supported if it has information and hasn't been removed
    return True


def get_latest_version() -> RuleVersion:
    """Get the latest active rule version"""
    active = [v for v in KNOWN_RULE_VERSIONS.values() if v.is_active()]
    if not active:
        return DEFAULT_RULE_VERSION
    
    # Return version with highest version number
    return max(active, key=lambda v: v.version_tuple()).version


def compare_versions(v1: RuleVersion, v2: RuleVersion) -> int:
    """
    Compare two rule versions.
    
    Returns:
        -1 if v1 < v2
        0 if v1 == v2
        1 if v1 > v2
    """
    info1 = get_version_info(v1)
    info2 = get_version_info(v2)
    
    if not info1 or not info2:
        raise ValueError(f"Unknown version")
    
    if info1 < info2:
        return -1
    elif info1 > info2:
        return 1
    else:
        return 0
