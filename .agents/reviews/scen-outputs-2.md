# Review scen-outputs — round 2

- Đối tượng: HEAD c7f95a2644a680a89847414c779127cb6094574b
- verdict: PASS
- Reviewer: Antigravity (Gemini Hydrogen (High))
- Inputs read: `task.md`, `decision.md`, `log.md`, `VERSION.txt`, `previous-review.md`, `changes.patch`, `since-round-1.patch`, `source/` (10 files), `swat-source/` (5 Fortran files)

## Findings

No blockers.

Confirmed from `since-round-1.patch`:
- Early stop for yearly print (`spyswat/swat_calib/scenarios/batch.py:320-330`, `425`): `_check_print_steps(jobs, files)` runs for every batch regardless of `observed` or `Scenario.evaluate`, filters `usable` jobs whose `file.cio` exists (so a broken `txinout_dir` without `file.cio` still fails only its own jobs instead of aborting other scenarios), respects `Scenario.cio["IPRINT"]` overrides over `file.cio`, rejects invalid `IPRINT` codes (`_get_print_steps`), rejects `IPRINT = 2` (`"YS"`) for all output files, and rejects non-daily print (`freq != "D"`) when `"sed"` is requested. It does not stop any request that could succeed before (`OutputFileManager.read_rch` and `read_sed` already raised `NotImplementedError` for `'YS'`, and `_read_file` rejects yearly `sub`/`hru` rows).
- Zero-row guard (`spyswat/swat_calib/scenarios/outputs.py:90`): `if not width or len(rows) != width * len(dates):` now catches 0-row files cleanly before `ids.reshape(-1, width)`.
- New and updated tests (`tests/test_scenario_outputs.py:28-40`, `83-101`, `161-186`, `217`, `245-252`): sound and directly exercise `NYSKIP > 0` with `Scenario.cio` `IPRINT=0` and `evaluate=False`, `np.int64` unit IDs, single-subbasin models (`UNITS` reduced to 1) at both monthly and daily print, pre-run rejection of `IPRINT=2` across `rch` and `sub`, duplicate variable via short+long form, swapped subbasin IDs across dates, and 0-row `output.sub`.
- Withdrawal of `clean-2c-gwno3` format `1001` finding (`log.md:13-14`): remains verified against `swat-source/readfile.f:335-340`, `531-540`, `swat-source/hruaa.f:274-317`, and `swat-source/hrumon.f:290-342` (`ipdvas(1) > 0` is always true, so `hruaa.f` always uses format `1000` with `i5`).

### Minor
- `spyswat/swat_calib/scenarios/outputs.py:89-92` and `spyswat/swat_calib/io/file_cio.py:29-42`: if `NYSKIP >= NBYR`, `dates` is empty and `dates[0].date()` in the error string of `_read_file` raises `IndexError` instead of `ValueError`.
- `spyswat/swat_calib/scenarios/outputs.py:25-32`: `split_name` uses `rpartition(".")` and `_has_values` only excludes `category in ("identifier", "time")`; acknowledged in `log.md:24` that registered mappings with `.` in a name do not exist (though a custom `dtype == "str"` mapping without `category == "identifier"` would still fail post-SWAT).
- `spyswat/swat_calib/scenarios/outputs.py:44-54`: `_normalise_numbers` accepts `bool` as `int` (`True` -> `[1]`), truncates `float` elements in sequences (`[1.9]` -> `[1]`), and raises `TypeError` for a scalar `float`; acknowledged in `log.md:23` as unchanged pre-existing behavior.
- `spyswat/swat_calib/core/output_manager.py:173-205`: `read_hru` and `read_sub` still do not raise `NotImplementedError` on `file_freq == 'YS'` (file is outside `files_allowed` in `task.md`).
- `tests/test_scenario_outputs.py`: missing tests for `Scenario.cio={"IPRINT": 2}` and invalid `Scenario.cio={"IPRINT": 9}`, `BatchResult.series("SED_OUTtons")` ambiguity when both `rch` and `sed` are extracted, `BatchResult.series()` / `to_csv()` on empty results (all jobs failed), `NYSKIP > 0` with daily print and `hru`/`sed`, and registered custom mappings.
- `README.md:679-684` and `README_VI.md:669-674`: `outputs` row notes daily-only for `"sed"` without mentioning that yearly print (`IPRINT = 2`) is unsupported for all files (noted in `CHANGELOG.md:23-24`); `docs/sample_run_scenarios.py:66-86` and `CHANGELOG.md:23-31` match the implementation.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: running `pytest` or any commands (file-read-only review); real SWAT 2012 projects; `calib_manager.py`, `scheduler.py`, `signature.py`, `workingFolder_manager.py`, and `run_state.py` (not present in `source/`)
- Memory proposal: none
