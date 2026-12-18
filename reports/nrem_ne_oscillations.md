# Does nerve injury change the NE oscillations in NREM sleep?

*Last revised 2026-12-18. Code: [`ne_oscillations.py`](../ne_oscillations.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/ne_oscillations/stats_summary.txt`](../results/ne_oscillations/stats_summary.txt), per recording in [`per_recording.csv`](../results/ne_oscillations/per_recording.csv), every test in [`stats.csv`](../results/ne_oscillations/stats.csv).*

In NREM sleep, NE rises and falls about once a minute ([background](../background.md)). Tina's earlier cohort found
faster and larger swings in SNI mice at day 30 than in shams. This report tests whether the nerve injury changes
the swings in this cohort, from each mouse's baseline to day 30. It covers Tina's question 3, and question 7 for NE.
It can't yet say anything about the sleep deprivation run (not uploaded) or about times other than day 30. It
answers:

1. Does the nerve injury change how often NE peaks in NREM, how large and how regular the swings are?
2. Do SNI mice at day 30 differ from shams, as in Tina's earlier cohort?
3. Does the answer depend on how the peaks are counted?

## Summary

- **(1) The nerve injury did not change the NE oscillations in NREM sleep.** From baseline to day 30, SNI mice
  changed no differently from shams in any of the eight measures in Table 1: how often NE peaks, how large the
  swings are, how regular they are, how often a wake-up starts with an NE peak, and NREM bout length. All p ≥ 0.15,
  most > 0.3, with 5 SNI and 6 sham mice. With this few mice, that rules out only large effects (see
  [Caveats](#caveats)).
- **(2) At day 30 SNI mice have more NE peaks than shams, but most of that gap was there before the surgery.**
  At day 30: 1.38 vs. 1.11 peaks per minute of NREM (p = 0.03). At baseline: already 1.24 vs. 1.05 (p = 0.35).
  The change from baseline, +0.14 in SNI against +0.06 in sham, does not differ (p = 0.67). The day-30 gap points
  the same way as Tina's earlier cohort but is much smaller: SNI ÷ sham is about 1.2 here and about 2.9 in her
  figure. Amplitude doesn't differ at day 30 here; in her cohort it was about 3 times larger.
- **(3) The answer is the same however the peaks are counted.** Tina's method joins the NREM bouts end to end
  before finding peaks. Counting on the uninterrupted recording instead finds a median 85 % as many peaks, in both
  groups alike. The answer also stays the same at every peak threshold
  from 0.5 to 3 % ΔF/F (Figure 3).

![NREM NE oscillation measures per mouse](../figures/ne_oscillations/paired_measures.png)

*Figure 1. The eight measures of Table 1, per mouse, at baseline and day 30. Blue: sham; orange: SNI. Thin lines:
one mouse; thick: group mean. Hollow: mouse 9 at day 30, whose NE Tina rated very noisy.
[PDF](../figures/ne_oscillations/paired_measures.pdf).*

## Results

### The change from baseline to day 30

No measure changes differently in SNI and sham mice (Table 1). Without mouse 9's day 30 (very noisy NE), all
p ≥ 0.15 as well.

**Table 1. NE oscillations in NREM: group mean at baseline → day 30, and the SNI vs. sham test on the change.**

| Measure | Sham (n = 6) | SNI (n = 5) | p, change SNI vs. sham (Welch / Mann-Whitney<sup>[1](#1-welchs-t-test-and-the-mann-whitney-test)</sup>) |
|---|---|---|---|
| NE peaks per min of NREM, Tina's method | 1.25 → 1.34 | 1.47 → 1.61 | 0.81 / 0.54 |
| NE peaks per min of NREM + MA, continuous | 1.05 → 1.11 | 1.24 → 1.38 | 0.67 / 0.25 |
| Amplitude, Tina's method (P90–P10<sup>[2](#2-prominence-and-p90p10)</sup> per bout, mean; % ΔF/F) | 2.8 → 3.1 | 3.4 → 3.3 | 0.36 / 0.33 |
| Amplitude in bouts ≥ 60 s (P90–P10, % ΔF/F) | 3.8 → 3.8 | 4.5 → 4.1 | 0.39 / 0.54 |
| Size of a typical peak (median prominence<sup>[2](#2-prominence-and-p90p10)</sup>, % ΔF/F) | 3.2 → 3.3 | 3.3 → 3.1 | 0.37 / 0.33 |
| Irregularity of peak timing (CV<sup>[3](#3-coefficient-of-variation-cv)</sup> of peak-to-peak intervals) | 0.45 → 0.42 | 0.45 → 0.49 | 0.25 / 0.33 |
| Wake-ups (wake ≥ 15 s) with an NE peak in the first 30 s | 68 % → 76 % | 69 % → 84 % | 0.69 / 0.66 |
| Mean NREM bout length (s) | 56 → 66 | 58 → 66 | 0.87 / 0.93 |

NREM bouts are about 9 s longer at day 30 in both groups (not significant within either group). If that's real,
it comes from time or habituation, not from the injury. It matters for Tina's method, because fewer bouts mean
fewer joins.

### SNI against sham at day 30, and at baseline

At day 30, SNI mice have more peaks than shams, but the gap at baseline accounts for most of it: 0.19 of the 0.26
peaks per minute. At day 30, the continuous count gives p = 0.03 and Tina's count p = 0.055. Peak timing is
slightly more irregular in SNI (p = 0.05–0.06), and amplitude doesn't differ (all p ≥ 0.5). At baseline, before
any surgery, SNI mice already had more peaks (p = 0.35) and larger swings (p = 0.13–0.4). With 5 and 6 mice
those baseline gaps aren't significant, but they are as large as most of the day-30 gap.

This day-30 comparison is not the test of the injury. It is here for comparison with Tina's earlier cohort. Her
figure shows NE at day 30 only, so we can't tell whether that cohort's SNI mice also differed before surgery. Her
figure's numbers came from peak-to-peak period and peak-to-trough amplitude, not from the code she sent us, so only
the SNI ÷ sham ratios are comparable: about 1.2 here (1.61 vs. 1.34 per minute with her method) against about 2.9 in
hers (0.046 vs. 0.016 Hz).

### How the peaks are counted

Joining the bouts adds peaks in proportion, so it doesn't change the comparison. Our continuous count is a median
85 % of Tina's in both groups (Figure 3, left). A fixed 1.5 % threshold ties the count to how strong each mouse's
signal is: mouse 9 (baseline) and mouse 13 have the weakest NE swings and among the fewest peaks. At every
threshold from 0.5 to 3 %, the SNI and sham changes still don't differ (Figure 3, right).

| Joining adds peaks to every recording | The answer doesn't depend on the threshold |
|---|---|
| ![Tina's rate vs. continuous rate](../figures/ne_oscillations/join_effect.png) | ![Rate change vs. threshold](../figures/ne_oscillations/threshold_sensitivity.png) |

*Figure 3. Left: NE peak rate per recording, Tina's method (x) against the continuous count (y); dashed line:
equal. Right: change in peak rate from baseline to day 30 (mean ± SEM) at thresholds from 0.5 to 3 % ΔF/F; dotted
line: Tina's 1.5 %.*

## Methodology

**Given:** 5 SNI mice (1, 3, 5, 9, 11) and 6 shams (13, 15, 17, 19, 21, 23), each recorded for about 3 h at
baseline and again 30 days after surgery. The NE trace is the one in the scored files: Tina's processed trace
(ΔF/F against the 405 nm reference, smoothed, 10 samples per second). We rebuilt it from the raw recordings and
it matches (r = 0.99–1.00). Klaudia scored sleep per second.

**Comparing changes, not day 30 alone.** Each mouse's NE signal depends on its sensor expression and fiber
placement, so mice differ before anything is done to them. Comparing the *change* in SNI mice with the *change* in
shams removes those differences. It also removes any drift with time since implant that both groups share. The
statistics use one value per mouse, never seconds or peaks.

**NREM includes microarousals.** A microarousal (MA) is a wake bout of up to 14 s between two NREM bouts (Tina's
"< 15 s"). NE peaks often fall in MAs, and counting only the peaks scored NREM misses about a sixth of them. So
NREM + MA is treated as one stretch of sleep.

**Finding peaks.** Both methods use Tina's settings: peaks at least 10 s apart that stand at least 1.5 % ΔF/F
above their surroundings (prominence<sup>[2](#2-prominence-and-p90p10)</sup>). Her method finds them in the NREM bouts joined end to end. Ours finds
them in the uninterrupted recording and keeps those whose top falls in NREM or an MA (Figure 2). Joining creates a
jump at each join, which can count as a peak. Our code reproduces MATLAB's `findpeaks` exactly, including the order
in which it applies the two rules. Python's default applies them the other way round and finds different peaks.

![Example of joined vs. continuous peak detection](../figures/ne_oscillations/example_joins.png)

*Figure 2. 15 minutes of mouse 3 at baseline. Top: the recording as it is, with the peaks we count (black dots:
NREM; orange triangles: MAs; open circles: wake or REM, not counted). Bottom: the same NREM bouts joined end to
end, as in Tina's method. A jump at a join can count as a peak (×). Many of these are real MA peaks seen from the
other side of the gap; some are artefacts of the join.*

## Caveats

- **5 SNI vs. 6 sham mice.** A difference in the change as large as one between-mouse standard deviation could
  easily be missed. "No difference" here means none large enough to detect, not proof that there is none.
- **Day 30 only.** Whether the injury changes NE oscillations at another time, or after sleep deprivation, is open.
- **Peaks come from Tina's processed NE trace at 10 samples per second,** not her full-rate trace. Its smoothing
  makes the difference small, but her own numbers may differ slightly from ours.
- **The p-values are not corrected** for the eight measures. Correcting would only make them larger.

## Questions

1. **Tina's earlier cohort:** did she compare the NE oscillations at baseline as well as at day 30, and how were
   the published frequency and amplitude measured? If its SNI mice also differed at baseline, the two cohorts
   agree. If they didn't, the cohorts disagree.
2. **Surgery dates:** when was each mouse operated on? Baseline was recorded 5–7 March 2025 and day 30 on
   13–18 May, about 10 weeks apart, so the surgery was probably around mid-April. Comparing against sham accounts
   for the gap. The exact dates would show whether "day 30" means the same delay for every mouse.

## Appendix

### Assumptions made to run the analysis

1. **Session per mouse:** where a mouse has two sessions in a run, we use the one Tina picked in her overview
   (2026-12-09).
2. **Microarousal:** a wake bout up to 14 s between NREM bouts, from Tina's "< 15 s" (2026-12-09).
3. **Mouse 9 at day 30** is reported with and without, because Tina rated its NE very noisy. Our call.
4. **The first 10 s of every recording are left out.** The photometry starts with a brief drop to about −100 %,
   and several recordings are scored NREM from the first second, so the drop could count as a huge NE peak. Our
   call.
5. **Mouse 13's baseline is used up to 163 min,** because of an optical jump at 163.8 min (see the
   [albumin report's data checks](albumin_signal.md#data-checks-on-the-raw-recordings)). Our call.

### Terms explained

The numbered superscripts in the text point here.

#### 1. Welch's t-test and the Mann-Whitney test

Both ask whether the SNI mice's changes differ from the sham mice's. Welch's t-test compares the two group means
and allows the groups to differ in spread. The Mann-Whitney test uses only the order: it ranks all 11 changes and
asks whether the SNI ones sit higher or lower than chance would put them. It doesn't assume a bell curve, which
can't be checked with 5 and 6 mice. When both give a large p, as here, the conclusion doesn't hang on that
assumption.

#### 2. Prominence and P90–P10

A peak's **prominence** is how far it rises above the higher of the two lowest points on either side of it, before
the signal climbs to a taller peak. It measures the peak itself, so a peak riding a slow upward drift isn't counted
as large. **P90–P10** is the range of the middle 80 % of the values in a bout (90th minus 10th percentile): the size
of the swings, ignoring the most extreme 10 % at each end.

#### 3. Coefficient of variation (CV)

The standard deviation of the time between consecutive peaks, divided by its mean. 0 would be a perfect clock;
larger is less regular. Here it is about 0.45: the gaps typically vary by about ±45 % around their average. Only
gaps within one stretch of sleep count, not gaps across a wake bout.
