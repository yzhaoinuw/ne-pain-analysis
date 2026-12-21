"""What the recordings hold and what they look like (the data overview; reports/data_overview.md).

Per recording used (sessions.SESSIONS): date and start time, scored and NE length, and, over the part with
NE, time in each sleep state, microarousals (sessions.ma_mask), NREM->REM transitions and the NE spread in
NREM. Also one figure per run with every mouse's NE through the whole recording over its sleep scoring.
Describes only; no group comparisons.

Start time is the recording PC's local clock, from the TDT block's file name (`..._Subject1-YYMMDD-HHMMSS.tsq`).
The tank header holds the same moment in UTC (two hours earlier in May, one in March).
Usage: python data_overview.py
"""

import argparse
import warnings
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import sessions as S

INK, INK2 = "#1f1f1f", "#6b6b6b"
REM_SHADE, WAKE_SHADE = "#f3d9ec", "#fbecc8"
REM_LONG_S = 90  # Tina's minimum REM episode for her NREM->REM transition traces
RUN_NAME = {1: "before surgery", 2: "30 days after surgery"}


def tank_start(tank, data):
    """Local start time of the TDT block, from its file name."""
    (tsq,) = (Path(data) / tank).glob("*.tsq")
    return datetime.strptime("-".join(tsq.stem.split("-")[-2:]), "%y%m%d-%H%M%S")


def sleep_counts(scores):
    """Minutes per state, microarousals, and REM episodes entered from NREM (all, and >= REM_LONG_S)."""
    scores = np.asarray(scores)
    ma = S.ma_mask(scores)
    rem = S.bouts(scores, S.REM)
    from_nrem = np.array([s > 0 and scores[s - 1] == S.NREM for s, _ in rem], bool)
    lens = rem[:, 1] - rem[:, 0] if len(rem) else np.array([])
    nrem_min = (scores == S.NREM).sum() / 60
    n_ma = len(S.bouts(ma.astype(int), 1))
    return dict(
        scored_min=(scores >= 0).sum() / 60,
        unscored_min=(scores < 0).sum() / 60,
        wake_min=((scores == S.WAKE) & ~ma).sum() / 60,
        ma_min=ma.sum() / 60,
        nrem_min=nrem_min,
        rem_min=(scores == S.REM).sum() / 60,
        n_ma=n_ma,
        ma_per_h_nrem=n_ma / (nrem_min / 60) if nrem_min else np.nan,
        n_nrem_rem=int(from_nrem.sum()),
        n_nrem_rem_long=int((from_nrem & (lens >= REM_LONG_S)).sum()),
    )


def recording_row(mouse, run, data):
    ne_raw, fs, scores = S.load_recording(S.scored_file(mouse, run, data))
    ne, _, _ = S.load_session(mouse, run, data)
    sec = (np.arange(len(ne)) / fs).astype(int)
    nrem_ma = S.nrem_ma_mask(scores)[np.minimum(sec, len(scores) - 1)] & (sec < len(scores))
    tank, fiber = S.TANKS[(mouse, run)]
    start = tank_start(tank, data)
    with_ne = scores[: int(np.flatnonzero(np.isfinite(ne_raw))[-1] / fs) + 1]
    row = dict(
        mouse=mouse, group=S.GROUP[mouse], run=run, session=S.SESSIONS[(mouse, run)][0].split("/")[-1],
        tank=tank.split("/")[-1], fiber=fiber, date=start.date().isoformat(), start=start.strftime("%H:%M"),
        scoring_min=len(scores) / 60, ne_min=np.isfinite(ne_raw).sum() / fs / 60, analysed_ne_min=np.isfinite(ne).sum() / fs / 60,
        **sleep_counts(with_ne),
        ne_sd_nrem=np.nanstd(ne[nrem_ma]),
        tina_note=S.SESSIONS[(mouse, run)][1],
    )  # fmt: skip
    return row, (ne_raw, fs, scores)


def fig_ne(traces, run, path):
    keys = sorted(k for k in traces if k[1] == run)
    fig, axes = plt.subplots(len(keys), 1, figsize=(12, 1.25 * len(keys) + 0.6), sharex=True)
    for ax, (mouse, _) in zip(axes, keys):
        ne, fs, scores = traces[(mouse, run)]
        for code, color in ((S.REM, REM_SHADE), (S.WAKE, WAKE_SHADE)):
            for s, e in S.bouts(scores, code):
                if e - s > S.MA_MAX_S or code == S.REM:
                    ax.axvspan(s / 60, e / 60, color=color, lw=0)
        sec = int(len(ne) / fs)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN seconds after the photometry stops
            n1 = np.array([np.nanmean(ne[int(i * fs) : int((i + 1) * fs)]) for i in range(sec)])
        ax.plot(np.arange(sec) / 60, n1, color=INK, lw=0.5)
        if (mouse, run) in S.CUT_AFTER_S:
            ax.axvline(S.CUT_AFTER_S[(mouse, run)] / 60, color=INK2, lw=1, ls="--")
            ax.text(S.CUT_AFTER_S[(mouse, run)] / 60, 0.95, "optical step: cut here ", transform=ax.get_xaxis_transform(), ha="right",
                    fontsize=7, color=INK2, va="top")  # fmt: skip
        lo, hi = np.nanpercentile(n1[S.START_BLANK_S :], [0.2, 99.8])
        ax.set_ylim(lo - 1, hi + 1)
        note = "\n(noisy)" if (mouse, run) in S.NOISY_NE else ""
        ax.set_ylabel(
            f"M{mouse}\n{S.GROUP[mouse]}{note}", fontsize=8, color=INK, rotation=0, ha="right", va="center"
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7, colors=INK2, labelcolor=INK)
    t_end = max(np.flatnonzero(np.isfinite(traces[k][0]))[-1] / traces[k][1] for k in keys) / 60
    axes[-1].set_xlim(-2, t_end + 2)  # scoring runs on past the photometry in two recordings
    axes[-1].set_xlabel("Time from the start of the recording (min)", fontsize=9, color=INK)
    fig.suptitle(
        f"NE dF/F (%), {RUN_NAME[run]}, 1-s means, scored trace as uploaded. "
        "Pink = REM, yellow = wake >= 15 s, white = NREM and microarousals",
        fontsize=10, color=INK,
    )  # fmt: skip
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=150)
    plt.close(fig)


def rng(s, fmt="{:.0f}"):
    return f"{fmt.format(s.min())}-{fmt.format(s.max())} (median {fmt.format(s.median())})"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=S.DATA)
    ap.add_argument("--out", type=Path, default=Path("results/data_overview"))
    ap.add_argument("--fig", type=Path, default=Path("figures/data_overview"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.fig.mkdir(parents=True, exist_ok=True)
    rows, traces = [], {}
    for mouse, run in sorted(S.SESSIONS, key=lambda k: (k[1], k[0])):
        row, tr = recording_row(mouse, run, args.data)
        rows.append(row)
        traces[(mouse, run)] = tr
    df = pd.DataFrame(rows)
    df.to_csv(args.out / "per_recording.csv", index=False, float_format="%.4g")

    lines = [
        "Data overview: the recordings used, one per mouse per run. Describes only; no group comparisons.",
        "Generated by data_overview.py. Per recording: results/data_overview/per_recording.csv.",
        "",
        f"Mice: {df.mouse.nunique()} ({(df[df.run == 1].group == 'SNI').sum()} SNI, "
        f"{(df[df.run == 1].group == 'Sham').sum()} sham); recordings: {len(df)}.",
    ]
    for run in (1, 2):
        d = df[df.run == run]
        lines += [
            "",
            f"== run {run}, {RUN_NAME[run]}",
            f"dates: {', '.join(sorted(d.date.unique()))}; start times {d.start.min()}-{d.start.max()}",
            f"scoring length (min): {rng(d.scoring_min)}; unscored where NE exists (min): {rng(d.unscored_min, '{:.1f}')}",
            f"NE length (min): {rng(d.ne_min)}",
            f"% of scored time with NE: wake {rng(100 * d.wake_min / d.scored_min)}, "
            f"MA {rng(100 * d.ma_min / d.scored_min, '{:.1f}')}, NREM {rng(100 * d.nrem_min / d.scored_min)}, "
            f"REM {rng(100 * d.rem_min / d.scored_min, '{:.1f}')}",
            f"microarousals: {rng(d.n_ma)}; per hour of NREM {rng(d.ma_per_h_nrem)}",
            f"NREM->REM transitions: {rng(d.n_nrem_rem)}; with REM >= {REM_LONG_S} s: {rng(d.n_nrem_rem_long)}",
            f"NE SD in NREM + MA (% dF/F): {rng(d.ne_sd_nrem, '{:.2f}')}",
        ]
    short = df[df.ne_min < df.scoring_min - 5]
    lines += ["", "NE shorter than the scoring by > 5 min (photometry stopped first):"]
    lines += [
        f"  mouse {r.mouse} run {r.run}: NE {r.ne_min:.1f} min, scored {r.scoring_min:.1f} min"
        for r in short.itertuples()
    ]
    lines += ["", f"Fewest NREM->REM transitions with REM >= {REM_LONG_S} s:"]
    lines += [
        f"  mouse {r.mouse} run {r.run}: {r.n_nrem_rem_long} (all REM entries from NREM: {r.n_nrem_rem})"
        for r in df.nsmallest(3, "n_nrem_rem_long").itertuples()
    ]
    (args.out / "stats_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    for run in (1, 2):
        fig_ne(traces, run, args.fig / f"ne_run{run}")


if __name__ == "__main__":
    main()
