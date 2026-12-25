# Review clean-2a-inputs — round 2

- Đối tượng: HEAD 970e3cd9e9892214bbbb0d686ee412b38fd991df
- verdict: PASS
- Reviewer: agy-gemini (Gemini Hydrogen (High))
- Inputs read: `task.md`, `log.md`, `plan-task-2a.md`, `audit-F11-F14.md`, `previous-review.md`, `since-round-1.patch`, `changes.patch`, `source/*`, `VERSION.txt` (no worker chat history)

## Findings

### Minor
- `spyswat/swat_calib/core/workingFolder_manager.py:149` and `spyswat/swat_calib/scenarios/batch.py:473`: `(_read_manifest(worker_dir) or {}).get("extensions", [])` and `(old_sig or {}).get("scenario_inputs", {})` still raise `TypeError`/`AttributeError` if a hand-edited or externally corrupted file stores `null` for those keys, though library writes always emit lists/dicts atomically.
- `spyswat/swat_project.py:302-308,365-374`: `manager.setup_parallel(...)` still runs before the `txinout_inputs` check on `resume=True`, so a refused resume updates worker folders before raising `ValueError` (the session folder itself is untouched).
- `CHANGELOG.md:29`, `README.md:926`, `README_VI.md:899`: `CHANGELOG.md:29` cites `setup_parallel()` (the `CalibrationManager` method) rather than `WorkingFolder.setup()`.
- `spyswat/swat_calib/core/workingFolder_manager.py:29-33`: Standard SWAT 2012 input files do not match `_SWAT_WRITTEN`, though `"output*.*"` would skip a hypothetical custom inlet/point-source file whose name starts with `output`.
- `tests/test_working_folder.py:151-188`: New tests verify case-only renames (for both regular and parameter files) and skipping unchanged-name parameter files during `setup()`, but do not test `setup(overwrite=False)` when `.spyswat_manifest.json` is missing/corrupt or followed by a `run_parallel()` job that picks up a parameter file edited in `TxtInOut`.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: `.agents/tasks/clean-2a-inputs.md` and `.agents/log/clean-2a-inputs.md` appear in `changes.patch` alongside the product, test, doc, and round-1 review files named in `log.md`.
- What this review did not cover: Command or test execution (read-only review), codebase files outside `source/` and `changes.patch` (such as `scheduler.py`, `test_scenarios.py`, and unpatched sections of `README.md`/`README_VI.md`), and testing `_SWAT_WRITTEN` against a real SWAT 2012 run (plan step 7).
- Memory proposal: none
