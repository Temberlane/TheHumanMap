"""Tests for hours service."""

import pytest
from datetime import datetime, time
from unittest.mock import patch

from app.services.hours import is_open_now, next_opening
from app.utils.timezones import get_ottawa_now
from tests.conftest import db_session, sample_place_with_hours


def test_is_open_now_closed(db_session, sample_place_with_hours):
    """Test is_open_now when place is closed."""
    # Mock current time to be outside business hours
    with patch("app.services.hours.get_ottawa_now") as mock_now:
        mock_now.return_value = datetime(2024, 1, 1, 8, 0)  # 8 AM (before 9 AM opening)
        result = is_open_now(db_session, sample_place_with_hours)
        assert result is False


def test_is_open_now_open(db_session, sample_place_with_hours):
    """Test is_open_now when place is open."""
    # Mock current time to be within business hours
    with patch("app.services.hours.get_ottawa_now") as mock_now:
        mock_now.return_value = datetime(2024, 1, 1, 12, 0)  # 12 PM (between 9 AM and 5 PM)
        result = is_open_now(db_session, sample_place_with_hours)
        assert result is True


def test_next_opening(db_session, sample_place_with_hours):
    """Test next_opening calculation."""
    with patch("app.services.hours.get_ottawa_now") as mock_now:
        mock_now.return_value = datetime(2024, 1, 1, 8, 0)  # 8 AM Monday
        result = next_opening(db_session, sample_place_with_hours)
        assert result is not None
        assert isinstance(result, datetime)
