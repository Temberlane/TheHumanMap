"""Internationalization strings for EN/FR."""

from typing import Literal

# Language type
Language = Literal["en", "fr"]

# Current language (default: English)
_current_language: Language = "en"

# String dictionaries
_strings: dict[Language, dict[str, str]] = {
    "en": {
        # SMS responses
        "sms_greeting": "Hi! I can help you find shelters, washrooms, showers, and drop-ins near you.",
        "sms_ask_location": "What's your location? (e.g., 'I'm at 180 Laurier Avenue East')",
        "sms_no_results": "Sorry, I couldn't find any places nearby. Try expanding your search or call 3-1-1 for overnight placement.",
        "sms_results_header": "Here are the nearest places:",
        "sms_shelter_note": "For overnight placement, call 3-1-1.",
        "sms_error": "Sorry, I encountered an error. Please try again or call 3-1-1.",
        # Voice responses
        "voice_greeting": "Hello. This is The Human Map. I can help you find shelters, washrooms, showers, and drop-in centers near you.",
        "voice_ask_location": "What's your current location? Please say the address or street name.",
        "voice_collecting": "Got it. Let me search for places near you.",
        "voice_no_results": "I couldn't find any places nearby. For overnight placement, please call 3-1-1.",
        "voice_results": "I found {count} place near you. I'll send you a text message with the details.",
        "voice_sms_offer": "Would you like me to send you a text message with directions and hours?",
        "voice_error": "I'm sorry, I encountered an error. Please try again or call 3-1-1 for assistance.",
        "voice_goodbye": "Thank you for calling. Take care.",
        # Common
        "open": "OPEN",
        "closed": "CLOSED",
        "distance_km": "{distance}km",
    },
    "fr": {
        # SMS responses
        "sms_greeting": "Bonjour! Je peux vous aider à trouver des refuges, des toilettes, des douches et des centres d'accueil près de chez vous.",
        "sms_ask_location": "Quelle est votre localisation? (par exemple, 'Je suis au 180, avenue Laurier Est')",
        "sms_no_results": "Désolé, je n'ai trouvé aucun endroit à proximité. Essayez d'élargir votre recherche ou appelez le 3-1-1 pour un placement de nuit.",
        "sms_results_header": "Voici les endroits les plus proches:",
        "sms_shelter_note": "Pour un placement de nuit, appelez le 3-1-1.",
        "sms_error": "Désolé, j'ai rencontré une erreur. Veuillez réessayer ou appelez le 3-1-1.",
        # Voice responses
        "voice_greeting": "Bonjour. C'est The Human Map. Je peux vous aider à trouver des refuges, des toilettes, des douches et des centres d'accueil près de chez vous.",
        "voice_ask_location": "Quelle est votre localisation actuelle? Veuillez dire l'adresse ou le nom de la rue.",
        "voice_collecting": "Compris. Laissez-moi chercher des endroits près de chez vous.",
        "voice_no_results": "Je n'ai trouvé aucun endroit à proximité. Pour un placement de nuit, veuillez appeler le 3-1-1.",
        "voice_results": "J'ai trouvé {count} endroit près de chez vous. Je vais vous envoyer un message texte avec les détails.",
        "voice_sms_offer": "Voulez-vous que je vous envoie un message texte avec les directions et les heures?",
        "voice_error": "Je suis désolé, j'ai rencontré une erreur. Veuillez réessayer ou appelez le 3-1-1 pour obtenir de l'aide.",
        "voice_goodbye": "Merci d'avoir appelé. Prenez soin de vous.",
        # Common
        "open": "OUVERT",
        "closed": "FERMÉ",
        "distance_km": "{distance}km",
    },
}


def set_language(language: Language) -> None:
    """Set the current language.

    Args:
        language: Language code ("en" or "fr")
    """
    global _current_language
    if language in _strings:
        _current_language = language


def get_string(key: str, language: Language | None = None, **kwargs) -> str:
    """Get a localized string.

    Args:
        key: String key
        language: Optional language override
        **kwargs: Format arguments

    Returns:
        Localized string
    """
    lang = language or _current_language
    string = _strings.get(lang, _strings["en"]).get(key, key)

    # Format with kwargs if provided
    if kwargs:
        try:
            return string.format(**kwargs)
        except KeyError:
            return string

    return string
