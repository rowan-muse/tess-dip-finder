"""Dip-finder core: rolling median + MAD robust z-score, with an absolute depth floor.

A point is flagged when it sits more than 5 robust sigma below a rolling median
(101 cadences) AND more than `floor` (default 1%) below that median. Runs of
>= 3 consecutive flagged points are reported. floor=0 reproduces the original
(no-floor) method used in the synthetic and Kepler control tests.
"""
import numpy as np
import pandas as pd

WINDOW = 101
Z_CUT = -5.0


def flag_dips(f, floor=0.01, window=WINDOW, z_cut=Z_CUT):
    f = np.asarray(f, dtype=float)
    med = pd.Series(f).rolling(window, center=True, min_periods=window // 2 + 1).median().values
    resid = f - med
    sigma = 1.4826 * np.nanmedian(np.abs(resid - np.nanmedian(resid)))
    z = resid / sigma
    depth = (med - f) / med
    dip = z < z_cut
    if floor > 0:
        dip &= depth > floor
    return dip, z, sigma


def runs(dip, min_len=3):
    idx = np.where(dip)[0]
    if len(idx) == 0:
        return []
    return [r for r in np.split(idx, np.where(np.diff(idx) != 1)[0] + 1) if len(r) >= min_len]
