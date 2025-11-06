"""Geocoding service using Nominatim with Redis caching."""

import json
from typing import NamedTuple

import redis
from geopy.geocoders import Nominatim
from geopy.location import Location

from app.config import settings

# Initialize Redis client
redis_client = redis.from_url(settings.redis_url, decode_responses=True)

# Initialize Nominatim geocoder
geocoder = Nominatim(user_agent=settings.nominatim_user_agent)


class GeocodeResult(NamedTuple):
    """Geocoding result."""

    latitude: float
    longitude: float
    address: str
    confidence: float = 1.0


def geocode_address(address: str, cache_ttl: int = 86400) -> GeocodeResult | None:
    """Geocode an address using Nominatim with Redis caching.

    Args:
        address: Address string to geocode
        cache_ttl: Cache TTL in seconds (default: 24 hours)

    Returns:
        GeocodeResult with coordinates and formatted address, or None if not found
    """
    # Check cache first
    cache_key = f"geocode:{address.lower().strip()}"
    cached = redis_client.get(cache_key)

    if cached:
        data = json.loads(cached)
        return GeocodeResult(
            latitude=data["latitude"],
            longitude=data["longitude"],
            address=data["address"],
            confidence=data.get("confidence", 1.0),
        )

    # Geocode using Nominatim
    try:
        location: Location = geocoder.geocode(address, timeout=10)
        if not location:
            return None

        result = GeocodeResult(
            latitude=location.latitude,
            longitude=location.longitude,
            address=location.address or address,
            confidence=1.0,
        )

        # Cache the result
        cache_data = {
            "latitude": result.latitude,
            "longitude": result.longitude,
            "address": result.address,
            "confidence": result.confidence,
        }
        redis_client.setex(
            cache_key,
            cache_ttl,
            json.dumps(cache_data),
        )

        return result

    except Exception:
        # TODO: Add proper logging
        return None


def reverse_geocode(
    latitude: float,
    longitude: float,
    cache_ttl: int = 86400,
) -> str | None:
    """Reverse geocode coordinates to an address.

    Args:
        latitude: Latitude
        longitude: Longitude
        cache_ttl: Cache TTL in seconds (default: 24 hours)

    Returns:
        Formatted address string, or None if not found
    """
    # Check cache first
    cache_key = f"reverse_geocode:{latitude:.6f},{longitude:.6f}"
    cached = redis_client.get(cache_key)

    if cached:
        return cached

    # Reverse geocode using Nominatim
    try:
        location: Location = geocoder.reverse(
            (latitude, longitude),
            timeout=10,
        )
        if not location:
            return None

        address = location.address or f"{latitude}, {longitude}"

        # Cache the result
        redis_client.setex(cache_key, cache_ttl, address)

        return address

    except Exception:
        # TODO: Add proper logging
        return None
