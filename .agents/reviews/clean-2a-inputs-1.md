# Review clean-2a-inputs — round 1

- Đối tượng: HEAD e578d1d7f6658aade04fb954790e331ebdd4094d
- verdict: FAIL
- Reviewer: agy-gemini (Gemini Hydrogen (High))
- Inputs read: `task.md`, `log.md`, `plan-task-2a.md`, `audit-F11-F14.md`, `changes.patch`, `source/*`, `VERSION.txt` (no worker chat history)

## Findings

### Blocker 1: `_sync_inputs` deletes a file on Windows when its name only changes case
- class: spec
- severity: high
- Location: `spyswat/swat_calib/core/workingFolder_manager.py:150-157`
- Problem: On Windows (case-insensitive filesystem), suppose `TxtInOut` initially contains `PCP1.PCP` and `setup()` creates `TxInOut1/PCP1.PCP`. Next, the user replaces `TxtInOut/PCP1.PCP` with `TxtInOut/pcp1.pcp` (lowercase) and calls `setup(overwrite=False)`. In `_sync_inputs`, `wanted` (`input_stats(baseline.directory)`) has `"pcp1.pcp"` while `present` (`input_stats(worker_dir)`) has `"PCP1.PCP"`. Because the dict/set comparisons are case-sensitive, `changed` includes `"pcp1.pcp"` and `removed` includes `"PCP1.PCP"`. The `changed` loop runs first (`workingFolder_manager.py:153-154`) and calls `_copy_over(baseline / "pcp1.pcp", worker_dir / "pcp1.pcp")`, overwriting the existing file in `TxInOut1`. The `removed` loop runs second (`workingFolder_manager.py:155-157`) and calls `(worker_dir / "PCP1.PCP").unlink()`, which on Windows unlinks the exact same file that was just copied. `TxInOut1` finishes `setup()` completely missing `pcp1.pcp`. (Similarly, if a parameter file in `left_to_job` changed case from `000010001.MGT` to `000010001.mgt`, `changed` skips it and `removed` deletes it from `TxInOut1` until a later `_restore_worker_dir` re-creates it.)
- Fix: Process `removed` before `changed`, and compare filenames with `os.path.normcase` when `os.name == "nt"` so that case-only renames are not treated as absent from `wanted` (or if unlinked during case normalization, are not skipped via `left_to_job` in `changed`). Add a test in `tests/test_working_folder.py` that replaces `PCP1.PCP` with `pcp1.pcp` on Windows/case-insensitive paths and verifies the file still exists with the new content after `setup()`.

### Minor
- `spyswat/swat_calib/core/workingFolder_manager.py:149`: `(_read_manifest(worker_dir) or {}).get("extensions", [])` returns `None` if a damaged `.spyswat_manifest.json` contains `{"extensions": null}`, causing `TypeError` in `_baseline_files`; using `or []` after `.get("extensions")` avoids this.
- `spyswat/swat_calib/scenarios/batch.py:473`: `(old_sig or {}).get("scenario_inputs", {})` similarly assumes `"scenario_inputs"` is not `null` if present in `.signature.json`.
- `spyswat/swat_project.py:302-308,365-374`: `manager.setup_parallel(...)` runs before the `txinout_inputs` check on `resume=True`, so a refused resume still syncs/rebuilds worker folders before raising `ValueError`.
- `README.md:926`, `README_VI.md:899`, `CHANGELOG.md:29`: These refer to `setup_parallel()` (a `CalibrationManager` method), whereas the public facade exposes `project.WorkingFolder.setup()` and `project.calibration(...)`.
- `spyswat/swat_calib/core/workingFolder_manager.py:29-33`: Standard SWAT 2012 input files do not match `_SWAT_WRITTEN`, though `"output*.*"` is broader than `"output.*"` and would skip a hypothetical custom inlet/point-source file whose name starts with `output`.
- `tests/test_working_folder.py:151-172`, `tests/test_facade_resume.py:124-132`: Tests do not cover Windows case changes, missing/damaged `.spyswat_manifest.json`, edited parameter files being restored on the subsequent job after `_sync_inputs` skips them, or verifying that `session_dir` on disk is untouched when `test_resume_refuses_changed_inputs` raises `ValueError`.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: `.agents/tasks/clean-2a-inputs.md` and `.agents/log/clean-2a-inputs.md` appear in `changes.patch` alongside the 12 product, test, and doc files named in `log.md`.
- What this review did not cover: Command or test execution (read-only review), codebase files outside `source/` and `changes.patch` (such as `scheduler.py`, `test_scenarios.py`, and unpatched sections of `README.md`/`README_VI.md`), and testing `_SWAT_WRITTEN` against a real SWAT 2012 run (plan step 7).
- Memory proposal: none
