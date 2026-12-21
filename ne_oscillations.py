"""NREM NE oscillations (Tina's Q3, and Q7 for NE): rate, amplitude and regularity, SNI vs. sham.

Input: the `*_scored.mat` `ne`, which is already Tina's smoothed trace (1000-sample moving average at
1017 Hz, downsampled x100 to 10.17 Hz), with 1-s `sleep_scores`. Sessions per mouse: sessions.py.

Two families of measures, one value per mouse per run:

* Tina's method, reproduced: all NREM bouts joined end to end, MATLAB findpeaks with MinPeakDistance
  10 s and MinPeakProminence 1.5 % dF/F (prominence filter applied before the distance rule, as MATLAB
  does); rate = peaks per minute of NREM; amplitude = mean over bouts of the 90th - 10th percentile.
* Ours: peaks found on the continuous recording, so each peak's prominence is measured against the real
  signal around it, never against a glued-on bout. A peak counts if its apex falls in NREM or in a
  microarousal (MA: wake bout <= 14 s with NREM on both sides): NE peaks in NREM often come with an MA,
  and Tina's joins cut exactly those out. Rate = peaks per second of NREM + MA.
  `rate_cont` keeps Tina's settings, so it differs from hers only by not joining. With a fixed
  threshold a weaker signal gives fewer peaks, so `rate_prom_<p>` repeats the rate at thresholds
  0.5-3 %: if the group difference is the same at every threshold, amplitude is not driving it.
  (A threshold scaled to each recording's spread was tried and dropped: in the two weakest recordings it
  fell to ~0.8 % and counted noise.) `amp_spread` = 90th - 10th percentile per NREM bout of >= 60 s,
  weighted by bout length. `amp_peak` = median prominence of NREM peaks; `cv_ipi` = CV of intervals between
  consecutive peaks in the same NREM episode (NREM + its MAs); `surge_frac` = fraction of NREM -> wake
  (>= 15 s) transitions with a peak apex in the first 30 s of the wake bout (for Q8);
  `mean_bout_s` = mean NREM bout length (fragmentation, which sets how many joins Tina's method has).

Stats: change = run 2 - run 1 per mouse; SNI vs. sham change by Welch t-test and Mann-Whitney U (exact);
reported with all mice and without the recordings in sessions.NOISY_NE.

Usage: python ne_oscillations.py [--data DIR] [--out results/ne_oscillations] [--fig figures/ne_oscillations]
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import find_peaks

import sessions as S

MIN_DIST_S = 10.0  # Tina's MinPeakDistance
MIN_PROM = 1.5  # Tina's MinPeakProminence, % dF/F
LONG_BOUT_S = 60  # bouts used for amp_spread
SURGE_WINDOW_S = 30
JOIN_NEAR_S = 2.0
SENS_PROMS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]

COLORS = {"Sham": "#257de0", "SNI": "#f47230"}  # validated: CVD dE 26.6, normal dE 35.2 (light)
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
MA_SHADE = "#fde1d1"
MEASURES = {
    "rate_tina": "NE peak rate, Tina's method\n(peaks/min NREM)",
    "rate_cont": "NE peak rate, continuous\n(peaks/min NREM + MA)",
    "amp_tina": "Amplitude, Tina's method\n(P90-P10 per bout, % dF/F)",
    "amp_spread": "Amplitude, bouts >= 60 s\n(P90-P10, % dF/F)",
    "amp_peak": "Peak prominence, median\n(% dF/F)",
    "cv_ipi": "Irregularity: CV of\npeak-to-peak interval",
    "surge_frac": "NREM->wake (>= 15 s) transitions\nwith an NE peak in the first 30 s",
    "mean_bout_s": "Mean NREM bout length (s)",
}


# ---------------------------------------------------------------- peak detection


def matlab_findpeaks(x, fs, min_dist_s=MIN_DIST_S, min_prom=MIN_PROM):
    """Peaks as MATLAB findpeaks(x, t, 'MinPeakDistance', d, 'MinPeakProminence', p) finds them.

    MATLAB drops peaks below the prominence first, then keeps the tallest peak and removes every other
    peak within +-d (inclusive), in order of height. scipy applies distance before prominence, which can
    give different peaks. Returns (indices, prominences). NaN-free input expected.
    """
    pk, props = find_peaks(x, prominence=min_prom)
    prom = props["prominences"]
    if len(pk) < 2:
        return pk, prom
    t = pk / fs
    keep = np.ones(len(pk), bool)
    for i in np.argsort(-x[pk], kind="stable"):
        if keep[i]:
            keep &= ~((t >= t[i] - min_dist_s) & (t <= t[i] + min_dist_s))
            keep[i] = True
    return pk[keep], prom[keep]


def continuous_peaks(ne, fs, min_dist_s=MIN_DIST_S, min_prom=MIN_PROM):
    """matlab_findpeaks over each NaN-free stretch of the whole recording."""
    ok = np.isfinite(ne)
    d = np.diff(np.r_[0, ok.astype(int), 0])
    idx, prom = [], []
    for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        p, q = matlab_findpeaks(ne[a:b], fs, min_dist_s, min_prom)
        idx.append(p + a)
        prom.append(q)
    return (np.concatenate(idx) if idx else np.array([], int)), (
        np.concatenate(prom) if prom else np.array([])
    )


def bout_traces(ne, fs, scores, code=S.NREM):
    """[(start_s, end_s, finite samples of ne in the bout)] for each bout with >= 2 finite samples."""
    out = []
    for s, e in S.bouts(scores, code):
        x = ne[int(round(s * fs)) : int(round(e * fs))]
        x = x[np.isfinite(x)]
        if len(x) >= 2:
            out.append((s, e, x))
    return out


def p90_10(x):
    # MATLAB prctile interpolation (percentiles at (i - 0.5) / n) = numpy "hazen"
    return np.percentile(x, 90, method="hazen") - np.percentile(x, 10, method="hazen")


# ---------------------------------------------------------------- measures


def tina_measures(ne, fs, scores):
    """Her method: NREM bouts joined end to end, then findpeaks; amplitude = mean per-bout P90-P10."""
    bt = bout_traces(ne, fs, scores)
    if not bt:
        return dict(rate_tina=np.nan, amp_tina=np.nan, n_bouts=0, join_share=np.nan)
    pieces = [x for _, _, x in bt]
    trace = np.concatenate(pieces)
    joins = np.cumsum([len(x) for x in pieces])[:-1]
    pk, _ = matlab_findpeaks(trace, fs)
    if len(joins) and len(pk):
        near = np.min(np.abs(pk[:, None] - joins[None, :]), axis=1) <= JOIN_NEAR_S * fs
        join_share = near.mean()
    else:
        join_share = np.nan
    return dict(
        rate_tina=60 * len(pk) / (len(trace) / fs),
        amp_tina=float(np.mean([p90_10(x) for x in pieces])),
        n_bouts=len(bt),
        n_peaks_tina=len(pk),
        join_share=join_share,
    )


def nrem_seconds(ne, fs, scores):
    """Boolean per 1-s bin: NREM or microarousal, and NE present."""
    n = min(len(scores), int(len(ne) / fs))
    sec_ok = np.array([np.isfinite(ne[int(i * fs) : int((i + 1) * fs)]).all() for i in range(n)])
    return S.nrem_ma_mask(scores)[:n] & sec_ok


def amp_spread(ne, fs, scores, min_len_s=LONG_BOUT_S):
    bt = [(s, e, x) for s, e, x in bout_traces(ne, fs, scores) if e - s >= min_len_s]
    if not bt:
        return np.nan
    w = np.array([len(x) for _, _, x in bt], float)
    return float(np.sum(w * np.array([p90_10(x) for _, _, x in bt])) / w.sum())


def nrem_peaks(ne, fs, scores, min_prom):
    """Continuous-trace peaks whose apex second is NREM or a microarousal: (indices, prominences)."""
    pk, prom = continuous_peaks(ne, fs, MIN_DIST_S, min_prom)
    sec = (pk / fs).astype(int)
    inside = sec < len(scores)
    pk, prom, sec = pk[inside], prom[inside], sec[inside]
    m = S.nrem_ma_mask(scores)[sec]
    return pk[m], prom[m], pk, sec


def cv_ipi(pk, fs, scores):
    """CV of intervals between consecutive peaks in the same NREM episode (NREM + its microarousals)."""
    if len(pk) < 3:
        return np.nan
    b = S.bouts(S.nrem_ma_mask(scores).astype(int), 1)
    bout_id = np.searchsorted(b[:, 0], (pk / fs).astype(int), side="right") - 1
    same = bout_id[1:] == bout_id[:-1]
    ipi = np.diff(pk / fs)[same]
    return float(ipi.std(ddof=1) / ipi.mean()) if len(ipi) >= 2 else np.nan


def surge_frac(all_pk_sec, ne, fs, scores):
    """Fraction of NREM -> wake (not microarousal) transitions with a peak apex in the first
    SURGE_WINDOW_S s of wake."""
    wake = S.bouts(scores, S.WAKE)
    hits, n = 0, 0
    for s, e in wake:
        if s == 0 or scores[s - 1] != S.NREM or e - s <= S.MA_MAX_S:
            continue
        seg = ne[int(round((s - 5) * fs)) : int(round(min(e, s + SURGE_WINDOW_S) * fs))]
        if len(seg) == 0 or not np.isfinite(seg).all():
            continue
        n += 1
        hits += bool(np.any((all_pk_sec >= s) & (all_pk_sec < min(e, s + SURGE_WINDOW_S))))
    return hits / n if n else np.nan, n


def recording_measures(ne, fs, scores):
    out = tina_measures(ne, fs, scores)
    nrem_s = int(nrem_seconds(ne, fs, scores).sum())
    out["nrem_s"] = nrem_s
    out["mean_bout_s"] = nrem_s / out["n_bouts"] if out["n_bouts"] else np.nan
    pk, prom, _, all_sec = nrem_peaks(ne, fs, scores, MIN_PROM)
    out["rate_cont"] = 60 * len(pk) / nrem_s
    out["amp_spread"] = amp_spread(ne, fs, scores)
    out["amp_peak"] = float(np.median(prom)) if len(prom) else np.nan
    out["cv_ipi"] = cv_ipi(pk, fs, scores)
    out["surge_frac"], out["n_nrem_wake"] = surge_frac(all_sec, ne, fs, scores)
    for p in SENS_PROMS:
        out[f"rate_prom_{p}"] = 60 * len(nrem_peaks(ne, fs, scores, p)[0]) / nrem_s
    return out


# ---------------------------------------------------------------- stats


def change_table(df, measure, drop=()):
    w = df.pivot(index="mouse", columns="run", values=measure)
    for m, r in drop:
        w.loc[m, r] = np.nan
    w = w.dropna()
    w["change"] = w[2] - w[1]
    w["group"] = [S.GROUP[m] for m in w.index]
    return w


def compare(w):
    a, b = w.loc[w.group == "SNI", "change"], w.loc[w.group == "Sham", "change"]
    t = stats.ttest_ind(a, b, equal_var=False)
    u = stats.mannwhitneyu(a, b, alternative="two-sided", method="exact")
    within = {
        g: stats.ttest_rel(w.loc[w.group == g, 2], w.loc[w.group == g, 1]).pvalue for g in ("SNI", "Sham")
    }
    return dict(
        n_sni=len(a), n_sham=len(b), sni_change=a.mean(), sham_change=b.mean(), diff=a.mean() - b.mean(),
        welch_p=t.pvalue, mwu_p=u.pvalue, sni_paired_p=within["SNI"], sham_paired_p=within["Sham"],
    )  # fmt: skip


def group_summary(df, measure):
    g = df.groupby(["group", "run"])[measure]
    return g.mean(), g.std(ddof=1)


# ---------------------------------------------------------------- figures


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelcolor=INK, labelsize=8, width=0.8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


PAIRED_TITLE = (
    "NREM NE oscillations per mouse, before vs. 30 days after surgery "
    "(thin = one mouse, thick = group mean; hollow = mouse 9 after surgery, noisy)"
)


def fig_paired(df, path, measures=MEASURES, hollow=S.NOISY_NE, title=PAIRED_TITLE):
    """One panel per measure: each mouse before and after surgery, per group; `hollow` recordings open."""
    ncol = 4
    nrow = -(-len(measures) // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(13, 3.3 * nrow), constrained_layout=True, squeeze=False)
    for ax in axes.flat[len(measures) :]:
        ax.set_visible(False)
    xpos = {("Sham", 1): 0, ("Sham", 2): 1, ("SNI", 1): 2.6, ("SNI", 2): 3.6}
    for ax, (meas, label) in zip(axes.flat, measures.items()):
        _style(ax)
        for m, d in df.groupby("mouse"):
            g = S.GROUP[m]
            d = d.set_index("run")
            if not {1, 2} <= set(d.index):
                continue
            xs, ys = [xpos[(g, 1)], xpos[(g, 2)]], [d.loc[1, meas], d.loc[2, meas]]
            ax.plot(xs, ys, color=COLORS[g], lw=1, alpha=0.45, zorder=2)
            for x, y, r in zip(xs, ys, (1, 2)):
                noisy = (m, r) in hollow
                ax.scatter(
                    x, y, s=16, zorder=3, linewidth=1,
                    color="white" if noisy else COLORS[g], edgecolor=COLORS[g] if noisy else "white",
                )  # fmt: skip
        mean, _ = group_summary(df, meas)
        for g in ("Sham", "SNI"):
            ax.plot(
                [xpos[(g, 1)], xpos[(g, 2)]], [mean[(g, 1)], mean[(g, 2)]],
                color=COLORS[g], lw=2.5, marker="o", ms=8, mec="white", mew=2, zorder=4,
            )  # fmt: skip
        ax.set_xticks(list(xpos.values()), ["Before", "After"] * 2)
        ax.set_xlim(-0.5, 4.1)
        lo, hi = ax.get_ylim()
        for g, x in (("Sham", 0.5), ("SNI", 3.1)):
            ax.text(x, hi, g, ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
        ax.set_ylim(lo, hi + 0.08 * (hi - lo))
        ax.set_title(label, fontsize=9, color=INK, pad=14)
    fig.suptitle(title, fontsize=10, color=INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_join_effect(df, path):
    fig, ax = plt.subplots(figsize=(5.2, 4.6), constrained_layout=True)
    _style(ax)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    for g in ("Sham", "SNI"):
        d = df[df.group == g]
        ax.scatter(d.rate_tina, d.rate_cont, s=30, color=COLORS[g], edgecolor="white", linewidth=1.5, label=g)
    lim = [0, max(df.rate_tina.max(), df.rate_cont.max()) * 1.08]
    ax.plot(lim, lim, color=INK2, lw=1, ls="--")
    ax.text(lim[1] * 0.97, lim[1] * 0.93, "equal", color=INK2, fontsize=8, ha="right", rotation=38)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("Tina's method: NREM bouts joined (peaks/min)", fontsize=9, color=INK)
    ax.set_ylabel("Continuous trace, same settings (peaks/min)", fontsize=9, color=INK)
    ax.set_title(
        f"Joining bouts adds peaks: the continuous count (NREM + MA)\n"
        f"is a median {np.median(df.rate_cont / df.rate_tina):.0%} of Tina's (one dot per recording)",
        fontsize=9, color=INK,
    )  # fmt: skip
    ax.legend(frameon=False, fontsize=8, labelcolor=INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_sensitivity(df, path, drop=()):
    fig, ax = plt.subplots(figsize=(5.6, 4.2), constrained_layout=True)
    _style(ax)
    ax.axhline(0, color=INK2, lw=0.8)
    for g in ("Sham", "SNI"):
        means, sems = [], []
        for p in SENS_PROMS:
            w = change_table(df, f"rate_prom_{p}", drop)
            c = w.loc[w.group == g, "change"]
            means.append(c.mean())
            sems.append(c.std(ddof=1) / np.sqrt(len(c)))
        means, sems = np.array(means), np.array(sems)
        ax.fill_between(SENS_PROMS, means - sems, means + sems, color=COLORS[g], alpha=0.15, lw=0)
        ax.plot(SENS_PROMS, means, color=COLORS[g], lw=2, marker="o", ms=5, mec="white", mew=1.5)
        ax.text(SENS_PROMS[-1] + 0.08, means[-1], g, color=INK, fontsize=9, va="center")
    ax.axvline(MIN_PROM, color=INK2, lw=0.8, ls=":")
    ax.text(MIN_PROM, ax.get_ylim()[1], " Tina's 1.5 %", color=INK2, fontsize=8, va="top")
    ax.set_xlim(SENS_PROMS[0] - 0.1, SENS_PROMS[-1] + 0.5)
    ax.set_xlabel("Peak prominence threshold (% dF/F)", fontsize=9, color=INK)
    ax.set_ylabel(
        "Change in NREM peak rate, after - before surgery\n(peaks/min, mean +- SEM)", fontsize=9, color=INK
    )
    ax.set_title("Does the rate change depend on the threshold?\n(continuous trace)", fontsize=9, color=INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_example_joins(ne, fs, scores, title, path, t0=None, span_s=900):
    """Same NREM stretch two ways: continuous with its peaks, and joined end to end with its peaks."""
    b = S.bouts(scores, S.NREM)
    if t0 is None:  # the window with the most NREM bouts
        starts = np.arange(0, len(scores) - span_s, 30)
        t0 = int(starts[np.argmax([np.sum((b[:, 0] >= s) & (b[:, 1] <= s + span_s)) for s in starts])])
    sel = b[(b[:, 0] >= t0) & (b[:, 1] <= t0 + span_s)]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 5.4), constrained_layout=True)
    for ax in (a1, a2):
        _style(ax)
        ax.yaxis.grid(False)
    i0, i1 = int(t0 * fs), int((t0 + span_s) * fs)
    t = np.arange(i0, i1) / fs
    for s, e in sel:
        a1.axvspan(s, e, color=GRID, lw=0)
    a1.plot(t, ne[i0:i1], color=INK, lw=0.8)
    pk, _ = continuous_peaks(ne, fs)
    pk = pk[(pk >= i0) & (pk < i1)]
    sec = (pk / fs).astype(int)
    ma = S.ma_mask(scores)
    for s, e in S.bouts(ma.astype(int), 1):
        if t0 <= s < t0 + span_s:
            a1.axvspan(s, e, color=MA_SHADE, lw=0)
    isn, isma = scores[sec] == S.NREM, ma[sec]
    other = ~isn & ~isma
    a1.scatter(pk[isn] / fs, ne[pk[isn]], s=22, color=INK, zorder=3, label="peak in NREM")
    a1.scatter(
        pk[isma] / fs, ne[pk[isma]], s=34, marker="^", color=COLORS["SNI"], zorder=3, label="peak in MA"
    )
    a1.scatter(
        pk[other] / fs, ne[pk[other]], s=22, color="white", edgecolor=INK2, zorder=3, label="peak in wake/REM"
    )
    a1.set_title(
        "Continuous recording (grey = NREM, peach = microarousal, white = wake >= 15 s or REM)",
        fontsize=9, color=INK, loc="left",
    )  # fmt: skip
    a1.legend(frameon=False, fontsize=8, loc="upper right", ncol=3, labelcolor=INK)
    a1.set_xlabel("Time (s)", fontsize=9, color=INK)
    pieces = [ne[int(round(s * fs)) : int(round(e * fs))] for s, e in sel]
    trace = np.concatenate(pieces)
    joins = np.cumsum([len(x) for x in pieces])[:-1]
    for j in joins:
        a2.axvline(j / fs, color=GRID, lw=1.2)
    a2.plot(np.arange(len(trace)) / fs, trace, color=INK, lw=0.8)
    pk2, _ = matlab_findpeaks(trace, fs)
    near = np.min(np.abs(pk2[:, None] - joins[None, :]), axis=1) <= JOIN_NEAR_S * fs if len(joins) else []
    pk2 = np.asarray(pk2)
    near = np.asarray(near, bool)
    a2.scatter(pk2[~near] / fs, trace[pk2[~near]], s=22, color=COLORS["SNI"], zorder=3, label="peak")
    a2.scatter(
        pk2[near] / fs,
        trace[pk2[near]],
        s=40,
        marker="x",
        color=INK,
        zorder=3,
        label="peak within 2 s of a join",
    )
    a2.set_title(
        "The same NREM bouts joined end to end, as in Tina's method (grey lines = joins)",
        fontsize=9, color=INK, loc="left",
    )  # fmt: skip
    a2.legend(frameon=False, fontsize=8, loc="upper right", ncol=2, labelcolor=INK)
    a2.set_xlabel("Time in joined NREM (s)", fontsize=9, color=INK)
    for ax in (a1, a2):
        ax.set_ylabel("NE (% dF/F)", fontsize=9, color=INK)
    fig.suptitle(title, fontsize=10, color=INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=S.DATA)
    ap.add_argument("--out", type=Path, default=Path("results/ne_oscillations"))
    ap.add_argument("--fig", type=Path, default=Path("figures/ne_oscillations"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.fig.mkdir(parents=True, exist_ok=True)

    rows, example = [], None
    for (mouse, run), (folder, note) in sorted(S.SESSIONS.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        ne, fs, scores = S.load_session(mouse, run, args.data)
        r = recording_measures(ne, fs, scores)
        rows.append(dict(mouse=mouse, run=run, group=S.GROUP[mouse], session=folder, note=note, **r))
        if (mouse, run) == (3, 1):
            example = (ne, fs, scores)
        print(f"mouse {mouse:>2} run {run}: rate_tina {r['rate_tina']:.3f} rate_cont {r['rate_cont']:.3f} "
              f"amp_tina {r['amp_tina']:.2f}")  # fmt: skip
    df = pd.DataFrame(rows)
    df.to_csv(args.out / "per_recording.csv", index=False, float_format="%.5g")

    lines = [
        "NREM NE oscillations: SNI vs. sham, change from before surgery (run 1) to 30 days after (run 2).",
        "One value per mouse per run. Welch t and Mann-Whitney U (exact) on the change; paired t within group.",
        "p-values are uncorrected. Generated by ne_oscillations.py.",
        "",
    ]
    stat_rows = []
    for label, drop in (
        ("all mice", ()),
        ("without " + ", ".join(f"mouse {m} run {r}" for m, r in S.NOISY_NE), S.NOISY_NE),
    ):
        lines.append(f"== {label}")
        lines.append(
            f"{'measure':<12}{'nSNI':>5}{'nSham':>6}{'SNI chg':>10}{'Sham chg':>10}{'diff':>10}"
            f"{'Welch p':>9}{'MWU p':>8}{'SNI pair p':>11}{'Sham pair p':>12}"
        )
        for meas in [*MEASURES, *[f"rate_prom_{p}" for p in SENS_PROMS]]:
            w = change_table(df, meas, drop)
            c = compare(w)
            stat_rows.append(dict(subset=label, measure=meas, **c))
            lines.append(
                f"{meas:<12}{c['n_sni']:>5}{c['n_sham']:>6}{c['sni_change']:>10.4g}{c['sham_change']:>10.4g}"
                f"{c['diff']:>10.4g}{c['welch_p']:>9.3f}{c['mwu_p']:>8.3f}{c['sni_paired_p']:>11.3f}"
                f"{c['sham_paired_p']:>12.3f}"
            )
        lines.append("")
    lines.append("Group means (sd) per run:")
    for meas in MEASURES:
        mean, sd = group_summary(df, meas)
        cells = "  ".join(
            f"{g} r{r}: {mean[(g, r)]:.4g} ({sd[(g, r)]:.2g})" for g in ("Sham", "SNI") for r in (1, 2)
        )
        lines.append(f"  {meas:<12}{cells}")
    lines.append("")
    lines.append("Each run on its own, SNI vs. sham (all mice; not the test of the injury, see the caveat):")
    lines.append(f"{'measure':<12}{'run':>4}{'SNI':>8}{'Sham':>8}{'Welch p':>9}{'MWU p':>8}")
    for meas in MEASURES:
        for run in (1, 2):
            d = df[df.run == run]
            a, b = d.loc[d.group == "SNI", meas], d.loc[d.group == "Sham", meas]
            t = stats.ttest_ind(a, b, equal_var=False).pvalue
            u = stats.mannwhitneyu(a, b, alternative="two-sided", method="exact").pvalue
            lines.append(f"{meas:<12}{run:>4}{a.mean():>8.3g}{b.mean():>8.3g}{t:>9.3f}{u:>8.3f}")
    lines.append(
        "Caveat: SNI and sham mice already differ before surgery (run 1), so a difference after surgery alone can be"
        " a pre-existing one; the change above is the test of the injury."
    )
    lines.append("")
    lines.append(
        f"Joining effect: median {df.join_share.median():.0%} of Tina-method peaks within {JOIN_NEAR_S:g} s of a "
        f"join; continuous / joined rate, median {np.median(df.rate_cont / df.rate_tina):.2f}."
    )
    pd.DataFrame(stat_rows).to_csv(args.out / "stats.csv", index=False, float_format="%.5g")
    (args.out / "stats_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    fig_paired(df, args.fig / "paired_measures")
    fig_join_effect(df, args.fig / "join_effect")
    fig_sensitivity(df, args.fig / "threshold_sensitivity")
    if example is not None:
        fig_example_joins(*example, "Example: mouse 3, before surgery", args.fig / "example_joins")


if __name__ == "__main__":
    main()
