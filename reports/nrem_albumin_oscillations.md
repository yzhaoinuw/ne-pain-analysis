# Does nerve injury change the albumin oscillations in NREM sleep?

*Last revised 2026-12-21. Code: [`albumin_oscillations.py`](../albumin_oscillations.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/albumin_oscillations/stats_summary.txt`](../results/albumin_oscillations/stats_summary.txt), per recording in [`per_recording.csv`](../results/albumin_oscillations/per_recording.csv), every test in [`stats.csv`](../results/albumin_oscillations/stats.csv). Preliminary: how much of albumin's link to NE is optical rather than vascular is the next step ([next steps](../treaty_docs/next_steps.md#analysis-plan-for-tinas-questions-claude-opus-5-5-effort-low)).*

Albumin marks blood volume. In NREM sleep it dips when NE rises ([albumin report](albumin_signal.md)).
This report asks whether the nerve injury changes those albumin swings from before to after surgery (30 days
after the SNI or sham operation; Tina's "baseline" and "day 30"), as [step 1](nrem_ne_oscillations.md) did for
NE. It covers Tina's question 1, and question 7 for albumin. To measure albumin "oscillations" we first have to
know whether albumin has a rhythm of its own or only follows NE. The strength and timing of the NE–albumin link
(her questions 2, 4 and 5) come in the next report. It answers:

1. Does albumin have its own rhythm in NREM, or does it follow NE's?
2. Does the nerve injury change how often albumin dips, how large and how regular its swings are?
3. Does the answer depend on the dip threshold or on the recordings with poor albumin?

## Summary

- **(1) Albumin has no NREM rhythm of its own: its slow swings follow NE's, loosely.** NE's spectrum peaks near
  0.02 Hz, one cycle every 50 s or so. Albumin's has no peak there, but the part of albumin at that pace moves
  opposite to NE (coherence<sup>[1](#1-spectrum-and-coherence)</sup> 0.13–0.55, median 0.43, in 19 recordings).
  Albumin dips about as often as NE peaks (median ratio 0.93). 40 % of albumin dips come with an NE peak within
  5 s, against 13 % by chance, and 40 % of NE peaks come with an albumin dip, against 14 %. Albumin's faster
  fluctuations (0.1–0.3 Hz) are unrelated to NE and the same size in every sleep state. They look like
  measurement noise, so the measures leave them out.
- **(2) The nerve injury did not detectably change the albumin swings.** From before to after surgery, SNI mice
  changed no differently from shams in any of the five measures in Table 1. Without the three recordings with poor
  albumin (4 SNI vs. 5 sham mice), all p ≥ 0.27; with them (5 vs. 6), all p ≥ 0.4. The dip rate moves as NE's
  peak rate did in step 1: SNI mice dip more often already before surgery and gain a little more after (1.29 →
  1.61 vs. 1.12 → 1.19 dips per minute, p = 0.27).
- **(3) Only one threshold of four gives p < 0.05, so we read it as not established.** Counting only dips of
  at least 1.0 %, without the poor recordings, SNI dip rate rises more than sham's (p = 0.03–0.05). At 0.25, 0.5
  and 0.75 % it doesn't (p ≥ 0.16), and with all recordings no threshold does (p ≥ 0.13). This is one of 16
  uncorrected tests, and the NE peaks that the dips follow showed no such change.

![NREM spectra and NE–albumin coherence](../figures/albumin_oscillations/spectra.png)

*Figure 1. NREM spectra, averaged over the recordings with good albumin, per group and run. Left and middle: how
NE's and albumin's power spreads over frequency (each recording scaled to its own total). Right: NE–albumin
coherence. Grey band: 0.01–0.05 Hz, NE's rhythm. Dotted line: 0.1 Hz, above which albumin is left out of the
measures. [PDF](../figures/albumin_oscillations/spectra.pdf).*

## Results

### Albumin follows NE's rhythm, loosely

NE oscillates at about 0.02 Hz in NREM. Albumin has no peak of its own there, and its power is spread up to
0.3 Hz (Figure 1, left and middle). The part of albumin at NE's pace moves with NE, in the opposite direction:
coherence 0.13–0.55 (median 0.43) between 0.01 and 0.05 Hz. Above 0.1 Hz it is near zero (median 0.09 between
0.1 and 0.3 Hz). That faster albumin is the same size in NREM, REM and wake (median 0.23, 0.23 and 0.21 % ΔF/F).
Blood volume changes with sleep state, so the faster part is more likely measurement noise than a vessel rhythm.

Counted as events, the link is clear but loose (Figure 3). About 2 in 5 albumin dips come with an NE peak within
5 s, and about 2 in 5 NE peaks with an albumin dip. That is about three times as often as by chance (13 and 14 %),
but most dips and peaks have no partner. The largest albumin dips are the ones that come with large NE peaks
(Figure 4).

![Albumin dips and NE peaks](../figures/albumin_oscillations/dips_and_ne_peaks.png)

*Figure 3. Each dot one recording. Left: share of albumin dips with an NE peak within 5 s (y) against the share
expected if the two were unrelated, from NE peak times shifted in time (x). Right: albumin dips against NE peaks
per minute of NREM. Blue: sham; orange: SNI; hollow: poor albumin; dashed: equal.
[PDF](../figures/albumin_oscillations/dips_and_ne_peaks.pdf).*

![Example: NE and albumin through 10 min of NREM](../figures/albumin_oscillations/example.png)

*Figure 4. Mouse 3 before surgery, the 10 minutes with the most NREM. Top: NE with its peaks (orange). Bottom:
albumin with the slow drift removed (grey) and the same below 0.1 Hz (black), with its dips (blue). The four
deepest albumin dips sit on four of the five largest NE peaks; the smaller dips follow no pattern.
[PDF](../figures/albumin_oscillations/example.pdf).*

### The change from before to after surgery

No measure changes differently in SNI and sham mice (Table 1, Figure 2).

**Table 1. Albumin oscillations in NREM, recordings with good albumin: group mean before → after surgery, and the
SNI vs. sham test on the change.**

| Measure | Sham (n = 5) | SNI (n = 4) | p, change SNI vs. sham (Welch / Mann-Whitney<sup>[2](#2-tests-prominence-and-cv)</sup>) | p, all recordings (5 vs. 6) |
|---|---|---|---|---|
| Albumin dips per min of NREM + MA (≥ 0.5 %) | 1.12 → 1.19 | 1.29 → 1.61 | 0.27 / 0.41 | 0.70 / 0.79 |
| Size of a typical dip (median prominence<sup>[2](#2-tests-prominence-and-cv)</sup>, % ΔF/F) | 0.80 → 0.79 | 0.81 → 0.83 | 0.84 / 0.73 | 0.56 / 0.43 |
| Size of the slow swings (SD below 0.1 Hz, % ΔF/F) | 0.53 → 0.56 | 0.46 → 0.60 | 0.51 / 0.41 | 0.62 / 0.79 |
| Irregularity of dip timing (CV<sup>[2](#2-tests-prominence-and-cv)</sup> of dip-to-dip intervals) | 0.57 → 0.57 | 0.58 → 0.56 | 0.76 / 1.00 | 0.72 / 0.93 |
| Albumin dips with an NE peak within 5 s | 41 % → 40 % | 39 % → 41 % | 0.98 / 1.00 | 0.57 / 0.54 |

![Albumin oscillation measures per mouse](../figures/albumin_oscillations/paired_measures.png)

*Figure 2. The measures of Table 1, per mouse, before and after surgery. Blue: sham; orange: SNI. Thin lines: one
mouse; thick: group mean of all recordings. Hollow: poor albumin (mouse 9 after surgery, mouse 13 before and
after). [PDF](../figures/albumin_oscillations/paired_measures.pdf).*

### Dip threshold and poor albumin

The dip rate's answer holds at 0.25, 0.5 and 0.75 %, and fails only at 1.0 % without the poor recordings
(Figure 5). There, SNI mice gain 0.17 dips per minute and shams 0.03 (p = 0.046 Welch, 0.032 Mann-Whitney). At
1.0 %, 16 of the 22 recordings have fewer than 0.5 dips per minute, so the count rests on few events. It is the
only p below 0.05 among the 16 tests, and the NE peaks behind the dips didn't change differently in step 1. Read it as
a lead to check in a larger cohort, not as a finding.

| The dip rate's answer at each threshold |
|---|
| ![Dip rate change vs. threshold](../figures/albumin_oscillations/threshold_sensitivity.png) |

*Figure 5. Change in albumin dip rate from before to after surgery (mean ± SEM), recordings with good albumin, at
thresholds from 0.25 to 1.0 % ΔF/F. Dotted line: the 0.5 % used in Table 1.
[PDF](../figures/albumin_oscillations/threshold_sensitivity.pdf).*

## Methodology

**Given:** albumin from the raw recordings, on the same time base as NE ([albumin report](albumin_signal.md)),
and NREM including microarousals, as in [step 1](nrem_ne_oscillations.md#methodology). Three recordings have
poor albumin, so every result is given with and without them.

**Blocker: NE's peak rule doesn't transfer to albumin.** Albumin's swings are a few times smaller than NE's, and
the signal carries faster fluctuations that are not tied to NE (Figure 1). A 1.5 % threshold would find almost no
dips, and a small one would count the fast fluctuations.

**Workaround: measure only the slow part.** We remove each recording's slow drift (its 5-min running mean) and
then everything faster than 0.1 Hz. Dips are the low points of that slow albumin, at least 10 s apart (as for NE)
and at least 0.5 % deep (prominence), about one standard deviation of the slow albumin (median 0.46 %). That is
a convenience pick: NE's 1.5 % is about three-quarters of NE's spread. Dips, not peaks, because albumin falls when NE rises. The threshold is a choice, so the dip rate is repeated at
0.25 to 1.0 %, and the size of the swings is also measured without any threshold (standard deviation of the slow
albumin in NREM).

**Albumin with NE.** An albumin dip "comes with" an NE peak if the two are within 5 s. The chance level comes
from the same count with every NE peak time shifted by a random 1 minute to a quarter of the recording (50
shifts), which keeps the number and spacing of the peaks but breaks any link to albumin. Statistics are as in
step 1: one value per mouse, the change from before to after surgery compared between groups.

## Caveats

- **4 SNI vs. 5 sham mice with good albumin.** With so few, the Mann-Whitney p can't go below 0.016, and only
  large effects could be seen. "No change" means none large enough to detect.
- **The NE–albumin link is not yet split into optical and vascular parts.** Blood absorbs light, so a rise in
  blood volume can dim the NE signal by itself ([albumin report](albumin_signal.md#the-optical-effect-of-blood)).
  Part of the coincidence of NE peaks and albumin dips may be optical. The next step tests it.
- **The p-values are not corrected** for the 16 tests. Correcting would only make them larger.
- **The albumin processing is ours** (slow drift and the 0.1 Hz cut-off), not Tina's. Different choices could
  shift the numbers, but the same choice applies to both groups and both runs.

## Questions

1. **What counts as an albumin oscillation for Tina?** We count dips of the slow albumin, at least 10 s apart and
   0.5 % deep. If she measured albumin swings before (peaks or troughs, a threshold, a frequency band), we can
   match her method, as we did for NE.

Questions about the data itself are in the [data overview](data_overview.md#questions).

## Appendix

### Assumptions made to run the analysis

1. **Albumin above 0.1 Hz is left out** of the measures, because it is unrelated to NE and doesn't change with
   sleep state. Our call (2026-12-21).
2. **Dip threshold 0.5 %,** with 0.25–1.0 % as a check, pending Tina's answer to question 1. Our call.
3. **Coinciding means within 5 s.** NE peaks are at least 10 s apart, so a 5-s window can't match one dip to two
   peaks. Our call.
4. **Poor albumin, and the data assumptions:** as in the [albumin report](albumin_signal.md#assumptions-made-to-run-the-analysis)
   and the [data overview](data_overview.md#assumptions-made-to-run-the-analysis).

### Terms explained

The numbered superscripts in the text point here.

#### 1. Spectrum and coherence

A **spectrum** shows how much of a signal's variation happens at each pace (frequency). A rhythm shows up as a
peak; NE's is at about 0.02 Hz, one cycle every 50 s. **Coherence** says, for each frequency, how consistently two
signals move together: 1 if one always follows the other with the same timing, 0 if they are unrelated. A
coherence of 0.43 means about 43 % of albumin's variation at that pace moves in step with NE. We compute both over
NREM stretches of at least 2 minutes (Welch's method, 2-min windows).

#### 2. Tests, prominence and CV

As in step 1; see its [terms explained](nrem_ne_oscillations.md#terms-explained). For a dip, prominence is how far
it falls below its surroundings.
