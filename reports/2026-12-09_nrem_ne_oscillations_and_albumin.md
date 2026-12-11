# NE oscillations in NREM sleep after nerve injury, and the albumin signal: first results

*2026-12-09. Code: [`ne_oscillations.py`](../ne_oscillations.py) (`python ne_oscillations.py`) and [`extract_albumin.py`](../extract_albumin.py). Which recording is used per mouse: [`sessions.py`](../sessions.py). Results: [`results/`](../results/) and [`figures/`](../figures/); all NE numbers are in [`stats_summary.txt`](../results/ne_oscillations/stats_summary.txt). This covers Tina's question 3 (NE oscillations in NREM, SNI vs. sham) and prepares the albumin signal for her questions on NE–albumin coupling.*

## Summary

- **The nerve injury did not change the NE oscillations in NREM sleep.** From baseline to day 30, SNI mice did not change differently from sham mice in any measure we tried: how often NE peaks, how large the swings are, how regular they are, how often a wake-up starts with an NE peak, and NREM bout length (Figure 1, Table 1). All p ≥ 0.15, most > 0.3, with 5 SNI and 6 sham mice.
- **At day 30 alone, SNI mice do have more NE peaks than shams** (1.4 vs. 1.1 per minute of NREM, p = 0.03). That is the same direction as Tina's earlier cohort but a much smaller gap: about 1.2 times the sham rate, where hers was about 3 times (0.046 vs. 0.016 Hz, i.e. 2.8 vs. 1.0 per minute), and amplitude doesn't differ here at all (hers was also about 3 times). **And the SNI mice already had about 18 % more before the surgery** (1.24 vs. 1.05, not significant). Their increase from baseline (+0.14 per minute) is not significantly larger than the shams' (+0.06; p = 0.67), because the changes vary a lot from mouse to mouse. So most of the day-30 difference was there before the injury, and the rest can't be told apart from chance. This is why we compare the change from baseline (see [Data and method](#data-and-method)).
- **Tina's method and ours agree.** Her method joins the NREM bouts end to end before finding peaks, and about 40 % of her peaks sit at a join. Counting on the uninterrupted recording instead gives 15 % fewer peaks, by the same amount in both groups (Figures 2 and 3), so the conclusion is the same either way. The result also doesn't depend on the 1.5 % peak-size threshold (Figure 3).
- **Albumin is now extracted for all 22 recordings and lines up exactly with the NE trace.** In good recordings it rises in REM (median +3 % above NREM) and dips when NE rises in NREM. Three recordings have poor albumin: mouse 9 at day 30 and mouse 13 in both runs. Left out, the albumin comparison is 4 SNI vs. 5 sham (5 vs. 6 with them).
- **Blood absorbs light, and this shows up in the signals** (albumin tends to rise when the 405 nm reference light dims). The coupling analysis must allow for it before reading an NE–albumin relationship as biology.

![NREM NE oscillation measures per mouse](../figures/ne_oscillations/paired_measures.png)

*Figure 1. Eight measures of the NE oscillations in NREM, per mouse, at baseline and day 30. Blue: sham; orange: SNI. Thin lines: one mouse; thick: group mean. Hollow: mouse 9 at day 30, whose NE Tina rated very noisy. Each measure is defined in Table 1. [PDF](../figures/ne_oscillations/paired_measures.pdf).*

## Data and method

- **Mice:** SNI 1, 3, 5, 9, 11; sham 13, 15, 17, 19, 21, 23. Each has a baseline recording (run 1) and one 30 days after surgery (run 2), about 3 h each, with NE (GRAB-NE), albumin and EEG/EMG. Sleep scored per second by Klaudia. Where a mouse has two sessions in a run, we use the one from Tina's overview.
- **Why the change from baseline:** each mouse's NE signal depends on its sensor expression and fiber placement, so mice differ before anything is done to them. Comparing the *change* in SNI with the *change* in sham removes that, and also any drift with time since implant that both groups share. Statistics use one value per mouse, never seconds or peaks. Tests: Welch's t-test and the Mann-Whitney test<sup>[1](#1-welchs-t-test-and-the-mann-whitney-test)</sup> on the change; p-values not corrected for the number of measures (which would only make them larger).
- **NE trace:** the NE in the scored files, which is Tina's processed trace (ΔF/F against the 405 nm reference, smoothed, 10 samples per second). We rebuilt it from the raw recordings and it matches (r = 0.99–1.00), starting at the first sample.
- **NREM includes microarousals.** A microarousal (MA) is a wake bout of up to 14 s between two NREM bouts (Tina's "< 15 s"). NE peaks often fall in MAs: counting only peaks scored NREM misses about a sixth of them. So NREM + MA is treated as one stretch of sleep.
- **The first 10 s of every recording are left out:** the photometry starts with a brief drop to about −100 %, and several recordings are scored NREM from the first second, so it could otherwise count as a huge NE peak.
- **NE peaks:** Tina's settings: peaks at least 10 s apart and at least 1.5 % ΔF/F above their surroundings (prominence<sup>[2](#2-prominence-and-p90p10)</sup>). Her method finds them in the NREM bouts joined end to end. Ours finds them in the uninterrupted recording and keeps those whose top falls in NREM or an MA (Figure 2). We reproduce MATLAB's `findpeaks` exactly, including the order of the two rules (Python's default does it the other way round and finds different peaks).

![Example of joined vs. continuous peak detection](../figures/ne_oscillations/example_joins.png)

*Figure 2. 15 minutes of mouse 3 at baseline. Top: the recording as it is, with the peaks we count (black in NREM, orange triangles in MAs; open circles in wake or REM are not counted). Bottom: the same NREM bouts joined end to end, as in Tina's method. The jump at a join can count as a peak (×): these are often real MA peaks seen from the other side of the gap, but some are artefacts of the join.*

## Results

**Table 1. NE oscillations in NREM, group mean at baseline → day 30, and the SNI vs. sham test on the change.** Per-recording values: [`per_recording.csv`](../results/ne_oscillations/per_recording.csv); all tests: [`stats.csv`](../results/ne_oscillations/stats.csv).

| Measure | Sham (n = 6) | SNI (n = 5) | p, change SNI vs. sham (Welch / Mann-Whitney) |
|---|---|---|---|
| NE peaks per min of NREM, Tina's method | 1.25 → 1.34 | 1.47 → 1.61 | 0.81 / 0.54 |
| NE peaks per min of NREM + MA, continuous | 1.05 → 1.11 | 1.24 → 1.38 | 0.67 / 0.25 |
| Amplitude, Tina's method (P90–P10<sup>[2](#2-prominence-and-p90p10)</sup> per bout, mean; % ΔF/F) | 2.8 → 3.1 | 3.4 → 3.3 | 0.36 / 0.33 |
| Amplitude in bouts ≥ 60 s (P90–P10, % ΔF/F) | 3.8 → 3.8 | 4.5 → 4.1 | 0.39 / 0.54 |
| Size of a typical peak (median prominence, % ΔF/F) | 3.2 → 3.3 | 3.3 → 3.1 | 0.37 / 0.33 |
| Irregularity of peak timing (CV<sup>[3](#3-coefficient-of-variation-cv)</sup> of peak-to-peak intervals) | 0.45 → 0.42 | 0.45 → 0.49 | 0.25 / 0.33 |
| Wake-ups (wake ≥ 15 s) with an NE peak in the first 30 s | 68 % → 76 % | 69 % → 84 % | 0.69 / 0.66 |
| Mean NREM bout length (s) | 56 → 66 | 58 → 66 | 0.87 / 0.93 |

- **Without mouse 9's day 30 (very noisy NE)** nothing changes: all p ≥ 0.15.
- **Day 30 on its own** (not the test of the injury, for comparison with Tina's earlier cohort): SNI have more peaks (continuous count p = 0.03; Tina's count p = 0.055) and slightly more irregular timing (p = 0.05–0.06). Amplitude doesn't differ (all p ≥ 0.5), unlike in Tina's earlier cohort. Even the peak-rate gap is far smaller than hers: SNI ÷ sham is 1.2 with her method (1.61 vs. 1.34 per minute), against about 2.9 in her earlier figure. Her figure shows NE at day 30 only, although that cohort also had a baseline recording, so we can't tell whether its SNI mice already differed before surgery. The numbers in her figure came from peak-to-peak period and peak-to-trough amplitude, not the code she sent us, so only the SNI ÷ sham ratios are comparable, not the raw values. At baseline, before surgery, SNI mice already had more peaks (p = 0.35) and larger amplitudes (p = 0.13–0.4); with 5 and 6 mice that doesn't reach significance, but it accounts for most of the day-30 difference (0.19 of the 0.26 peaks per minute).
- **NREM bouts tend to be longer at day 30 in both groups** (about +9 s; not significant within either group). If real, it is time or habituation, not the injury. It matters for Tina's method: fewer bouts means fewer joins.

**Joining and the threshold.** Joining adds peaks in proportion: our continuous count is a median 85 % of Tina's, in both groups (SNI 0.85, sham 0.85; Figure 3, left). A fixed 1.5 % threshold also ties the count to how strong each mouse's signal is: mouse 9 (baseline) and mouse 13 have the weakest NE swings and among the fewest peaks. Repeating the comparison at thresholds from 0.5 to 3 % gives the same answer at every one (Figure 3, right).

| Joining adds peaks to every recording | The answer doesn't depend on the threshold |
|---|---|
| ![Tina's rate vs. continuous rate](../figures/ne_oscillations/join_effect.png) | ![Rate change vs. threshold](../figures/ne_oscillations/threshold_sensitivity.png) |

*Figure 3. Left: NE peak rate per recording, Tina's method (x) vs. the continuous count (y); dashed line = equal. Right: change in peak rate from baseline to day 30 (mean ± SEM) at peak thresholds from 0.5 to 3 % ΔF/F; dotted line = Tina's 1.5 %.*

### Albumin

**How it was extracted.** The red (albumin) signal was taken from the raw recordings and processed like NE: smoothed and brought to 10 samples per second. Because the scored NE starts at the first sample of the raw recording, the two line up exactly, with no alignment needed. There is no reference channel for red, so the slow change over the night (tracer clearance, bleaching) is removed with a smooth curve over time (a 2nd-order polynomial). We don't know how Tina processed albumin; ours looks like the screenshots in her overview. Per-recording checks: [`extraction_check.csv`](../results/albumin_extraction/extraction_check.csv).

![Albumin, baseline, all mice](../figures/albumin_extraction/albumin_run1.png)

*Figure 4. Albumin through the whole baseline night, every mouse (1-s means). Pink: REM; yellow: wake ≥ 15 s. Day 30: [`albumin_run2.png`](../figures/albumin_extraction/albumin_run2.png). PDFs alongside.*

**What it shows in good recordings:**

- **Albumin rises in REM,** on average 0.8 to 7 % (median 3 %) above NREM, with a visible rise in nearly every REM episode (Figure 4): more blood in the brain in REM, as expected.
- **In NREM it dips when NE rises.** With the slow drift removed, the correlation between NE and albumin in NREM is −0.21 to −0.57 in all 19 good recordings. This fits NE constricting the vessels, which is what Tina wants to test.

**Blood absorbs light, so part of this relationship can be optical.** More blood under the fiber means more red tracer but also less light coming back at other colours. In all 19 good recordings the albumin and the 405 nm reference move in opposite directions in NREM (r −0.26 to −0.61 with slow drift removed): when blood volume rises, the reference dims. The NE signal is corrected with that same reference, so blood volume can leak into the NE trace and create, or hide, part of an NE–albumin relationship. The coupling analysis (next step) has to separate the two, for example by checking whether the albumin change *follows* the NE change in time and by how much the result changes with the reference removed.

**Recordings with poor albumin.** The same blood-absorption signature works as a quality check: where the red signal really is blood volume, it must move against the 405 reference. In three recordings it doesn't, or only weakly (r +0.04, +0.02, −0.12, against −0.26 to −0.61 in all the others):

| Recording | Signature (r, albumin vs. 405) | REM rise | Tina's note |
|---|---|---|---|
| Mouse 9, day 30 (SNI) | +0.04 | 0.7 % | NE and albumin very noisy |
| Mouse 13, day 30 (sham) | +0.02 | 0.3 % | albumin noisy |
| Mouse 13, baseline (sham) | −0.12 | 1.1 % | — (also has an optical jump, below) |

These will be reported with and without. Without them, mouse 13 has no usable albumin in either run and mouse 9 none at day 30, so the change in albumin is 4 SNI vs. 5 sham.

## Other findings for Tina

- **EEG channel (her question):** her `Data(2,:)` is **EEGFP**, not EEG2. In all 26 recordings only `EMG`, `EEGFP` and `TTL` were switched on, so EEG2 and EEG3 were never recorded. We checked that the EEG in every scored file is the EEGFP channel of the raw `.bin` file.
- **Fiber-to-mouse assignment confirmed in all 22 recordings:** in a session folder `..._MouseX_MouseY...`, MouseX is fiber A and MouseY fiber C.
- **A corrupted stretch** in the session holding mice 13 and 11 (baseline) at about 1546 s: missing values, zeros and nonsense values. Her NE already handled it; we bridge it in all channels.
- **Mouse 13's baseline has an optical jump at 163.8 min,** in NE, albumin and the 405 reference at the same moment (a fiber or cable moved). We use it up to 163 min. Mouse 13's NE swings are also the weakest of the shams in both runs.
- **Mouse 23's baseline albumin looks clean to us,** with clear REM rises and the normal blood-absorption signature, although she rated it "not good". Kept for now; what did she see?

## Caveats

- **5 SNI vs. 6 sham.** Even a difference in the change as large as one standard deviation between mice could easily be missed. "No difference" here means none large enough to detect, not proof that there is none.
- **Day 30 only.** Whether the injury changes NE oscillations at another time, or after the sleep deprivation run, is open.
- **Our peaks come from Tina's processed NE trace** at 10 samples per second, not from her full-rate trace. Its smoothing makes the difference small, but her own numbers may differ slightly from ours.
- **Albumin baseline method is ours,** not Tina's. Its slow trends (over minutes) depend on that choice; the REM rises and NREM dips we use do not.

## Next steps

- **Albumin oscillations in NREM (her Q1, Q7):** albumin swings in NREM are small (SD about 0.4–1.1 % once the slow drift is removed), so Tina's 1.5 % NE threshold can't be reused. First check whether albumin has its own rhythm in NREM or only follows NE.
- **NE–albumin coupling in NREM (Q2, Q4, Q5),** allowing for the light absorption described above; SNI vs. sham, change from baseline.
- Later: NE and albumin around state transitions (Q6), NE peaks and arousals (Q8), sleep spindles (Q9).
- **Question for Tina about her earlier cohort:** did she compare the NE oscillations at baseline as well as at day 30, and how were the published frequency and amplitude measured? That tells us whether the two cohorts really disagree or were measured differently.
- **Small question for Tina: when was the surgery?** We don't have the dates. Baseline was recorded 5–7 March 2025 and day 30 on 13–18 May, about 10 weeks apart, so the surgery was probably around mid-April. Comparing against sham accounts for that gap, but it would help to know the exact date for each mouse.

## Appendix: terms explained

The numbered superscripts in the text point here.

### 1. Welch's t-test and the Mann-Whitney test

Both ask whether the SNI mice's changes differ from the sham mice's changes. Welch's t-test compares the two group means and allows the groups to differ in how spread out they are. The Mann-Whitney test uses only the order: it ranks all 11 changes and asks whether the SNI ones sit higher or lower than expected by chance. It doesn't assume the values follow a bell curve, which can't be checked with 5 and 6 mice. When both give a large p, as here, the conclusion doesn't hang on that assumption.

### 2. Prominence and P90–P10

**Prominence** is how far a peak rises above the higher of the two lowest points on either side of it before the signal climbs to a taller peak. It measures the peak itself, not where it sits, so a peak on a slow upward drift isn't counted as large. **P90–P10** is the range covered by the middle 80 % of the values in a bout: the 90th minus the 10th percentile. It measures the size of the swings while ignoring the most extreme 10 % at each end.

### 3. Coefficient of variation (CV)

The standard deviation of the time between consecutive peaks, divided by its mean. 0 would be a perfect clock; larger means less regular. Here about 0.45: the gaps typically vary by about ±45 % around their average. Only gaps within one stretch of sleep count, not across a wake bout.
