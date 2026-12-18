# The albumin signal: is it usable, and what does it show?

*Last revised 2026-12-18. Code: [`extract_albumin.py`](../extract_albumin.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/albumin_extraction/extraction_check.csv`](../results/albumin_extraction/extraction_check.csv). Preliminary: albumin oscillations and NE–albumin coupling are not analysed yet ([next steps](../treaty_docs/next_steps.md#analysis-plan-for-tinas-questions-claude-opus-5-5-effort-low)).*

Tina's main interest is how NE and blood volume move together in NREM sleep. Blood volume is read from red
fluorescent albumin ([background](../background.md#albumin-the-blood-volume-channel)), which is not in the scored
files, so it has to come from the raw recordings. This report gets the albumin signal ready for her questions on
coupling (1, 2, 4, 5 and 7) and checks which recordings can be used. It doesn't answer those questions yet: the
albumin oscillations and the coupling analysis come next. It answers:

1. Can albumin be read from the raw recordings and lined up with the NE trace?
2. Which recordings have usable albumin?
3. What does albumin do across sleep states, and with NE in NREM?
4. Can part of the NE–albumin relationship be optical rather than biological?

## Summary

- **(1) Albumin is extracted for all 22 recordings and lines up exactly with the NE trace.** The scored NE starts
  at the first sample of the raw recording, so no alignment is needed.
- **(2) Three recordings have poor albumin:** mouse 9 at day 30 and mouse 13 in both runs. They will be reported
  with and without. Without them, the change in albumin compares 4 SNI with 5 sham mice (5 with 6 with them).
- **(3) In good recordings albumin rises in REM and dips when NE rises in NREM.** The REM rise is 0.8 to 7 % above
  NREM (median 3 %). In NREM, the correlation between NE and albumin is −0.21 to −0.57 in all 19 good recordings,
  with the slow drift removed.
- **(4) Yes: blood absorbs light, and it shows in the signals.** When albumin rises, the 405 nm reference dims, in
  all 19 good recordings. The NE signal is corrected with that reference, so the coupling analysis has to separate
  this optical effect from biology before reading an NE–albumin relationship as NE acting on vessels.

![Albumin, baseline, all mice](../figures/albumin_extraction/albumin_run1.png)

*Figure 1. Albumin through the whole baseline recording, every mouse (1-s means, slow drift removed). Pink: REM;
yellow: wake ≥ 15 s. Day 30: [`albumin_run2.png`](../figures/albumin_extraction/albumin_run2.png). PDFs alongside.*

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
| Mouse 9, day 30 (SNI) | +0.04 | 0.7 % | NE and albumin very noisy |
| Mouse 13, day 30 (sham) | +0.02 | 0.3 % | albumin noisy |
| Mouse 13, baseline (sham) | −0.12 | 1.1 % | none (also has an optical jump, see the [data checks](#data-checks-on-the-raw-recordings)) |

Without them, mouse 13 has no usable albumin in either run and mouse 9 none at day 30.

## Methodology

**Given:** the raw recordings (TDT tanks), which hold the red channel the scored files lack, and the scored NE
trace with its sleep scores.

**Extraction.** The red signal is processed like NE: smoothed, then brought to 10 samples per second. The red
channel has no reference channel of its own, so the slow change over the recording (tracer clearance, bleaching)
is removed with a smooth curve over time (a 2nd-order polynomial). We don't know how Tina processed albumin; ours
looks like the screenshots in her overview.

**Correlations use the signals with slow drift removed.** A drift shared by two signals would otherwise dominate
their correlation.

## Caveats

- **The albumin baseline method is ours,** not Tina's. Its slow trends (over minutes) depend on that choice; the
  REM rises and NREM dips do not.
- **The optical effect is not yet separated** from NE's effect on vessels. Until it is, the NREM NE–albumin
  correlation can't be read as NE acting on vessels: the optical effect could inflate it or hide part of it.

## Questions

1. **Mouse 23's baseline albumin:** Tina rated it "not good", but it looks clean to us, with clear REM rises and
   the normal optical signature. What did she see? If there is a problem we missed, it drops out of the albumin
   analysis; for now it is kept.

## Appendix

### Assumptions made to run the analysis

1. **Poor albumin is judged from the data:** the three recordings with a weak or absent optical signature are
   reported with and without. Tina's own notes agree for two of them. Our call (2026-12-09).
2. **Slow drift is removed with a 2nd-order polynomial,** pending how Tina processed albumin. Our call.

### Data checks on the raw recordings

Checks made while reading the raw recordings, including Tina's question about the EEG channel:

- **EEG channel:** her `Data(2,:)` is **EEGFP**, not EEG2. In all 26 recordings only `EMG`, `EEGFP` and `TTL` were
  switched on, so EEG2 and EEG3 were never recorded. The EEG in every scored file is the EEGFP channel of the raw
  `.bin` file.
- **Fiber-to-mouse assignment, confirmed in all 22 recordings:** in a session folder `..._MouseX_MouseY...`,
  MouseX is fiber A and MouseY fiber C.
- **A corrupted stretch** in the baseline session holding mice 13 and 11, at about 1546 s: missing values, zeros
  and nonsense values. Her NE already handled it; we bridge it in all channels.
- **Mouse 13's baseline has an optical jump at 163.8 min,** in NE, albumin and the 405 reference at the same
  moment (a fiber or cable moved). We use the recording up to 163 min. Mouse 13's NE swings are also the weakest of
  the shams in both runs.
