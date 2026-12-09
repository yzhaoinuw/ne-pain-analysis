"""Which recording to use per mouse and run, and how to load it.

Choices follow Tina's per-mouse overview (2026-12-09; reference/tina_recording_overview_per_mouse.docx,
page 1). See project_overview.md, "Groups, usable recordings and Tina's methods".
"""

from pathlib import Path

import numpy as np
import scipy.io as sio

DATA = Path(__file__).resolve().parent / "data"

GROUP = {m: "SNI" for m in (1, 3, 5, 9, 11)} | {m: "Sham" for m in (13, 15, 17, 19, 21, 23)}

# (mouse, run) -> (EEG_EMG folder holding the *_scored.mat, note from Tina's overview)
SESSIONS = {
    (1, 1): ("First run/EEG_EMG/Mouse1", "EEG strange spectrogram"),
    (3, 1): ("First run/EEG_EMG/Mouse3", ""),
    (5, 1): ("First run/EEG_EMG/Mouse5", "EEG not great, usable"),
    (9, 1): ("First run/EEG_EMG/Mouse9_2", "repeat; first session has no usable EEG"),
    (11, 1): ("First run/EEG_EMG/Mouse11", "albumin a little noisy"),
    (13, 1): ("First run/EEG_EMG/Mouse13", ""),
    (15, 1): ("First run/EEG_EMG/Mouse15", ""),
    (17, 1): ("First run/EEG_EMG/Mouse17", ""),
    (19, 1): ("First run/EEG_EMG/Mouse19", ""),
    (21, 1): ("First run/EEG_EMG/Mouse21", ""),
    (23, 1): ("First run/EEG_EMG/Mouse23", "albumin not good"),
    (1, 2): ("Second run/EEG_EMG/Mouse1_130525", "EEG okay"),
    (3, 2): ("Second run/EEG_EMG/Mouse3_130525", "EEG okay"),
    (5, 2): ("Second run/EEG_EMG/Mouse5_140525", "photometry stops ~10947 s"),
    (9, 2): ("Second run/EEG_EMG/Mouse9_140525", "NE and albumin very noisy; photometry stops ~10947 s"),
    (11, 2): ("Second run/EEG_EMG/Mouse11.2_180525", "repeat; all good"),
    (13, 2): ("Second run/EEG_EMG/Mouse13_150525", "NE okay, albumin noisy"),
    (15, 2): ("Second run/EEG_EMG/Mouse15_160525", ""),
    (17, 2): ("Second run/EEG_EMG/Mouse17_160525", ""),
    (19, 2): ("Second run/EEG_EMG/Mouse19_170525", "NE looks a bit different"),
    (21, 2): ("Second run/EEG_EMG/Mouse21_170525", ""),
    (23, 2): ("Second run/EEG_EMG/Mouse23_180525", ""),
}

# Recordings Tina advises against when n allows; results are reported with and without them.
NOISY_NE = {(9, 2)}
# Albumin to report with and without. Blood absorbs 405 light, so in good recordings the fast part of
# NREM albumin (5-min running mean removed) and 405 are clearly anticorrelated (r -0.26 to -0.61 in all
# 19 others). In these three that signature is absent or weak (r +0.04, +0.02, -0.12), so the red signal
# is mostly not blood volume: 9 day 30 (Tina: very noisy), 13 day 30 (Tina: noisy), 13 baseline (also
# drifts with 405 before its optical step). Tina also rated 23 baseline "not good", but its albumin looks
# clean (r -0.53, clear REM rises): kept, question to Tina.
POOR_ALB = {(9, 2), (13, 1), (13, 2)}
# Optical artefact: NE, albumin and 405 all step at ~163.8 min (fiber or cable). Data from here on is NaN.
CUT_AFTER_S = {(13, 1): 9780}

WAKE, NREM, REM = 0, 1, 2


def cut(x, fs, mouse, run):
    """Set samples after CUT_AFTER_S[(mouse, run)] to NaN (copy)."""
    if (mouse, run) in CUT_AFTER_S:
        x = np.array(x, float)
        x[int(CUT_AFTER_S[(mouse, run)] * fs) :] = np.nan
    return x


def scored_file(mouse, run, data=DATA):
    folder = Path(data) / SESSIONS[(mouse, run)][0]
    files = sorted(folder.glob("*_scored.mat"))
    if len(files) != 1:
        raise FileNotFoundError(f"expected one *_scored.mat in {folder}, found {len(files)}")
    return files[0]


def load_recording(path):
    """Return (ne, ne_fs, scores): NE (% dF/F, already ~1 s smoothed), its rate (Hz), 1-s scores."""
    m = sio.loadmat(path, squeeze_me=True, variable_names=["ne", "ne_frequency", "sleep_scores"])
    return np.asarray(m["ne"], float), float(m["ne_frequency"]), np.asarray(m["sleep_scores"], int)


# Every recording starts with a photometry start-up transient (NE at about -100 % for ~0.5 s; albumin
# longer): the first START_BLANK_S seconds are set to NaN. Several recordings are scored NREM from the start.
START_BLANK_S = 10


def load_session(mouse, run, data=DATA):
    """(ne, ne_fs, scores) for the chosen recording, first START_BLANK_S s blanked and CUT_AFTER_S
    applied. Use this in analyses."""
    ne, fs, scores = load_recording(scored_file(mouse, run, data))
    ne = cut(ne, fs, mouse, run)
    ne[: int(np.ceil(START_BLANK_S * fs))] = np.nan
    return ne, fs, scores


def bouts(scores, code):
    """Runs of `code` in the 1-s scores as an (n, 2) int array of [start_s, end_s)."""
    d = np.diff(np.r_[0, (np.asarray(scores) == code).astype(int), 0])
    return np.column_stack([np.flatnonzero(d == 1), np.flatnonzero(d == -1)])


MA_MAX_S = 14  # Tina: microarousal = wake bout < 15 s (1-s scoring)


def ma_mask(scores, max_s=MA_MAX_S):
    """Per second: True in a microarousal, a wake bout of <= max_s s with NREM on both sides."""
    scores = np.asarray(scores)
    out = np.zeros(len(scores), bool)
    for s, e in bouts(scores, WAKE):
        if e - s <= max_s and s > 0 and e < len(scores) and scores[s - 1] == NREM and scores[e] == NREM:
            out[s:e] = True
    return out


def nrem_ma_mask(scores):
    """Per second: NREM including its microarousals (the lab's usual unit for NREM NE oscillations)."""
    return (np.asarray(scores) == NREM) | ma_mask(scores)


# (mouse, run) -> (TDT session folder, fiber). Fiber from the folder name (first mouse = A, second = C);
# extract_albumin.py checks it by correlating the tank 465 with the scored `ne`.
TANKS = {
    (1, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/050325_Mouse3_Mouse1", "C"),
    (3, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/050325_Mouse3_Mouse1", "A"),
    (5, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/050325_Mouse9_Mouse5", "C"),
    (9, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/070325_Mouse9_2_Mouse23", "A"),
    (11, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/060325_Mouse13_Mouse11", "C"),
    (13, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/060325_Mouse13_Mouse11", "A"),
    (15, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/060325_Mouse17_Mouse15", "C"),
    (17, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/060325_Mouse17_Mouse15", "A"),
    (19, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/070325_Mouse21_Mouse19", "C"),
    (21, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/070325_Mouse21_Mouse19", "A"),
    (23, 1): ("First run/Tina_2FP_NE_Alb-250305-101641/070325_Mouse9_2_Mouse23", "C"),
    (1, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse3_Mouse1_130525", "C"),
    (3, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse3_Mouse1_130525", "A"),
    (5, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse9_Mouse5_140525", "C"),
    (9, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse9_Mouse5_140525", "A"),
    (11, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse23_Mouse11.2_180525", "C"),
    (13, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse11_Mouse13_150525", "C"),
    (15, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse15_Mouse17_160525", "A"),
    (17, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse15_Mouse17_160525", "C"),
    (19, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse19_Mouse21_170525", "A"),
    (21, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse19_Mouse21_170525", "C"),
    (23, 2): ("Second run/Tina_2FP_NE_Alb-250513-074622/Mouse23_Mouse11.2_180525", "A"),
}
RED_STORE = {"A": "560B", "C": "560D"}  # 560A / 560C are empty

DERIVED = Path(__file__).resolve().parent / "derived"


def albumin_file(mouse, run, derived=DERIVED):
    return Path(derived) / "albumin" / f"M{mouse}_run{run}.npz"


def load_albumin(mouse, run, derived=DERIVED):
    """Return (albumin, iso405): % dF/F on the scored `ne` time base (same length, same rate), with
    CUT_AFTER_S applied."""
    z = np.load(albumin_file(mouse, run, derived))
    fs = float(z["fs"])
    return cut(z["albumin"], fs, mouse, run), cut(z["iso405"], fs, mouse, run)
