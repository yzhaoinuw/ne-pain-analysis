# The albumin signal: is it usable, and what does it show?

*Last revised 2026-12-21. Code: [`extract_albumin.py`](../extract_albumin.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/albumin_extraction/extraction_check.csv`](../results/albumin_extraction/extraction_check.csv). Albumin oscillations are in [their own report](nrem_albumin_oscillations.md); NE–albumin coupling is not analysed yet ([next steps](../treaty_docs/next_steps.md#analysis-plan-for-tinas-questions-claude-opus-5-5-effort-low)).*

Tina's main interest is how NE and blood volume move together in NREM sleep. Blood volume is read from red
fluorescent albumin ([background](../background.md#albumin-the-blood-volume-channel)), which is not in the scored
files, so it has to come from the raw recordings. Each mouse was recorded
**before surgery** (5–7 March 2025) and **after surgery** (13–18 May 2025; Tina's "baseline" and "day 30"), with the SNI or sham operation in between. This report gets the albumin
signal ready for her questions on coupling (1, 2, 4, 5 and 7) and checks which recordings can be used. The albumin
oscillations are in [their own report](nrem_albumin_oscillations.md); the coupling analysis comes next. It answers:

1. Can albumin be read from the raw recordings and lined up with the NE trace?
2. Which recordings have usable albumin?
3. What does albumin do across sleep states, and with NE in NREM?
4. Can part of the NE–albumin relationship be optical rather than biological?

## Summary

- **(1) Albumin is extracted for all 22 recordings and lines up exactly with the NE trace.** The scored NE starts
  at the first sample of the raw recording, so no alignment is needed.
- **(2) Three recordings have poor albumin:** mouse 9 after surgery and mouse 13 both before and after. They will be reported
  with and without. Without them, the change in albumin compares 4 SNI with 5 sham mice (5 with 6 with them).
- **(3) In good recordings albumin rises in REM and dips when NE rises in NREM.** The REM rise is 0.8 to 7 % above
  NREM (median 3 %). In NREM, the correlation between NE and albumin is −0.21 to −0.57 in all 19 good recordings,
  with the slow drift removed.
- **(4) Yes: blood absorbs light, and it shows in the signals.** When albumin rises, the 405 nm reference dims, in
  all 19 good recordings. The NE signal is corrected with that reference, so the coupling analysis has to separate
  this optical effect from biology before reading an NE–albumin relationship as NE acting on vessels.

![Albumin before surgery, all mice](../figures/albumin_extraction/albumin_run1.png)

*Figure 1. Albumin through the whole recording before surgery, every mouse (1-s means, slow drift removed). Pink:
REM; yellow: wake ≥ 15 s. After surgery: [`albumin_run2.png`](../figures/albumin_extraction/albumin_run2.png). PDFs
alongside.*

## Results

### Albumin across sleep states, and with NE

Albumin rises in REM and falls when NE rises in NREM (Figure 1):

- **REM:** albumin is 0.8 to 7 % (median 3 %) above NREM on average, with a visible rise in nearly every REM
  episode: more blood in the brain in REM, as expected.
- **NREM:** NE and albumin move in opposite directions (r −0.21 to −0.57 in all 19 good recordings). This fits NE
  constricting the vessels, which is what Tina wants to test.

### The optical effect of blood

More blood under the fiber means more red tracer, but also less light coming back at other colours. So when blood
volume rises, the 405 nm reference should dim. It does: in NREM, albumin and the reference move in opposite
directions in all 19 good recordings (r −0.26 to −0.61, slow drift removed). Because the NE signal is corrected
with that same reference, blood volume can leak into the NE trace and create, or hide, part of an NE–albumin
relationship. The coupling analysis will test whether the albumin change *follows* the NE change in time, and how
much the result changes with the reference removed.

### Recordings with poor albumin

The optical effect also works as a quality check: where the red signal really is blood volume, it must move
against the 405 reference. In three recordings it doesn't, or only weakly (r +0.04, +0.02 and −0.12, against
−0.26 to −0.61 in all the others):

| Recording | r, albumin vs. 405 | REM rise | Tina's note |
|---|---|---|---|
| Mouse 9, after surgery (SNI) | +0.04 | 0.7 % | NE and albumin very noisy |
| Mouse 13, after surgery (sham) | +0.02 | 0.3 % | albumin noisy |
| Mouse 13, before surgery (sham) | −0.12 | 1.1 % | none (also has an optical jump, see the [data overview](data_overview.md#problems-and-how-they-are-handled)) |

Without them, mouse 13 has no usable albumin before or after surgery, and mouse 9 none after surgery.

## Methodology

**Given:** the raw recordings (TDT tanks), which hold the red channel the scored files lack, and the scored NE
trace with its sleep scores. Which fiber is which mouse, and the problems in the raw recordings, are in the
[data overview](data_overview.md).

**Extraction.** The red signal is processed like NE: smoothed, then brought to 10 samples per second. The red
channel has no reference channel of its own, so the slow change over the recording (tracer clearance, bleaching)
is removed with a smooth curve over time (a 2nd-order polynomial). We don't know how Tina processed albumin; ours
looks like the screenshots in her overview.

**Correlations use the signals with slow drift removed.** A drift shared by two signals would otherwise dominate
their correlation.

## Caveats

- **The way slow drift is removed from albumin is ours,** not Tina's. Its slow trends (over minutes) depend on that choice; the
  REM rises and NREM dips do not.
- **The optical effect is not yet separated** from NE's effect on vessels. Until it is, the NREM NE–albumin
  correlation can't be read as NE acting on vessels: the optical effect could inflate it or hide part of it.

## Questions

None of its own yet. Mouse 23's albumin before surgery, which Tina rated "not good" but looks clean to us, is
[question 2 in the data overview](data_overview.md#questions).

## Appendix

### Assumptions made to run the analysis

1. **Poor albumin is judged from the data:** the three recordings with a weak or absent optical signature are
   reported with and without. Tina's own notes agree for two of them. Our call (2026-12-09).
2. **Slow drift is removed with a 2nd-order polynomial,** pending how Tina processed albumin. Our call.
3. **The data assumptions** in the [data overview](data_overview.md#assumptions-made-to-run-the-analysis), the
   same as for NE.
