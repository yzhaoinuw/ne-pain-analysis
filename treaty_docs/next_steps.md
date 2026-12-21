# Next Steps

Use this checklist alongside `work_log.md`.

## Currently Hot

Active threads — read these first to know what work is in flight:

- [Analysis plan for Tina's questions](#analysis-plan-for-tinas-questions-claude-opus-5-5-effort-low): steps 1–3 done, each in its report under `reports/` (step 3: [`reports/nrem_albumin_oscillations.md`](../reports/nrem_albumin_oscillations.md), 2026-12-21). **The user reads step 3 before we go on.** Next: step 4 (NE–albumin coupling, its own report), then 5–7. The user's plan: once every analysis possible now is in a report, email Tina (claude-opus-5-5, effort low).
- [Follow-ups for Tina](#follow-ups-for-tina-claude-opus-5-5-effort-low): collected for that email; nothing blocks the analysis.

When an agent (or human) creates or significantly updates a thread/plan here, include model + version, effort/thinking mode, and token budget (if known) in parentheses after the thread name or at the end of the status line, using the same compact convention as `work_log.md`.

## Analysis plan for Tina's questions (claude-opus-5-5, effort low)

Status: ready to start (updated 2026-12-09). The Q-numbers are Tina's questions in [`project_overview.md`](../project_overview.md#study-design-tinas-answers-2026-12-09); sessions per mouse and her methods are in its [second-reply section](../project_overview.md#groups-usable-recordings-and-tinas-methods-2026-12-09). Design: SNI (1, 3, 5, 9, 11) vs. sham (13–23 odd), run 1 vs. run 2; the pain effect is the run 2 − run 1 change in SNI against sham. One value per mouse per run. Mouse 9 run 2 is noisy: report with and without it.

- [x] 1. **NREM NE oscillations (Q3, Q7 for NE)**: `ne_oscillations.py` (2026-12-09). Her higher rate and amplitude in SNI is **not reproduced**: no measure's run 2 − run 1 change differs between SNI and sham (all p ≥ 0.15, with or without mouse 9 day 30), at any threshold 0.5–3 %. Day 30 alone does show a higher SNI rate (continuous p = 0.03), but SNI was ~18 % higher already at baseline; amplitude doesn't differ at day 30. Her method counts ~15 % more peaks than the continuous count (median ratio 0.85), the same in both groups. Open: whether to weight bouts by length in her amplitude; a mixed model if Tina wants baseline differences tested too. Original plan:
  from the scored `ne` (already her smoothed trace). First reproduce her numbers exactly (bouts joined, `findpeaks` distance 10 s, prominence 1.5; amplitude = per-bout 90th − 10th percentile). Then our version: detect peaks within each bout (no false peaks at the joins), a minimum bout length, and a prominence relative to the mouse's own signal. **Her fixed prominence of 1.5 % ties the peak rate to signal size:** a smaller run 2 signal (sensor or fiber change) gives fewer peaks above 1.5 %, so frequency and amplitude are not independent measures; the infraslow spectral peak (`../GlucoseProjectFiberNE/spectra/`) gives a frequency that doesn't depend on amplitude. Regularity: CV of peak-to-peak intervals, spectral peak width.
- [x] 2. **Albumin extraction from the tanks**: `extract_albumin.py` (2026-12-09). No alignment needed (scored `ne` starts at tank time 0); fiber mapping confirmed in all 22 recordings. Albumin rises 0.8–7 % (median 3 %) in REM in good recordings; NREM r(NE, albumin) −0.21 to −0.57 with slow drift removed. Poor albumin: 9 day 30, 13 both runs (`POOR_ALB`), so the albumin change is 4 SNI vs. 5 sham without them, 5 vs. 6 with.
- [x] 3. **Albumin oscillations (Q1, Q7)**: `albumin_oscillations.py` (2026-12-21). Albumin has no NREM rhythm of its own: its slow part follows NE's (coherence median 0.43 at 0.01–0.05 Hz, opposite phase; 40 % of dips with an NE peak within 5 s vs. 13 % chance). Its 0.1–0.3 Hz part is not coherent with NE and the same size in every state, so it is treated as noise (measures on albumin low-passed at 0.1 Hz). No measure's change differs SNI vs. sham (p ≥ 0.27 without poor albumin), except the dip rate at the 1.0 % threshold only, without poor albumin (p = 0.03–0.05), read as not established. Open: Tina's own albumin oscillation measure, if any (report question 1).
- [ ] 4. **NE-albumin coupling in NREM (Q2, Q4, Q5)**: cross-correlation, peak r and lag (Q2, Q4); per NE cycle, albumin response size against NE amplitude, slope per mouse (Q5). Own report. **Found in step 3's exploration:** the NE–albumin cross-correlation is most negative at a lag of 0–4 s (most 0–1 s), and the coherence phase at 0.02 Hz is ~180°, i.e. albumin dips at the same moment NE peaks. A vessel response should lag NE by seconds, so this zero lag fits the optical effect (blood dimming the 465/405 light). Separating optical from vascular is the core of step 4: e.g. regress 405 (or albumin) out of NE, look at the lag in raw 465 vs. 405, and at albumin's lag after NE's *rise onset* rather than its peak.
- [ ] 5. **Transitions (Q6)**: NREM→REM (REM ≥ 90 s), NREM→MA (wake < 15 s) and NREM→Wake, ±60 s, NE and albumin. She picked time points by hand; we find them automatically from the scoring and align to the NE rise/fall onset, so every transition counts. NREM→REM is only 3–19 per recording.
- [ ] 6. **NE peaks → arousal (Q8)**: fraction of NREM NE peaks followed by MA or wake within a fixed window, against a shuffled-timing baseline.
- [ ] 7. **Spindles (Q9)**: her detector (8–15 Hz, squared, 0.25 s smoothing, 0.8 × SD, 0.5–10 s) on `EEGFP` (the only EEG), but with the threshold from NREM only and events kept only in NREM; then spindle rate by NE oscillation phase. Check first-run M1's EEG before using it.
- [ ] Run 3 (sleep deprivation): later. Her overview already rates the sessions, but the data isn't uploaded.

Ideas of our own to offer Tina:

- **Blood volume can fake NE signal.** Albumin marks blood volume; blood absorbs 465 nm light, so a vessel dilation can dip the GRAB-NE signal by itself. An NE-albumin correlation could partly be this optical effect. Check how much of `ne` the albumin (and 405) signal explains before reading coupling as biology. **Evidence (step 2):** NREM albumin and 405 are anticorrelated (r −0.26 to −0.61, slow drift removed) in all 19 good recordings, so blood volume does reach the violet channel optically; step 4 must account for it.
- **Peak rate with an absolute threshold mixes amplitude into frequency** (step 1); offer an amplitude-free frequency measure.
- Time of day: run 1 starts 08:45–14:39, run 2 all ~08:50; with shams, this hits both groups alike.

## Follow-ups for Tina (claude-opus-5-5, effort low)

- [ ] Tell her the EEG answer: only `EMG`, `EEGFP`, `TTL` were recorded in these files, so `Data(2,:)` is `EEGFP`, not `EEG2`, and it's the channel in the scored files (user to send). Written up in `reports/data_overview.md`, Table 1.
- [ ] Step 3 question: what counts as an albumin oscillation for her (peaks or troughs, threshold, band)? (`reports/nrem_albumin_oscillations.md`, Questions.)
- [ ] Optional, only if we re-extract NE: the 405 fit window she used.
- [ ] Minor: surgery date per mouse. Not in the data; recording dates (before surgery 5–7 Mar 2025, after 13–18 May) put it around mid-April. Now question 1 of `reports/data_overview.md`. Same batch, also minor: brain region and sensor version, albumin dye and route, whether von Frey was tested (listed in `background.md`).
- [ ] Earlier cohort: did she compare the NE oscillations at baseline (day −2) too, or only day 30? Her figure shows NE at day 30 only. Its day-30 gap is ~3× (rate and amplitude); this cohort's is ~1.2× in rate and none in amplitude.
- [ ] Mouse 23 albumin before surgery: she rated it "not good", but it looks clean in our extraction. What did she see? Question 2 of `reports/data_overview.md`.
- [ ] Step 1 result for her (user decides how): not reproduced in this cohort; her joined-bout method and our continuous count agree on that. NE peaks in NREM often fall inside MAs, which her joins cut out.

## Done: design answers (2026-12-09)

Second reply (same day): groups, per-mouse overview, MA definition and her NE/spindle code, written into `project_overview.md`. That closes the sham-group and repeat-session questions from her first reply.

First reply: Tina's answers to the 2026-12-07 questions are written into `project_overview.md` (Study Design) and `AGENTS.md` (Purpose).
