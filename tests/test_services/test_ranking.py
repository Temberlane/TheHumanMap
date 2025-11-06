"""Tests for ranking service."""

import pytest

from app.services.ranking import calculate_score, rank_places
from tests.conftest import db_session, sample_place


def test_calculate_score(db_session, sample_place):
    """Test score calculation."""
    score = calculate_score(
        db_session,
        sample_place,
        latitude=45.4215,
        longitude=-75.6972,
    )

    assert score > 0
    assert isinstance(score, float)


def test_calculate_score_with_filters(db_session, sample_place):
    """Test score calculation with filters."""
    filters = {"no_id": True}
    score = calculate_score(
        db_session,
        sample_place,
        latitude=45.4215,
        longitude=-75.6972,
        filters=filters,
    )

    assert score > 0


def test_rank_places(db_session, sample_place):
    """Test place ranking."""
    places = [sample_place]
    ranked = rank_places(
        db_session,
        places,
        latitude=45.4215,
        longitude=-75.6972,
    )

    assert len(ranked) == 1
    assert ranked[0][0].id == sample_place.id
    assert ranked[0][1] > 0  # Score should be positive
