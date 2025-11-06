"""Ranking and scoring service for places."""

from typing import TYPE_CHECKING

from app.services.distance import calculate_distance_km

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.models.place import Place


def calculate_score(
    session: "Session",
    place: "Place",
    latitude: float,
    longitude: float,
    filters: dict[str, bool] | None = None,
) -> float:
    """Calculate a score for a place based on distance and filters.

    Score formula: 1/distance + bonuses - penalties

    Args:
        session: Database session
        place: Place to score
        latitude: Target latitude
        longitude: Target longitude
        filters: Optional filters (e.g., {"women_only": True, "accessible": True})

    Returns:
        Score (higher is better)
    """
    # Calculate distance
    distance_km = calculate_distance_km(session, place, latitude, longitude)

    # Base score: inverse distance (closer = higher score)
    # Add small epsilon to avoid division by zero
    base_score = 1.0 / (distance_km + 0.001)

    # Bonuses
    bonuses = 0.0

    # Verified places get a bonus
    if place.verified_at:
        bonuses += 0.5

    # Filter-based bonuses
    if filters:
        eligibility_tags = set(place.eligibility_tags or [])

        # Women-only filter
        if filters.get("women_only") and "women" in eligibility_tags:
            bonuses += 0.3

        # Youth filter
        if filters.get("youth") and "youth" in eligibility_tags:
            bonuses += 0.3

        # Accessible filter
        if filters.get("accessible") and "accessible" in eligibility_tags:
            bonuses += 0.3

        # No ID required
        if filters.get("no_id") and "no_id" in eligibility_tags:
            bonuses += 0.2

        # Pets allowed
        if filters.get("pets") and "pets" in eligibility_tags:
            bonuses += 0.2

    # Penalties
    penalties = 0.0

    # Unverified places get a small penalty
    if not place.verified_at:
        penalties += 0.1

    return base_score + bonuses - penalties


def rank_places(
    session: "Session",
    places: list["Place"],
    latitude: float,
    longitude: float,
    filters: dict[str, bool] | None = None,
) -> list[tuple["Place", float]]:
    """Rank places by score.

    Args:
        session: Database session
        places: List of places to rank
        latitude: Target latitude
        longitude: Target longitude
        filters: Optional filters

    Returns:
        List of (Place, score) tuples sorted by score (highest first)
    """
    scored = [
        (place, calculate_score(session, place, latitude, longitude, filters))
        for place in places
    ]

    # Sort by score (descending)
    scored.sort(key=lambda x: x[1], reverse=True)

    return scored
