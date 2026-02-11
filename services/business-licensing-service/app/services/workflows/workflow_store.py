# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/services/workflows/workflow_store.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): typing, threading, app.services.workflows.models
# Imports (VI): typing, threading, app.services.workflows.models
# Functions (EN): none
# Functions (VI): none
# Classes (EN): WorkflowStore
# Classes (VI): WorkflowStore
# Variables (EN): workflow_store
# Variables (VI): workflow_store
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/business-licensing-service/app/services/workflows/workflow_store.py
Purpose: In-memory storage for workflow state (Phase 4 only)
EN: Temporary storage for workflow execution state, replaced by database in Phase 5
VI: Lưu trữ tạm thời cho trạng thái thực thi quy trình, thay thế bằng cơ sở dữ liệu ở Giai đoạn 5

PHASE 4 - ORCHESTRATION:
- In-memory dict storage
- Thread-safe operations
- TEMPORARY: Phase 5 will replace with database persistence
"""

from typing import Dict, Optional, List
from threading import Lock

from app.services.workflows.models import WorkflowState


class WorkflowStore:
    """
    In-memory storage for workflow execution state.
    
    EN: Thread-safe dict-based storage for Phase 4 development.
    VI: Lưu trữ dựa trên dict an toàn luồng cho phát triển Giai đoạn 4.
    
    IMPORTANT: This is TEMPORARY storage for Phase 4 only.
    Phase 5 will replace with proper database persistence (PostgreSQL/SQLite).
    
    Singleton pattern ensures single store instance.
    """
    
    _instance: Optional["WorkflowStore"] = None
    _lock: Lock = Lock()
    
    def __new__(cls) -> "WorkflowStore":
        """Singleton: Return same instance"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._workflows: Dict[str, WorkflowState] = {}
                    cls._instance._store_lock = Lock()
        return cls._instance
    
    def save(self, workflow_state: WorkflowState) -> None:
        """
        Save workflow state to storage.
        
        Args:
            workflow_state: WorkflowState to persist
        
        Thread-safe operation.
        """
        with self._store_lock:
            self._workflows[workflow_state.workflow_id] = workflow_state
    
    def get(self, workflow_id: str) -> Optional[WorkflowState]:
        """
        Retrieve workflow state by ID.
        
        Args:
            workflow_id: Workflow execution ID
        
        Returns:
            WorkflowState if found, None otherwise
        
        Thread-safe operation.
        """
        with self._store_lock:
            return self._workflows.get(workflow_id)
    
    def list_by_registration_id(self, registration_id: str) -> List[WorkflowState]:
        """
        List all workflows for a registration ID.
        
        Args:
            registration_id: Business registration ID (e.g., "REG-2025-001234")
        
        Returns:
            List of WorkflowState objects (may be empty)
        
        Thread-safe operation.
        """
        with self._store_lock:
            return [
                workflow
                for workflow in self._workflows.values()
                if workflow.registration_id == registration_id
            ]
    
    def list_by_type(self, workflow_type: str) -> List[WorkflowState]:
        """
        List all workflows of specific type.
        
        Args:
            workflow_type: WorkflowType enum value
        
        Returns:
            List of WorkflowState objects (may be empty)
        
        Thread-safe operation.
        """
        with self._store_lock:
            return [
                workflow
                for workflow in self._workflows.values()
                if workflow.workflow_type.value == workflow_type
            ]
    
    def delete(self, workflow_id: str) -> bool:
        """
        Delete workflow state (testing only).
        
        Args:
            workflow_id: Workflow execution ID
        
        Returns:
            True if deleted, False if not found
        
        Thread-safe operation.
        """
        with self._store_lock:
            if workflow_id in self._workflows:
                del self._workflows[workflow_id]
                return True
            return False
    
    def clear(self) -> None:
        """
        Clear all workflow states (testing only).
        
        WARNING: Deletes all stored workflows!
        
        Thread-safe operation.
        """
        with self._store_lock:
            self._workflows.clear()
    
    def count(self) -> int:
        """
        Count total workflows in storage.
        
        Returns:
            Number of stored workflows
        
        Thread-safe operation.
        """
        with self._store_lock:
            return len(self._workflows)


# Global singleton instance
workflow_store = WorkflowStore()

