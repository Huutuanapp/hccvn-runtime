# ============================================
# File: hccvn-runtime/services/business-licensing-service/tests/test_review_flow.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pytest, datetime, uuid, fastapi.testclient, sqlalchemy, sqlalchemy.pool, sqlalchemy.orm, app.main, app.core.config, app.core.db.database, app.models.review_task_db
# Imports (VI): pytest, datetime, uuid, fastapi.testclient, sqlalchemy, sqlalchemy.pool, sqlalchemy.orm, app.main, app.core.config, app.core.db.database, app.models.review_task_db
# Functions (EN): override_get_db, reset_settings, review_payload, test_hitl_disabled_returns_503, test_create_and_queue_review_task, test_decision_requires_reason, test_decision_success_with_reason
# Functions (VI): override_get_db, reset_settings, review_payload, test_hitl_disabled_returns_503, test_create_and_queue_review_task, test_decision_requires_reason, test_decision_success_with_reason
# Classes (EN): none
# Classes (VI): none
# Variables (EN): engine, TestingSessionLocal, client
# Variables (VI): engine, TestingSessionLocal, client
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.config import get_settings
from app.core.db.database import Base, get_db
from app.models.review_task_db import ReviewTask


# ---------------------------------------------------------------------------
# Test setup: in-memory SQLite for review workflow tests
# ---------------------------------------------------------------------------
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_settings():
    """Reset HITL toggle before each test."""
    settings = get_settings()
    original = settings.HITL_ENABLED
    settings.HITL_ENABLED = True
    yield
    settings.HITL_ENABLED = original


@pytest.fixture
def review_payload():
    return {
        "procedure_id": str(uuid4()),
        "procedure_code": "CAPITAL_CHANGE",
    }


def test_hitl_disabled_returns_503(review_payload):
    settings = get_settings()
    settings.HITL_ENABLED = False

    response = client.post(
        "/api/v1/reviews/tasks",
        json=review_payload,
        headers={"X-Role": "REVIEWER"},
    )
    assert response.status_code == 503
    body = response.json()
    assert body["detail"]["code"] == "HITL_DISABLED"


def test_create_and_queue_review_task(review_payload):
    response = client.post(
        "/api/v1/reviews/tasks",
        json=review_payload,
        headers={"X-Role": "REVIEWER"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "PENDING"

    queue_resp = client.get(
        "/api/v1/reviews/queue",
        headers={"X-Role": "OFFICER"},
    )
    assert queue_resp.status_code == 200
    queue_data = queue_resp.json()
    assert queue_data["count"] == 1
    assert queue_data["tasks"][0]["id"] == data["id"]

    sla_due = datetime.fromisoformat(data["sla_due_at"].replace('Z', '+00:00'))
    assert sla_due > datetime.now(timezone.utc) - timedelta(seconds=5)


def test_decision_requires_reason(review_payload):
    create_resp = client.post(
        "/api/v1/reviews/tasks",
        json=review_payload,
        headers={"X-Role": "REVIEWER"},
    )
    task_id = create_resp.json()["id"]

    decision_resp = client.post(
        f"/api/v1/reviews/tasks/{task_id}/decision",
        json={"decision": "APPROVED", "reason": ""},
        headers={"X-Role": "REVIEWER"},
    )
    assert decision_resp.status_code == 400


def test_decision_success_with_reason(review_payload):
    create_resp = client.post(
        "/api/v1/reviews/tasks",
        json=review_payload,
        headers={"X-Role": "REVIEWER"},
    )
    task_id = create_resp.json()["id"]

    decision_resp = client.post(
        f"/api/v1/reviews/tasks/{task_id}/decision",
        json={"decision": "APPROVED", "reason": "Manual approval"},
        headers={"X-Role": "REVIEWER"},
    )
    assert decision_resp.status_code == 200
    data = decision_resp.json()
    assert data["status"] == "COMPLETED"
    assert data["decision_action"] == "APPROVED"
    assert data["decision_reason"] == "Manual approval"
    assert data["decided_by_role"] == "REVIEWER"
