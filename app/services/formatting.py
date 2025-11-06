"""Text formatting utilities for SMS and voice responses."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.place import Place


def format_sms_safe(text: str, max_length: int = 160) -> str:
    """Format text to be SMS-safe (remove special characters, limit length).

    Args:
        text: Text to format
        max_length: Maximum length (default: 160)

    Returns:
        SMS-safe formatted text
    """
    # Remove or replace problematic characters
    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")
    # Collapse multiple spaces
    while "  " in text:
        text = text.replace("  ", " ")
    text = text.strip()

    # Truncate if too long
    if len(text) > max_length:
        text = text[: max_length - 3] + "..."

    return text


def format_voice_safe(text: str) -> str:
    """Format text to be voice-safe (short sentences, clear pronunciation).

    Args:
        text: Text to format

    Returns:
        Voice-safe formatted text
    """
    # Replace abbreviations
    text = text.replace("St.", "Street")
    text = text.replace("Ave.", "Avenue")
    text = text.replace("Blvd.", "Boulevard")
    text = text.replace("Dr.", "Drive")
    text = text.replace("Rd.", "Road")

    # Remove special characters that might confuse TTS
    text = text.replace("&", "and")
    text = text.replace("@", "at")
    text = text.replace("#", "number")

    # Limit sentence length for better TTS
    sentences = text.split(". ")
    short_sentences = []
    for sentence in sentences:
        if len(sentence) > 50:
            # Split long sentences
            words = sentence.split()
            current = []
            for word in words:
                if len(" ".join(current + [word])) > 50:
                    short_sentences.append(" ".join(current) + ".")
                    current = [word]
                else:
                    current.append(word)
            if current:
                short_sentences.append(" ".join(current))
        else:
            short_sentences.append(sentence)

    return ". ".join(short_sentences)


def format_place_sms(place: "Place", distance_km: float, is_open: bool) -> str:
    """Format a place for SMS response.

    Args:
        place: Place object
        distance_km: Distance in kilometers
        is_open: Whether the place is currently open

    Returns:
        SMS-formatted string
    """
    status = "OPEN" if is_open else "CLOSED"
    distance_str = f"{distance_km:.1f}km"

    # Build address
    address_parts = []
    if place.address:
        address_parts.append(place.address)
    if place.city:
        address_parts.append(place.city)

    address = ", ".join(address_parts) if address_parts else "Address not available"

    # Format: Name - Status - Distance - Address
    text = f"{place.name} - {status} - {distance_str} - {address}"

    return format_sms_safe(text, max_length=200)


def format_places_sms(
    places: list[tuple["Place", float]],
    distances: dict[str, float],
    open_status: dict[str, bool],
    max_results: int = 3,
    max_length: int = 700,
) -> str:
    """Format multiple places for SMS response.

    Args:
        places: List of (Place, score) tuples
        distances: Dict mapping place_id to distance_km
        open_status: Dict mapping place_id to is_open
        max_results: Maximum number of results (default: 3)
        max_length: Maximum total length (default: 700)

    Returns:
        SMS-formatted string with multiple places
    """
    results = []
    current_length = 0

    for place, _score in places[:max_results]:
        place_text = format_place_sms(
            place,
            distances.get(str(place.id), 0.0),
            open_status.get(str(place.id), False),
        )

        # Check if adding this would exceed max length
        if current_length + len(place_text) + 2 > max_length:  # +2 for "\n"
            break

        results.append(place_text)
        current_length += len(place_text) + 2

    return "\n".join(results)
