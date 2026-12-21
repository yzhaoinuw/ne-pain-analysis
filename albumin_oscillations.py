"""NREM albumin oscillations (Tina's Q1, and Q7 for albumin), SNI vs. sham, and whether albumin swings on
its own or with NE (step 3).

Input: albumin from extract_albumin.py (derived/albumin/, on the scored `ne` time base) and the scored `ne`,
loaded through sessions.py (first 10 s blanked, CUT_AFTER_S applied). NREM = NREM + microarousals, as in
ne_oscillations.py.

Albumin in NREM has two parts (`spectra` figure): a slow part at NE's rhythm (~0.02 Hz) that moves opposite
to NE, and a broad faster part (0.1-0.3 Hz) that is not coherent with NE and is about the same size in
every sleep state, so it is mostly measurement noise. The measures use the slow part: albumin with its
5-min running mean removed (extract_albumin.fast), then low-passed at LOWPASS_HZ.

Per recording (one value per mouse per run):
* `alb_slow_amp`: standard deviation of the slow albumin over NREM + MA, % dF/F. No threshold.
* `alb_dip_rate`: albumin dips per minute of NREM: minima at least 10 s apart with prominence >=
  DIP_PROM (% dF/F), found on the continuous recording like NE peaks in step 1. `alb_dip_rate_<p>` repeats
  it at SENS_PROMS.
* `alb_dip_size`: median dip prominence. `alb_cv`: CV of intervals between consecutive dips in the same NREM
  episode.
* `dip_with_ne`: share of albumin dips with an NE peak (step 1's continuous peaks, 1.5 %) within
  +-MATCH_S s; `dip_with_ne_chance`: the same with the NE peak times shifted in time (mean of N_SHIFTS
  shifts of 60 s to a quarter of the recording, wrapping round), i.e. the share expected if the two were
  unrelated. `ne_with_dip` (and its chance level): the reverse, NE peaks with an albumin dip.
* `alb_fast_rms_<state>`: RMS of albumin in FAST_BAND in NREM, REM and wake (60-s segments), to check
  whether the faster part changes with state, as a signal would and noise would not.
* For the spectra figure: NREM spectra of NE and albumin and their coherence (Welch, 120-s Hann segments,
  half overlap, linear detrend, on NREM episodes of >= 120 s).

Stats as in step 1: change = after - before surgery per mouse; SNI vs. sham by Welch t and Mann-Whitney U
(exact); all recordings, and without sessions.POOR_ALB.

Usage: python albumin_oscillations.py [--data DIR] [--out results/albumin_oscillations]
       [--fig figures/albumin_oscillations]
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import butter, csd, sosfiltfilt, welch

import ne_oscillations as N
import sessions as S
from extract_albumin import fast

LOWPASS_HZ = 0.1
SLOW_BAND = (0.01, 0.05)  # Hz; the NE rhythm (~0.02 Hz) sits in it, as in ../GlucoseProjectFiberNE/spectra
DIP_PROM = 0.5  # % dF/F; NREM albumin SD is ~0.4-1.1 %, so NE's 1.5 % doesn't transfer
SENS_PROMS = [0.25, 0.5, 0.75, 1.0]
MATCH_S = 5.0  # NE peak and albumin dip coincide within a second or two (cross-correlation lag 0-4 s)
N_SHIFTS = 50
SEG_S = 120.0
FAST_BAND = (0.1, 0.3)  # Hz
FAST_SEG_S = 60.0

MEASURES = {
    "alb_dip_rate": f"Albumin dip rate\n(dips/min NREM + MA, >= {DIP_PROM} %)",
    "alb_dip_size": "Albumin dip size\n(median prominence, % dF/F)",
    "alb_slow_amp": "Albumin slow swings\n(SD below 0.1 Hz, % dF/F)",
    "alb_cv": "Irregularity: CV of\ndip-to-dip interval",
    "dip_with_ne": f"Albumin dips with an NE peak\nwithin {MATCH_S:g} s (share)",
}
TITLE = (
    "NREM albumin oscillations per mouse, before vs. 30 days after surgery "
    "(thin = one mouse, thick = group mean; hollow = poor albumin)"
)


# ---------------------------------------------------------------- signals


def lowpass(x, fs, hz=LOWPASS_HZ):
    """Zero-phase 4th-order Butterworth low-pass on each NaN-free stretch (NaN kept)."""
    sos = butter(4, hz, fs=fs, output="sos")
    out = np.full(len(x), np.nan)
    ok = np.isfinite(x)
    d = np.diff(np.r_[0, ok.astype(int), 0])
    for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if b - a > 27:  # sosfiltfilt's minimum padding for 4th order
            out[a:b] = sosfiltfilt(sos, x[a:b])
    return out


def slow_albumin(alb, fs):
    return lowpass(fast(alb, fs), fs)


def nrem_spectra(x, y, fs, scores, seg_s=SEG_S, mask=None):
    """Welch spectra of x and y and their coherence over NREM + MA episodes (or the runs of the 1-s
    `mask`) of >= seg_s with no NaN. Returns (f, pxx, pyy, coherence, n_segments), or None."""
    n = int(seg_s * fs)
    kw = dict(fs=fs, window="hann", nperseg=n, noverlap=n // 2, detrend="linear")
    pxx = pyy = pxy = 0
    k = 0
    mask = S.nrem_ma_mask(scores) if mask is None else mask
    for s, e in S.bouts(np.asarray(mask).astype(int), 1):
        a, b = x[int(s * fs) : int(e * fs)], y[int(s * fs) : int(e * fs)]
        if len(a) < n or not (np.isfinite(a).all() and np.isfinite(b).all()):
            continue
        w = 1 + (len(a) - n) // (n // 2)
        f, p = welch(a, **kw)
        _, q = welch(b, **kw)
        _, c = csd(a, b, **kw)
        pxx, pyy, pxy, k = pxx + w * p, pyy + w * q, pxy + w * c, k + w
    if k == 0:
        return None
    return f, pxx / k, pyy / k, np.abs(pxy) ** 2 / (pxx * pyy), k


def band_rms(f, p, lo, hi):
    b = (f >= lo) & (f <= hi)
    return float(np.sqrt(np.trapezoid(p[b], f[b])))


# ---------------------------------------------------------------- measures


def matched_share(dip_s, pk_s, window_s=MATCH_S):
    """Share of dips with a peak within +-window_s s."""
    if len(dip_s) == 0:
        return np.nan
    if len(pk_s) == 0:
        return 0.0
    return float(np.mean(np.min(np.abs(dip_s[:, None] - pk_s[None, :]), axis=1) <= window_s))


def chance_share(dip_s, pk_s, length_s, rng, window_s=MATCH_S, n=N_SHIFTS):
    """matched_share with the peak times shifted round the recording by 60 s to a quarter of its length."""
    shifts = rng.uniform(60, max(61, length_s / 4), n)
    return float(np.mean([matched_share(dip_s, (pk_s + s) % length_s, window_s) for s in shifts]))


def recording_measures(ne, alb, fs, scores, rng):
    out = {}
    slow = slow_albumin(alb, fs)
    nrem_s = int(N.nrem_seconds(slow, fs, scores).sum())
    sec = (np.arange(len(slow)) / fs).astype(int)
    in_nrem = np.zeros(len(slow), bool)
    in_nrem[sec < len(scores)] = S.nrem_ma_mask(scores)[sec[sec < len(scores)]]
    out["alb_slow_amp"] = float(np.nanstd(slow[in_nrem]))
    dip, prom, _, _ = N.nrem_peaks(-slow, fs, scores, DIP_PROM)
    out["alb_dip_rate"] = 60 * len(dip) / nrem_s
    out["alb_dip_size"] = float(np.median(prom)) if len(prom) else np.nan
    out["alb_cv"] = N.cv_ipi(dip, fs, scores)
    for p in SENS_PROMS:
        out[f"alb_dip_rate_{p}"] = 60 * len(N.nrem_peaks(-slow, fs, scores, p)[0]) / nrem_s
    pk, _, _, _ = N.nrem_peaks(ne, fs, scores, N.MIN_PROM)
    out["ne_peak_rate"] = 60 * len(pk) / nrem_s
    out["dip_with_ne"] = matched_share(dip / fs, pk / fs)
    out["dip_with_ne_chance"] = chance_share(dip / fs, pk / fs, len(ne) / fs, rng)
    out["ne_with_dip"] = matched_share(pk / fs, dip / fs)
    out["ne_with_dip_chance"] = chance_share(pk / fs, dip / fs, len(ne) / fs, rng)
    sp = nrem_spectra(ne, alb, fs, scores)
    f, _, _, coh, k = sp
    b = (f >= SLOW_BAND[0]) & (f <= SLOW_BAND[1])
    out["coh_slow"] = float(np.mean(coh[b]))
    out["coh_fast"] = float(np.mean(coh[(f >= FAST_BAND[0]) & (f <= FAST_BAND[1])]))
    out["n_segments"] = k
    # the faster part by state (60-s segments, so REM episodes count): noise would not change with state
    states = {
        "nrem": S.nrem_ma_mask(scores),
        "rem": scores == S.REM,
        "wake": (scores == S.WAKE) & ~S.ma_mask(scores),
    }
    for name, m in states.items():
        st = nrem_spectra(alb, alb, fs, scores, seg_s=FAST_SEG_S, mask=m)
        out[f"alb_fast_rms_{name}"] = band_rms(st[0], st[1], *FAST_BAND) if st else np.nan
    out["nrem_s"] = nrem_s
    out["n_dips"] = len(dip)
    return out, sp


# ---------------------------------------------------------------- figures


def fig_spectra(spectra, path):
    """Mean NREM spectra (each recording scaled to its own total) and NE-albumin coherence, per group and
    run; good albumin only."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    titles = ("NE spectrum", "Albumin spectrum", "NE-albumin coherence")
    styles = {1: dict(ls="--", lw=1.4), 2: dict(ls="-", lw=1.8)}
    for (g, run), items in sorted(spectra.items()):
        f = items[0][0]
        b = (f >= 0.008) & (f <= 0.5)
        for ax, i in zip(axes, (1, 2, 3)):
            if i < 3:
                rows = [(f * it[i])[b] / np.sum((f * it[i])[b]) for it in items]
            else:
                rows = [it[3][b] for it in items]
            when = "before" if run == 1 else "after"
            ax.semilogx(f[b], np.mean(rows, axis=0), color=N.COLORS[g], label=f"{g}, {when}", **styles[run])
    for ax, t in zip(axes, titles):
        N._style(ax)
        ax.axvspan(*SLOW_BAND, color=N.GRID, alpha=0.6, lw=0)
        ax.axvline(LOWPASS_HZ, color=N.INK2, lw=0.8, ls=":")
        ax.set_title(t, fontsize=9, color=N.INK)
        ax.set_xlabel("Frequency (Hz)", fontsize=9, color=N.INK)
    axes[0].set_ylabel("Share of the power (f x PSD, scaled)", fontsize=9, color=N.INK)
    axes[2].set_ylabel("Coherence", fontsize=9, color=N.INK)
    axes[2].legend(frameon=False, fontsize=8, labelcolor=N.INK)
    fig.suptitle(
        "NREM spectra, mean over mice with good albumin. Grey band: 0.01-0.05 Hz (the NE rhythm); "
        f"dotted: {LOWPASS_HZ:g} Hz low-pass used for the albumin measures",
        fontsize=10, color=N.INK,
    )  # fmt: skip
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_example(ne, alb, fs, scores, title, path, span_s=600):
    """NE and slow albumin through the 10 min with the most NREM + MA, with NE peaks and albumin dips."""
    slow = slow_albumin(alb, fs)
    nrem = S.nrem_ma_mask(scores)
    starts = np.arange(S.START_BLANK_S, len(scores) - span_s, 30)
    t0 = int(starts[np.argmax([nrem[s : s + span_s].sum() for s in starts])])
    i0, i1 = int(t0 * fs), int((t0 + span_s) * fs)
    t = np.arange(i0, i1) / fs
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 5), sharex=True, constrained_layout=True)
    for ax in (a1, a2):
        N._style(ax)
        ax.yaxis.grid(False)
        for code, color in ((S.REM, "#f3d9ec"), (S.WAKE, "#fbecc8")):
            for s, e in S.bouts(scores, code):
                if e > t0 and s < t0 + span_s and (code == S.REM or e - s > S.MA_MAX_S):
                    ax.axvspan(max(s, t0), min(e, t0 + span_s), color=color, lw=0)
    pk, _, _, _ = N.nrem_peaks(ne, fs, scores, N.MIN_PROM)
    dip, _, _, _ = N.nrem_peaks(-slow, fs, scores, DIP_PROM)
    pk, dip = pk[(pk >= i0) & (pk < i1)], dip[(dip >= i0) & (dip < i1)]
    a1.plot(t, ne[i0:i1], color=N.INK, lw=0.8)
    a1.scatter(pk / fs, ne[pk], s=22, color=N.COLORS["SNI"], zorder=3, label="NE peak")
    a1.set_ylabel("NE (% dF/F)", fontsize=9, color=N.INK)
    a2.plot(t, fast(alb, fs)[i0:i1], color=N.GRID, lw=0.8, label="albumin, slow drift removed")
    a2.plot(t, slow[i0:i1], color=N.INK, lw=1, label=f"the same, below {LOWPASS_HZ:g} Hz")
    a2.scatter(dip / fs, slow[dip], s=22, color=N.COLORS["Sham"], zorder=3, label="albumin dip")
    a2.set_ylabel("Albumin (% dF/F)", fontsize=9, color=N.INK)
    a2.set_xlabel("Time (s)", fontsize=9, color=N.INK)
    for ax in (a1, a2):
        ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=3, labelcolor=N.INK)
    fig.suptitle(title, fontsize=10, color=N.INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_sensitivity(df, path, drop=()):
    fig, ax = plt.subplots(figsize=(5.2, 4.2), constrained_layout=True)
    N._style(ax)
    for g in ("Sham", "SNI"):
        means, sems = [], []
        for p in SENS_PROMS:
            w = N.change_table(df, f"alb_dip_rate_{p}", drop)
            c = w.loc[w.group == g, "change"]
            means.append(c.mean())
            sems.append(c.std(ddof=1) / np.sqrt(len(c)))
        means, sems = np.array(means), np.array(sems)
        ax.fill_between(SENS_PROMS, means - sems, means + sems, color=N.COLORS[g], alpha=0.15, lw=0)
        ax.plot(SENS_PROMS, means, color=N.COLORS[g], lw=2, marker="o", ms=5, mec="white", mew=1.5)
        ax.text(SENS_PROMS[-1] + 0.03, means[-1], g, color=N.INK, fontsize=9, va="center")
    ax.axhline(0, color=N.INK2, lw=0.8)
    ax.axvline(DIP_PROM, color=N.INK2, lw=0.8, ls=":")
    ax.set_xlim(SENS_PROMS[0] - 0.05, SENS_PROMS[-1] + 0.2)
    ax.set_xlabel("Dip prominence threshold (% dF/F)", fontsize=9, color=N.INK)
    ax.set_ylabel(
        "Change in albumin dip rate, after - before\n(dips/min, mean +- SEM)", fontsize=9, color=N.INK
    )
    ax.set_title("Good albumin only", fontsize=9, color=N.INK)
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


def fig_with_ne(df, path):
    """Per recording: share of albumin dips with an NE peak, against chance; and dip rate vs. NE peak rate."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4), constrained_layout=True)
    for ax in (a1, a2):
        N._style(ax)
    for r in df.itertuples():
        poor = (r.mouse, r.run) in S.POOR_ALB
        kw = dict(s=26, zorder=3, linewidth=1, color="white" if poor else N.COLORS[r.group])
        kw["edgecolor"] = N.COLORS[r.group] if poor else "white"
        a1.scatter(r.dip_with_ne_chance, r.dip_with_ne, **kw)
        a2.scatter(r.ne_peak_rate, r.alb_dip_rate, **kw)
    for ax, lo, hi in ((a1, 0, 1), (a2, 0.5, 2.2)):
        ax.plot([lo, hi], [lo, hi], color=N.INK2, lw=0.8, ls="--")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
    a1.set_xlabel("Expected by chance (NE peak times shifted)", fontsize=9, color=N.INK)
    a1.set_ylabel(f"Albumin dips with an NE peak within {MATCH_S:g} s", fontsize=9, color=N.INK)
    a1.set_title(
        "Albumin dips come with an NE peak about 3 times as often as by chance", fontsize=9, color=N.INK
    )
    a2.set_xlabel("NE peaks per min of NREM (1.5 %)", fontsize=9, color=N.INK)
    a2.set_ylabel(f"Albumin dips per min of NREM ({DIP_PROM} %)", fontsize=9, color=N.INK)
    a2.set_title("Albumin dips vs. NE peaks, per recording", fontsize=9, color=N.INK)
    fig.suptitle(
        "Each dot one recording. Blue: sham; orange: SNI; hollow: poor albumin; dashed: equal",
        fontsize=10, color=N.INK,
    )  # fmt: skip
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=S.DATA)
    ap.add_argument("--out", type=Path, default=Path("results/albumin_oscillations"))
    ap.add_argument("--fig", type=Path, default=Path("figures/albumin_oscillations"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.fig.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)

    rows, spectra, example = [], {}, None
    for mouse, run in sorted(S.SESSIONS, key=lambda k: (k[1], k[0])):
        ne, fs, scores = S.load_session(mouse, run, args.data)
        alb, _ = S.load_albumin(mouse, run)
        r, sp = recording_measures(ne, alb, fs, scores, rng)
        rows.append(
            dict(mouse=mouse, group=S.GROUP[mouse], run=run, poor_albumin=(mouse, run) in S.POOR_ALB, **r)
        )
        if (mouse, run) not in S.POOR_ALB:
            spectra.setdefault((S.GROUP[mouse], run), []).append(sp)
        if (mouse, run) == (3, 1):
            example = (ne, alb, fs, scores)
    df = pd.DataFrame(rows)
    df.to_csv(args.out / "per_recording.csv", index=False, float_format="%.5g")

    good = df[~df.poor_albumin]
    lines = [
        "NREM albumin oscillations: SNI vs. sham, change from before surgery (run 1) to 30 days after (run 2).",
        "One value per mouse per run. Welch t and Mann-Whitney U (exact) on the change; paired t within group.",
        "p-values are uncorrected. Generated by albumin_oscillations.py.",
        "",
        "Albumin vs. NE in NREM, per recording (good albumin, n = %d):" % len(good),
        f"  coherence 0.01-0.05 Hz: {good.coh_slow.min():.2f}-{good.coh_slow.max():.2f} "
        f"(median {good.coh_slow.median():.2f}); 0.1-0.3 Hz: {good.coh_fast.min():.2f}-{good.coh_fast.max():.2f} "
        f"(median {good.coh_fast.median():.2f})",
        f"  dips with an NE peak within {MATCH_S:g} s: {good.dip_with_ne.min():.2f}-{good.dip_with_ne.max():.2f} "
        f"(median {good.dip_with_ne.median():.2f}); by chance {good.dip_with_ne_chance.min():.2f}-"
        f"{good.dip_with_ne_chance.max():.2f} (median {good.dip_with_ne_chance.median():.2f})",
        f"  NE peaks with an albumin dip within {MATCH_S:g} s: {good.ne_with_dip.min():.2f}-{good.ne_with_dip.max():.2f} "
        f"(median {good.ne_with_dip.median():.2f}); by chance {good.ne_with_dip_chance.min():.2f}-"
        f"{good.ne_with_dip_chance.max():.2f} (median {good.ne_with_dip_chance.median():.2f})",
        f"  albumin dips / NE peaks per min: median ratio {np.median(good.alb_dip_rate / good.ne_peak_rate):.2f} "
        f"(range {np.min(good.alb_dip_rate / good.ne_peak_rate):.2f}-{np.max(good.alb_dip_rate / good.ne_peak_rate):.2f})",
        "  albumin 0.1-0.3 Hz RMS (% dF/F), median (range) over recordings: "
        + ", ".join(
            f"{st} {good[f'alb_fast_rms_{st}'].median():.2f} ({good[f'alb_fast_rms_{st}'].min():.2f}-"
            f"{good[f'alb_fast_rms_{st}'].max():.2f})"
            for st in ("nrem", "rem", "wake")
        )
        + f"; REM / NREM per recording {np.nanmin(good.alb_fast_rms_rem / good.alb_fast_rms_nrem):.2f}-"
        f"{np.nanmax(good.alb_fast_rms_rem / good.alb_fast_rms_nrem):.2f}, wake / NREM "
        f"{np.nanmin(good.alb_fast_rms_wake / good.alb_fast_rms_nrem):.2f}-"
        f"{np.nanmax(good.alb_fast_rms_wake / good.alb_fast_rms_nrem):.2f}",
        f"  albumin slow SD in NREM (% dF/F): {good.alb_slow_amp.min():.2f}-{good.alb_slow_amp.max():.2f}; "
        f"dip size: {good.alb_dip_size.min():.2f}-{good.alb_dip_size.max():.2f}",
        "",
    ]
    poor = sorted(S.POOR_ALB)
    stat_rows = []
    for label, drop in (("all recordings", ()), ("without poor albumin " + str(poor), poor)):
        lines.append(f"== {label}")
        lines.append(
            f"{'measure':<16}{'nSNI':>5}{'nSham':>6}{'SNI chg':>10}{'Sham chg':>10}{'diff':>10}"
            f"{'Welch p':>9}{'MWU p':>8}{'SNI pair p':>11}{'Sham pair p':>12}"
        )
        for meas in [*MEASURES, *[f"alb_dip_rate_{p}" for p in SENS_PROMS]]:
            c = N.compare(N.change_table(df, meas, drop))
            stat_rows.append(dict(subset=label, measure=meas, **c))
            lines.append(
                f"{meas:<16}{c['n_sni']:>5}{c['n_sham']:>6}{c['sni_change']:>10.4g}{c['sham_change']:>10.4g}"
                f"{c['diff']:>10.4g}{c['welch_p']:>9.3f}{c['mwu_p']:>8.3f}{c['sni_paired_p']:>11.3f}"
                f"{c['sham_paired_p']:>12.3f}"
            )
        lines.append("")
    lines.append("Group means (sd) per run, without poor albumin:")
    for meas in MEASURES:
        mean, sd = N.group_summary(good, meas)
        cells = "  ".join(
            f"{g} r{r}: {mean[(g, r)]:.3g} ({sd[(g, r)]:.2g})" for g in ("Sham", "SNI") for r in (1, 2)
        )
        lines.append(f"  {meas:<16}{cells}")
    pd.DataFrame(stat_rows).to_csv(args.out / "stats.csv", index=False, float_format="%.5g")
    (args.out / "stats_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    N.fig_paired(df, args.fig / "paired_measures", MEASURES, S.POOR_ALB, TITLE)
    fig_spectra(spectra, args.fig / "spectra")
    fig_sensitivity(df, args.fig / "threshold_sensitivity", poor)
    fig_with_ne(df, args.fig / "dips_and_ne_peaks")
    if example is not None:
        fig_example(
            *example, "Example: mouse 3 before surgery, the 10 min with the most NREM", args.fig / "example"
        )


if __name__ == "__main__":
    main()
