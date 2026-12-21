# Does nerve injury change the NE oscillations in NREM sleep?

*Last revised 2026-12-21. Code: [`ne_oscillations.py`](../ne_oscillations.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/ne_oscillations/stats_summary.txt`](../results/ne_oscillations/stats_summary.txt), per recording in [`per_recording.csv`](../results/ne_oscillations/per_recording.csv), every test in [`stats.csv`](../results/ne_oscillations/stats.csv).*

In NREM sleep, NE rises and falls about once a minute ([background](../background.md)). Tina's earlier cohort found
faster and larger swings in SNI mice than in shams after surgery. Here each mouse was recorded twice:
**before surgery** (5–7 March 2025) and **after surgery** (13–18 May 2025; Tina's "baseline" and "day 30"), with the SNI or sham operation in between. This report tests whether the nerve injury changes the swings from before to after surgery. It covers Tina's
question 3, and question 7 for NE. It can't yet say anything about the sleep deprivation run (not uploaded) or
about other times after surgery. It answers:

1. Does the nerve injury change how often NE peaks in NREM, how large and how regular the swings are?
2. After surgery, do SNI mice differ from shams, as in Tina's earlier cohort?
3. Does the answer depend on how the peaks are counted?

## Summary

- **(1) The nerve injury did not change the NE oscillations in NREM sleep.** From before to after surgery, SNI mice
  changed no differently from shams in any of the eight measures in Table 1: how often NE peaks, how large the
  swings are, how regular they are, how often a wake-up starts with an NE peak, and NREM bout length. All p ≥ 0.15,
  most > 0.3, with 5 SNI and 6 sham mice. With this few mice, that rules out only large effects (see
  [Caveats](#caveats)).
- **(2) After surgery SNI mice have more NE peaks than shams, but most of that gap was there before surgery.**
  After surgery: 1.38 vs. 1.11 peaks per minute of NREM (p = 0.03). Before surgery: already 1.24 vs. 1.05
  (p = 0.35). The change, +0.14 in SNI against +0.06 in sham, does not differ (p = 0.67). The gap after surgery
  points the same way as Tina's earlier cohort but is much smaller: SNI ÷ sham is about 1.2 here and about 2.9 in
  her figure. Amplitude doesn't differ after surgery here; in her cohort it was about 3 times larger.
- **(3) The answer is the same however the peaks are counted.** Tina's method joins the NREM bouts end to end
  before finding peaks. Counting on the uninterrupted recording instead finds a median 85 % as many peaks, in both
  groups alike. The answer also stays the same at every peak threshold
  from 0.5 to 3 % ΔF/F (Figure 3).

![NREM NE oscillation measures per mouse](../figures/ne_oscillations/paired_measures.png)

*Figure 1. The eight measures of Table 1, per mouse, before and after surgery. Blue: sham; orange: SNI. Thin lines:
one mouse; thick: group mean. Hollow: mouse 9 after surgery, whose NE Tina rated very noisy.
[PDF](../figures/ne_oscillations/paired_measures.pdf).*

## Results

### The change from before to after surgery

No measure changes differently in SNI and sham mice (Table 1). Without mouse 9 after surgery (very noisy NE), all
p ≥ 0.15 as well.

**Table 1. NE oscillations in NREM: group mean before → after surgery, and the SNI vs. sham test on the change.**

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

NREM bouts are about 9 s longer after surgery in both groups (not significant within either group). If that's real,
it comes from time or habituation, not from the injury. It matters for Tina's method, because fewer bouts mean
fewer joins.

### SNI against sham after surgery, and before

After surgery, SNI mice have more peaks than shams, but the gap before surgery accounts for most of it: 0.19 of
the 0.26 peaks per minute. After surgery, the continuous count gives p = 0.03 and Tina's count p = 0.055. Peak timing is
slightly more irregular in SNI (p = 0.05–0.06), and amplitude doesn't differ (all p ≥ 0.5). Before surgery, SNI
mice already had more peaks (p = 0.35) and larger swings (p = 0.13–0.4). With 5 and 6 mice those gaps aren't
significant, but they are as large as most of the gap after surgery.

This comparison after surgery is not the test of the injury. It is here for comparison with Tina's earlier
cohort. Her figure shows NE 30 days after surgery only, so we can't tell whether that cohort's SNI mice also differed before surgery. Her
figure's numbers came from peak-to-peak period and peak-to-trough amplitude, not from the code she sent us, so only
the SNI ÷ sham ratios are comparable: about 1.2 here (1.61 vs. 1.34 per minute with her method) against about 2.9 in
hers (0.046 vs. 0.016 Hz).

### How the peaks are counted

Joining the bouts adds peaks in proportion, so it doesn't change the comparison. Our continuous count is a median
85 % of Tina's in both groups (Figure 3, left). A fixed 1.5 % threshold ties the count to how strong each mouse's
signal is: mouse 9 (before surgery) and mouse 13 have the weakest NE swings and among the fewest peaks. At every
threshold from 0.5 to 3 %, the SNI and sham changes still don't differ (Figure 3, right).

| Joining adds peaks to every recording | The answer doesn't depend on the threshold |
|---|---|
| ![Tina's rate vs. continuous rate](../figures/ne_oscillations/join_effect.png) | ![Rate change vs. threshold](../figures/ne_oscillations/threshold_sensitivity.png) |

*Figure 3. Left: NE peak rate per recording, Tina's method (x) against the continuous count (y); dashed line:
equal. Right: change in peak rate from before to after surgery (mean ± SEM) at thresholds from 0.5 to 3 % ΔF/F; dotted
line: Tina's 1.5 %.*

## Methodology

**Given:** 5 SNI mice (1, 3, 5, 9, 11) and 6 shams (13, 15, 17, 19, 21, 23), each recorded for about 3 h before
surgery and again after it. The NE trace is the one in the scored files: Tina's processed trace
(ΔF/F against the 405 nm reference, smoothed, 10 samples per second). Klaudia scored sleep per second. What the
recordings hold and look like, and the checks on them, are in the [data overview](data_overview.md).

**Comparing changes, not the recordings after surgery alone.** Each mouse's NE signal depends on its sensor
expression and fiber placement, so mice differ before anything is done to them. Comparing the *change* in SNI mice with the *change* in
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

*Figure 2. 15 minutes of mouse 3 before surgery. Top: the recording as it is, with the peaks we count (black dots:
NREM; orange triangles: MAs; open circles: wake or REM, not counted). Bottom: the same NREM bouts joined end to
end, as in Tina's method. A jump at a join can count as a peak (×). Many of these are real MA peaks seen from the
other side of the gap; some are artefacts of the join.*

## Caveats

- **5 SNI vs. 6 sham mice.** A difference in the change as large as one between-mouse standard deviation could
  easily be missed. "No difference" here means none large enough to detect, not proof that there is none.
- **One time after surgery.** Whether the injury changes NE oscillations at another time, or after
  sleep deprivation, is open.
- **Peaks come from Tina's processed NE trace at 10 samples per second,** not her full-rate trace. Its smoothing
  makes the difference small, but her own numbers may differ slightly from ours.
- **The p-values are not corrected** for the eight measures. Correcting would only make them larger.

## Questions

1. **Tina's earlier cohort:** did she compare the NE oscillations before surgery as well as 30 days after, and
   how were the published frequency and amplitude measured? If its SNI mice also differed before surgery, the two
   cohorts agree. If they didn't, the cohorts disagree.

Questions about the data itself, such as the surgery dates, are in the
[data overview](data_overview.md#questions).

## Appendix

### Assumptions made to run the analysis

1. **Mouse 9 after surgery** is reported with and without, because Tina rated its NE very noisy. Our call.
2. **The data assumptions** in the [data overview](data_overview.md#assumptions-made-to-run-the-analysis): Tina's
   session per mouse, microarousal = wake of up to 14 s between NREM bouts, the first 10 s of every recording left
   out, and mouse 13's recording before surgery used up to 163 min (an optical jump).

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
