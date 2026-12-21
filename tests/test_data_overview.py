import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import data_overview as D  # noqa: E402
import sessions as S  # noqa: E402

W, N, R = S.WAKE, S.NREM, S.REM


def test_sleep_counts_separates_microarousals_and_counts_rem_from_nrem():
    # NREM 60 s, MA 10 s, NREM 60 s, REM 100 s (from NREM), wake 30 s, REM 20 s (from wake), NREM 20 s
    scores = np.r_[[N] * 60, [W] * 10, [N] * 60, [R] * 100, [W] * 30, [R] * 20, [N] * 20, [-1] * 5]
    c = D.sleep_counts(scores)
    assert c["n_ma"] == 1 and np.isclose(c["ma_min"], 10 / 60)
    assert np.isclose(c["wake_min"], 30 / 60)  # the MA is not counted as wake
    assert np.isclose(c["nrem_min"], 140 / 60) and np.isclose(c["rem_min"], 120 / 60)
    assert c["n_nrem_rem"] == 1 and c["n_nrem_rem_long"] == 1  # the REM after wake doesn't count
    assert np.isclose(c["unscored_min"], 5 / 60)


def test_start_time_comes_from_the_block_file_name(tmp_path):
    tank = tmp_path / "Mouse3_Mouse1_130525"
    tank.mkdir()
    (tank / "Tina_2FP_NE_Alb-250513-074622_Subject1-250513-084557.tsq").touch()
    assert D.tank_start("Mouse3_Mouse1_130525", tmp_path) == datetime(2025, 5, 13, 8, 45, 57)
