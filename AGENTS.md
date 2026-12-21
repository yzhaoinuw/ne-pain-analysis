# Guidelines and Tips for Agents

This file is the first thing any agent (Claude, Codex, or other) should read when joining a session on this repo. It defines the runtime, the common tasks, the conventions, and the project-specific reminders.

**Keep this file lean — aim for under 150 lines.** It is a quick-reference map, not a manual: when a topic needs more than a few tight lines, put the detail in the doc it points to and link there instead of growing this file. Generic treaty mechanics already live in [`treaty_docs/treaty_conventions.md`](treaty_docs/treaty_conventions.md); keep this file for the answers specific to *this* project.

## Startup Rule

At the beginning of a new chat or agent session for this project, read this file first and do not automatically read every markdown file in the repository. Use the [Documentation](#documentation) map below to decide which other files are relevant to the current task.

## Runtime Environment

When running code, tests, or the application for this repository, use:

- **Python:** the conda env `glucose_ne_spectra` (Python 3.11: numpy, scipy, pandas, matplotlib, statsmodels, pytest, black), shared with the sister repos `GlucoseProjectFiberNE` and `ne-sleep-state-analysis`. Or call `~/.conda/envs/glucose_ne_spectra/bin/python` directly. Don't use the cluster's base Python (3.7, no numpy).
- **Reading raw TDT tanks:** the `tdt` package is not in that env. Either `pip install --target <dir> tdt` (then delete the `numpy*` it pulls into `<dir>`, or it shadows the env's) and pass `--tdt-lib <dir>`, or use the MATLAB reader vendored in `../GlucoseProjectFiberNE/extraction/tdt/`. Store names come back with a leading underscore (`blk.streams._465A`). One tank (~1.4 GB) reads in 15–60 s.
- **Git:** RHEL 9 nodes have no system git; `module load git/2.50.1`.
- **Treaty CLI:** its own venv, `~/.local/venvs/treaty/bin/treaty`.

Typical startup:

```
module load git/2.50.1
module load miniforge3/25.11.0-1 && conda activate glucose_ne_spectra
```

If `conda activate` complains about `conda init` (non-interactive shells), call the env's Python by its full path instead.

After activation, use that environment for commands such as the verification command below, the app launch, import checks, and one-off scripts.

## Common Tasks

Short recipes for the things you'll usually do in a session.

Data overview (~15 s; writes `results/data_overview/` and `figures/data_overview/`; feeds `reports/data_overview.md`):

```
python data_overview.py
```

NREM NE oscillations (step 1; ~20 s; writes `results/ne_oscillations/` and `figures/ne_oscillations/`, both tracked):

```
python ne_oscillations.py
python -m pytest -q tests
```

Write-ups are living reports in `reports/`, one per question (index: `reports/README.md`): follow the `analysis-reports` skill (`../minimalistic-writing-skills/skills/analysis-reports/SKILL.md`). Peak rates are per minute of NREM.

NREM albumin oscillations (step 3; ~10 s; needs `derived/albumin/` from step 2; writes `results/albumin_oscillations/` and `figures/albumin_oscillations/`):

```
python albumin_oscillations.py
```

Albumin from the raw tanks (step 2; ~5 min; writes `derived/albumin/` (gitignored), `results/albumin_extraction/`, `figures/albumin_extraction/`). Needs `tdt` (see Runtime Environment); rerun only if the extraction changes:

```
python extract_albumin.py --tdt-lib <dir with the tdt package>
```

Which recording to use per mouse and run lives in `sessions.py`; change it there, not per script.

Verify the repo is in good shape — the CI-equivalent check:

```
~/.local/venvs/treaty/bin/treaty validate .
```

Pre-flight checklist before committing:

- `black -l 110 --check *.py tests` (the sister repos' setting) and `python -m pytest -q tests`. If a script changed, rerun it and check that its `stats_summary.txt` changed only where you meant it to.
- Verification is green: `~/.local/venvs/treaty/bin/treaty validate .`
- `git status` shows nothing from `data/` and no data files (`.mat`, `.tev`, `.bin`, `.avi`, …) staged; see `.gitignore`.
- A new `treaty_docs/work_log.md` entry records the decisions made and the verification commands actually run — see [When To Update Treaty Docs](#when-to-update-treaty-docs).

## When To Update Treaty Docs

At the end of any substantive work session, prepend an entry to `treaty_docs/work_log.md` and bring `treaty_docs/next_steps.md` in line with it — unless the user asks you not to document it, says it is off the book, or the exchange was clearly trivial.

The rule that decides what goes in: **the work log records decisions about the project, not the content of the work produced.** The work itself is already in version control; the reasoning behind it is not. See [Work Log Discipline](treaty_docs/treaty_conventions.md#work-log-discipline) for what counts as substantive, what to skip, and how an entry is structured.

## Branch Handoff Discipline

Before switching away from an experimental or feature branch, fully resolve the work on that branch: confirm it holds all intended changes, that they are committed, and whether the user expects them merged, pushed, or intentionally parked.

Do not switch to the integration branch (`main`) or start new work elsewhere while important experimental-branch changes are only local, unmerged, or unverified. Pre-switch checks and the recovery procedure: [Branch Handoff](treaty_docs/treaty_conventions.md#branch-handoff).

## Updating The Treaty

Pulling upstream treaty refinements into this project is a maintainer's call — only do it when asked, and note it is distinct from updating `treaty_docs/work_log.md` / `treaty_docs/next_steps.md` content (above).

`treaty diff` shows this project's section-level drift from the template version it is pinned to; `treaty update --dry-run` previews the merge; `treaty update` applies it as a three-way merge and can leave conflict markers to resolve. Procedure: [Updating The Treaty](treaty_docs/treaty_conventions.md#updating-the-treaty).

## Documentation

Read these documents only as needed. The map below names each file and when it's worth opening.

- `treaty_docs/treaty_conventions.md` — the generic treaty mechanics: work-log criteria and structure, dated-entry and rotation rules, branch handoff, and how `treaty update` behaves. Maintained upstream — prefer not to edit it.
- `treaty_docs/work_log.md` and `treaty_docs/work_log_archive/` — recent implementation history, decisions, experiment outcomes, and verification breadcrumbs. Default to reading the two most recent dated entries; find anchors with `rg -n '^## [0-9]{4}-[0-9]{2}-[0-9]{2}' treaty_docs/work_log.md`.
- `treaty_docs/next_steps.md` — unfinished work from previous sessions. The "Currently Hot" pointer at the top names the active threads; read it first.
- `project_overview.md` — codebase structure, for onboarding or when a task touches an unfamiliar area. "What Looks Active vs. Legacy" and "Authored vs. Derived" are the two maps to check before editing anything.
- `background.md` — plain-terms biology and methods cheatsheet (SNI, NE/LC, sleep scoring, photometry, albumin, design). For explaining the project, or when a domain term is unclear; add new background there, not here.
- `README.md` — user-facing setup, packaging, usage, and input-file expectations.
- `CONTRIBUTING.md` (if present) — collaboration workflow, branch/test expectations, documentation conventions.

The same anchor-grep pattern works for any structured Markdown doc in the repo — `grep -n '^## ' <file>` for the section map, then a targeted slice read rather than loading the whole file.

## Commit Message Guidelines

- A short title line.
- A short body with flat bullet points when a commit bundles several user-requested changes.
- Bullets describe high-level added or changed behavior, not implementation details. For feature commits, mention only the user-facing behavior.
- Do not mention tests, docs, project memory updates, or behind-the-scenes implementation in a feature commit message unless that internal work is itself the commit's main purpose.

## Git Ownership Note

If Git reports a "detected dubious ownership" warning for this repo, mark the repository as safe rather than changing OS-level ownership:

```
git config --global --add safe.directory <absolute path to this repo>
```

Use forward slashes on Windows (`C:/path/to/repo`); quote the path on macOS / Linux (`"$HOME/path/to/repo"`).

## Project-Specific Reminders

Add domain-specific gotchas here. These are the things that aren't obvious from reading the code and that an agent would otherwise have to learn the hard way. This section, plus Runtime Environment and Common Tasks above, is where your project's own conventions belong — adding sections here always merges cleanly on `treaty update`.

- **Purpose:** the PI (Maiken) wants more out of Tina's data on how sleep and pain alter NE oscillations. Tina has already analysed it; ours should add to, not repeat, hers. Design (Tina, 2026-12-09): SNI mice 1, 3, 5, 9, 11 and sham mice 13–23 (odd), each before surgery (run 1, 5–7 Mar 2025) and after surgery (run 2, 13–18 May 2025); a sleep deprivation run 3 comes later. Her nine questions, the session to use per mouse, the MA definition (wake bout < 15 s) and her methods are in [`project_overview.md`](project_overview.md#study-design-tinas-answers-2026-12-09). Her main interest is NE-albumin (vascular) coupling. Write anything meant for the PI or Tina in plain terms.
- **`reference/` is gitignored on purpose:** it holds Tina's unpublished figure, and the remote is public.
- **`data/` is the only copy of the upload.** It was moved (not copied) here from `BrainFlowZZZ/Tina/FOR YUE/` on 2026-12-07. Read it in place and never modify, rename or clean it. The GitHub remote is public: push code, results, figures, reports and docs only, never data.
- **Not this project:** the rest of `BrainFlowZZZ/Tina/` (midazolam miniscope movies, vessel-diameter MATLAB code, `readme.txt` about pulsatility) is a 2023 project.
- **Fiber mapping:** in a TDT session folder `..._MouseX_MouseY...`, MouseX is fiber A (`465A`/`405A`/`560B`) and MouseY fiber C (`465C`/`405C`/`560D`). Confirmed in all 12 tanks we use (`extract_albumin.py` checks it every run). The scored `ne` starts at tank time 0, so tank-derived signals need no alignment search.
- **Load data through `sessions.load_session` / `load_albumin`:** they blank the first 10 s (photometry start-up transient at about −100 %, inside NREM in several recordings) and apply `CUT_AFTER_S` (mouse 13 run 1 has an optical step at 163.8 min). Correlate signals with slow drift removed (`extract_albumin.fast`): a shared drift otherwise dominates. Albumin is poor in `POOR_ALB` (9 run 2, 13 both runs); report with and without.
- **Use the `*_scored.mat` files first.** They already hold aligned `ne` (10.17 Hz ΔF/F), 1-s `sleep_scores` (0/1/2 = Wake/NREM/REM, −1 unscored) and EEG/EMG, the same format `../ne-sleep-state-analysis/ne_by_state.py` reads. `FullHypno` uses SleepScore codes 1/2/4 instead. Go to the raw tanks only for things they lack (405, the albumin channel, full rate).
- **Scored `ne` is already smoothed** (Tina's 1000-sample moving average at 1017 Hz, then ×100 downsampling), so her peak settings apply to it directly. **Only one EEG channel exists:** every `.exp` has just `EMG`, `EEGFP`, `TTL` switched on, and scored `eeg` = `EEGFP`; `EEG2`/`EEG3` were never recorded.
- **NE peaks in NREM often fall in microarousals** (MA = wake bout <= 14 s between NREM, `sessions.ma_mask`). Count NREM + MA as one unit for oscillation measures; NREM-only peak counts miss about a sixth of the peaks.
- **Red channel = fluorescent albumin** (blood-volume tracer, the lab's usual one in these experiments), on `560B`/`560D`. `560A`/`560C` are empty.
- **Name the runs "before surgery" and "after surgery"** in reports, figures and anything for the PI or Tina (the user asked for names that need no remembering, 2026-12-21); each report says once that they are Tina's "baseline" and "day 30" and gives the recording dates. Not "day 30" or "baseline" alone, which make the reader remember what they mean, and not "30 days after": surgery dates are not in the data, and the after-surgery recordings span six days (user, 2026-12-21). `run` 1/2 is fine in code.
- **One value per mouse** in statistics, as in the sister repos; never treat seconds or epochs as independent samples. Four mice have within-run repeat sessions; use the one picked in the overview's per-mouse table.
