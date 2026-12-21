"""Extract the albumin (red, 560 nm) signal from the TDT tanks onto the scored `ne` time base (step 2).

Checked 2026-12-09: the scored `ne` is Tina's NE trace from the *whole* tank, starting at tank time 0,
downsampled x100 from sample 0 (MATLAB `downsample`), with NaN padding at the end. Rebuilding it here
(465 vs. a linear fit of 405, 1000-sample moving average with filtfilt, detrend, x100) matches the
scored `ne` at r = 0.99-1.00 with no offset. So albumin needs no alignment search, only the same steps.

Albumin: dF/F = 100 * (560 - F0) / F0 with F0 a 2nd-order polynomial in time (the red signal drifts
slowly over the night, from tracer kinetics or bleaching), then the same moving average and x100
downsampling as NE. There is no isosbestic channel for red. The 405 signal is processed the same way
and saved too (`iso405`), to check later how much of NE and albumin is shared optical or motion signal.
The first START_BLANK_S seconds (a start-up transient in the red channel) are set to NaN.

Per recording this also checks the fiber: the rebuilt NE of the chosen fiber must match the scored `ne`
(r >= 0.95 after removing a 5-min running mean from both) and the other fiber must not (r <= 0.6). Writes derived/albumin/M<mouse>_run<run>.npz (gitignored),
results/albumin_extraction/extraction_check.csv and a QC figure per run.

Needs the `tdt` package, which is not in the conda env:
  pip install --target <dir> tdt   (then remove <dir>/numpy*), and pass --tdt-lib <dir>
Usage: python extract_albumin.py --tdt-lib DIR [--only 3:1 1:2 ...]
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from scipy.signal import detrend, filtfilt

import sessions as S

MA_ORDER = 1000  # Tina's moving-average length, raw samples
DS = 100  # downsampling factor raw -> scored `ne`
START_BLANK_S = S.START_BLANK_S
MIN_R_OWN, MAX_R_OTHER = 0.95, 0.6
INK, INK2 = "#1f1f1f", "#6b6b6b"
REM_SHADE, WAKE_SHADE = "#f3d9ec", "#fbecc8"


def smooth(x):
    return filtfilt(np.ones(MA_ORDER) / MA_ORDER, 1, x)


def rebuild_ne(s465, s405):
    """Tina's NE pipeline on the whole tank, at the raw rate (before downsampling)."""
    a, b = np.polyfit(s405, s465, 1)
    fit = smooth(a * s405 + b)
    return detrend(smooth(100 * (s465 - fit) / fit))


def dff_poly(x, fs, deg=2):
    """100 * (x - F0) / F0, F0 = polynomial in time fitted after the start-up transient; smoothed."""
    t = np.arange(len(x)) / fs
    keep = t >= START_BLANK_S
    f0 = np.polyval(np.polyfit(t[keep], x[keep], deg), t)
    return smooth(100 * (x - f0) / f0)


def to_ne_base(x_raw, n):
    """Downsample like MATLAB downsample(x, 100) and pad/cut with NaN to length n."""
    y = x_raw[::DS]
    out = np.full(n, np.nan)
    out[: min(n, len(y))] = y[:n]
    return out


def corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


def fast(x, fs, win_s=300):
    """x minus its 5-min running mean (NaN kept): the oscillations without the slow drift."""
    ok = np.isfinite(x)
    y = np.interp(np.arange(len(x)), np.flatnonzero(ok), x[ok]) if not ok.all() else x
    y = y - uniform_filter1d(y, int(win_s * fs), mode="nearest")
    y[~ok] = np.nan
    return y


def corr_fast(a, b, fs, win_s=300):
    """Correlation after removing a 5-min running mean from both: compares the oscillations and
    ignores slow baseline differences (Tina fitted 405 over her own window, `mouse{7}:mouse{8}`)."""
    ok = np.isfinite(a) & np.isfinite(b)
    ok[: int(np.ceil(START_BLANK_S * fs))] = False  # the start-up transient (~ -100 %) would dominate
    n = int(win_s * fs)
    hp = lambda x: x - uniform_filter1d(x, n, mode="nearest")  # noqa: E731
    return float(np.corrcoef(hp(a[ok]), hp(b[ok]))[0, 1])


def bad_mask(x, fs):
    """Corrupted samples: non-finite, <= 0 or > 20 x the median. One corrupted block was seen
    (060325_Mouse13_Mouse11, ~1546.2-1547 s: NaN, zeros and values up to 1e37); flagged samples less
    than 1 s apart are merged into one stretch and padded by 256 samples (one TDT block) each side."""
    with np.errstate(invalid="ignore"):
        bad = ~np.isfinite(x) | (x <= 0) | (x > 20 * np.nanmedian(x))
    bad[: int(START_BLANK_S * fs)] = False  # the start-up transient is blanked separately
    idx = np.flatnonzero(bad)
    out = np.zeros(len(x), bool)
    if len(idx):
        br = np.flatnonzero(np.diff(idx) > fs)
        for a, b in zip(np.r_[idx[0], idx[br + 1]], np.r_[idx[br], idx[-1]]):
            out[max(0, a - 256) : b + 257] = True
    return out


def repair(x, bad):
    """Linear interpolation over the masked samples."""
    if bad.any():
        x = x.copy()
        idx = np.arange(len(x))
        x[bad] = np.interp(idx[bad], idx[~bad], x[~bad])
    return x


def read_tank(path, tdt):
    import warnings

    blk = tdt.read_block(
        str(path), evtype=["streams"], store=["465A", "405A", "560B", "465C", "405C", "560D"]
    )
    st = blk.streams
    fs = float(getattr(st, "_465A").fs)
    raw = {}
    for k in ("465A", "405A", "560B", "465C", "405C", "560D"):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)  # NaN in the corrupted block
            raw[k] = np.asarray(getattr(st, "_" + k).data, float)
    n = min(len(x) for x in raw.values())  # stores can differ by a few samples
    raw = {k: x[:n] for k, x in raw.items()}
    bad = np.logical_or.reduce([bad_mask(x, fs) for x in raw.values()])  # the block is shared
    out = {k: repair(x, bad) for k, x in raw.items()}
    n_bad = int(bad.sum())
    return fs, out, n_bad


def extract(mouse, run, tdt, data, derived, cache):
    tank, fiber = S.TANKS[(mouse, run)]
    if tank not in cache:
        cache.clear()  # one tank in memory at a time
        cache[tank] = read_tank(Path(data) / tank, tdt)
    fs, st, n_bad = cache[tank]
    ne, ne_fs, scores = S.load_recording(S.scored_file(mouse, run, data))
    n = len(ne)
    other = "C" if fiber == "A" else "A"
    own = to_ne_base(rebuild_ne(st["465" + fiber], st["405" + fiber]), n)
    oth = to_ne_base(rebuild_ne(st["465" + other], st["405" + other]), n)
    r_own, r_other = corr_fast(ne, own, ne_fs), corr_fast(ne, oth, ne_fs)
    alb = to_ne_base(dff_poly(st[S.RED_STORE[fiber]], fs), n)
    iso = to_ne_base(dff_poly(st["405" + fiber], fs), n)
    blank = int(np.ceil(START_BLANK_S * ne_fs))
    alb[:blank] = iso[:blank] = np.nan
    alb[~np.isfinite(ne)] = iso[~np.isfinite(ne)] = np.nan
    out = S.albumin_file(mouse, run, derived)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, albumin=alb.astype(np.float32), iso405=iso.astype(np.float32), fs=ne_fs)
    sec = (np.arange(n) / ne_fs).astype(int)
    state = np.where(sec < len(scores), scores[np.minimum(sec, len(scores) - 1)], -1)
    # summary stats on the analysed part only (CUT_AFTER_S applied); the saved traces are uncut
    ne_c, alb_c, iso_c = (S.cut(x, ne_fs, mouse, run) for x in (ne, alb, iso))
    ne_c[:blank] = np.nan  # NE's start-up transient would bend its running mean for minutes
    # correlations on the fast part only: a slow drift shared by two channels would otherwise dominate
    ne_f, alb_f, iso_f = (fast(x, ne_fs) for x in (ne_c, alb_c, iso_c))
    ok = np.isfinite(alb_c)
    nrem = state == S.NREM
    row = dict(
        mouse=mouse, run=run, group=S.GROUP[mouse], tank=tank.split("/")[-1], fiber=fiber,
        red_store=S.RED_STORE[fiber], r_own_fiber=r_own, r_other_fiber=r_other, r_own_overall=corr(ne, own),
        fiber_ok=(r_own >= MIN_R_OWN) and (r_other <= MAX_R_OTHER), tank_s=len(st["465A"]) / fs,
        repaired_samples=n_bad,
        alb_sd_nrem=np.nanstd(alb_c[ok & nrem]),
        alb_sd_nrem_fast=np.nanstd(alb_f[ok & nrem]),
        alb_mean_rem_minus_nrem=np.nanmean(alb_c[ok & (state == S.REM)]) - np.nanmean(alb_c[ok & nrem]),
        r_ne_alb_nrem_fast=corr(ne_f[nrem], alb_f[nrem]),
        r_alb_iso_nrem_fast=corr(alb_f[nrem], iso_f[nrem]),
        poor_albumin=(mouse, run) in S.POOR_ALB,
    )  # fmt: skip
    return row, (ne, alb, ne_fs, scores)


def fig_qc(traces, run, path):
    keys = sorted(k for k in traces if k[1] == run)
    fig, axes = plt.subplots(len(keys), 1, figsize=(12, 1.25 * len(keys) + 0.6), sharex=True)
    for ax, (mouse, _) in zip(axes, keys):
        ne, alb, fs, scores = traces[(mouse, run)]
        for code, color in ((S.REM, REM_SHADE), (S.WAKE, WAKE_SHADE)):
            for s, e in S.bouts(scores, code):
                if e - s > S.MA_MAX_S or code == S.REM:
                    ax.axvspan(s / 60, e / 60, color=color, lw=0)
        sec = int(len(alb) / fs)
        a1 = np.array([np.nanmean(alb[int(i * fs) : int((i + 1) * fs)]) for i in range(sec)])
        ax.plot(np.arange(sec) / 60, a1, color=INK, lw=0.6)
        if (mouse, run) in S.CUT_AFTER_S:
            ax.axvline(S.CUT_AFTER_S[(mouse, run)] / 60, color=INK2, lw=1, ls="--")
            ax.text(S.CUT_AFTER_S[(mouse, run)] / 60, 0.95, " cut: optical step", transform=ax.get_xaxis_transform(),
                    fontsize=7, color=INK2, va="top")  # fmt: skip
        lo, hi = np.nanpercentile(a1, [0.5, 99.5])
        ax.set_ylim(lo - 0.5, hi + 0.5)
        ax.set_ylabel(
            f"M{mouse}\n{S.GROUP[mouse]}" + ("\n(poor)" if (mouse, run) in S.POOR_ALB else ""),
            fontsize=8,
            color=INK,
            rotation=0,
            ha="right",
            va="center",
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7, colors=INK2, labelcolor=INK)
    t_end = max(np.flatnonzero(np.isfinite(traces[k][1]))[-1] / traces[k][2] for k in keys) / 60
    axes[-1].set_xlim(-2, t_end + 2)
    axes[-1].set_xlabel("Time (min)", fontsize=9, color=INK)
    fig.suptitle(
        f"Albumin dF/F (%), {'before surgery' if run == 1 else '30 days after surgery'}, 1-s means. "
        "Pink = REM, yellow = wake >= 15 s, (poor) = poor albumin",
        fontsize=10, color=INK,
    )  # fmt: skip
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tdt-lib", type=Path, help="folder holding the tdt package, if not installed")
    ap.add_argument("--data", type=Path, default=S.DATA)
    ap.add_argument("--derived", type=Path, default=S.DERIVED)
    ap.add_argument("--out", type=Path, default=Path("results/albumin_extraction"))
    ap.add_argument("--fig", type=Path, default=Path("figures/albumin_extraction"))
    ap.add_argument("--only", nargs="*", help="mouse:run pairs, e.g. 3:1 1:2")
    args = ap.parse_args()
    if args.tdt_lib:
        sys.path.insert(0, str(args.tdt_lib))
    import tdt

    keys = sorted(S.TANKS, key=lambda k: (S.TANKS[k][0], k))  # group by tank: each tank read once
    if args.only:
        keys = [k for k in keys if f"{k[0]}:{k[1]}" in args.only]
    rows, traces, cache = [], {}, {}
    for mouse, run in keys:
        row, tr = extract(mouse, run, tdt, args.data, args.derived, cache)
        rows.append(row)
        traces[(mouse, run)] = tr
        print(f"mouse {mouse:>2} run {run} fiber {row['fiber']}: r own {row['r_own_fiber']:.4f} "
              f"other {row['r_other_fiber']:.3f} {'ok' if row['fiber_ok'] else 'CHECK'}; "
              f"alb REM-NREM {row['alb_mean_rem_minus_nrem']:.2f} %, r(NE, alb) NREM {row['r_ne_alb_nrem_fast']:.2f}")  # fmt: skip
    if args.only:
        return
    args.out.mkdir(parents=True, exist_ok=True)
    args.fig.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows).sort_values(["run", "mouse"])
    df.to_csv(args.out / "extraction_check.csv", index=False, float_format="%.4g")
    for run in (1, 2):
        fig_qc(traces, run, args.fig / f"albumin_run{run}")
    bad = df[~df.fiber_ok]
    print(
        f"fiber check: {len(df) - len(bad)}/{len(df)} ok"
        + (f"; CHECK {bad[['mouse', 'run']].values}" if len(bad) else "")
    )


if __name__ == "__main__":
    main()
