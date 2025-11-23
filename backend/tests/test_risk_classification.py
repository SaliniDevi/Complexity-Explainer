"""
Unit tests for risk classification function.
"""

import pytest
from app.complexity_analyzer import classify_risk


def test_classify_risk_low_boundary():
    """Test risk classification at low boundary values."""
    assert classify_risk(0) == "Low"
    assert classify_risk(33) == "Low"


def test_classify_risk_medium_boundary():
    """Test risk classification at medium boundary values."""
    assert classify_risk(34) == "Medium"
    assert classify_risk(66) == "Medium"


def test_classify_risk_high_boundary():
    """Test risk classification at high boundary values."""
    assert classify_risk(67) == "High"
    assert classify_risk(100) == "High"


def test_classify_risk_mid_ranges():
    """Test risk classification in middle of each range."""
    assert classify_risk(15) == "Low"
    assert classify_risk(50) == "Medium"
    assert classify_risk(85) == "High"


def test_classify_risk_invalid_score_negative():
    """Test that negative scores raise ValueError."""
    with pytest.raises(ValueError, match="Score must be between 0 and 100"):
        classify_risk(-1)


def test_classify_risk_invalid_score_too_high():
    """Test that scores over 100 raise ValueError."""
    with pytest.raises(ValueError, match="Score must be between 0 and 100"):
        classify_risk(101)


def test_classify_risk_deterministic():
    """Test that risk classification is deterministic."""
    # Same score should always produce same result
    for score in [0, 33, 34, 66, 67, 100]:
        result1 = classify_risk(score)
        result2 = classify_risk(score)
        assert result1 == result2
