import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_albumin as X  # noqa: E402
import sessions as S  # noqa: E402

FS = 1017.25


def test_bad_block_is_masked_whole_and_interpolated():
    x = np.full(int(60 * FS), 50.0)
    i = int(30 * FS)
    x[i : i + 256] = 0
    x[i + 100] = np.nan
    x[i + 300] = 3e37  # garbage just after the zeroed block
    x[i + 310] = 42.0  # a plausible-looking garbage value inside the stretch
    bad = X.bad_mask(x, FS)
    assert bad[i : i + 311].all() and bad[i - 256] and not bad[: i - 300].any()
    y = X.repair(x, bad)
    assert np.allclose(y, 50.0)


def test_start_transient_is_not_flagged():
    x = np.full(int(60 * FS), 50.0)
    x[:500] = 0.5
    assert not X.bad_mask(x, FS).any()


def test_downsampling_matches_matlab_and_pads_with_nan():
    x = np.arange(1050.0)
    y = X.to_ne_base(x, 12)
    assert y[:11].tolist() == list(range(0, 1050, 100)) and np.isnan(y[11])


def test_dff_poly_removes_quadratic_drift():
    t = np.arange(int(600 * FS)) / FS
    x = 40 + 0.01 * t - 1e-5 * t**2
    d = X.dff_poly(x, FS)
    assert np.abs(d[int(20 * FS) : -int(20 * FS)]).max() < 0.05


def test_fast_correlation_ignores_slow_baseline_and_start_transient():
    fs = 10.17
    t = np.arange(int(3000 * fs)) / fs
    osc = np.sin(2 * np.pi * t / 40)
    a = osc + 0.002 * t
    b = osc - 0.003 * t
    a[:5] = b[:5] = -100
    assert X.corr_fast(a, b, fs) > 0.99


def test_cut_sets_tail_to_nan():
    x = np.ones(100)
    S.CUT_AFTER_S[(99, 9)] = 5
    try:
        y = S.cut(x, 10.0, 99, 9)
    finally:
        del S.CUT_AFTER_S[(99, 9)]
    assert np.isfinite(y[:50]).all() and np.isnan(y[50:]).all() and np.isfinite(x).all()


def test_fast_removes_drift_and_keeps_nan():
    fs = 10.0
    t = np.arange(0, 3600, 1 / fs)
    x = 0.01 * t + np.sin(2 * np.pi * t / 40)  # slow ramp + 40 s oscillation
    x[5000:5100] = np.nan
    y = X.fast(x, fs)
    assert np.isnan(y[5000:5100]).all() and np.isfinite(y[:5000]).all()
    mid = slice(3000, -3000)  # away from the edges
    assert abs(np.nanmean(y[mid])) < 0.05
    assert (
        np.corrcoef(y[mid][np.isfinite(y[mid])], np.sin(2 * np.pi * t[mid] / 40)[np.isfinite(y[mid])])[0, 1]
        > 0.99
    )


def test_load_session_blanks_the_start(monkeypatch):
    fs = 10.0
    ne = np.r_[np.full(5, -100.0), np.zeros(995)]
    monkeypatch.setattr(S, "load_recording", lambda path: (ne.copy(), fs, np.ones(100, int)))
    out, _, _ = S.load_session(1, 1)
    assert (
        np.isnan(out[: int(S.START_BLANK_S * fs)]).all()
        and np.isfinite(out[int(S.START_BLANK_S * fs) :]).all()
    )
