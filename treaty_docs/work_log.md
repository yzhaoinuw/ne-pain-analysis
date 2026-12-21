# Work Log

Prepend new session notes to the top of this file.

Rotation policy: the live log holds at most the **5 most recent unique calendar dates**. When a new date would push the file past 5 unique dates, move the oldest 5 dates as a chunk into a new file at `work_log_archive/work_log_<earliest>_to_<latest>.md`. The live file always holds at most 5 unique dates; each archive file always holds exactly 5.

If today's date already has a `## YYYY-MM-DD` header at the top, add a new `###` session subsection under it rather than starting a second `## YYYY-MM-DD` header for the same date.

Update this log at the end of any substantive work session unless the user explicitly asks not to document it. **The log records decisions about the project, not the content of the work produced** — the diff already says what changed. See [Work Log Discipline](treaty_conventions.md#work-log-discipline) for what counts as substantive and what to skip.

## 2026-12-21

### "30 days" dropped from the run names (claude-opus-5-5, effort low)

- **"After surgery" no longer says "30 days after".** Surgery dates are not in the data and the after-surgery recordings span 13–18 May (68–73 days after each mouse's first recording), so the delay may differ between mice; claiming exactly 30 days was confusing (user). Reports give the recording dates instead, once, with Tina's "baseline"/"day 30" names. If Tina's dates show the delay varies, it could be a factor in the analysis (data overview question 1).
- Verification:
  - Reran `data_overview.py`, `ne_oscillations.py`, `albumin_oscillations.py` and `extract_albumin.py` (fiber check 22/22); only the run-2 wording in the three `stats_summary.txt` files changed.
  - `black -l 110 --check *.py tests`, `pytest -q tests` (21 passed), `treaty validate .`, report link check (0 bad).

### Naming, data overview report, step 3 (claude-opus-5-5, effort low)

- **Runs are named "before surgery" / "after surgery"** in reports, figures and summaries, at the user's request ("day 30" made the reader remember what it means). Each report defines the pair once (Tina's "baseline"/"day 30"; see the next session for the "30 days"). Recorded in `AGENTS.md` reminders. `run` 1/2 stays in code and CSVs.
- **Data overview report added** (`reports/data_overview.md`, `data_overview.py`), as the updated `analysis-reports` skill asks: what we were told vs. what the data shows, every recording's NE over its scoring, and a problems table. The albumin report's data-checks appendix, the surgery-date question and the mouse 23 question moved there; the NE and albumin reports keep only what changes their numbers and link to it.
- **Start times come from the TDT block file name** (local clock); the tank header's `start_time` is UTC (1 h off in March, 2 h in May), and Python on the cluster renders it in EST, 6 h off. Sleep amounts are counted only over the part with NE (mice 5 and 9 after surgery have 5 h of scoring, 3 h of photometry).
- **Step 3 got its own report** (`reports/nrem_albumin_oscillations.md`), not an extension of the albumin-signal report as planned on 2026-12-18: it answers its own Tina question (Q1) and mirrors the NE report.
- **Step 3 design decisions:** albumin above 0.1 Hz is left out (not coherent with NE, same size in NREM/REM/wake, so likely noise); dips (not peaks) of the slow albumin, 10 s apart, 0.5 % prominence (about one SD of slow albumin; a convenience pick, swept 0.25–1.0 %). The size of the swings is a time-domain SD, not band power: a 0.01–0.05 Hz band with 120-s Welch windows lost ~30 % of a 0.02 Hz sine to leakage (caught by a test). Autocorrelation periods were tried for frequency and dropped (NE 70–195 s, unstable).
- **Step 3 result:** no albumin rhythm of its own; no SNI vs. sham difference in the change; one p < 0.05 (dip rate at 1.0 %, without poor albumin) among 16 uncorrected tests, reported as not established. The zero-lag NE–albumin link points at the optical effect; it is step 4's first job (see `next_steps.md`).
- Refactor: `ne_oscillations.fig_paired` takes the measures, hollow recordings and title, so step 3 reuses it; step 1's numbers are unchanged.
- Nothing committed yet; awaiting the user's read of step 3.
- Verification:
  - `python ne_oscillations.py` (stats summary changed in two wording lines only), `python extract_albumin.py --tdt-lib <scratch>` (extraction_check.csv unchanged, 22/22 fibers ok), `python data_overview.py`, `python albumin_oscillations.py`
  - `black -l 110 --check *.py tests`, `python -m pytest -q tests` (21 passed)
  - Relative link and anchor check over `reports/` and the docs
  - `~/.local/venvs/treaty/bin/treaty validate .`

## 2026-12-18

### Reports restructured with the analysis-reports skill (claude-opus-5-5, effort low)

- The user asked to try their own `analysis-reports` skill (`../minimalistic-writing-skills`, pulled to `327ca36`). It is linked into `~/.claude/skills/` and `AGENTS.md` now points to it in place of the old dated-report rule.
- **Split the one dated report into two living reports**, each owning one question: `reports/nrem_ne_oscillations.md` (step 1, Tina's Q3/Q7 for NE) and `reports/albumin_signal.md` (step 2, groundwork for the coupling questions). The old file was renamed by `git mv`, not archived: a restructure of the same content, not a superseded version. Added the `reports/README.md` index.
- Step 3 (albumin oscillations) extends `albumin_signal.md`. Whether step 4 (coupling) gets its own report is decided when it is written.
- "Other findings for Tina" became the albumin report's appendix "Data checks on the raw recordings", since they came from reading the tanks. The EEG answer lives there too. Our own run decisions (10-s blanking, mouse 13 cut, mouse 9 with/without, poor albumin) are now numbered assumptions.
- Numbers carried over unchanged. No script was rerun.
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - Relative link and anchor check over `reports/`, `background.md`, `next_steps.md`

## 2026-12-11

### Step 1 vs. Tina's earlier cohort, wording (claude-opus-5-5, effort low)

- The user asked whether our step 1 result means Tina did something wrong. Answer: no. Her joined-bout method gives the same no-effect answer on this cohort, so the method doesn't explain the disagreement.
- **Correction:** her earlier cohort did have a baseline (day −2). Its figure shows NE at day 30 only, so whether she checked baseline NE is unknown. That is now a Tina follow-up, and `project_overview.md` is fixed.
- **Reframed the day-30 comparison:** same direction as her cohort, but SNI ÷ sham is ~1.2 in rate (hers ~2.9) and ~1.1 in amplitude (hers ~2.8), so a baseline difference can't account for the gap between cohorts. The report no longer says day 30 "looks like" her finding. We compare ratios only, because her figure used peak-to-peak period and peak-to-trough amplitude.
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`

### Background cheatsheet (claude-opus-5-5, effort low)

- Added `background.md` at the user's request: plain-terms biology and methods so the user can explain the experiment to others. Kept as a separate file (not merged into `project_overview.md`, which is about code and data) and linked from `AGENTS.md` and `README.md`. Results stay in `reports/`; the cheatsheet only links to them.
- Surgery date is not in the data: recording dates (baseline 5–7 Mar 2025, day 30 13–18 May) put it around mid-April. The user treats it as minor: one bullet in the 2026-12-09 report's Next steps and a Tina follow-up, along with other unconfirmed cohort details (region, sensor, dye, von Frey).
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`

## 2026-12-09

### Report on steps 1–2 (claude-opus-5-5, effort low)

- Wrote `reports/2026-12-09_nrem_ne_oscillations_and_albumin.md`, modelled on the sister repo's report, at the user's request. The user reads it before steps 3–4 start.
- **Correction while checking numbers for it:** the albumin–405 correlation used for quality was dominated by slow drift (mouse 13 baseline +0.89; some good recordings near 0). With a 5-min running mean removed, all 19 good recordings are −0.26 to −0.61 and the three in `POOR_ALB` are +0.04, +0.02, −0.12. Same three flagged, but 13 baseline is "weak", not "reversed". `extraction_check.csv` now reports the drift-free correlations (`*_fast`).
- **Correction to what the user was told:** without the poor albumin recordings the albumin change is 4 SNI vs. 5 sham (mouse 9 loses its day 30), not 5 vs. 5.
- Added each run's SNI vs. sham test to step 1's summary: day 30 alone shows a higher SNI peak rate (continuous p = 0.03), but SNI was ~18 % higher at baseline, so it isn't the injury. Kept as context for Tina's earlier-cohort result, not as a finding.
- Peak rates now per minute of NREM (were per second) for readability; p-values unchanged.
- **NE start-up transient:** every scored `ne` starts at about −100 % for ~0.5 s, and several recordings are scored NREM from the first second. It added one spurious peak in 5 recordings and bent NE's 5-min running mean (NE–albumin r looked −0.09 to −0.50, one positive). `load_session` now blanks the first 10 s (`sessions.START_BLANK_S`, as for albumin). Step 1 moved in the 3rd–4th digit only; conclusions unchanged.
- Verification:
  - `python -m pytest -q tests` (14 passed); `black -l 110 --check *.py tests`
  - `python extract_albumin.py --tdt-lib <scratch>` (22/22 fiber check ok); `python ne_oscillations.py`
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status`: no data, `derived/` or `reference/` files staged

### Step 2: albumin extracted from the tanks (claude-opus-5-5, effort low)

- `extract_albumin.py` added; traces go to `derived/albumin/` (gitignored: data), check table and QC figures are tracked. `tdt` installed into the session scratchpad with `pip --target` (its bundled numpy removed so the env's is used).
- Found that the scored `ne` is Tina's pipeline on the whole tank from time 0, downsampled from sample 0: rebuilt at r = 0.99–1.00, offset 0. So no alignment search; albumin goes through the same smoothing and ×100 downsampling.
- Albumin ΔF/F baseline = 2nd-order polynomial in time (the red signal drifts slowly over the night; no isosbestic for red). Tina's albumin method is unknown; ours matches the look of her overview screenshot (REM rises ~5 %).
- Fiber check uses correlation after removing a 5-min running mean from both traces and skips the first 10 s. Reason: Tina's 405 fit window gives slow baseline differences (mouse 13 baseline r = 0.81 overall, 0.99 fast), and the −100 % start transient otherwise dominates (made the other fiber look like r ≈ 0.8). 22/22 confirmed.
- Corrupted TDT block in `060325_Mouse13_Mouse11` (~1546.2–1547 s: NaN, zeros, ±1e37): the whole stretch is masked across all stores and interpolated. Some stores differ by a few samples in length; trimmed to the shortest.
- Mouse 13 baseline has an optical step at 163.8 min in NE, albumin and 405 together: cut from 163 min via `sessions.CUT_AFTER_S`, applied by `load_session`/`load_albumin`. Step 1 was rerun with it; changes only in the 4th significant figure.
- Poor albumin decided by the sign of the NREM albumin-405 correlation (negative in good recordings, as blood absorption predicts; positive in 9 day 30, 13 day 30, 13 baseline), which agrees with Tina's ratings for the two day-30 ones. Her "not good" for 23 baseline is not borne out; kept, asked.
- Verification:
  - `python -m pytest -q tests` (13 passed); `black -l 110 --check *.py tests`
  - `python extract_albumin.py --tdt-lib <scratch>` (22/22 fiber check ok); `python ne_oscillations.py`
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status`: no data, `derived/` or `reference/` files staged

### Step 1: NREM NE oscillations, Tina's method vs. ours (claude-opus-5-5, effort low)

- Added `sessions.py` (groups, chosen recording per mouse/run, MA rule) and `ne_oscillations.py` with tests; outputs in `results/` and `figures/ne_oscillations/`, tracked as in the sister repos.
- Her method reproduced with MATLAB's `findpeaks` order (prominence before distance; scipy does the reverse and can drop prominent peaks, covered by a test) and MATLAB `prctile` interpolation (numpy `hazen`). Run on the scored `ne` at 10.17 Hz, not her 1017 Hz trace; the smoothing makes the difference small but it is not an exact copy.
- **Correction to what was told to the user earlier today:** the "~30 % fewer peaks without joining" counted only peaks whose apex is scored NREM. The example figure showed most of the excluded peaks sit inside microarousals, the known NE-peak/MA pairing, and her joins stand in for many of them. Peaks are now counted in NREM + MA (wake <= 14 s between NREM). Joining then inflates her rate by ~15 % (median ratio 0.85), the same in both groups (SNI 0.85, sham 0.85). The earlier hint that SNI peaks became less regular (CV p = 0.004 within SNI) came from the NREM-only count and went away (group p = 0.29).
- Dropped a threshold scaled to each recording's spread: in the two weakest recordings (mouse 9 and 13, day 30; spread ~1.6 %) it fell to ~0.8 % and counted noise. The threshold sweep (0.5–3 %) is used instead to show amplitude is not driving the result.
- Result: no SNI vs. sham difference in the run change for any measure (rate, amplitude, peak prominence, irregularity, NE peak before wake, bout length), all p ≥ 0.15 (most > 0.3), n = 5 vs. 6, uncorrected. Her earlier-cohort finding (higher rate and amplitude in SNI) is not reproduced here.
- Verification:
  - `python -m pytest -q tests` (7 passed); `black -l 110 --check *.py tests`
  - `python ne_oscillations.py`
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status`: no data or `reference/` files staged

### Tina's second reply: groups, usable sessions, her methods; EEG channel checked (claude-opus-5-5, effort low)

- Groups: SNI = 1, 3, 5, 9, 11; sham = 13–23 odd. That resolves the confound raised earlier (pain vs. time since implant): the effect is now the run change in SNI against sham.
- Her per-mouse overview and MATLAB code moved to `reference/` (gitignored, public remote), renamed with a `tina_` prefix. Only page 1 of the overview (quality table) was used; of its screenshots only first-run M1's was opened (EEG larger in wake than NREM, which matches her "strange spectrogram" note). Session picks per mouse are in `project_overview.md`. Scoring was by Klaudia, not Tina; corrected.
- EEG channel (her question): all 26 `.exp` files enable only `EMG`, `EEGFP`, `TTL`; scored `eeg` = raw channel 2 = `EEGFP` in all 26, by cross-correlation against the `.bin` (uint16, 3 interleaved channels). So her `Data(2,:)` is `EEGFP`, not `EEG2`. Answer for the user to send.
- Scored `ne` = her smoothed trace (moving-average nulls at exactly 1.017 and 2.035 Hz), so step 1 can run on the scored files with her settings.
- Decided for step 1: reproduce her numbers first, then our version (peaks per bout, not across joins; a mouse-relative threshold; spectral frequency). Reason: her fixed 1.5 % prominence ties peak rate to signal amplitude. For spindles, keep her detector but take the threshold from NREM only.
- Throwaway check scripts in the session scratchpad.
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status`: no data or `reference/` files staged

### Tina's design answers recorded; analysis plan (claude-opus-5-5, effort low)

- Tina answered the 2026-12-07 questions: new cohort, run 1 = baseline, run 2 = 30 days after spared nerve injury, run 3 (sleep deprivation) later; albumin wanted, main interest NE-vascular coupling; nine concrete questions. Her per-mouse overview attachment couldn't be opened; the user is asking for it again. Whether there is a sham group and which repeat sessions to use remain open.
- Her figure from the earlier cohort was renamed to `reference/tina_prior_cohort_sni_vs_sham_ne_sleep_fig.png` and kept out of git (unpublished; the remote is public). The user hasn't decided whether it may be pushed.
- Plan: her questions mapped to seven steps in `next_steps.md`, starting with what doesn't depend on the overview: NREM NE oscillations from the scored files (Q3), then albumin extraction from the tanks.
- Microarousals aren't a scored class, so they must be short wake bouts inside NREM; the cutoff is a question for Tina. NREM→REM transitions are few (3–19 per recording). Throwaway count script in the session scratchpad.
- Raised for Tina: blood-volume absorption can make the GRAB-NE signal look correlated with albumin; with no shams, pain is mixed with time since implant.
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status`: no data or `reference/` files staged

## 2026-12-07

### Data survey, data moved in, repo created (claude-opus-5-5, effort low)

- Request (PI, by email via the user): get more out of Tina's sleep/pain NE photometry data, which she has already analysed. Surveyed `BrainFlowZZZ/Tina/`: only the `FOR YUE/` subfolder (uploaded 2026-12-03) is this project; the rest, including the pulsatility `readme.txt`, is a 2023 midazolam miniscope project.
- `Tina/FOR YUE/` moved (rename on the same GPFS fileset, nothing copied) to `data/` at the user's request; renamed to drop the space and to match the sister repos' `data/` gitignore rule. Inner structure untouched.
- Verified from the files: `*_scored.mat` already in the sleep-scoring app format for all 26 recordings; `sleep_scores` = `FullHypno` remapped (1/2/4/0 → 0/1/2/−1) in all 26; folder name order gives fiber A then C (checked in 2 sessions by correlating `ne` with raw 465, r = 1.00); `560B`/`560D` carry the albumin signal. Probe scripts were throwaway (session scratchpad) and not kept.
- Design questions emailed to Maiken and Tina by the user. The list was cut to questions whose answers change the analysis; the pain model, who scored, region and sex were dropped on purpose. The user confirmed the red channel is fluorescent albumin, the lab's usual tracer.
- No write-up or analysis until the answers arrive (user's call).
- Treaty v0.11.1 installed with the same answers as `ne-sleep-state-analysis`. Public GitHub repo `ne-pain-analysis` created at the user's request; `data/` is gitignored.
- Verification:
  - `~/.local/venvs/treaty/bin/treaty validate .`
  - `git status` / `git ls-files`: no data tracked

<!--
Each session entry follows this shape:

## YYYY-MM-DD

### Short title for what was done (model + version, effort/thinking mode, token budget if known)

- bullet describing what was added or changed
- another bullet — keep them high-level and user/agent-facing, not implementation play-by-play
- if relevant, intended profiling signal or measurement:
  - what to look for in logs / output
  - what numbers were observed
- Verification:
  - the exact command(s) that were actually run
  - what passed / what was confirmed

Model / effort / token info goes in the parentheses after the `###` title when available from the system. Use whatever the model or interface actually reports — do not estimate or hallucinate. Omit any field that the interface does not surface.

- **Model**: the version string the interface reports (e.g. `grok-4.3`, `gpt-4o`, `claude-opus-4-7`).
- **Effort / thinking mode**: the effort knob the interface reports (e.g. `high`, `low`, `extended thinking`). Omit if no such knob exists or its setting is not surfaced.
- **Token budget**: **output tokens for the session** (output + thinking/reasoning tokens for models that report them separately, e.g. Claude with extended thinking). This is the cleanest cross-agent proxy for "amount produced." Omit if the interface does not surface a count.

Purely human-driven work can use `(human)`. Mixed human + agent sessions can combine them, e.g. `(human + grok-4.3, high)`.

Keep the parenthetical compact. Examples:
- `(grok-4.3, high, ~18k out)`
- `(gpt-4o, high, ~22k out)`
- `(claude-opus-4-7, extended thinking, ~30k out)`
- `(grok-4.3, low)`

Newest entry goes on top. If the session did multiple distinct pieces of work, use multiple `###` subsections under one `##` date header.
-->
