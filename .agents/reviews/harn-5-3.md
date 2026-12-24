# Review harn-5 — round 3
- Đối tượng: HEAD f5199c0ce029a2cfcbede6f18ae3df89f359e3ad
- verdict: PASS
- Reviewer: Gemini Hydrogen (High), read-only review of the changes since round 2
- Inputs read: `BRIEF.md`, `changes-since-round-2.patch`, `audit.md`, `plan.md`, `evidence.txt`, `trial-of-tasks-2a-2b.patch`, `source/batch.py`, `source/calib_manager.py`, `source/evaluate.py`, `source/run_state.py`, `source/sample_run_single.py`, `source/sensitivity.py`, `source/session_store.py`, `source/signature.py`, `source/swat_project.py`, `source/workingFolder_manager.py`

## Findings

No blockers found.

### Minor
- `plan.md` Task 2a (Interfaces, Steps 2–3): `input_stats` does not specify that it scans only regular files directly in `directory` (non-recursive) with sorted keys; because `txinout_fingerprint` serialises a list of tuples, `json.dumps(stats, sort_keys=True)` does not sort list elements unless `input_stats` (or `txinout_fingerprint`) sorts by name and converts `{name: (size, mtime_ns)}` into `[(name, size, mtime_ns), ...]`. Step 3 also says "copy the files" without naming `_copy_over` (Step 4 only mentions `copy_over` for sequential runs), though `_sync_inputs` needs `_copy_over` (or `shutil.copy2`) so `st_mtime_ns` is preserved and read-only destination files are handled.
- `plan.md` Task 2a (Step 5) and `plan.md` Task 2b (Step 3): Step 5 does not explicitly note removing `"txinout_inputs"` from the expected signature dict before `store.check_signature(signature)` when `txinout_inputs` is absent in a 0.3.2 `session.json`; Step 3 does not mention adding `methods, subbasins` to `_X_to_param_sets`. Both are straightforward from the surrounding code (`source/session_store.py:501-509`, `source/sensitivity.py:405-410`) and are enforced by the Step 1 tests.
- Real-project edge cases in Task 2a (`trial-of-tasks-2a-2b.patch` on `core/workingFolder_manager.py` and `swat_project.py`):
  - `_SWAT_WRITTEN` is a hardcoded list from SWAT 2012 rev 692, whereas the repository references rev 688 (`source/sample_run_single.py:16`) and rev 695 (`audit.md:54`), and `SWATProject.fig_viewer()` (`source/swat_project.py:216`) writes `fig_viewer.html` inside `TxtInOut` by default. Any unrecognised file written into `TxtInOut` will cause `resume=True` to refuse continuation (`ScenarioBatch.run` has no `txinout_inputs`-style escape hatch other than `resume=False` or editing `.signature.json`).
  - In `WorkingFolderManager.setup(overwrite=False)`, `_sync_inputs` calls `input_stats(baseline_dir)` once per worker instead of once before the loop, and because `_worker_job` leaves the last job's modified parameter files in `TxInOut1..N` until the next job starts, a subsequent `setup(overwrite=False)` will re-copy every parameter file touched by the last job (or every file on filesystems with coarser timestamp granularity).
  - In `_sync_inputs`, `(worker_dir / name).unlink()` does not retry on `PermissionError` or clear read-only flags (`stat.S_IWRITE`), and `_copy_over` surfaces a raw `PermissionError` rather than the busy-folder `RuntimeError` used by `setup(overwrite=True)` (`source/workingFolder_manager.py:287-293`).
  - Resuming a 0.3.2 calibration session after `TxtInOut` inputs were modified logs a warning and continues, mixing old-input replayed runs with new-input live runs because 0.3.2 `session.json` lacks `txinout_inputs`.

## Scope and hygiene
- Audit verification (F11–F15):
  - F11 supported (`source/workingFolder_manager.py:295` skips existing `TxInOut<i>`; `_restore_worker_dir` at `:139-160` refreshes only `file.cio`, parameter files of `exts`, and overlays; `source/swat_project.py:322-343` has no input fingerprint in `_signature()`).
  - F12 supported (`source/sensitivity.py:327` uses raw `delta_p`; `:376` clips `current[idx] + delta` to `[0, 1]`).
  - F13 supported (`source/sample_run_single.py:38-41,51-59` passes undated `read_rch` output to `evaluate`, which requires `DatetimeIndex` at `source/evaluate.py:217`; `one_at_a_time` at `source/sensitivity.py:135`, `_generate_morris_trajectories` at `:367`, and `_build_problem` at `:402` fail on `((low, high), "r")`; `morris_salib` at `:415-435` and `sobol_method` at `:550-569` lack `seed`).
  - F14 supported (`source/signature.py:12,21` uses `_OUTPUT_IGNORE` from `source/workingFolder_manager.py:26`, hashing `input.std`, `hyd.out`, etc., so `ScenarioBatch._signature_diff` at `source/batch.py:349-350` refuses resume).
  - F15 supported (`source/evaluate.py:122,134` sets `sim_max` to `2012-12-01` for monthly print and `_validate_period` at `:413` raises; `CalibrationManager._run_batch_multi` at `source/calib_manager.py:868-878` runs `score_sites` and re-raises `ValueError` after the first batch).
- Arithmetic, counts, and hygiene in `changes-since-round-2.patch`: all 6 changed files stay within the updated `files_allowed` in `.agents/tasks/harn-5.md`; no files under `spyswat/` changed; `780` (`645 + 15 + 120`) and `117` (`25 + 11 + 15 + 2 + 42 + 22`) test counts match `evidence.txt`; priority scores in `audit.md:39-54` and branch count (`8` for 0.3.3) in `plan.md:8` are consistent; no secrets, personal data, or personal machine paths appear in the diff.
- Did not check: ran no commands (relied on `evidence.txt` for pytest, `ruff`, `check_guardrails.py`, `lint_harness.py`, and `check_brief.py` results); `source/` did not include `regression_sensitivity.py`, `param_spec.py`, `tests/test_outputs.py`, or the edits from tasks 1–6 (beyond the context lines shown in `trial-of-tasks-2a-2b.patch`), and no real SWAT executable was run.

> Stored unchanged by the coordinator (the reviewer had no write access). Answers to the findings: `.agents/log/harn-5.md`.
