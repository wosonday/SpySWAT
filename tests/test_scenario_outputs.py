"""ScenarioBatch extracts output.sub, output.hru and output.sed as well as output.rch.

The synthetic files follow the FORMAT statements of SWAT (subday.f, hruday.f, rsedday.f ...), not the tables of the library.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_check_real_project import e10_5, e12
from test_scenarios import (
    PARAMS,
    env,
    expected,
    fake_runner,
    make_project,
    read_cn2,
)

from spyswat.swat_calib.scenarios import Scenario, ScenarioBatch

__all__ = ["env"]
UNITS = (1, 2, 3)
BASE = [Scenario("base")]


def get_blocks(folder: Path) -> list[tuple[str, int]]:
    """(MON as printed, number of the step) of every block of rows for the file.cio in ``folder``."""
    cio = (folder / "file.cio").read_text().splitlines()
    nbyr, first, iprint, skipped = (int(cio[i][12:16]) for i in (7, 8, 58, 59))
    nbyr, first = nbyr - skipped, first + skipped
    years = range(first, first + nbyr)
    if iprint == 1:
        days = pd.date_range(f"{first}-01-01", f"{first + nbyr - 1}-12-31")
        return [(str(day), step) for step, day in enumerate(days.dayofyear)]
    blocks = []
    for n, year in enumerate(years):
        blocks += [(str(month), 12 * n + month - 1) for month in range(1, 13)] + [(str(year), 900)]
    return [*blocks, (f"{nbyr:.1f}", 901)]


def get_value(cn2: float, unit: int, step: int, position: int) -> float:
    """Differs by run, unit, step and variable; survives f10.3."""
    return cn2 + 200 * position + 10 * unit + step / 100


def all_files_runner(worker_dir: str) -> None:
    fake_runner(worker_dir)
    folder, cn2 = Path(worker_dir), read_cn2(worker_dir)
    sub, hru, sed = ["\n"] * 9, ["\n"] * 9, ["\n"]
    for mon, step in get_blocks(folder):
        for unit in UNITS:
            f3 = "".join(f"{get_value(cn2, unit, step, k):10.3f}" for k in range(66))
            e3 = "".join(f"{0.5:10.3E}" for _ in range(8))
            sub.append(f"BIGSUB{unit:5d} {0:8d} {mon:>4}{e10_5(12.5)}{f3[:180]} {e10_5(0.5)}{e3[:50]}\n")
            hru.append(f"AGRR{unit:5d} 0000{unit}0001{unit:5d} {0:4d} {mon:>4}{e10_5(12.5)}{f3} {e10_5(0.5)} {e10_5(0.5)}"
                       f"{e3}{f3[:30]}\n")
            sed.append(f"REACH {unit:4d} {0:8d} {mon:>5}" + "".join(e12(get_value(cn2, unit, step, k)) for k in range(20)) + "\n")
    for name, lines in (("sub", sub), ("hru", hru), ("sed", sed)):
        (folder / f"output.{name}").write_text("".join(lines))


def rch_and_old_sub_runner(worker_dir: str) -> None:
    """The second job finds the output.sub of the first one and writes no new one."""
    if read_cn2(worker_dir) == 35.0:
        all_files_runner(worker_dir)
    else:
        fake_runner(worker_dir)


def shifted_dates_runner(worker_dir: str) -> None:
    all_files_runner(worker_dir)
    path = Path(worker_dir) / "output.sub"
    lines = path.read_text().splitlines(keepends=True)
    path.write_text("".join(lines[:9] + lines[12:] + lines[9:12]))     # same number of rows, first day last


def fail_if_called(worker_dir: str) -> None:
    raise AssertionError("SWAT was started")


def one_subbasin_runner(worker_dir: str) -> None:
    all_files_runner(worker_dir)
    path = Path(worker_dir) / "output.sub"
    lines = path.read_text().splitlines(keepends=True)
    path.write_text("".join(lines[:9] + lines[9::len(UNITS)]))


def other_numbers_runner(worker_dir: str) -> None:
    all_files_runner(worker_dir)
    path = Path(worker_dir) / "output.sub"
    lines = path.read_text().splitlines(keepends=True)
    lines[12], lines[13] = lines[13], lines[12]                        # second day: 2, 1, 3
    path.write_text("".join(lines))


def no_rows_runner(worker_dir: str) -> None:
    all_files_runner(worker_dir)
    (Path(worker_dir) / "output.sub").write_text("\n" * 9)


def set_iprint(txinout: Path, value: int) -> None:
    lines = (txinout / "file.cio").read_text().splitlines()
    lines[58] = f"{'':12s}{value:4d}    | IPRINT"
    (txinout / "file.cio").write_text("\n".join(lines) + "\n")


def run(env, outputs, params=PARAMS[:1], runner=all_files_runner, n=1, **options):
    batch = ScenarioBatch(make_project(env, n=n), env[0] / "res")
    return batch.run(BASE, params, outputs=outputs, runner=runner, **options)


# position of the variable among the f10.3 (sub, hru) or e12.4 (sed, without the area) values
SUB_WYLD, HRU_ET, SUB_ET, SED_OUT = 8, 5, 3, 1


def test_one_batch_reads_all_four_files(env):
    out = run(env, {"rch": {"FLOW_OUTcms": [1, 3]}, "sub": {"WYLD": "all", "ET": [2]}, "hru": {"ET": [3, 1]},
                    "sed": {"SED_OUTtons": [2]}}, params=PARAMS[:2], n=2)
    assert out.failed == []
    flow, water = out.series("FLOW_OUTcms"), out.series("WYLD")
    np.testing.assert_allclose(flow[("base", "p_v60", 3)], expected(60.0, 10.0, 3, 731), atol=1e-3)
    assert water.index[0] == pd.Timestamp("2000-01-01") and water.index[-1] == pd.Timestamp("2001-12-31")
    assert water.columns.names == ["scenario", "param_set", "sub"]
    assert list(water["base"]["p_none"].columns) == [1, 2, 3]
    for name, cn2 in (("p_none", 35.0), ("p_v60", 60.0)):
        for unit in UNITS:
            want = [get_value(cn2, unit, step, SUB_WYLD) for step in range(731)]
            np.testing.assert_allclose(water[("base", name, unit)], want, atol=1e-3)
    hru = out.series("ET", file="hru")
    assert hru.columns.names[-1] == "hru" and list(hru["base"]["p_none"].columns) == [3, 1]
    np.testing.assert_allclose(hru[("base", "p_none", 3)], [get_value(35.0, 3, d, HRU_ET) for d in range(731)], atol=1e-3)
    np.testing.assert_allclose(out.series("ET", file="sub")[("base", "p_none", 2)],
                               [get_value(35.0, 2, d, SUB_ET) for d in range(731)], atol=1e-3)
    np.testing.assert_allclose(out.series("SED_OUTtons")[("base", "p_none", 2)],
                               [get_value(35.0, 2, d, SED_OUT + 1) for d in range(731)], rtol=1e-3)


def test_a_name_in_two_files_needs_the_file(env):
    out = run(env, {"sub": {"ET": [1]}, "hru": {"ET": [1]}})
    with pytest.raises(ValueError, match="hru.*sub.*file="):
        out.series("ET")
    path = out.to_csv("ET", env[0] / "et.csv", file="hru")
    assert list(pd.read_csv(path).columns) == ["date", "base|p_none|1"]
    with pytest.raises(ValueError, match="output file"):
        out.series("ET", file="reach")


def test_monthly_print_gives_the_months_only(env):
    set_iprint(env[1], 0)
    out = run(env, {"sub": {"WYLD": [2]}, "hru": {"ET": "all"}})
    assert out.failed == []
    water = out.series("WYLD")[("base", "p_none", 2)]
    assert len(water) == 24 and water.index[13] == pd.Timestamp("2001-02-01")
    np.testing.assert_allclose(water, [get_value(35.0, 2, step, SUB_WYLD) for step in range(24)], atol=1e-3)
    np.testing.assert_allclose(out.series("ET")[("base", "p_none", 3)],
                               [get_value(35.0, 3, step, HRU_ET) for step in range(24)], atol=1e-3)


def test_scenario_with_its_own_print_step_and_skipped_year(env):
    batch = ScenarioBatch(make_project(env, n=1), env[0] / "res")
    own = Scenario("own", evaluate=False, cio={"IPRINT": 0, "NYSKIP": 1})
    out = batch.run([own], PARAMS[:1], outputs={"sub": {"WYLD": [np.int64(3)]}}, runner=all_files_runner)
    assert out.failed == []
    water = out.series("WYLD")[("own", "p_none", 3)]
    assert (len(water), water.index[0]) == (12, pd.Timestamp("2001-01-01"))
    np.testing.assert_allclose(water, [get_value(35.0, 3, step, SUB_WYLD) for step in range(12)], atol=1e-3)
    with pytest.raises(ValueError, match="output.sed.*daily.*'own'"):
        batch.run([own], PARAMS[:1], outputs={"sed": {"SED_OUTtons": [1]}}, runner=fail_if_called, resume=False)


@pytest.mark.parametrize("iprint", [0, 1])
def test_a_model_with_one_subbasin(env, iprint):
    set_iprint(env[1], iprint)
    out = run(env, {"sub": {"WYLD": "all"}}, runner=one_subbasin_runner)
    assert out.failed == []
    np.testing.assert_allclose(out.series("WYLD")[("base", "p_none", 1)],
                               [get_value(35.0, 1, step, SUB_WYLD) for step in range([24, 731][iprint])], atol=1e-3)


@pytest.mark.parametrize("outputs", [{"FLOW_OUTcms": [1]}, {"sub": {"WYLD": "all"}}])
def test_yearly_print_stops_before_swat(env, outputs):
    set_iprint(env[1], 2)
    with pytest.raises(ValueError, match="'base'.*yearly.*IPRINT"):
        run(env, outputs, runner=fail_if_called)


def test_the_old_form_keeps_its_files_and_still_resumes(env):
    old = run(env, {"FLOW_OUTcms": [1, 2]})
    table = pd.read_csv(old.results[0].series_path)
    assert list(table.columns) == ["date", "FLOW_OUTcms@1", "FLOW_OUTcms@2"]
    signature = json.loads((env[0] / "res" / ".signature.json").read_text())
    assert signature["outputs"] == {"FLOW_OUTcms": [1, 2]}
    again = run(env, {"rch": {"FLOW_OUTcms": [1, 2]}}, runner=fail_if_called)      # the same request in the new form
    assert [r.status for r in again.results] == ["skipped"]


def test_both_forms_in_one_call_and_another_request_does_not_resume(env):
    out = run(env, {"FLOW_OUTcms": 1, "sub": {"WYLD": 2}})
    assert list(pd.read_csv(out.results[0].series_path).columns) == ["date", "FLOW_OUTcms@1", "sub.WYLD@2"]
    assert [r.status for r in run(env, {"FLOW_OUTcms": 1, "sub": {"WYLD": 2}}).results] == ["skipped"]
    with pytest.raises(ValueError, match="outputs"):
        run(env, {"FLOW_OUTcms": 1, "sub": {"WYLD": "all"}})


@pytest.mark.parametrize("outputs, message", [
    ({"WYLD": [1]}, "output.rch.*'WYLD'.*sub"),                       # says in which file it is
    ({"sub": {"FLOW_OUTcms": [1]}}, "output.sub.*'FLOW_OUTcms'"),
    ({"hru": {"LULC": "all"}}, "output.hru.*'LULC'"),                 # text
    ({"sub": {"MON": "all"}}, "output.sub.*'MON'"),                   # no result, a label of the row
    ({"sub": ["WYLD"]}, "'sub'.*all"),
    ({"dat": {"FLOW_OUTcms": [1]}}, "'dat'.*rch, sub, hru, sed"),
    ({"sub": {"WYLD": "ALL"}}, "'ALL'"),
    ({"sub": {"WYLD": []}}, "WYLD"),
    ({"sub": {}}, "sub"),
    ({"FLOW_OUTcms": [1], "rch": {"FLOW_OUTcms": [2]}}, "'FLOW_OUTcms'.*twice"),
    ({}, "at least one"),
])
def test_wrong_requests_stop_before_swat(env, outputs, message):
    with pytest.raises(ValueError, match=message):
        run(env, outputs, runner=fail_if_called)
    assert not (env[0] / "res" / "summary.csv").exists()


def test_monthly_sed_stops_before_swat(env):
    set_iprint(env[1], 0)
    with pytest.raises(ValueError, match="output.sed.*daily"):
        run(env, {"sed": {"SED_OUTtons": [1]}}, runner=fail_if_called)


def test_observations_belong_to_reaches(env):
    obs = pd.Series(1.0, index=pd.date_range("2000-01-01", "2001-12-31"))
    with pytest.raises(ValueError, match="output.rch"):
        run(env, {"sub": {"WYLD": [1]}}, observed={("WYLD", 1): obs}, runner=fail_if_called)
    out = run(env, {"FLOW_OUTcms": [1], "sub": {"WYLD": [1]}}, observed={("FLOW_OUTcms", 1): obs}, metrics=("rmse",))
    assert out.metrics[["variable", "reach"]].values.tolist() == [["FLOW_OUTcms", 1]]


def test_an_unknown_number_fails_the_job_with_its_name(env):
    out = run(env, {"hru": {"ET": [1, 99]}})
    assert "HRU 99 not found in output.hru" in out.failed[0].error


@pytest.mark.parametrize("runner, message", [
    (shifted_dates_runner, "output.sub does not fit the period in file.cio"),
    (other_numbers_runner, "output.sub does not list the same subbasin numbers"),
    (no_rows_runner, "output.sub has 0 rows"),
])
def test_unusable_rows_fail_the_job(env, runner, message):
    out = run(env, {"sub": {"WYLD": [1]}}, runner=runner)
    assert message in out.failed[0].error


def test_output_of_an_earlier_job_is_never_read(env):
    out = run(env, {"sub": {"WYLD": [1]}}, params=PARAMS[:2], runner=rch_and_old_sub_runner, cleanup_outputs=False)
    assert [r.status for r in out.results] == ["ok", "failed"]
    assert "output.sub" in out.failed[0].error
