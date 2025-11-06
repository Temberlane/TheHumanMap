"""Tests for geocoding service."""

import pytest
from unittest.mock import patch, MagicMock

from app.services.geocode import geocode_address, GeocodeResult


@patch("app.services.geocode.redis_client")
@patch("app.services.geocode.geocoder")
def test_geocode_address_cached(mock_geocoder, mock_redis):
    """Test geocoding with cache hit."""
    # Mock cache hit
    mock_redis.get.return_value = '{"latitude": 45.4215, "longitude": -75.6972, "address": "Ottawa, ON", "confidence": 1.0}'

    result = geocode_address("Ottawa, ON")

    assert result is not None
    assert result.latitude == 45.4215
    assert result.longitude == -75.6972
    assert result.address == "Ottawa, ON"
    # Should not call geocoder if cached
    mock_geocoder.geocode.assert_not_called()


@patch("app.services.geocode.redis_client")
@patch("app.services.geocode.geocoder")
def test_geocode_address_not_cached(mock_geocoder, mock_redis):
    """Test geocoding with cache miss."""
    # Mock cache miss
    mock_redis.get.return_value = None

    # Mock geocoder response
    mock_location = MagicMock()
    mock_location.latitude = 45.4215
    mock_location.longitude = -75.6972
    mock_location.address = "Ottawa, ON"
    mock_geocoder.geocode.return_value = mock_location

    result = geocode_address("Ottawa, ON")

    assert result is not None
    assert result.latitude == 45.4215
    assert result.longitude == -75.6972
    # Should call geocoder and cache result
    mock_geocoder.geocode.assert_called_once()
    mock_redis.setex.assert_called_once()


@patch("app.services.geocode.redis_client")
@patch("app.services.geocode.geocoder")
def test_geocode_address_not_found(mock_geocoder, mock_redis):
    """Test geocoding when address not found."""
    mock_redis.get.return_value = None
    mock_geocoder.geocode.return_value = None

    result = geocode_address("Nonexistent Place XYZ123")

    assert result is None
