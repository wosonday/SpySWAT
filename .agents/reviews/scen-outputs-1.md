# Review scen-outputs — round 1

- Đối tượng: HEAD 91fd66b27b1a0c72bb17a69876e8b0a2ac193db8
- verdict: PASS
- Reviewer: Antigravity (Gemini Hydrogen (High))
- Inputs read: `task.md`, `decision.md`, `log.md`, `VERSION.txt`, `changes.patch`, `source/` (11 files), `swat-source/` (5 Fortran files)

## Findings

No blockers.

### Minor
- `spyswat/swat_calib/scenarios/batch.py:413-417`: `_get_print_steps(jobs)` is only called when `"sed"` is in `files` (or inside `_check_observation_steps` for `evaluate=True` scenarios when `observed` is given). When `observed` is omitted or all scenarios have `evaluate=False`, yearly print (`IPRINT=2`, `freq == "YS"`) is not rejected before SWAT starts: SWAT runs every job and fails only during extraction (`output_manager.py:143-145` for `rch`; `outputs.py:88-98` for `sub`/`hru`). An invalid `Scenario.cio["IPRINT"]` similarly fails inside `_prepare_dispatch` instead of pre-run.
- `spyswat/swat_calib/core/output_manager.py:173-205`: `read_hru` and `read_sub` do not raise `NotImplementedError` when `file_freq == 'YS'` (unlike `read_rch` at `143-145` and `read_sed` at `159-162`).
- `spyswat/swat_calib/scenarios/outputs.py:22-33`: `get_name` and `split_name` use `.` as the separator (`rpartition(".")`), and `_has_values` only excludes `category in ("identifier", "time")`. A custom registered mapping with `.` or `@` in a variable name, or a `dtype == 'str'` column without `category == 'identifier'`, is not rejected by `normalise_outputs` before SWAT runs.
- `spyswat/swat_calib/scenarios/outputs.py:45-55`: `_normalise_numbers` treats `bool` as `int` (`True` becomes `[1]`), silently truncates floats in sequences (`[1.9]` becomes `[1]`), and raises `TypeError` rather than `ValueError` for a scalar `float`.
- `spyswat/swat_calib/scenarios/outputs.py:88-90`: if a daily `output.<file>` has 0 data rows, `width` is `0`, so `len(rows) != width * len(dates)` (`0 != 0`) does not trigger and the code fails on `ids.reshape(-1, 0)` with a NumPy reshape error instead of a clear row-count message.
- `tests/test_scenario_outputs.py`: missing test coverage for `NYSKIP > 0` with `sub`/`hru`/`sed`, `Scenario.cio` with `IPRINT` overrides (including `evaluate=False` with `"sed"` and monthly `IPRINT`), `IPRINT=2` yearly print, a single-unit model (`UNITS = (1,)`, especially monthly `_split_monthly`), inconsistent unit IDs across dates and wrong row counts in `_read_file`, duplicate variable via combined short+long form, `np.int64` unit numbers, registered custom mappings, and `BatchResult.series("SED_OUTtons")` ambiguity when both `rch` and `sed` are extracted.
- `README.md:682` and `README_VI.md:672`: state memory use during reading is 2–3x the size of `output.hru`, whereas `log.md:12` reports 243 MB for a 61 MB file (~4x); the `outputs` option description also notes daily-only for `"sed"` without stating that yearly print (`IPRINT=2`) is unsupported for all output files.
- Verified `log.md:13-14`: the withdrawal of the earlier `clean-2c-gwno3` finding on `hruaa.f` format `1001` (`i7`) holds against `swat-source/readfile.f:335-340`, `swat-source/hruaa.f:274-317`, and `swat-source/hrumon.f:290-343` (`readfile.f` populates `ipdvas(ii) = ii` whenever `ipdvas(1) <= 0`, so `ipdvas(1) > 0` is always true and `hruaa.f` always selects format `1000` with `i5`).

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: `spyswat/swat_project.py` (docstring update), `ARCHITECTURE.md`, `CHANGELOG.md`, and `docs/sample_run_scenarios.py` are not explicitly listed in `log.md`
- What this review did not cover: running `pytest` or any commands (file-read-only review); real SWAT 2012 projects; `calib_manager.py`, `scheduler.py`, `signature.py`, and `run_state.py` (not present in `source/`)
- Memory proposal: none
