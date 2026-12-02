"""Pure helper functions used by the analysis scripts (numpy only, no ULog dependency)."""
import numpy as np


def seconds_since(timestamps, t0):
    """Seconds since t0 as a signed value.

    ULog timestamps are unsigned 64-bit integers. Subtracting a larger t0 from them
    directly wraps around to a huge number, so convert to signed integers first.
    """
    return (np.asarray(timestamps).astype("int64") - int(t0)) / 1e6


def takeoff_time(t, alt, threshold=0.3):
    """First time the altitude exceeds `threshold` metres."""
    idx = np.where(np.asarray(alt) > threshold)[0]
    if len(idx) == 0:
        raise ValueError("altitude never exceeds %.2f m" % threshold)
    return float(np.asarray(t)[idx[0]])


def hover_window(t_sp, sp_alt, tol=0.05, trim=5.0):
    """Hover window from a setpoint series: samples within `tol` of the peak, trimmed by `trim` s per side.

    NaN setpoints are ignored. Returns (start, end, peak).
    """
    t_sp = np.asarray(t_sp)
    sp_alt = np.asarray(sp_alt, dtype=float)
    ok = ~np.isnan(sp_alt)
    t, a = t_sp[ok], sp_alt[ok]
    peak = a.max()
    hv = t[a >= peak - tol]
    return float(hv.min() + trim), float(hv.max() - trim), float(peak)


def mean_in(t, a, lo, hi):
    """Mean of `a` where lo <= t <= hi (inclusive)."""
    t = np.asarray(t)
    a = np.asarray(a)
    return float(a[(t >= lo) & (t <= hi)].mean())


def reference_before(t_est, alt_est, t_first_sp, span=3.0):
    """Mean estimated altitude in the `span` seconds up to the first setpoint sample."""
    t_est = np.asarray(t_est)
    alt_est = np.asarray(alt_est)
    return float(alt_est[(t_est >= t_first_sp - span) & (t_est <= t_first_sp)].mean())
