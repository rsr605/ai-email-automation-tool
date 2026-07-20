"""Unit tests for analytics helper math."""
from __future__ import annotations

from app.services.analytics_service import _percentile


def test_percentile_empty():
    assert _percentile([], 50) is None
    assert _percentile([], 90) is None


def test_percentile_single():
    assert _percentile([5.0], 50) == 5.0
    assert _percentile([5.0], 90) == 5.0


def test_percentile_median_even():
    # median of [1,2,3,4] is 2.5
    assert _percentile([1, 2, 3, 4], 50) == 2.5


def test_percentile_median_odd():
    assert _percentile([1, 2, 3], 50) == 2.0


def test_percentile_p90():
    values = [float(i) for i in range(1, 11)]  # 1..10
    p90 = _percentile(values, 90)
    # p90 should be near the top of the range
    assert p90 is not None
    assert 9.0 <= p90 <= 10.0


def test_percentile_unsorted_input():
    assert _percentile([4, 1, 3, 2], 50) == 2.5


def test_percentile_p0_p100():
    assert _percentile([1, 2, 3], 0) == 1.0
    assert _percentile([1, 2, 3], 100) == 3.0
