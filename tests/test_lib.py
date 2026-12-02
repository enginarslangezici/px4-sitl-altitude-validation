import numpy as np
import pytest

from analysis.lib import hover_window, mean_in, reference_before, seconds_since, takeoff_time


def test_seconds_since_is_signed_for_unsigned_timestamps():
    ts = np.array([1_000_000, 1_500_000, 2_000_000], dtype=np.uint64)
    assert seconds_since(ts, 2_000_000) == pytest.approx([-1.0, -0.5, 0.0])


def test_naive_unsigned_subtraction_would_wrap():
    # Documents the bug fixed by seconds_since(): uint64 subtraction wraps to a huge number.
    ts = np.array([1_000_000], dtype=np.uint64)
    naive = (ts - np.uint64(2_000_000)) / 1e6
    assert naive[0] > 1e10


def test_takeoff_time_is_first_sample_above_threshold():
    t = np.arange(0.0, 10.0, 1.0)
    alt = np.array([0, 0, 0, 0.1, 0.5, 1, 1, 1, 1, 1], dtype=float)
    assert takeoff_time(t, alt) == 4.0


def test_takeoff_time_raises_without_takeoff():
    with pytest.raises(ValueError):
        takeoff_time(np.arange(3.0), np.zeros(3))


def test_hover_window_trims_plateau_and_ignores_nan():
    t = np.arange(0.0, 50.0, 1.0)
    sp = np.full(50, np.nan)
    sp[5:10] = np.linspace(0.0, 2.4, 5)   # climb
    sp[10:40] = 2.5                        # plateau, t = 10 .. 39
    sp[40:45] = np.linspace(2.4, 0.0, 5)  # descent
    lo, hi, peak = hover_window(t, sp)
    assert peak == 2.5
    assert (lo, hi) == (15.0, 34.0)


def test_mean_in_uses_inclusive_bounds():
    t = np.arange(0.0, 5.0, 1.0)
    a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert mean_in(t, a, 1.0, 3.0) == 3.0


def test_reference_before_averages_the_seconds_before_first_setpoint():
    t = np.arange(0.0, 10.0, 1.0)
    alt = np.array([9, 9, 9, 0.1, 0.2, 0.3, 0.4, 9, 9, 9], dtype=float)
    assert reference_before(t, alt, 6.0) == pytest.approx(np.mean([0.1, 0.2, 0.3, 0.4]))
