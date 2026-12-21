# ne-pain-analysis

Analysis of norepinephrine (NE) oscillations across sleep states in mice, and how pain changes them. The data are fiber photometry (GRAB-NE, plus a red fluorescent albumin channel) recorded together with EEG/EMG sleep scoring. Experiments by Tina; the analysis was requested by the PI (Maiken) in December 2026 to "drag more out of" data Tina has already analysed.

**Status (2026-12-21):** NREM NE oscillations and the albumin signal are analysed; the write-ups are in [`reports/`](reports/README.md). Run 1 is before surgery, run 2 is after spared nerve injury (SNI) or sham surgery (surgery dates are not in the data). Her questions and the plan: [`project_overview.md`](project_overview.md#study-design-tinas-answers-2026-12-09), [`treaty_docs/next_steps.md`](treaty_docs/next_steps.md).

## Data

The recordings are in `data/` (37 GB, gitignored; never pushed). **They were moved here on 2026-12-07 from `/gpfs/fs3/archive/dkell12_lab/BrainFlowZZZ/Tina/FOR YUE/`**, where they had been uploaded on 2026-12-03. The inside of the folder is unchanged. The rest of `BrainFlowZZZ/Tina/` (and its `readme.txt`) belongs to an unrelated 2023 midazolam miniscope vessel-pulsatility project, not this one.

```text
data/
|- First run/                          # March 2025 (+ one session on 2025-04-05)
|  |- Tina_2FP_NE_Alb-250305-101641/   # TDT Synapse tanks, one folder per session (2 mice per session)
|  |- EEG_EMG/<mouse>/                 # Viewpoint EEG/EMG/video + hypnogram + ready-made *_scored.mat
|- Second run/                         # May 2025, same mice
   |- Tina_2FP_NE_Alb-250513-074622/
   |- EEG_EMG/<mouse>_<ddmmyy>/
```

- 11 mice (1, 3, 5, 9, 11, 13, 15, 17, 19, 21, 23), recorded in both runs, about 3 h each in the light phase. 26 recordings in all, including 4 within-run repeats.
- Each `EEG_EMG/<mouse>/*_scored.mat` is already in the sleep-scoring app format: `ne` (ΔF/F %, ~10.17 Hz), `sleep_scores` (1 s; 0 Wake, 1 NREM, 2 REM), `eeg`, `emg` (~512 Hz).
- Full description, the fiber-to-mouse mapping and data caveats: [`project_overview.md`](project_overview.md#user-data-expectations).

## Repo

Code and docs only for now. Start at [`AGENTS.md`](AGENTS.md) (agents) or [`project_overview.md`](project_overview.md) (people); [`background.md`](background.md) explains the biology and methods in plain terms. Sister repos: `GlucoseProjectFiberNE` (NE oscillation spectra) and `ne-sleep-state-analysis` (NE level by sleep state).
