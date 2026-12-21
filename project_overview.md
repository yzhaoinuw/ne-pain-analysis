# Project Overview

This document orients a new agent (or human collaborator) to the codebase. It's the single most valuable artifact for getting useful work done quickly. Keep it current — when the active code path changes, update the relevant sections here.

## What This Repo Is

An analysis repo for Tina's fiber photometry + EEG/EMG experiments on **how sleep and pain alter norepinephrine (NE) oscillations** in mice. The PI (Maiken) asked for it in December 2026, after the glucose NE spectra work (`../GlucoseProjectFiberNE`). Tina has already analysed the data herself; the aim is to get more out of it.

The design and Tina's questions are in [Study Design](#study-design-tinas-answers-2026-12-09). Analysis is one top-level script per step of the plan in `treaty_docs/next_steps.md`, in Python 3.11 (numpy, scipy, pandas, matplotlib), as in the sister repos, which have reusable pieces: spectra (`../GlucoseProjectFiberNE/spectra/`), TDT extraction (`../GlucoseProjectFiberNE/extraction/`, MATLAB) and NE by sleep state (`../ne-sleep-state-analysis/ne_by_state.py`).

## Active Runtime Path

- [`sessions.py`](sessions.py): groups, the chosen recording per mouse and run (from Tina's overview), loading a `*_scored.mat`, bouts and the microarousal rule (wake bout <= 14 s between NREM). Every analysis script imports it.
- [`data_overview.py`](data_overview.py): per-recording facts (date and local start time from the TDT block file name, lengths, sleep amounts, microarousals, NREM→REM transitions, NE spread) and every recording's NE over its scoring, per run. Describes only; no group tests. Writes `results/data_overview/` and `figures/data_overview/`.
- [`ne_oscillations.py`](ne_oscillations.py): step 1, NREM NE oscillation rate, amplitude and regularity (Q3, Q7). Reproduces Tina's method (bouts joined, MATLAB `findpeaks` order: prominence before distance) next to ours (continuous trace, peaks in NREM or MA). Writes `results/ne_oscillations/` (`per_recording.csv`, `stats.csv`, `stats_summary.txt`) and `figures/ne_oscillations/`.
- [`albumin_oscillations.py`](albumin_oscillations.py): step 3, NREM albumin oscillations (Q1, Q7) on the slow albumin (5-min running mean removed, low-passed at 0.1 Hz): dip rate with a threshold sweep, dip size, SD, CV of dip intervals, dips coinciding with NE peaks against a time-shifted chance level, and NREM spectra and NE–albumin coherence. Reuses step 1's peak finder and stats. Writes `results/albumin_oscillations/` and `figures/albumin_oscillations/`.
- [`extract_albumin.py`](extract_albumin.py): step 2, albumin (red) and 405 from the TDT tanks onto the scored `ne` time base: ΔF/F against a 2nd-order polynomial baseline, then Tina's NE smoothing and ×100 downsampling. Checks the fiber per recording, repairs corrupted blocks. Writes `derived/albumin/M<mouse>_run<run>.npz` (gitignored; read with `sessions.load_albumin`), `results/albumin_extraction/extraction_check.csv` and QC figures.

## Repo Structure Map

```text
ne-pain-analysis/
|- AGENTS.md
|- CLAUDE.md                 # pointer to AGENTS.md
|- project_overview.md
|- README.md
|- sessions.py               # groups, chosen recording per mouse/run, loaders, MA rule
|- data_overview.py          # per-recording facts and NE traces, no comparisons
|- ne_oscillations.py        # step 1: NREM NE oscillations
|- extract_albumin.py        # step 2: albumin + 405 from the tanks -> derived/ (gitignored)
|- albumin_oscillations.py   # step 3: NREM albumin oscillations
|- results/, figures/        # outputs, tracked
|- reports/                  # living write-ups for the user, PI and Tina, one per question
|- tests/
|- data/                     # the recordings, gitignored (see User Data Expectations)
|- reference/                # Tina's material, gitignored: earlier figure, per-mouse overview (.docx), her MATLAB NE/spindle code
|- treaty_docs/
|  |- treaty_conventions.md
|  |- next_steps.md
|  |- work_log.md
|  |- work_log_archive/
|- .copier-answers.yml       # treaty template pin
```

## What Looks Active vs. Legacy

### Active / relevant now

- `sessions.py`, `ne_oscillations.py`, and [`data/`](data/) (read in place).

### Likely older or secondary

- None yet.

## Authored vs. Derived

### Authored — hand-edit these

- The Markdown docs, `sessions.py`, the analysis scripts and `tests/`.

### Derived — never hand-edit; regenerate instead

- [`.copier-answers.yml`](.copier-answers.yml): written by `treaty init` / `treaty update`.
- `results/` and `figures/`: written by the scripts; rerun the script instead of editing.
- In `data/`, the `*_scored.mat` and `*_FullHypno.mat` files were derived (by the experimenters, Nov 2026) from the TDT tanks and the Viewpoint hypnograms. We did not make them and have no script for them.

## Tests And Fixtures

`tests/test_ne_oscillations.py`: synthetic traces only (no data needed), covering the MATLAB peak order, the joining effect, the amplitude dependence of a fixed threshold, NaN tails and the MA rule.

## User Data Expectations

**Origin:** uploaded on 2026-12-03 to `/gpfs/fs3/archive/dkell12_lab/BrainFlowZZZ/Tina/FOR YUE/`, and moved here as `data/` on 2026-12-07 (a plain rename on the same filesystem; contents untouched). The rest of `BrainFlowZZZ/Tina/` is a 2023 midazolam miniscope vessel-pulsatility project (`.lif` movies, `skc_*.m` / `kasb_results.m`, a `readme.txt` about pulsatility) and is not part of this project.

**Layout:** `data/First run/` (March 2025, plus 2025-04-05) and `data/Second run/` (May 13–18, 2025). Each run has:

- `Tina_2FP_NE_Alb-<block>/<session>/`: a TDT Synapse tank (`.tev/.tsq/...`, `StoresListing.txt`), one session = **two mice on two fibers**. Stores at ~1017.3 Hz: fiber 1 = `465A` (NE), `405A` (isosbestic), `560B` (red, albumin); fiber 2 = `465C`, `405C`, `560D`. `560A`/`560C` are near zero (560 nm light read on the green detector) and can be ignored. `Tick` = 1 s ticks; `PtC0`/`Pu1/` = one sync pulse at start. No injection or stimulus markers.
- `EEG_EMG/<mouse>/`: Viewpoint/SleepScore files (`.bin` EEG/EMG/TTL at 512 Hz, `.exp` XML metadata, `.avi` video at 15 fps, `quantitatif*.xls` hourly sleep summaries), plus:
  - `M<id>_<run>_FullHypno.mat`: `FullHypno`, 1-s hypnogram in SleepScore codes (1 Wake, 2 NREM/SWS, 4 REM/PS, 0 unscored).
  - `M<id>_<run>_scored.mat`: sleep-scoring app format. `sleep_scores` (1 s; 0 Wake, 1 NREM, 2 REM, −1 unscored; equals `FullHypno` remapped, checked in all 26), `ne` (ΔF/F %, `ne_frequency` ≈ 10.172 Hz, already aligned to the EEG), `eeg`, `emg` (`eeg_frequency` ≈ 512 Hz), `video_name`, `video_start_time`, `num_class = 3`. `ne_standardized` is all NaN (unused placeholder).

**Fiber-to-mouse mapping:** in a session folder named `..._MouseX_MouseY...`, **MouseX is on fiber A and MouseY on fiber C**. Confirmed for all 22 chosen recordings (12 tanks) on 2026-12-09: NE rebuilt from the named fiber matches the scored `ne` at r ≥ 0.99 after removing slow trends, the other fiber at |r| ≤ 0.15. The two single-mouse sessions (`050425_Mouse3.2`, `080325_Mouse1_2`) are not used and unchecked.

**Sessions** (start time from `StoresListing.txt`):

| Run | Session folder | Fiber A | Fiber C | Start |
|---|---|---|---|---|
| 1 | `050325_Mouse3_Mouse1` | 3 | 1 | 2025-03-05 10:16 |
| 1 | `050325_Mouse9_Mouse5` | 9 | 5 | 2025-03-05 14:39 |
| 1 | `060325_Mouse13_Mouse11` | 13 | 11 | 2025-03-06 08:45 |
| 1 | `060325_Mouse17_Mouse15` | 17 | 15 | 2025-03-06 12:49 |
| 1 | `070325_Mouse9_2_Mouse23` | 9 (repeat) | 23 | 2025-03-07 08:45 |
| 1 | `070325_Mouse21_Mouse19` | 21 | 19 | 2025-03-07 12:45 |
| 1 | `080325_Mouse1_2` | 1 (repeat), fiber unchecked | | 2025-03-08 08:45 |
| 1 | `050425_Mouse3.2` | 3 (repeat), fiber unchecked | | 2025-04-05 08:45 |
| 2 | `Mouse3_Mouse1_130525` | 3 | 1 | 2025-05-13 08:46 |
| 2 | `Mouse9_Mouse5_140525` | 9 | 5 | 2025-05-14 08:45 |
| 2 | `Mouse11_Mouse13_150525` | 11 | 13 | 2025-05-15 08:54 |
| 2 | `Mouse15_Mouse17_160525` | 15 | 17 | 2025-05-16 08:50 |
| 2 | `Mouse19_Mouse21_170525` | 19 | 21 | 2025-05-17 08:50 |
| 2 | `Mouse23_Mouse11.2_180525` | 23 | 11 (repeat) | 2025-05-18 08:55 |

**Caveats found so far:**

- `ne` sits near 0 in every recording (mean −0.2 to +1.8 %). It is Tina's pipeline run on the whole tank from time 0 (rebuilt at r = 0.99–1.00; slow baselines differ where her 405 fit window differs), with NaN padding at the end to the EEG length.
- **Corrupted block** in `060325_Mouse13_Mouse11` at ~1546.2–1547 s (NaN, zeros, values up to ±1e37 in all stores). Tina's `ne` has no glitch there; `extract_albumin.py` masks and interpolates it.
- **Mouse 13 baseline: optical step** at 163.8 min in NE, albumin and 405 together; cut from there on (`sessions.CUT_AFTER_S`).
- **Albumin quality:** with slow drift removed, NREM albumin and 405 are anticorrelated in all 19 good recordings (r −0.26 to −0.61), as expected if blood absorbs the 405 light. In 9 day 30, 13 day 30 and 13 baseline the signature is absent or weak (+0.04, +0.02, −0.12): `sessions.POOR_ALB`. (Without removing the drift, 13 baseline looked reversed, +0.89, and some good recordings looked weak; don't use that version.) Tina rated 23 baseline albumin "not good", but it looks clean here (question to her).
- The first-run repeats `Mouse1_2` and `Mouse3_2` are about 4× noisier than the rest (`ne` SD ~11.6 vs. 1–5 %).
- First-run start times range from 08:45 to 14:39; all second-run sessions start ~08:50. Time of day may confound a run 1 vs. run 2 comparison.
- `Second run/EEG_EMG/Mouse5_140525` and `Mouse9_140525` have 5 h of EEG, but `ne` is NaN after 182.5 min (the photometry ran ~3 h).
- `First run/Tina_2FP_NE_Alb-250305-101641/050325_Mouse9_Mouse5/Mouse5.mat` is an older copy (May 2025) with empty `sleep_scores`; use `First run/EEG_EMG/Mouse5/` instead.
- The red channel (`560B`/`560D`) is fluorescent albumin, the lab's usual blood-volume tracer. In the two mice checked it rises ~2 % in REM while 465 falls ~5 %.
- Mac/Windows clutter (`.DS_Store`, `desktop.ini`, `cache/`, empty `.csv`/`.act` files) is left as uploaded.

## Practical Mental Model

1. [`README.md`](README.md)
2. This file's [User Data Expectations](#user-data-expectations)
3. [`treaty_docs/next_steps.md`](treaty_docs/next_steps.md)

## Study Design (Tina's answers, 2026-12-09)

From Tina's reply to the 2026-12-07 email; groups, usable recordings and her methods are in [her second reply](#groups-usable-recordings-and-tinas-methods-2026-12-09) below.

- **This is a new cohort**, not the data behind her earlier SNI finding. Same paradigm, plus the albumin channel and, later, a sleep deprivation run.
- **Pain model: spared nerve injury (SNI).** First run = baseline; second run = 30 days after the SNI surgery. A third run (sleep deprivation) will come after runs 1 and 2 are compared; details to follow.
- **Sleep was rescored** (by Klaudia, per the overview) with our sleep-scoring app, which fixed many errors in the older scoring. The `*_scored.mat` files are that rescoring.
- **Albumin: yes.** Her main question is whether altered NE dynamics in chronic pain go with altered vascular dynamics or disrupted NE-vascular coupling, which might explain the impaired glymphatic function seen in these mice.
- **Her earlier cohort** (figure kept locally, not in git: `reference/tina_prior_cohort_sni_vs_sham_ne_sleep_fig.png`): GRAB-NE2m in mPFC, SHAM vs. SNI groups, recorded at baseline (day −2) and days 5, 15 and 30. Sleep amounts are shown at every time point, but the NE panels (oscillations, transitions) only at day 30, SNI vs. sham: the figure doesn't show whether NE differed at baseline. At day 30, SNI mice had larger NE swings around NREM→REM, NREM→MA and NREM→Wake transitions (traces aligned to the NE trough), and NREM NE oscillations of higher frequency (~0.046 vs. 0.016 periods/s) and amplitude (~4.5 vs. 1.6 % ΔF/F), with peak-to-trough amplitude and peak-to-peak period. Sleep amounts and EEG spectra did not differ.

**Tina's questions** (Q-numbers are used in the plan in `treaty_docs/next_steps.md`):

1. Are albumin oscillations altered in amplitude and frequency?
2. Is the NE-albumin correlation altered in SNI mice?
3. Can we reproduce the higher NE oscillation amplitude and frequency in NREM?
4. Does the time lag between NE and albumin oscillations change?
5. Do larger NE oscillations go with larger or smaller vascular responses in SNI mice?
6. How do NE and albumin change across NREM→REM, NREM→MA and NREM→Wake transitions?
7. Are NE and albumin oscillations less regular in SNI mice?
8. Are NE peaks more likely to be followed by microarousals or awakenings in SNI mice?
9. Is the relationship between NE oscillations and sleep spindles altered?

She also asked for our own ideas for further analyses.

**Found in the data (2026-12-09):** the scoring has only Wake/NREM/REM, so microarousals (MA) have to be defined as short wake bouts inside NREM. Each recording has 70–170 wake bouts of ≤ 15 s between NREM bouts, but only 3–19 NREM→REM transitions (3 in mouse 5, first run), so per-mouse REM-transition averages will be noisy.

### Groups, usable recordings and Tina's methods (2026-12-09)

From her second reply, her per-mouse overview (`reference/tina_recording_overview_per_mouse.docx`; only page 1, the quality table, matters; the rest is trace screenshots per mouse) and her MATLAB code (`reference/tina_NE_and_spindle_analysis.m`).

- **Groups:** SNI = mice 1, 3, 5, 9, 11; sham = 13, 15, 17, 19, 21, 23. So the design is group × run (5 vs. 6 mice), and the pain effect is the run 2 − run 1 change in SNI compared with sham.
- **Which session per mouse** (her ratings; we pick one session per mouse per run):

  | Mouse | Group | Run 1 | Run 2 |
  |---|---|---|---|
  | 1 | SNI | `Mouse1` (EEG "strange spectrogram", careful); `Mouse1_2` has no NE/albumin | `Mouse1_130525` (EEG okay) |
  | 3 | SNI | `Mouse3`; `Mouse3_2` has no NE/albumin | `Mouse3_130525` (EEG okay) |
  | 5 | SNI | `Mouse5` (EEG "not great, usable") | `Mouse5_140525` (photometry stops ~10947 s) |
  | 9 | SNI | `Mouse9_2`; `Mouse9` has no usable EEG | `Mouse9_140525`: NE and albumin very noisy ("better not use if n is enough"), stops ~10947 s |
  | 11 | SNI | `Mouse11` (albumin a little noisy) | `Mouse11.2_180525` all good (use the 2025-05-18 `.exp`); `Mouse11_150525` has noisy albumin |
  | 13 | sham | good | NE "okay", albumin noisy |
  | 15, 17, 21 | sham | good | good |
  | 19 | sham | good | NE "looks a bit different" |
  | 23 | sham | albumin not good; EEG okay | good |

  The overview also covers sleep deprivation sessions (baseline, R1, R2 for mice 1, 1_2, 5, 9, 11, 19, 21, 23; no photometry in the 21 and 23 baselines). That data is not in `data/` yet.
- **Microarousal (MA):** a wake bout shorter than 15 s; the app's MA class was not used. With 1-s scoring that means ≤ 14 s.
- **Her NE processing:** ΔF/F against a 405 fit over a chosen window (`mouse{7}:mouse{8}`, not given), smoothed with a 1000-sample moving average (`filtfilt`, ~1 s at 1017 Hz), detrended, and downsampled ×100. **The scored `ne` is that trace:** its spectrum has deep nulls at exactly 1.017 and 2.035 Hz, the moving-average signature, and its rate is 1017.25/100. Its small leftover slope suggests it was detrended over the whole tank before being cut to the EEG.
- **Her NREM oscillation measures (Q3):** all NREM bouts joined end to end, then MATLAB `findpeaks` with `MinPeakDistance` 10 s and `MinPeakProminence` 1.5 (% ΔF/F). Rate = peaks per second of NREM. Amplitude = 90th − 10th percentile per NREM bout, averaged over bouts. No minimum bout length. Joining bouts can create false peaks at the joins (her code says so).
- **Her transition traces (Q6):** the time points were picked by hand from the NE trace (start of the NE rise or fall); ±60 s around each. REM episodes had to last ≥ 90 s.
- **Her spindle detector (Q9):** 3rd-order Butterworth 8–15 Hz, squared, 0.25-s moving average, threshold 0.8 × SD of the smoothed power over the whole recording, events of 0.5–10 s. Not restricted to NREM. The helper functions (`TriggerPoints`, `TriggerPointsEnd`, `PairEvents`) were not sent, but are simple to rewrite.
- **EEG channel (checked 2026-12-09):** all 26 `.exp` files have only three channels switched on: `EMG`, `EEGFP`, `TTL`. `EEG2` and `EEG3` are listed in the setup but not recorded. The `.bin` holds those three as interleaved little-endian uint16. The scored `eeg` is channel 2 (`EEGFP`) and the scored `emg` is channel 1, in all 26 (cross-correlation r ≈ 1.0; 0.74–0.96 in first-run 17 and 9_2 and second-run 9; the offset equals the trimmed start). So her `Data(2,:)` is `EEGFP`, not `EEG2`, in these files, and it is the only EEG channel for spindles.

## Questions Worth Clarifying Later

Answered on 2026-12-09 (above): design, groups, usable sessions, MA definition, her methods. Still open:

1. **The 405 fit window** (`mouse{7}:mouse{8}`) behind the scored `ne`. Only matters if we re-extract NE from the tanks alongside albumin.
2. **Where `EEGFP` sits** (frontal–parietal?), and whether her 2025 script's recordings had EEG2 enabled. Reported to her as part of the channel answer.
3. **What looks wrong in first-run M1's EEG.** Her screenshot shows EEG larger in wake than in NREM, the reverse of normal.

Held back on purpose (don't change the method): sex/genotype, why the two May 14 EEG files run 5 h.
