# Review harn-5 — round 4
- Đối tượng: HEAD 42fe0cf6fbc3f64897dad9e16d8bdae8b055a01b
- verdict: PASS
- Reviewer: Gemini Hydrogen (High), read-only review of the changes since round 3
- Inputs read: `BRIEF.md`, `round-3.md`, `changes-since-round-3.patch`, `plan.md`, `audit.md`, `evidence.txt`, `trial-of-tasks-2a-2b.patch`, `source/fig_viewer.py`, `source/logger.py`, `source/signature.py`, `source/swat_project.py`, `source/txinout.py`, `source/workingFolder_manager.py`

## Findings
No blockers found.

### Minor
- `plan.md` Task 2b (Step 3) still describes formatting SALib rows via `self._manager._format_params(values, methods, subbasins)` without naming `_X_to_param_sets`, and the new log entry does not mention that second half of round 3 bullet 2; `_sync_inputs` in `plan.md` Task 2a (Step 3) and `trial-of-tasks-2a-2b.patch` clears read-only flags before `unlink()` but still does not retry or wrap `PermissionError` in the busy-folder `RuntimeError`.
- Task 2a Step 3 (leaving changed parameter files in `TxInOut1..N` to the next job) is safe for all jobs run via `_worker_job`: `_sync_inputs` excludes `{f.name for f in _baseline_files(baseline, last_exts)}` from `manifest["extensions"]`, and `_worker_job` always passes `manifest["extensions"]` (unioned with `cur_exts`) into `_restore_worker_dir`, which calls the same `_baseline_files(TxInOut(baseline_dir), exts)` and `TxInOut.get_hru_file` before `_write_manifest` or running SWAT (only direct manual `SWATProject.worker(index).run()` calls in `source/swat_project.py:98-113` bypass `_worker_job`, which was already the case when `setup(overwrite=False)` skipped existing folders).

## Answers to round 3
- Point 1 (Task 2a Interfaces and Step 3 `_copy_over` / sorted `input_stats`): accepted; log item 1 is right and `plan.md` now specifies direct files sorted by name, `_sync_inputs(baseline: TxInOut, worker_dir: Path) -> int`, and `_copy_over`, matching `trial-of-tasks-2a-2b.patch`.
- Point 2 (Task 2a Step 5 `txinout_inputs` removal and Task 2b Step 3 `_X_to_param_sets`): partially addressed; log item 1 is right for Task 2a Step 5 and `plan.md` now spells out dropping `txinout_inputs` before `check_signature` (matching the trial), while Task 2b Step 3 still omits the `_X_to_param_sets` name.
- Point 3a (`_SWAT_WRITTEN` rev 695 names and `fig_viewer.html`): accepted; log item 2 is right (confirmed by `source/fig_viewer.py:40` and `evidence.txt`), and `plan.md` Step 2/Step 7 plus `trial-of-tasks-2a-2b.patch` add `sw_data.out`, `sw_output.dat`, `fig_viewer.html`, and an owner real-project check.
- Point 3b (`_sync_inputs` leaving last job's parameter files and `input_stats` per worker): accepted; log item 3 is right against `evidence.txt` (37.18 s / 4,000 copied vs 1.78 s / 0 copied, and 0.58 s for `input_stats`), and `plan.md` Step 1/Step 3 matches the trial.
- Point 3c (`_sync_inputs` read-only `unlink` and busy-folder `PermissionError`): accepted for read-only removal; log item 3 is right that read-only deletion was fixed (`os.chmod` in `plan.md` Step 3 and the trial), while `PermissionError` retry/wrapping remains unadded.
- Point 3d (resuming 0.3.2 sessions without `txinout_inputs`): accepted; log item 4 is right and `plan.md` Step 5 explicitly documents the warning and behaviour, matching the trial.

## Scope and hygiene
- F16 and Task 2b Step 6: confirmed against `source/logger.py` — `Logger.init` (`source/logger.py:83-112`) neither resolves `log_dir` nor stores the path on `Logger`, `Logger.init_queue_listener` calls `cls.init(...)` at `:154` (a no-op once initialized), and `:158` sets `log_path = Path(log_dir) / log_file` before opening `FileHandler` at `:163`; Step 6 in `plan.md` and `trial-of-tasks-2a-2b.patch` (`Logger._log_path` + `tests/test_logger.py`) matches this.
- Counts, support, and hygiene in `changes-since-round-3.patch`: all 6 changed files are within `.agents/tasks/harn-5.md` `files_allowed`; `783` (`645 + 15 + 123`), `120` (`26 + 11 + 15 + 2 + 42 + 22 + 2` across 7 files), Task 2a Step 1 (`6` failing + `1` passing = `7` tests), and F16 priority `25` (`(3 + 2) * (6 - 1)`) match `evidence.txt` and `plan.md`; measurements in the log (`37 s`, `4,000`, `1.8 s`, `0.6 s`, `10,000`) match `evidence.txt`; no personal data or personal machine paths appear in the changed lines.
- Did not check: ran no commands and modified no files (relied on `evidence.txt` for pytest, `ruff`, `check_guardrails.py`, `lint_harness.py`, `check_brief.py`, and the rev 695 executable strings); did not inspect files outside this review folder or run a real SWAT executable.

> Stored unchanged by the coordinator (the reviewer had no write access). Answers to the findings: `.agents/log/harn-5.md`.
