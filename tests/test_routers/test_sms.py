"""Tests for SMS router."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.conftest import db_session, twilio_sms_payload


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_sms_webhook_no_address(client, twilio_sms_payload):
    """Test SMS webhook when no address is provided."""
    # Modify payload to have no address
    twilio_sms_payload["Body"] = "I need a bathroom"

    response = client.post("/webhooks/sms", data=twilio_sms_payload)
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["status"] == "success"


def test_sms_webhook_with_address(client, twilio_sms_payload):
    """Test SMS webhook with address."""
    response = client.post("/webhooks/sms", data=twilio_sms_payload)
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


def test_sms_webhook_invalid_format(client):
    """Test SMS webhook with invalid format."""
    response = client.post("/webhooks/sms", json={})
    # Should handle gracefully
    assert response.status_code in [200, 422]  # 422 for validation error
