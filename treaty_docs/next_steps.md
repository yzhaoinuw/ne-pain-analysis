# Next Steps

Use this checklist alongside `work_log.md`.

## Currently Hot

Active threads — read these first to know what work is in flight:

- [Analysis plan for Tina's questions](#analysis-plan-for-tinas-questions-claude-opus-5-5-effort-low): the design is answered (baseline vs. 30 days after SNI, albumin wanted). Next: steps 1–2 below, which don't depend on her per-mouse overview.
- [Follow-ups for Tina](#follow-ups-for-tina-claude-opus-5-5-effort-low): her per-mouse overview didn't open; the user is asking for it again. It probably answers the sham and repeat-session questions.

When an agent (or human) creates or significantly updates a thread/plan here, include model + version, effort/thinking mode, and token budget (if known) in parentheses after the thread name or at the end of the status line, using the same compact convention as `work_log.md`.

## Analysis plan for Tina's questions (claude-opus-5-5, effort low)

Status: planned, not started (2026-12-09). The Q-numbers are Tina's questions in [`project_overview.md`](../project_overview.md#study-design-tinas-answers-2026-12-09). Everything is per mouse, run 1 vs. run 2, one value per mouse per run. Steps 1–2 can start now; group comparisons wait for the overview.

- [ ] 1. **NREM NE oscillations (Q3, Q7 for NE)** from the `*_scored.mat` `ne`, no tanks needed. Peak/trough detection as in her figure 1f: amplitude = peak to trough, frequency = periods per second of NREM. Cross-check with the infraslow spectrum (`../GlucoseProjectFiberNE/spectra/`). Regularity: CV of period and amplitude, spectral peak width. Match her peak-detection settings once known (open question 4).
- [ ] 2. **Albumin extraction from the tanks** (`560B`/`560D`, plus `405`): ΔF/F, downsample to the `ne` rate, align to `ne` by correlating the tank `465` with `ne`. This also confirms the fiber A/C mapping in all 14 sessions (checked in 2 so far), including the two single-mouse sessions.
- [ ] 3. **Albumin oscillations (Q1, Q7)**: same measures as step 1 on albumin.
- [ ] 4. **NE-albumin coupling in NREM (Q2, Q4, Q5)**: cross-correlation, peak r and lag (Q2, Q4); per NE cycle, albumin response size against NE amplitude, slope per mouse (Q5).
- [ ] 5. **Transitions (Q6)**: NE and albumin aligned to the NE trough before NREM→REM / MA / Wake, as in her figure 1g–i, adding albumin. MA = short wake bout inside NREM (cutoff from Tina; ≤ 15 s gives 70–170 per recording). NREM→REM is only 3–19 per recording.
- [ ] 6. **NE peaks → arousal (Q8)**: fraction of NREM NE peaks followed by MA or wake within a fixed window, against a shuffled-timing baseline.
- [ ] 7. **Spindles (Q9)**: detect spindles in the EEG (sigma band), then spindle rate by NE oscillation phase.
- [ ] Run 3 (sleep deprivation): later, when Tina sends details.

Ideas of our own to offer Tina:

- **Blood volume can fake NE signal.** Albumin marks blood volume; blood absorbs 465 nm light, so a vessel dilation can dip the GRAB-NE signal by itself. An NE-albumin correlation could partly be this optical effect. Check how much of `ne` the albumin (and 405) signal explains before reading coupling as biology.
- Without shams, run 1 vs. run 2 can't separate pain from time since implant; say so in any result if the cohort has no shams.
- Time of day: run 1 starts 08:45–14:39, run 2 all ~08:50.

## Follow-ups for Tina (claude-opus-5-5, effort low)

- [ ] The per-mouse overview, in a format that opens (user is asking).
- [ ] Sham group in this cohort, or all SNI? Which mice?
- [ ] Which recordings are usable; which repeat session for mice 1, 3, 9, 11.
- [ ] Her microarousal definition (maximum wake-bout length).
- [ ] How her NE amplitude and frequency were computed (peak detection settings).
- [ ] Electrode positions of the three EEG channels (`EEGFP`, `EEG2`, `EEG3`), which one is in the scored files, and which to use for spindles.

## Done: design answers (2026-12-09)

Tina's answers to the 2026-12-07 questions are written into `project_overview.md` (Study Design) and `AGENTS.md` (Purpose). The two still open (sham group, repeat sessions) are in the follow-ups above.
