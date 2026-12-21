# The data: what the recordings hold and what they look like

*Last revised 2026-12-21. Code: [`data_overview.py`](../data_overview.py); recording used per mouse: [`sessions.py`](../sessions.py). Numbers: [`results/data_overview/stats_summary.txt`](../results/data_overview/stats_summary.txt), per recording in [`per_recording.csv`](../results/data_overview/per_recording.csv); fiber and albumin checks in [`results/albumin_extraction/extraction_check.csv`](../results/albumin_extraction/extraction_check.csv) ([`extract_albumin.py`](../extract_albumin.py)).*

This report checks the uploaded recordings against what Tina told us about them and shows what they look like,
before the other reports answer her questions. Each mouse was recorded twice:
**before surgery** (5–7 March 2025) and **after surgery** (13–18 May 2025; Tina's "baseline" and "day 30"), with the SNI or sham operation in between. The
sleep deprivation recordings are not uploaded yet. It answers:

1. Does the data match what we were told?
2. What do the recordings look like?
3. What problems are in the data, and how are they handled?

## Summary

- **(1) The data matches what we were told, with one exception: only one EEG channel was recorded.** There are
  11 mice (5 SNI, 6 sham), each with one recording before surgery (5–7 March 2025) and one after (13–18 May), 22
  in all, each with about 3 h of NE, albumin and sleep scoring. The EEG is the `EEGFP` channel. `EEG2` and
  `EEG3` were never switched on.
- **(2) Every recording shows the expected pattern** (Figures 1 and 2). NE swings about once a minute through
  NREM, drops in every REM episode and sits high in long wake. NREM is 49–77 % of the time and REM 2–10 %. Each
  recording has 60–169 microarousals, but only 0–6 REM episodes of at least 90 s entered from NREM.
- **(3) There are nine problems, and none blocks the analysis.** The [problems table](#problems-and-how-they-are-handled)
  gives each one and what was done about it. Three change the other reports' numbers. Mouse 9 after surgery has
  very noisy NE and albumin, so it is reported with and without. Three recordings have poor albumin, also
  reported with and without. Mouse 13's recording before surgery is cut at an optical jump.

![NE before surgery, every mouse](../figures/data_overview/ne_run1.png)

*Figure 1. NE through the whole recording before surgery, every mouse (the scored trace as uploaded, 1-s means).
Pink: REM; yellow: wake of 15 s or more; white: NREM and microarousals. The spike at time 0 is the photometry
start-up (problem 1). Dashed line: where mouse 13's recording is cut (problem 2).
[PDF](../figures/data_overview/ne_run1.pdf).*

![NE after surgery, every mouse](../figures/data_overview/ne_run2.png)

*Figure 2. The same, after surgery. "(noisy)": mouse 9, whose NE Tina rated very noisy.
[PDF](../figures/data_overview/ne_run2.pdf).*

## Results

### What we were told and what the data shows

All of it matches, except the EEG channel (Table 1).

**Table 1. Each item checked against the data.**

| Item | What we were told | What the data shows | How it's handled |
|---|---|---|---|
| Mice and groups | SNI: 1, 3, 5, 9, 11; sham: 13, 15, 17, 19, 21, 23 | All 11 mice, before and after surgery | — |
| Sessions | Tina's overview picks one where a mouse has two | Two sessions for mice 1, 3 and 9 before surgery and 11 after | Her pick is used ([assumption 1](#assumptions-made-to-run-the-analysis)) |
| Timing | Before surgery, and 30 days after | Before: 5–7 March 2025. After: 13–18 May, about 10 weeks later. Surgery dates are not in the data | [Question 1](#questions) |
| Length | About 3 h | NE: 179–185 min. Scoring: 179–186 min, except mice 5 and 9 after surgery (304 min scored, NE stops at 182.5 min) | Only the part with NE is used |
| EEG channel | Tina's code reads `Data(2,:)` as `EEG2` | Only `EMG`, `EEGFP` and `TTL` were switched on, in all 26 recordings. `Data(2,:)` is `EEGFP`, and so is the EEG in every scored file | Spindles will use `EEGFP`. Answer to Tina |
| Sleep scoring | Wake, NREM, REM per second. Microarousal: wake < 15 s | Three states only, no microarousal class. No unscored second where there is NE | Microarousal = wake bout of up to 14 s between NREM bouts ([assumption 2](#assumptions-made-to-run-the-analysis)) |
| NE trace | Tina's processing: against the 405 nm reference, ~1-s smoothing, 10 samples per second | Rebuilt from the raw recordings, it matches the scored NE (r = 0.99–1.00) and starts at the first raw sample | Scored NE used as is. Albumin needs no alignment |
| Fibers | Session folder `..._MouseX_MouseY...` | MouseX on fiber A, MouseY on fiber C, confirmed in all 22 recordings by matching the NE | — |
| Albumin | Red fluorescent albumin | On the red channels of fibers A and C (`560B`, `560D`). The other two red channels are empty | — |

### What the recordings look like

In every recording NE swings about once a minute through NREM, falls in every REM episode and stays high through
long wake (Figures 1 and 2). The swings are smallest in mouse 9 (standard deviation in NREM 0.80 % ΔF/F after
surgery, 1.16 before) and mouse 13 (1.12 after), against 1.5–2.7 % in all the others.

Sleep varies a lot between recordings (Table 2). REM episodes are few: Tina's transition traces need REM of at
least 90 s, and recordings have 0–6 of them. Mouse 1 after surgery has none, and mouse 5 before surgery has one.
Averages per mouse around NREM→REM transitions will rest on few episodes.

**Table 2. Sleep in the part of each recording with NE: range over the 11 mice (median).**

| | Before surgery | After surgery |
|---|---|---|
| NREM (% of time) | 56–77 (62) | 49–72 (65) |
| REM (% of time) | 1.9–10.5 (7.3) | 3.0–9.5 (8.2) |
| Wake ≥ 15 s (% of time) | 12–32 (24) | 14–43 (22) |
| Microarousals (% of time) | 4.0–8.6 (6.5) | 3.8–6.9 (4.4) |
| Microarousals per recording | 66–169 (99) | 60–167 (85) |
| REM episodes entered from NREM | 3–13 (9) | 6–18 (10) |
| … of which ≥ 90 s | 1–6 (4) | 0–5 (4) |

These are descriptions, not comparisons. Whether sleep differs between SNI and sham is not tested here.

### Problems and how they are handled

**Table 3. Problems found in the data.** Problems 2, 4 and 5 change the other reports' numbers, which they say.

| # | Problem | Where | What was done |
|---|---|---|---|
| 1 | Photometry start-up: NE drops to about −100 % for half a second (albumin for longer). Several recordings are scored NREM from the first second, so the drop could count as a huge NE peak | Every recording | The first 10 s are left out ([assumption 3](#assumptions-made-to-run-the-analysis)) |
| 2 | Optical jump at 163.8 min in NE, albumin and the 405 nm reference at the same moment (a fiber or cable moved) | Mouse 13, before surgery | Used up to 163 min ([assumption 4](#assumptions-made-to-run-the-analysis)) |
| 3 | Corrupted stretch at about 1546 s: missing values, zeros and nonsense values in every channel | The session holding mice 13 and 11, before surgery | Tina's NE already handled it. We bridge it in albumin and 405 |
| 4 | NE and albumin very noisy (Tina's rating) | Mouse 9, after surgery | Reported with and without |
| 5 | Poor albumin: it doesn't move against the 405 reference, as blood volume should ([albumin report](albumin_signal.md#recordings-with-poor-albumin)) | Mouse 9 after surgery; mouse 13 before and after | Reported with and without |
| 6 | Albumin rated "not good" by Tina, but it looks clean to us | Mouse 23, before surgery | Kept. [Question 2](#questions) |
| 7 | Sleep scoring runs 2 h past the end of the photometry | Mice 5 and 9, after surgery | Only the part with NE is used |
| 8 | Repeat sessions without usable NE or albumin (Tina's overview) | Mice 1 and 3, second session before surgery | Not used: the first session is her pick |
| 9 | An older copy of mouse 5's scored file, with empty sleep scores | The raw session folder of mice 9 and 5, before surgery | Not used: the scored file in `EEG_EMG/Mouse5` is |

## Caveats

- **Time of day differs between the runs.** Recordings before surgery started between 08:45 and 14:39, those after
  all at 08:45–08:55 ([`per_recording.csv`](../results/data_overview/per_recording.csv)). Sleep and NE change over
  the day. Both groups had early and late starts before surgery (SNI 08:45–14:39, sham 08:45–12:49), so the shift
  hits both groups, but not exactly alike.
- **Few long REM episodes** (Table 2): per-mouse averages around NREM→REM transitions will be noisy, and mouse 1
  after surgery has none.

## Questions

1. **Surgery dates:** when was each mouse operated on? The recordings before surgery were made 5–7 March 2025
   and those after on 13–18 May, about 10 weeks apart, so the surgery was probably around mid-April. Comparing
   against sham accounts for the gap. The exact dates would show how long after surgery each mouse was
   recorded, and whether that delay differs between mice.
2. **Mouse 23's albumin before surgery:** Tina rated it "not good", but it looks clean to us, with clear REM rises
   and the normal sign of blood volume (it moves against the 405 reference, r = −0.53). What did she see? If there
   is a problem we missed, it drops out of the albumin analysis; for now it is kept.

## Appendix

### Assumptions made to run the analysis

1. **Session per mouse:** where a mouse has two sessions in a run, we use the one Tina picked in her overview
   (2026-12-09).
2. **Microarousal:** a wake bout of up to 14 s between NREM bouts, from Tina's "< 15 s" (2026-12-09). With 1-s
   scoring, "< 15 s" means at most 14 s.
3. **The first 10 s of every recording are left out** (problem 1). The start-up drop lasts about half a second in
   NE; 10 s leaves a margin for albumin. Our call.
4. **Mouse 13's recording before surgery is used up to 163 min** (problem 2), the last full minute before the
   jump. Our call.

### Start times

The start time of each recording is the recording computer's clock, read from the raw file's name
(`..._Subject1-250513-084557` is 13 May 2025, 08:45:57). The raw file's header holds the same moment in UTC, one
hour earlier in March and two in May.
