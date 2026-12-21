import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import albumin_oscillations as A  # noqa: E402

FS = 10.0


def test_matched_share_counts_within_window_both_sides():
    dips = np.array([10.0, 50.0, 100.0])
    peaks = np.array([14.0, 44.0, 300.0])
    assert A.matched_share(dips, peaks, 5) == 1 / 3  # 10 vs 14 matches; 50 vs 44 is 6 s off
    assert A.matched_share(dips, peaks, 6) == 2 / 3
    assert np.isnan(A.matched_share(np.array([]), peaks))
    assert A.matched_share(dips, np.array([])) == 0.0


def test_chance_share_is_low_for_sparse_unrelated_events():
    rng = np.random.default_rng(1)
    dips = np.arange(30, 3600, 60.0)  # once a minute for an hour
    peaks = dips + 1.0  # locked to the dips
    assert A.matched_share(dips, peaks) == 1.0
    assert A.chance_share(dips, peaks, 3600, rng) < 0.3  # shifting breaks the lock


def test_lowpass_keeps_slow_wave_removes_fast_and_keeps_nan():
    t = np.arange(0, 600, 1 / FS)
    slow, fast = np.sin(2 * np.pi * 0.02 * t), 0.5 * np.sin(2 * np.pi * 0.25 * t)
    x = slow + fast
    x[3000:3010] = np.nan
    y = A.lowpass(x, FS)
    assert np.isnan(y[3000:3010]).all()
    core = np.r_[300:2700, 3300:5700]  # away from the stretch ends
    assert np.max(np.abs(y[core] - slow[core])) < 0.05


def test_band_rms_of_a_sine_is_amplitude_over_root_two():
    t = np.arange(0, 3600, 1 / FS)
    x = 2 * np.sin(2 * np.pi * 0.02 * t)
    scores = np.ones(3600, int)  # all NREM
    f, p, _, _, _ = A.nrem_spectra(x, x, FS, scores)
    assert abs(A.band_rms(f, p, 0.0, 0.1) - 2 / np.sqrt(2)) < 0.05
