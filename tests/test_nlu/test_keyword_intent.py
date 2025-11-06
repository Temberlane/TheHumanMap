"""Tests for NLU keyword intent parser."""

import pytest

from app.nlu.keyword_intent import parse_intent


def test_parse_intent_bathroom():
    """Test parsing bathroom intent."""
    intent = parse_intent("I need a bathroom at 180 Laurier Avenue East")
    assert intent.need == "BATHROOM"
    assert "180" in intent.address.lower() or "laurier" in intent.address.lower()


def test_parse_intent_shelter():
    """Test parsing shelter intent."""
    intent = parse_intent("Where's the nearest shelter? I'm at 123 Main St")
    assert intent.need == "SHELTER"
    assert intent.address is not None


def test_parse_intent_filters():
    """Test parsing filters."""
    intent = parse_intent("I need a women's shelter near 123 Main St")
    assert intent.filters.get("women_only") is True

    intent = parse_intent("youth shelter accessible near 123 Main St")
    assert intent.filters.get("youth") is True
    assert intent.filters.get("accessible") is True


def test_parse_intent_time():
    """Test parsing time references."""
    intent = parse_intent("I need shelter tonight at 123 Main St")
    assert intent.time == "TONIGHT"

    intent = parse_intent("I need a washroom now at 123 Main St")
    assert intent.time == "NOW"


def test_parse_intent_no_address():
    """Test parsing when no address is provided."""
    intent = parse_intent("I need a bathroom")
    assert intent.need == "BATHROOM"
    assert intent.address is None
