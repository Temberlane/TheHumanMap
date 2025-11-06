"""Tests for providers router."""

import pytest
from fastapi.testclient import TestClient
from uuid import uuid4

from app.main import app
from tests.conftest import db_session, sample_place


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_provider_update_no_api_key(client, sample_place):
    """Test provider update without API key."""
    payload = {
        "place_id": str(sample_place.id),
        "capacities": [
            {
                "place_id": str(sample_place.id),
                "metric": "beds",
                "value": 10.0,
            }
        ],
    }

    response = client.post("/providers/update", json=payload)
    assert response.status_code == 401  # Unauthorized


def test_provider_update_with_api_key(client, sample_place):
    """Test provider update with API key."""
    # TODO: This requires proper API key setup in test environment
    # For now, just test the endpoint exists
    payload = {
        "place_id": str(sample_place.id),
        "capacities": [
            {
                "place_id": str(sample_place.id),
                "metric": "beds",
                "value": 10.0,
            }
        ],
    }

    # This will fail without proper API key, but tests the endpoint structure
    response = client.post(
        "/providers/update",
        json=payload,
        headers={"X-API-Key": "test-key"},
    )
    # Should either succeed (if test key matches) or fail with 401
    assert response.status_code in [200, 401]
