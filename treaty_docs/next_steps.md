# Next Steps

Use this checklist alongside `work_log.md`.

## Currently Hot

Active threads — read these first to know what work is in flight:

- [Waiting on design answers](#waiting-on-design-answers-claude-opus-5-5-effort-low): questions emailed to Maiken and Tina on 2026-12-07. Next: record their answers here, then choose the analysis.

When an agent (or human) creates or significantly updates a thread/plan here, include model + version, effort/thinking mode, and token budget (if known) in parentheses after the thread name or at the end of the status line, using the same compact convention as `work_log.md`.

## Waiting on design answers (claude-opus-5-5, effort low)

Status: blocked on the experimenters. The data has been surveyed and documented ([`project_overview.md`](../project_overview.md#user-data-expectations)); no analysis code yet, by the user's choice.

Questions sent (answers decide the analysis):

- [ ] Pain comparison: run 1 vs. run 2 in the same mice, or pain vs. control groups (and which mice)?
- [ ] What Tina has already found, and what she wants to learn about NE that she hasn't got.
- [ ] Whether to analyse the albumin (560 nm) channel alongside NE.
- [ ] Which session to use for mice 1, 3, 9 and 11, which have within-run repeats.

Once answered:

- [ ] Write the answers into `project_overview.md` (User Data Expectations / Questions) and `AGENTS.md` (Purpose).
- [ ] Likely first steps, depending on the answers: NE by sleep state per run (reuse `../ne-sleep-state-analysis/ne_by_state.py` on the `*_scored.mat` files); NREM infraslow NE oscillation spectra (adapt `../GlucoseProjectFiberNE/spectra/`).
- [ ] If the raw tanks are needed: confirm the fiber A/C mapping in all sessions (checked in 2 of 14), including the two single-mouse sessions.
- [ ] Consider time of day as a confound if comparing runs (first-run sessions start 08:45–14:39, second-run all ~08:50).
- [ ] A meeting with Maiken and Tina is expected once the data is in hand.
