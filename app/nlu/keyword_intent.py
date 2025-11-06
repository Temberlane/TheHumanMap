"""Rule-based keyword intent parser for SMS messages."""

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Literal

NeedType = "Literal['BATHROOM', 'SHOWER', 'SHELTER', 'DROP_IN', 'FOOD', None]"
FilterType = "Literal['WOMEN', 'YOUTH', 'ACCESSIBLE', 'NO_ID', 'PETS', None]"
TimeType = "Literal['TONIGHT', 'NOW', 'TOMORROW', None]"


class IntentResult:
    """Parsed intent result."""

    def __init__(
        self,
        need: str | None = None,
        address: str | None = None,
        filters: dict[str, bool] | None = None,
        time: str | None = None,
    ):
        self.need = need
        self.address = address
        self.filters = filters or {}
        self.time = time

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "need": self.need,
            "address": self.address,
            "filters": self.filters,
            "time": self.time,
        }


def parse_intent(message: str) -> IntentResult:
    """Parse intent from SMS message using keyword matching.

    Args:
        message: SMS message text

    Returns:
        IntentResult with extracted information
    """
    message_lower = message.lower()
    result = IntentResult()

    # Extract need (BATHROOM, SHOWER, SHELTER, etc.)
    need_keywords = {
        "bathroom": "BATHROOM",
        "washroom": "BATHROOM",
        "toilet": "BATHROOM",
        "restroom": "BATHROOM",
        "shower": "SHOWER",
        "shelter": "SHELTER",
        "refuge": "SHELTER",
        "drop-in": "DROP_IN",
        "drop in": "DROP_IN",
        "dropin": "DROP_IN",
        "food": "FOOD",
        "meal": "FOOD",
    }

    for keyword, need_type in need_keywords.items():
        if keyword in message_lower:
            result.need = need_type
            break

    # Extract filters
    filters = {}

    # Women-only
    if any(word in message_lower for word in ["women", "woman", "female", "ladies"]):
        filters["women_only"] = True

    # Youth
    if any(word in message_lower for word in ["youth", "teen", "teenager", "young"]):
        filters["youth"] = True

    # Accessible
    if any(
        word in message_lower
        for word in ["accessible", "wheelchair", "ada", "handicap"]
    ):
        filters["accessible"] = True

    # No ID required
    if any(
        word in message_lower
        for word in ["no id", "no identification", "no id required", "without id"]
    ):
        filters["no_id"] = True

    # Pets allowed
    if any(word in message_lower for word in ["pet", "dog", "cat", "animal"]):
        filters["pets"] = True

    result.filters = filters

    # Extract time
    if "tonight" in message_lower or "this evening" in message_lower:
        result.time = "TONIGHT"
    elif "now" in message_lower or "immediately" in message_lower or "asap" in message_lower:
        result.time = "NOW"
    elif "tomorrow" in message_lower:
        result.time = "TOMORROW"

    # Extract address
    # Common patterns:
    # - "I'm at 123 Main St"
    # - "at 123 Main St"
    # - "123 Main St"
    # - "near 123 Main St"
    address_patterns = [
        r"(?:i'?m\s+)?at\s+([^,\.]+?)(?:[,\.]|$)",
        r"near\s+([^,\.]+?)(?:[,\.]|$)",
        r"(\d+\s+[\w\s]+(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|way|circle|cir|lane|ln|place|pl)[^,\.]*?)(?:[,\.]|$)",
    ]

    for pattern in address_patterns:
        match = re.search(pattern, message_lower, re.IGNORECASE)
        if match:
            result.address = match.group(1).strip()
            break

    # If no address found with patterns, try to extract any address-like string
    if not result.address:
        # Look for patterns like "number + street name"
        address_match = re.search(
            r"(\d+\s+[\w\s]+(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|way|circle|cir|lane|ln|place|pl|ottawa|ontario)[^,\.]*?)",
            message,
            re.IGNORECASE,
        )
        if address_match:
            result.address = address_match.group(1).strip()

    return result
