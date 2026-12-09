import sys
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ne_oscillations as N  # noqa: E402
import sessions as S  # noqa: E402

FS = 10.0


def test_bouts_half_open_seconds():
    scores = np.array([0, 1, 1, 0, 1, 2, 1, 1, 1])
    assert S.bouts(scores, 1).tolist() == [[1, 3], [4, 5], [6, 9]]
    assert S.bouts(scores, 2).tolist() == [[5, 6]]


def test_prominence_is_applied_before_distance_as_in_matlab():
    # P (t=4, h=2, prominent), Q (t=12, h=2.05, not prominent: sits on the flank of R), R (t=26, h=4).
    t = np.arange(0, 40, 1 / FS)
    x = np.interp(t, [0, 4, 8, 12, 14, 26, 40], [0, 2, 0, 2.05, 2.0, 4, 0])
    pk, _ = N.matlab_findpeaks(x, FS, min_dist_s=10, min_prom=1.5)
    assert sorted(np.round(pk / FS).tolist()) == [4, 26]
    # scipy's own order (distance first) lets Q knock out P, then drops Q for low prominence
    sp, _ = find_peaks(x, distance=10 * FS, prominence=1.5)
    assert np.round(sp / FS).tolist() == [26]


def test_distance_keeps_tallest_and_is_inclusive():
    t = np.arange(0, 60, 1 / FS)
    x = np.interp(t, [0, 10, 15, 20, 40, 60], [0, 3, 0, 4, 0, 0])
    pk, _ = N.matlab_findpeaks(x, FS, min_dist_s=10, min_prom=1.5)
    assert np.round(pk / FS).tolist() == [20]  # 10 s apart exactly: the lower one goes


def _synthetic(amplitude=2.0, period=40.0, nrem=63, wake=11, n_cycles=60):
    """Sine NE through the whole recording; NREM bouts interrupted by short wake bouts."""
    scores = np.tile(np.r_[np.ones(nrem, int), np.zeros(wake, int)], n_cycles)
    t = np.arange(len(scores) * FS) / FS
    ne = amplitude * np.sin(2 * np.pi * t / period)
    return ne, FS, scores


def test_continuous_rate_matches_true_frequency_and_joining_adds_peaks():
    ne, fs, scores = _synthetic()
    r = N.recording_measures(ne, fs, scores)
    assert abs(r["rate_cont"] - 1 / 40) < 0.003
    assert r["rate_tina"] > r["rate_cont"] * 1.15  # joins create extra peaks
    assert r["join_share"] > 0.2
    assert abs(r["amp_spread"] - 2 * 2.0 * np.sin(0.4 * np.pi)) < 0.3  # P90-P10 of a sine


def test_fixed_threshold_rate_depends_on_amplitude():
    ne, fs, scores = _synthetic()
    big = N.recording_measures(ne, fs, scores)
    small = N.recording_measures(ne * 0.3, fs, scores)  # 0.6 % swings: below the 1.5 % prominence
    assert big["rate_cont"] > 0.02 and small["rate_cont"] == 0
    assert big["rate_prom_0.5"] > 0.02 and small["rate_prom_0.5"] > 0.02


def test_nan_tail_is_ignored():
    ne, fs, scores = _synthetic()
    cut = ne.copy()
    cut[len(cut) // 2 :] = np.nan
    r = N.recording_measures(cut, fs, scores)
    assert abs(r["rate_cont"] - 1 / 40) < 0.004
    assert r["nrem_s"] < S.nrem_ma_mask(scores).sum() * 0.55


def test_ma_is_short_wake_between_nrem():
    s = np.r_[[1] * 5, [0] * 14, [1] * 5, [0] * 15, [1] * 5, [0] * 3, [2] * 5, [0] * 2]
    ma = S.ma_mask(s)
    assert ma[5:19].all()  # 14 s between NREM: MA
    assert not ma[24:39].any()  # 15 s: wake
    assert not ma[44:47].any()  # followed by REM
    assert not ma[-2:].any()  # at the end
    assert (S.nrem_ma_mask(s) == ((s == 1) | ma)).all()
