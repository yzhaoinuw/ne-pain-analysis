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

WAKE, NREM, REM = 0, 1, 2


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
