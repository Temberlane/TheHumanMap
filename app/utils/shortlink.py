"""Shortlink generation for map URLs."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.place import Place


def generate_google_maps_url(place: "Place") -> str:
    """Generate a Google Maps URL for a place.

    Args:
        place: Place object

    Returns:
        Google Maps URL
    """
    # Format: https://www.google.com/maps/search/?api=1&query=lat,lng
    return (
        f"https://www.google.com/maps/search/?api=1"
        f"&query={place.latitude},{place.longitude}"
    )


def generate_osm_url(place: "Place") -> str:
    """Generate an OpenStreetMap URL for a place.

    Args:
        place: Place object

    Returns:
        OpenStreetMap URL
    """
    # Format: https://www.openstreetmap.org/?mlat=lat&mlon=lng&zoom=15
    return (
        f"https://www.openstreetmap.org/"
        f"?mlat={place.latitude}&mlon={place.longitude}&zoom=15"
    )


def generate_map_url(place: "Place", provider: str = "google") -> str:
    """Generate a map URL for a place.

    Args:
        place: Place object
        provider: Map provider ("google" or "osm")

    Returns:
        Map URL
    """
    if provider == "osm":
        return generate_osm_url(place)
    return generate_google_maps_url(place)


# TODO: Future integration with Bitly or similar service
def generate_short_link(url: str) -> str:
    """Generate a short link for a URL (placeholder for future Bitly integration).

    Args:
        url: Long URL to shorten

    Returns:
        Short URL (currently returns original URL)
    """
    # TODO: Implement Bitly integration
    return url
