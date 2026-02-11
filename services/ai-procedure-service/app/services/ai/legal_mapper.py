# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/ai/legal_mapper.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, app.schemas.analysis_result
# Imports (VI): typing, app.schemas.analysis_result
# Functions (EN): none
# Functions (VI): none
# Classes (EN): LegalMapper
# Classes (VI): LegalMapper
# Variables (EN): __all__
# Variables (VI): __all__
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/ai-procedure-service/app/services/ai/legal_mapper.py

Purpose (EN):
Stubbed legal mapping helper that returns a minimal checklist of statutory requirements for a given procedure.

Purpose (VI):
Trình hỗ trợ ánh xạ pháp lý mô phỏng trả về danh sách kiểm tra yêu cầu pháp lý tối thiểu cho thủ tục.

Status: NEW FILE (PLACEHOLDER)
"""

# Import (EN): typing for type hints
# Import (VI): typing cho chú thích kiểu
from typing import List

# Import (EN): Structured schema for legal requirements
# Import (VI): Schema có cấu trúc cho yêu cầu pháp lý
from app.schemas.analysis_result import LegalRequirement


class LegalMapper:
    """
    EN:
    - Purpose: Provide deterministic legal checklist for procedure codes
    - Inputs: procedure_code (str)
    - Outputs: List[LegalRequirement]
    - Side Effects: None

    VI:
    - Mục đích: Cung cấp danh sách pháp lý xác định cho mã thủ tục
    - Đầu vào: procedure_code (str)
    - Đầu ra: List[LegalRequirement]
    - Tác dụng phụ: Không
    """

    def map_requirements(self, procedure_code: str) -> List[LegalRequirement]:
        """
        EN:
        - Purpose: Generate mock statutory requirements for UI rendering
        - Inputs: procedure_code
        - Outputs: List of LegalRequirement items
        - Side Effects: None

        VI:
        - Mục đích: Tạo yêu cầu pháp lý mô phỏng phục vụ giao diện
        - Đầu vào: procedure_code
        - Đầu ra: Danh sách LegalRequirement
        - Tác dụng phụ: Không
        """
        defaults = [
            LegalRequirement(code="DOC_ID", description="Valid business registration document", mandatory=True),
            LegalRequirement(code="STAMP", description="Company stamp present on forms", mandatory=False),
        ]
        if procedure_code.startswith("BIZ_LICENSE_RESUME"):
            defaults.append(LegalRequirement(code="RESUME_NOTICE", description="Notice of resume operations", mandatory=True))
        return defaults


__all__ = ["LegalMapper"]
