"""The sample in docs/ runs to its last line, on a synthetic project."""
from pathlib import Path
import runpy

import pandas as pd
from spyswat import SWATProject

from test_outputs import daily_rows, monthly_rows, write_cio, write_rch
from test_working_folder import build_txinout
import pytest

DOCS = Path(__file__).resolve().parent.parent / "docs"
PARAMS = """CN2.mgt 11 1 16 2 35 98
ALPHA_BF.gw 5 1 16 4 0 1
ESCO.hru 3 1 16 3 0 1
"""


@pytest.mark.parametrize("iprint, freq", [(1, "D"), (0, "MS")])
def test_sample_run_single(tmp_path, monkeypatch, capsys, iprint, freq):
    txinout = build_txinout(tmp_path)
    write_cio(txinout, iprint, nbyr=12, iyr=2004, skip=1)
    dates = pd.date_range("2005-01-01", "2015-12-31", freq=freq)
    rows = daily_rows(1, len(dates)) if freq == "D" else monthly_rows(1, 11, 2005)
    monkeypatch.setattr(SWATProject, "run", lambda self: write_rch(txinout / "output.rch", rows))
    pd.Series(range(len(dates)), dates, name="flow").to_csv(tmp_path / "observed_flow.csv", index_label="date")
    (tmp_path / "params.txt").write_text(PARAMS)
    sample = tmp_path / "sample.py"
    text = (DOCS / "sample_run_single.py").read_text(encoding="utf-8")
    sample.write_text(text.replace("D:/SWAT", tmp_path.as_posix()), encoding="utf-8")

    runpy.run_path(str(sample), run_name="__main__")

    table = capsys.readouterr().out.split("nse")[-1]
    assert "calib" in table and "valid" in table
