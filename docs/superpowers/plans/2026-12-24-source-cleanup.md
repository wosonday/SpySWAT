# Source Cleanup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove every known way to get wrong numbers without an error, make the package legally and technically
clean, and check every change automatically, without removing a documented name before 0.4.0.

**Architecture:** Eight small branches for 0.3.3, merged in this order, then one for 0.4.0. Each starts with a
test that fails today. Task 2 marks every error boundary, which opens the gate for the later tasks. Tasks 2, 2a and
2b need no answer from the owner: start with them while Q4 is open.

**Tech Stack:** Python 3.12, numpy, pandas 3, pytest, uv, ruff 0.17.8, GitHub Actions on Windows.

**Spec:** [`docs/superpowers/specs/2026-12-24-source-audit.md`](../specs/2026-12-24-source-audit.md)

## Global Constraints

- The owner's answers come first: Q4 before step 6 of task 1; Q1 to Q7 before the tasks that name them.
- The coordinator writes one brief per task (`.agents/tasks/<id>.md`, `skills: tdd`). Branch `fix/<id>` or
  `feat/<id>`, commits `<id>: ...`, `CHANGELOG.md` updated on the same branch.
- Every test runs on Windows. Fixtures are synthetic: no watershed data, no personal paths.
- SWAT rewrites `input.std`, `hyd.out` and about twenty other files at every run, not only `output.*`. A test about
  changed inputs has to write some of them too, or it proves nothing about the real program.
- No new `# noqa` or `# type: ignore`. Every `try` with handlers in a touched file carries `# boundary: ...`.
- Runtime messages are in English. TxtInOut files are read and written as latin-1.
- Gate per branch: all product tests, `lint_harness.py`, and `check_guardrails.py` as in `AGENTS.md`.
- Run test files in separate processes. `test_scenarios.py` alone takes about 5 minutes.
- Paths without a folder in this plan are under `spyswat/swat_calib/`.

## Review Focus

1. A `TxtInOut` in which SWAT has just run does not count as changed (task 2a,
   `test_fingerprint_ignores_every_file_that_swat_writes`).
2. Sessions and scenario batches written by 0.3.2 can still be continued (task 2a,
   `test_resume_accepts_a_session_without_inputs`, `test_batch_of_0_3_2_resumes_beside_files_that_swat_writes`).
3. HRU numbers with five digits are read correctly (task 1, `test_hru_number_with_five_digits`).
4. A `file.cio` that ends before line 65, or has text after the numbers there, means "all variables"
   (task 1, `test_all_variables_printed`).
5. Every import line in the READMEs and samples keeps working (task 5, `test_documented_imports`).

---

### Task 1: `clean-1-readers` (F1)

**Files:**
- Modify: `utils/output_mapping_info.py`, `io/mapping_output.py`, `io/file_cio.py`, `core/output_manager.py`
- Modify: `README.md:848`, `README_VI.md:820`
- Test: create `tests/test_output_layouts.py`; modify `tests/test_outputs.py`, `tests/test_scenarios.py`

**Interfaces:**
- Produces, in `io/mapping_output.py`: `_id_shift(path: Path, line: str, line_no: int) -> int` and a new last
  parameter `text: frozenset = frozenset()` of `_parse_fixed_width`.
- Produces: `FileCIO.get_printed_variables(file_type: str) -> list[int]`; `[]` means every variable.
- Produces: `OutputFileManager._split_monthly(df, unit: str, file: str) -> DataFrame`, which replaces
  `_split_monthly_rch(df)`.

- [ ] **Step 1: Mark existing blocks, in a commit of its own.** `io/mapping_output.py` lines 123 and 128:
  `# boundary: parse`. The two `try` blocks of `tests/test_scenarios.py`: `# allow-test-try: <reason>`.
- [ ] **Step 2: Write `tests/test_output_layouts.py`.** The lines follow the formats of SWAT itself:

```python
F18 = "".join(f"{j + 0.5:10.3f}" for j in range(18))
F66 = "".join(f"{j + 0.5:10.3f}" for j in range(66))
E12 = "  0.1000E+01"
# ('BIGSUB',i5,1x,i8,1x,i4,e10.5,18f10.3,1x,e10.5,5e10.3)
SUB = "BIGSUB" + "    7" + "        0 " + "   3" + ".12345E+02" + F18 + " .00000E+00" + " 0.000E+00" * 5
# (a4,i5,1x,a5,a4,i5,1x,i4,1x,i4,e10.5,66f10.3,1x,e10.5,1x,e10.5,8e10.3,3f10.3)
HRU = ("AGRR" + "    9" + " 000070002" + "    7" + "    0 " + "   3" + ".15968E+01" + F66
       + " .00000E+00" * 2 + " 0.000E+00" * 8 + "     0.000" * 3)

def reach(width: int, values: list[str]) -> str:      # ('REACH ',i<width>,1x,i8,1x,i5,<n>e12.4)
    return f"REACH {12:{width}d}" + "        0 " + "    3" + "".join(values)

def read(tmp_path, name: str, line: str, header: int, columns):
    path = tmp_path / name
    path.write_text("\n" * header + line + "\n")
    return OutputFileReader(path).read(columns).iloc[0]
```

| Test | Line and header lines | Columns → expected |
|---|---|---|
| `test_sub_area_keeps_its_decimal_point` | `SUB`, 9 | `SUB, MON, AREAkm2, PRECIP, GWNO3` → 7, 3, 12.345, 0.5, 16.5 |
| `test_hru_land_use_is_text` | `HRU`, 9 | `LULC, HRU, MON, AREAkm2, ET` → `"AGRR"`, 9, 3, 1.5968, 5.5 |
| `test_hru_all_columns` | `HRU`, 9 | `None` → `LULC == "AGRR"` |
| `test_hru_number_with_five_digits` | `HRU` with number `12345`, 9 | `HRU, MON, AREAkm2` → 12345, 3, 1.5968 |
| `test_sed_reach_number_width[4, 6]` | `reach(width, [E12, "  0.2000E+01", "  0.3000E+01"] + [E12] * 17)`, 1 | `RCH, MON, AREAkm2, SED_INtons, SED_OUTtons` → 12, 3, 1, 2, 3 |
| `test_rch_keeps_the_minus_sign[4, 5, 6]` | `reach(width, [E12, " -0.2000E+01", " -0.3000E+01"] + [E12] * 56)`, 9 | `RCH, MON, AREAkm2, FLOW_INcms, FLOW_OUTcms` → 12, 3, 1, -2, -3 |
| `test_unknown_layout_is_refused` | `"REACH   12        0  3 15 2000 " + E12 * 59`, 9 | `ValueError`, match `expected layout` |

- [ ] **Step 3: Extend `tests/test_outputs.py`.** `FakeTxInOut.get_output_file` returns
  `self.directory / f"output{ext}"`. Then add:
  - `test_monthly_sub_and_hru_return_only_months[sub, hru]`: monthly print, two years, three units, `PRECIP` 100
    each month, a yearly row (`MON` = year, 1200) and one last row per unit with `MON` `2.0`. For unit 2, `MON`
    is 1 to 12 twice and `PRECIP` sums to 2400.
  - `test_selected_output_variables_are_refused[rch-65, sub-67, hru-69]`: that line holds `   2   6  13` and
    twelve zeros. `ValueError` matches `line <n> of file.cio.*\[2, 6, 13\]`.
  - `test_all_variables_printed`: line 65 is missing, empty, twenty zeros, or twenty zeros and then
    `    | IPDVAR 2 6`. `read_rch("FLOW_OUTcms", 2)` returns every day.
- [ ] **Step 4: Run both files.** `python -m pytest tests/test_output_layouts.py tests/test_outputs.py -q`.
  Expected: 12 failures: sub area, both HRU land-use tests, `sed[6]`, `rch[4]`, `rch[6]`, unknown layout,
  monthly (2), selected (3). Match two words, `expected layout`: the word `layout` alone is in the name of the
  test's temporary folder, so it matches every message that shows the path.
- [ ] **Step 5: Correct the readers.**
  - `ReachMapping`: `RCH` (6, 10), `GIS` (11, 19), `MON` (20, 25), every other column from (a, b) to
    (a − 2, b − 1). `SubbasinMapping`: `AREAkm2` (25, 35), `PRECIP` (35, 45), `MON` unchanged, every other
    column from (a, b) to (a − 1, b). `HRUMapping` is correct.
  - `_id_shift`: the first decimal point of a data line belongs to the area. Without the object number, 24
    characters come before it in `.rch` and `.sed`, 20 in `.sub`, 29 in `.hru`. The rest is the width of the
    number (mapping: 4, 4, 5, 5). Refuse a width outside 4 to 7. Take it from the first data line and shift the
    end of the number column and every later column. Leave `.dat` alone: `watout.dat` has no such number.
  - Columns with `dtype` `'str'` in the mapping stay text.
- [ ] **Step 6: Give `read_sub` and `read_hru` the rules of `read_rch`.** All three refuse selected variables:
  `file.cio` line 65 for `.rch`, 67 for `.sub`, 69 for `.hru`; take the numbers at the start of the line and
  ignore text after them. For monthly print, both call `_split_monthly` (Q4). `read_sed` already refuses
  monthly files.
- [ ] **Step 7: Correct two fixtures that SWAT would never write.** `test_read_sed_daily`: the GIS field is an
  integer, `buf[10:19] = b'0'.rjust(9)`. `test_scenarios.py`: `RCH_COLS = {"RCH": (6, 10), "MON": (20, 25),
  "FLOW_OUTcms": (49, 61), "SED_OUTtons": (97, 109)}`, and `_rch_line` sets `buf[25:37] = "  0.1000E+01"`.
- [ ] **Step 8: Run all product tests.** Expected: 0 failed. Say in both READMEs that the monthly rule and the
  refusal now hold for `read_sub` and `read_hru`. Commit.
- [ ] **Step 9 (owner, on a real project that prints all variables; the files stay local).** Run this with 0.3.2
  and with the branch; `pandas.testing.assert_frame_equal` on the two files must pass. On the branch, also check
  that `read_sub(columns="AREAkm2")` adds up to the watershed area for one day or month.

```python
import sys
from spyswat.swat_calib.core import OutputFileManager, TxInOut
out = OutputFileManager(TxInOut("D:/SWAT/TxtInOut"))
out.read_rch(columns=["FLOW_OUTcms", "SED_OUTtons", "NO3_OUTkg"]).to_pickle(sys.argv[1])
```

### Task 2: `clean-2-errors` (F7)

**Files:**
- Modify: 26 package files, `tests/test_calib_manager.py`, `test_calib_multisite.py`, `test_inputs.py`,
  `test_project_facade.py`, `test_resume_replay.py`
- Test: create `tests/test_error_policy.py`

- [ ] **Step 1: Write the failing tests.**

```python
def test_scoring_prints_nothing(capsys):
    SWATAnalysis(None).calculate_statistics([1.0, 2.0, 3.0], [1.1, 1.9, 3.2])
    assert capsys.readouterr().out == ""

def test_a_bug_in_a_metric_is_raised(monkeypatch):
    analysis = SWATAnalysis(None)
    monkeypatch.setattr(analysis, "_nse", lambda obs, sim: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        analysis.calculate_statistics([1.0, 2.0], [1.0, 2.0], metrics=["nse"])
```

  Add `test_degenerate_series` for `([1.0], [2.0])`, `([2.0] * 5, [1, 2, 3, 4, 5])` and
  `([0.0] * 4, [1, 2, 3, 4])`: each of the eight metrics returns a `float`. Add `test_unknown_metric` for
  `"nope"`, `None` and `["nse"]`: `is_maximize` raises `ValueError` matching `Unknown metric`. The last two pass
  today and must keep passing.
- [ ] **Step 2: Remove 13 blocks (commit 1).**
  - Six `tqdm` fallbacks: `dds.py:234`, `parallel_de.py:221`, `pso.py:160` and `476`, `calib_manager.py:678` and
    `831`. `tqdm` is a dependency: import it at the top and drop every `if pbar is not None`.
  - `statistics.py:34` and `158`, with the table printed at 169; `evaluate.py:289` and `431`;
    `sensitivity.py:693`; `session_store.py:88`.
  - `calib_manager.py:534`: return `None` when `directory` is `None`, otherwise `Path(directory)`.
  - The bare `except` at `observed_data.py:50` becomes `except ValueError`.
- [ ] **Step 3: Mark every other block (commit 2, comments only).** 98 blocks, two of them already marked in
  task 1. Kinds are per function; `#n` is the n-th block in it. Then check that `ast.dump` of each file is the
  same before and after the commit.

| File | `parse` | `io` | `process` | `orchestration` |
|---|---|---|---|---|
| `spyswat/__init__.py` | | | module level | |
| `spyswat/swat_project.py` | `_validate_n_parallel` | `_cio_stamp` | | `_regression_sensitivity` |
| `analysis/algorithms/dds.py`, `analysis/calibration.py` | | | | `objective` |
| `analysis/algorithms/glue.py` | | | | `uncertainty_band` |
| `analysis/evaluate.py` | `_prepare_observations`, `_period_bounds` | | | |
| `analysis/sensitivity.py` | | | `morris_salib`, `sobol_method` | `_sequential_mean`, `one_at_a_time`, `morris_method` |
| `calibration/calib_manager.py` | | | `run_iteration` #2 #3, `_run_iteration_multi` #2 #3, `_backup_state`, `_restore_state` | `run_iteration` #1, `_run_iteration_multi` #1, `_add_run_to_store`, `run_batch`, `_run_batch_multi` |
| `calibration/result.py` | | `load` | | `constant_parameters` |
| `calibration/run_log.py` | `_fmt`, `_g` | `_claim_session`, `_append_csv` #2 | | `_append_csv` #1, `_record_run` |
| `calibration/scoring.py` | `_normalise_outputs`, `_period_bounds` | | | |
| `calibration/session_store.py` | `_fmt_float`, `_run_id_from_col`, `_canon` | `_commit_file` #1 | `_commit_file` #2, `_remove_stale_parts` | |
| `calibration/validation_runner.py` | | | | `run` |
| `core/hru_manager.py` | `_safe_float`, `_collect_file_updates` | `validate_inputs` | `_apply_updates` | |
| `core/run_state.py` | | `rch_signature` | `copy_over`, `stamp_output_rch` | |
| `core/workingFolder_manager.py` | `_validate_param_sets` | `_read_manifest`, `_worker_job` #2 | `_force_remove`, `_restore_worker_dir` | `_worker_job` #1, `run_parallel` |
| `io/observed_data.py` | `__read_file` #2 | `__read_file` #1 | | |
| `io/writers.py` | `_sol_fields`, `__update_hru`, `inspect_param` | `atomic_write_lines` #1 #3 | `atomic_write_lines` #2 #4 #5 #6 | |
| `run/run.py` | | | `run`, `_kill` | |
| `scenarios/batch.py` | | `_read_csv_or_empty`, `run` #1, `save`, `_dispatch` | `_replace_retry`, `_extract_dispatch`, `_record_failure` | `_seed_and_run`, `_check_observation_steps`, `run` #2 to #5 |
| `scenarios/signature.py` | | `txinout_fingerprint` | | |
| `visualization/_build_fig_viewer.py` | `parse_int`, `parse_float`, `parse_fig` | | | |

- [ ] **Step 4: Run all product tests and the gate for the whole branch.** Expected: 0 failed, 0 violations.

### Task 2a: `clean-2a-inputs` (F11, F14)

**Files:**
- Modify: `core/workingFolder_manager.py`, `core/run_state.py`, `calibration/calib_manager.py`,
  `scenarios/signature.py`, `scenarios/batch.py`, `spyswat/swat_project.py`
- Test: `tests/test_working_folder.py`, `tests/test_scenario_signature.py`, `tests/test_facade_resume.py`

**Interfaces:**
- Produces, in `core/workingFolder_manager.py`: `_SWAT_WRITTEN`, a `shutil.ignore_patterns` of every file SWAT writes;
  `input_stats(directory, ignore=_SWAT_WRITTEN) -> dict[str, tuple[int, int]]`, size and `st_mtime_ns` of the files
  directly in the folder, sorted by name; `_sync_inputs(baseline: TxInOut, worker_dir: Path) -> int`, the number of
  files it copied or removed.
- Produces: `txinout_fingerprint(directory, ignore=_SWAT_WRITTEN) -> str`; the session signature gets the key
  `txinout_inputs` with this fingerprint of the base `TxtInOut`.

- [ ] **Step 1: Write the tests.** Six fail today; the second one passes and guards step 3.

| Test | Situation → expected |
|---|---|
| `test_setup_updates_a_reused_worker_folder` | after a first `setup()` the base gets a new `pcp1.pcp`, an extra `tmp1.tmp` and loses the read-only `old.wgn`; a second project calls `setup()` → every worker folder holds exactly the input files of the base |
| `test_setup_leaves_parameter_files_to_the_next_job` | `setup()` after a batch that changed `CN2.mgt`, inputs unchanged → `_copy_over` is not called |
| `test_fingerprint_ignores_every_file_that_swat_writes` | each file of step 2 is written in turn → same fingerprint |
| `test_batch_of_0_3_2_resumes_beside_files_that_swat_writes` | the stored signature still counts `input.std`, as 0.3.2 did → `skipped`, also after `input.std` changes; after `pcp1.pcp` changes → `ValueError`, match `scenario 'base' inputs changed` |
| `test_resume_refuses_changed_inputs` | resume after `input.std` appears → works; after `pcp1.pcp` changes → `ValueError`, match `TxtInOut changed since session s was written` |
| `test_resume_accepts_a_session_without_inputs` | `txinout_inputs` is missing in `session.json`, as in 0.3.2 → resumes, and a warning contains `cannot verify` |
| `test_sequential_runs_leave_the_inputs_unchanged` | three DDS runs → same fingerprint as before |

- [ ] **Step 2: Tell inputs from files that SWAT writes.** `_SWAT_WRITTEN` holds `output*.*`, `watout.dat`, `input.std`,
  `fin.fin`, `chan.deg`, `swat.qst`, `hyd.out`, `hourq.out`, `septic.out`, `bmp-ri.out`, `bmp-sedfil.out`,
  `ebandtemp.out`, `monsoon_plt.out`, `weather_day.out`, `cswat_daily.txt`, `cswat_profile.txt`, `rch.dat`, `hru.dat`,
  `sub.dat`, `rsv.dat`, `sw_data.out`, `sw_output.dat`, the page `fig_viewer.html` that `project.fig_viewer()` puts
  there, and the manifest. A file that is not in this list counts as an input: the worst case is a refused resume with a
  message, never a wrong number. Copying a whole folder keeps using `_OUTPUT_IGNORE`.
- [ ] **Step 3: Refresh reused worker folders.** `setup(overwrite=False)` calls `_sync_inputs` for an existing folder.
  It copies the files whose `input_stats` differ with `_copy_over`, makes the files that the base no longer has writable
  and deletes them, and the number is logged. It leaves out the parameter files that the last job changed
  (`_baseline_files` for the `extensions` in the manifest), because every job restores them before it starts. Copying
  them here too took 37 s for 4,000 files in one folder; without them the check of 10,000 files takes 1 to 2 s.
- [ ] **Step 4: Let equal size and time mean equal content.** `copy_over` gives the copy the times of the source
  (`os.utime` before `os.replace`), and `_backup_state` copies with `shutil.copy2`. Otherwise every sequential run
  would look like a change.
- [ ] **Step 5: Check the inputs on resume.** `SWATProject.calibration` compares `txinout_inputs`. Missing, as in every
  session of 0.3.2: warn `cannot verify that TxtInOut is unchanged` and leave the key out of the signature that
  `check_signature` compares. Different: `ValueError("TxtInOut changed since session <name> was
  written: use a new session name. If it is still the same model, delete 'txinout_inputs' from the session.json of
  that session.")`. `ScenarioBatch.run` first replaces a stored fingerprint that equals
  `txinout_fingerprint(base, _OUTPUT_IGNORE)`, the value 0.3.2 wrote, by the new one.
- [ ] **Step 6: Run all product tests.** Expected: 0 failed. The CHANGELOG says that worker folders follow `TxtInOut`
  and that a session is no longer resumed after its inputs changed. Commit.
- [ ] **Step 7 (owner, with step 9 of task 1; the files stay local).** Run SWAT once in a copy of a real `TxtInOut` and
  compare `txinout_fingerprint` before and after. If it differs, add the new names to `_SWAT_WRITTEN`: the list comes
  from the source of revision 692 and from the names inside the program of revision 695.

### Task 2b: `clean-2b-api` (F12, F13, F15, F16)

**Files:**
- Modify: `analysis/sensitivity.py`, `analysis/evaluate.py`, `docs/sample_run_single.py`, `spyswat/logger.py`
- Test: `tests/test_sensitivity.py`, `tests/test_evaluate.py`; create `tests/test_samples.py`, `tests/test_logger.py`

**Interfaces:**
- Produces: `seed=None` as the last parameter of `morris_salib` and `sobol_method`; all four sensitivity methods take
  the `param_ranges` forms of `calibration`.

- [ ] **Step 1: Write the failing tests,** with SALib 1.6 installed.

| Test | Situation → expected |
|---|---|
| `test_morris_ranking_does_not_depend_on_units` | score 10a / s + b, ranges (0, s) and (0, 1), five trajectories, s = 1 and s = 100 → `mu_star` 10 and 1 both times, five effects for each parameter |
| `test_method_and_subbasins_reach_the_run[4 methods]` | range `((-0.2, 0.2), "r", [1, 2])` → every set that runs holds `"r", [1, 2]` and a value inside the range |
| `test_salib_methods_accept_a_seed[morris_salib, sobol_method]` | `last_samples` is equal for seeds 3 and 3, not for 3 and 4 |
| `test_period_of_a_monthly_simulation_may_end_on_the_last_day[MS, None]` | months of 2000, period 2000-07-01 to 2000-12-31 → `n` is 6; to 2001-01-01 → `ValueError`, match `after the simulation end 2000-12-31` |
| `test_sample_run_single[daily, monthly]` | the sample with its paths moved to the test folder and `SWATProject.run` replaced by a function that writes `output.rch` → the printed table holds `calib` and `valid` |
| `test_parallel_runs_use_the_chosen_log_file[relative, absolute]` | `Logger.init(log_dir=...)`, `os.chdir` to an empty folder, one record through `init_queue_listener()` → the record is in the chosen `run.log`, the empty folder stays empty |

- [ ] **Step 2: Correct Morris.** An effect is the change of the score divided by the change of the parameter as a share
  of its range. Base levels come from the lower half, `rng.choice(n_levels // 2, n_params) / (n_levels - 1)`, so base
  plus delta stays within 0 to 1 and the clipping goes.
- [ ] **Step 3: Read the ranges like `calibration`.** Each method starts with `self._manager._parse_spec(param_ranges)`
  and builds its sets with `self._manager._format_params(values, methods, subbasins)`. Pass `seed` to the SALib
  sampler, and import only `SALib.sample.sobol`.
- [ ] **Step 4: Correct the end of a monthly simulation.** In `evaluate`, with monthly print, add
  `pd.offsets.MonthEnd(0)` to the last date before the periods are checked.
- [ ] **Step 5: Correct the sample.** Step 6 of the sample sets
  `sim.index = project.get_date_range(project.FileCIO.get_iprint())`.
- [ ] **Step 6: Use one log file.** `Logger.init` keeps the absolute path of the file it opened, and
  `init_queue_listener` opens that path. The new test starts with `Logger._initialized` set to `False` and removes the
  handlers it added, because `init` works once per process.
- [ ] **Step 7: Run all product tests.** Expected: 0 failed. The CHANGELOG says that `mu`, `mu_star` and `sigma` of
  `morris` now describe the whole range and cannot be compared with older results. Commit.

### Task 3: `clean-3-licence` (F2, F4; needs Q1 and Q7)

**Files:**
- Delete: `spyswat/swat_base/DBUtils.py`, `spyswat/swat_base/parameters.py`
- Create: `LICENSE`, `tests/test_package.py`
- Modify: `pyproject.toml`, `uv.lock`, `README.md:8`, `README_VI.md`, `Dockerfile`

- [ ] **Step 1: Write the failing test** `tests/test_package.py`: every module under `spyswat/` except `__main__`
  can be imported; no file contains `GNU General Public License`; `project["license"] == "MIT"`; `LICENSE`
  starts with `MIT License`; no dependency starts with `pyodbc`; the extra `sensitivity` equals
  `["SALib>=1.6"]`. Expected today: 4 failures.
- [ ] **Step 2: Delete the two files, add `LICENSE`,** and set in `pyproject.toml`: `license = "MIT"`,
  `license-files = ["LICENSE"]`, no `pyodbc`, `[project.optional-dependencies] sensitivity = ["SALib>=1.6"]`.
  Link the README badge to `LICENSE` and add `pip install -e ".[sensitivity]"` to the installation section.
- [ ] **Step 3: Refresh the lock.** `uv lock --upgrade-package pillow`, then `uv lock --check` exits with 0.
- [ ] **Step 4: Build the wheel** (`uv build --wheel`). `swat_base/` in it holds only `Weather.py`, and its
  metadata says `License-Expression: MIT`. Handle the `Dockerfile` as decided in Q7.

### Task 4: `clean-4-repo` (F6; needs Q2 and Q3)

**Files:**
- Remove from git: `main.py`, `main_test.py`, `package-lock.json`, `.idea/`, `pytest-cache-files-tqztfkmp/`, `src/`
- Modify: `.gitignore`, `utils/param_loader.py:16`

- [ ] **Step 1 (owner): Back up `src/`, `.idea/`, `main.py` and `main_test.py` outside the repository.** The merge
  deletes tracked files from the main working folder. Copy them back after it.
- [ ] **Step 2:** `git rm -r` the listed files; add `.idea/` and `/src/` to `.gitignore`.
- [ ] **Step 3:** In the docstring of `param_loader.py`, load `"params.csv"`.
- [ ] **Step 4:** `git ls-files` lists none of the files, and all product tests pass.

### Task 5: `clean-5-import` (F3)

**Files:**
- Modify: `__init__.py`, `visualization/__init__.py`
- Test: create `tests/test_import.py`

- [ ] **Step 1: Write the tests.** Each of the first three runs `python -c` in a subprocess.
  - `test_matplotlib_settings_are_untouched`: the list of `rcParams` changed by `import spyswat` is `[]`.
  - `test_plotting_libraries_are_not_loaded`: neither `matplotlib` nor `seaborn` is in `sys.modules`.
  - `test_module_can_be_imported_first` for `core.workingFolder_manager`, `io.mapping_output`, `scenarios.batch`.
  - `test_documented_imports`: every `from spyswat... import ...` in both READMEs and `docs/sample_*.py` runs.
- [ ] **Step 2: Run them.** Expected: the first two fail, the others pass.
- [ ] **Step 3: Replace the five star imports** in `swat_calib/__init__.py` with a docstring, and export only
  `FigViewer` from `visualization/__init__.py`. `SWATVisualization` stays importable from
  `spyswat.swat_calib.visualization.visualization` until 0.4.0.
- [ ] **Step 4: All product tests pass.** The CHANGELOG says that names are no longer available directly from
  `spyswat.swat_calib`, and where to import them from.

### Task 6: `clean-6-ci` (F5; needs Q5, gate with `--allow-config-change`)

**Files:**
- Create: `.github/workflows/tests.yml`
- Modify: `pyproject.toml`, `tests/test_run.py`, `tests/test_working_folder.py`, `tests/test_scenarios.py`,
  `tests/test_sensitivity.py`, and the files that ruff names

- [ ] **Step 1: Run the five POSIX-only tests on Windows.** On `win32`, `make_exe(path, body)` in
  `tests/test_run.py` writes `<name>.py` and returns `<name>.bat` with the lines `@"<python>" "<script>"` and
  `@exit /b %ERRORLEVEL%`. Remove the skip marks. `test_timeout_kills_child` checks with
  `tasklist /FI "PID eq <pid>" /NH` that the child is gone. `tests/test_working_folder.py` imports `make_exe`.
- [ ] **Step 2: Make the saving test independent of speed.** In
  `test_exception_mid_batch_saves_finished_rows_and_resume_skips`, set `bmod._SAVE_INTERVAL_S` to 3600 with
  `monkeypatch`.
- [ ] **Step 3: Name the extra.** Add `test_missing_salib_names_the_extra[morris_salib, sobol_method]`: with
  `SALib`, `SALib.sample` and `SALib.analyze` set to `None` in `sys.modules`, an `ImportError` matches
  `SpySWAT\[sensitivity\]`. Both methods then raise
  `ImportError('SALib is not installed. Run: pip install "SpySWAT[sensitivity]"') from None`.
- [ ] **Step 4: Add the lint configuration** to `pyproject.toml`:

```toml
[tool.ruff]
target-version = "py312"
line-length = 120
extend-exclude = ["archive", "scripts", "templates", "tests/test_codex_profiles.py", "tests/test_guardrail_examples.py",
  "tests/test_harness_markdown.py", "tests/test_harness_routing.py", "tests/test_skill_routing.py", "tests/test_snc.py",
  "tests/test_templates.py", "tests/test_verification_layers.py", "tests/test_wsl_agent_impl.py"]

[tool.ruff.lint]
select = ["E", "F", "W", "B", "RUF100"]
ignore = ["B905"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["B", "E731", "E741", "F811"]
"tests/test_scenario_signature.py" = ["F401"]
"spyswat/swat_calib/visualization/_build_fig_viewer.py" = ["E501"]
```

- [ ] **Step 5: Fix what `uvx ruff@0.17.8 check .` reports.** Three findings need more than the automatic fix:
  - The 13 comments `# noqa: BLE001 - <reason>` become `# <reason>`. Do not select `BLE001`: it would need new
    suppressions, which the gate forbids. The `# boundary:` markers do that job.
  - `StaleOutputError` in `core/workingFolder_manager.py` is re-exported for `tests/test_run_once.py`: import it
    `as StaleOutputError`.
  - `CalibrationResult` in `docs/sample_run_scenarios.py` is used by the commented example at line 59: move the
    import into that comment.
- [ ] **Step 6: Add the workflow.** Check that both pinned commits are still current releases.

```yaml
name: tests
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  lint:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
      - run: uvx ruff@0.17.8 check .
  test:
    name: test (${{ matrix.name }})
    runs-on: windows-latest
    timeout-minutes: 30
    strategy:
      fail-fast: false
      matrix:
        include:
          - name: scenarios
            args: tests/test_scenarios.py
          - name: workers
            args: tests/test_calib_manager.py tests/test_working_folder.py tests/test_scenario_signature.py
          - name: rest
            args: >-
              tests --ignore=tests/test_scenarios.py --ignore=tests/test_calib_manager.py
              --ignore=tests/test_working_folder.py --ignore=tests/test_scenario_signature.py
    env:
      MPLBACKEND: Agg
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
      - run: uv sync --frozen --extra sensitivity
      - run: uv run --frozen --with pytest python -m pytest ${{ matrix.args }} -q
```

- [ ] **Step 7: Check.** Ruff reports nothing, no product test is skipped on Windows with SALib installed, and
  after the owner approves the push the first run on GitHub is green. Update the test counts in both READMEs and
  in `AGENTS.md`.

### Task 7: `clean-7-unused` (F9, for 0.4.0; needs Q6)

**Files:**
- Delete: `visualization/visualization.py`, `io/observed_data.py`
- Modify: `io/__init__.py`, `io/readers.py`, `io/parameters.py`, `io/mapping_file.py`, `core/txinout.py`,
  `utils/output_mapping_info.py`, `spyswat/__main__.py`, `pyproject.toml`, `uv.lock`

- [ ] **Step 1:** Remove every name listed under F9, the options `--observed` and `--reach`, and the `seaborn`
  dependency. `git grep` finds none of the names outside `CHANGELOG.md`, `archive/` and `.agents/`.
- [ ] **Step 2:** All product tests and ruff pass. The CHANGELOG lists each public name with its replacement:
  `pandas.read_csv` for `ObservedData`, none for the others.

## Later, each with its own plan

1. Removal of the names already deprecated for 0.4.0.
2. One process pool for `run_batch` (F8): decide how a timeout or a crashed worker renews the pool.
3. Splitting `ScenarioBatch.run` (406 lines) and the other long functions (F10).
4. Reading files with selected variables instead of refusing them, which would make large projects faster.
