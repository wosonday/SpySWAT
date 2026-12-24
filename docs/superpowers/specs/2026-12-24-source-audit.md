# Source audit: what to check and clean

Date: 2026-12-24. Status: findings for the owner's decision. Nothing under `spyswat/` was changed.
Audited: commit `e7db67d` (0.3.2 plus the rain-width fix in `Weather.writePcp`); line numbers refer to it.
F11 to F16 were added on the same day, after every step of the documented API had been used on a synthetic project.
Plan: [source cleanup](../plans/2026-12-24-source-cleanup.md).

## In short

The calibration, scenario and storage code is well tested: 645 product tests pass, 78 % of statements and
branches are covered, 0.4 % is duplicated. Three defects still give wrong numbers without an error, and two of
them are in that code:

1. **Parallel runs can use old inputs** (F11): change a file in `TxtInOut`, keep `working_dir`, and the worker
   folders still hold the old file. Resuming an old session hides it as well.
2. **The default Morris ranking depends on the units of the parameters** (F12).
3. **The output readers can return another variable** (F1), when `file.cio` selects which variables SWAT prints.
   Flow read from a project that prints all variables is not affected.

Then: the package is labelled MIT and ships two GPL files (F2), `import spyswat` changes the plot settings of the
user's session (F3), and nothing checks the code automatically (F5): no CI, no linter, 15 tests that never run on
Windows.

## Decisions needed from the owner

| | Question | Recommendation |
|---|---|---|
| Q1 | Which licence? The README badge says MIT, there is no `LICENSE` file, two files are GPL v2 or later. | Delete the two files (nothing uses them, neither can be imported) and add an MIT `LICENSE`. |
| Q2 | Where does `src/swatParam.txt` come from? Old scripts point to an `RSWAT` folder, and [R-SWAT](https://github.com/tamnva/R-SWAT) is GPL-3.0. | Confirm the origin; untrack it either way. It is not in the wheel or sdist. |
| Q3 | Untrack `main.py`, `main_test.py`, `.idea/`, `pytest-cache-files-*/`, `package-lock.json` and `src/` (with `swat_695.exe`)? | Yes. Back up what you use first: the merge deletes these files from your working folder. No history rewrite. |
| Q4 | Monthly `read_sub` and `read_hru` also return yearly and average annual rows. Drop them in 0.3.3, as `read_rch` does? | Yes. A simulation that does not cover whole years then raises an error, as it already does in `read_rch`. |
| Q5 | Allow a lint configuration and a GitHub Actions workflow? The gate blocks both without approval. | Yes: Windows runners, read-only token, actions pinned by commit. |
| Q6 | Which unused public names may go in 0.4.0 (F9)? | All of them; none is in the README. |
| Q7 | Keep the `Dockerfile`? No document mentions it and most of it exists for `pyodbc`. | Remove it, or drop its `pyodbc` parts if it is in use. |

## Findings

Priority = (impact + risk) × (6 − effort), each from 1 to 5.

| | Finding | Impact | Risk | Effort | Priority | Task |
|---|---|---|---|---|---|---|
| F12 | Morris ranking depends on units | 4 | 5 | 1 | 45 | 2b |
| F11 | Parallel runs use old inputs | 5 | 5 | 2 | 40 | 2a |
| F1 | Output readers return wrong values or fail | 5 | 5 | 2 | 40 | 1 |
| F2 | GPL files in a package labelled MIT | 2 | 5 | 1 | 35 | 3 |
| F3 | Importing the package has side effects | 4 | 3 | 1 | 35 | 5 |
| F4 | Unused dependency, outdated lock file | 3 | 4 | 1 | 35 | 3 |
| F5 | No automatic check | 4 | 4 | 2 | 32 | 6 |
| F6 | Local files in the public repository | 2 | 4 | 1 | 30 | 4 |
| F7 | Hidden errors, unmarked `try` blocks | 3 | 4 | 2 | 28 | 2 |
| F13 | The sample stops, sensitivity refuses a documented form | 3 | 2 | 1 | 25 | 2b |
| F14 | A stored scenario batch cannot be continued | 3 | 2 | 1 | 25 | 2a |
| F15 | Monthly models refuse the last day of the simulation | 3 | 2 | 1 | 25 | 2b |
| F16 | Parallel runs stop when the log is in another folder | 3 | 2 | 1 | 25 | 2b |
| F9 | Unused code | 2 | 2 | 2 | 16 | 7 |
| F8 | One new process pool per chunk | 4 | 1 | 3 | 15 | own plan |
| F10 | 19 functions over 100 lines | 3 | 2 | 3 | 15 | own plan |

### F1. Output readers

| File | What happens | Condition | Error shown? |
|---|---|---|---|
| `output.rch`, `.sub`, `.hru` | another variable is returned | `file.cio` line 65, 67 or 69 holds codes other than 0 | No (`FLOW_OUTcms` with one or two codes: yes, the line is too short) |
| `output.sub` | `AREAkm2` 12.345 is read as 1,234,500 | always | No |
| `output.sub`, `.hru` | yearly and average annual rows come with the months: two years of 100 mm a month add up to 6,000 mm, not 2,400 | monthly print | No |
| `output.rch` | a negative value can lose its minus sign | rare | No |
| `output.hru` | reading `LULC` or all columns fails, also in the example at `README.md:828` | always | Yes |
| `output.sed` | reading fails: the reach number is six characters wide, not four | SWAT revision 695 | Yes |

Causes: `utils/output_mapping_info.py` lines 318 (area starts one character late), 64 (reach columns start
two characters late) and 121 (`LULC` is text). The layouts come from the Fortran formats inside
`src/swat_695.exe`. The selection lines are documented in the
[SWAT 2012 manual, chapter 3](https://swat.tamu.edu/media/69308/ch03_input_cio.pdf), pages 77 to 87:
only when they hold zeros does SWAT print every variable.

### F2. Licence

`spyswat/swat_base/DBUtils.py` and `parameters.py` (1,908 lines, QSWAT, 2014) are GPL v2 or later and are in
the wheel. `Weather.py` in the same folder is the project's own code and stays.

### F3. Import side effects

The star imports in `swat_calib/__init__.py` load `visualization.py`, whose lines 12 to 14 change 16
matplotlib settings. Without them, importing costs about 0.6 s less CPU time (2.2 s to 1.6 s). Names taken
directly from `spyswat.swat_calib` then stop working; no document uses that form.

### F4. Dependencies

`pyodbc` is used only by the GPL files. `uv.lock` still describes version 0.2.6 and pins Pillow 12.1.1, for
which `pip-audit` lists 78 advisories; the refreshed lock has one, without a fixed release. SALib is needed
for Sobol and `morris_salib` but is not declared as an extra.

### F5. Automatic checks

All 15 skipped tests can run on Windows: 5 with a `.bat` launcher as fake SWAT, 10 with SALib 1.6.0.
`test_exception_mid_batch_saves_finished_rows_and_resume_skips` depends on machine speed: it fails when both
results do not arrive within `_SAVE_INTERVAL_S` (`scenarios/batch.py:42`).

### F6. Local files

The files in Q3. `main.py:9` and `main_test.py:10` hold real machine paths. The docstring at
`utils/param_loader.py:16` names a file that does not exist.

### F7. Errors

`SWATAnalysis.calculate_statistics` turns every exception into NaN (`statistics.py:158`) and prints a table
on every call (line 169), so also for each run of a calibration. In all, 111 `try` blocks in 26 files have no
boundary marker: 13 should go, 98 need a marker. Until then the gate rejects any change to those files.

### F8. Process pools

`WorkingFolderManager.run_parallel` starts a new pool for every chunk (`workingFolder_manager.py:388`).
Measured with a fake SWAT and 4 workers: 4.1 s per chunk, against 0.04 s on a pool that stays open. That is
about 8 minutes in a calibration of 500 runs. `ScenarioBatch` already keeps one pool.

### F9. Unused code

- Public: `SWATVisualization` (499 lines; `plot_hydrograph` cannot run), `ObservedData`,
  `TxInOut.get_all_hru_files`, `TxInOut.get_resevoir` (broken), `SWATParam.get_param_by_name` (broken),
  `OutputReader`, and the CLI options `--observed` and `--reach`.
- Private: `FileMapping._get_subbasin_file`, `_get_reservoir_file`, `SUBBASIN_MAPPING`, `RESERVOIR_MAPPING`,
  `get_muti_colspecs`.

### F11. Old inputs in parallel runs

`WorkingFolderManager.setup(overwrite=False)` keeps an existing `TxInOut<i>` folder
(`workingFolder_manager.py:295`). Only `file.cio`, the parameter files and the overlays are refreshed before a
run. Mean flow at one reach of the synthetic project:

| | Sequential run | Parallel run |
|---|---|---|
| before | 52.301 | 52.301 |
| `pcp1.pcp` replaced | 63.980 | **52.301** |
| then `project.WorkingFolder.setup(overwrite=True)` | 63.980 | 63.980 |

`session.json` holds no trace of the inputs, so `resume=True` also returns the runs made with the old rain. By the
code, another `txinout_dir` with the same `working_dir` has the same effect; this was not measured. Until it is
fixed: call `setup(overwrite=True)` after every change of the inputs and use a new session name.

### F12. Morris

`morris_method` divides the change of the score by the change of the parameter in its own units
(`sensitivity.py:327`). For the score 10a + b, `mu_star` of a is 10.0 with the range 0 to 1 and 0.1 with the range
0 to 100, so parameters with a wide range, such as `CN2` or `GW_DELAY`, are ranked too low. Half of the base levels
are also cut off at the upper bound (line 376): with the default four levels, one step in four changes nothing.
`morris_salib`, `sobol`, `oat` and the regression in the calibration result do not depend on units.

### F13. Documents and arguments

- `docs/sample_run_single.py` stops at its last step: `read_rch` returns rows without dates, `evaluate` needs them.
- The sensitivity methods refuse `((low, high), "r")`, the form that `calibration` takes, with unclear errors.
- `morris_salib` and `sobol` take no `seed`, so a result cannot be repeated.

### F14. Scenario batches

`txinout_fingerprint` leaves out `output.*` and `watout.dat`. SWAT also rewrites `input.std`, `hyd.out`, `fin.fin` and
others, so after one run inside `TxtInOut` a stored batch is refused: `scenario 'today' inputs changed`. The page that
`project.fig_viewer()` puts into the folder has the same effect. The names of the files that SWAT writes come from the
[source of SWAT 2012](https://github.com/crazyzlj/SWAT), revision 692, and from the text inside `src/swat_695.exe`.

### F15. Monthly models

With monthly print, a period that ends on the last simulated day is refused: `Period 'valid' ends 2012-12-31 after
the simulation end 2012-12-01` (`evaluate.py:413`). A calibration stops after its first batch. `2012-12-01` works.

### F16. Log folder

`Logger.init(log_dir=...)` chooses where the log goes, by default `logs/` in the current folder. Parallel runs ignore
the choice and open `logs/run.log` in the folder that is current at that moment (`spyswat/logger.py:158`). Without a
`logs/` folder there, after another `log_dir` or after `os.chdir`, every parallel run stops with `FileNotFoundError`.
The tests replace this function, so none of them shows it.

## Already promised for 0.4.0

`ValidationRunner`, `PeriodConfig`, `observed_series`, `reach_id` with `output_variable`, and the result keys
`best_parameters` and `best_objective_value` (`analysis/calibration.py:186`).

## Smaller points

- The single-series path rounds scores to three decimals (`statistics.py:159`), the multi-site path does not,
  so an optimiser cannot see improvements below 0.001 on the first path.
- `README.md:56` says `pip install spyswat`. Confirm that the package is on PyPI; this was not checked.
- 77 comment lines in 6 files are still Vietnamese, 60 of them in `sensitivity.py`.
- `calibration(session="new")` raises `FileNotFoundError`, because `resume=True` is the default.
- Without `outputs`, reach 1 of `FLOW_OUTcms` is stored even when it is not observed.

## Not planned

Syntax modernisation, merging the four optimisers, `zip(strict=)`, and the 77 `mypy` findings, which are
mostly annotations.

## How this was checked

- Every defect in F1 and F11 to F16 was reproduced with synthetic files. **No real SWAT project was used and SWAT was
  not run**: a small program took its place, with daily and with monthly print. The plan therefore asks the owner for
  one local comparison. `watout.dat` could not be verified.
- The eight tasks for 0.3.3 were tried together in a throw-away copy with the refreshed lock and SALib: 783 product
  tests passed (645 of today, 15 formerly skipped, 123 new), none skipped; ruff and the gate reported nothing. The
  commands of the GitHub Actions workflow were run locally, the workflow itself was not.
- The tests did not show F11 to F16; using the API from a new user's side did. The first correction of F11 was wrong for
  the same reason that hid F14: the program in place of SWAT wrote only `output.rch`.
