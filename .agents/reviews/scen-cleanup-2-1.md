# Review scen-cleanup-2 — round 1

- Đối tượng: HEAD 768a2dd6ceb80ff11b04fc9371dfb8117e43e68c
- Reviewer: agy gemini-4-neon-high
- Sparring pre-review: none (codex-mgr pre-dispatch review recorded in log)
- Diff: git diff main...feat/scen-cleanup-2 at 768a2dd
- Inputs read: tasks/scen-cleanup-2.md, log/scen-cleanup-2.md, .agents/decisions/SCEN-CLEANUP-1.md, full git diff, .agents/memory/published/invariants.md

## Verdict: PASS

## Findings

| # | Severity | Location | Problem | Fix |
|---|---|---|---|---|
| 1 | Low (non-blocking) | `tests/test_scenarios.py` (`test_run_records_cleanup_warning_without_failing_job`) | Because `ProcessPoolExecutor` is monkeypatched to `ThreadPoolExecutor`, `_extract_dispatch` runs in-process and already writes to `caplog` before `_record_success` runs. Thus `assert out.warnings[0] in caplog.text` would still pass if the `if log_q is None: logger.warning(...)` fallback in `_record_success` were removed (and in-process `caplog` receives the warning twice). Production is unaffected because `ScenarioBatch.run()` uses `ProcessPoolExecutor`. | Optional follow-up: cover the parent `log_q is None` fallback directly (e.g., a spawned `ProcessPoolExecutor` test with `lock_runner` and `log_queue=None`, or asserting both worker and parent calls in the thread-pool test). |

## Code hygiene & scope check
- **Spec & ADR alignment:** All requirements in `.agents/tasks/scen-cleanup-2.md` and `.agents/decisions/SCEN-CLEANUP-1.md` are implemented faithfully:
  - `ScenarioBatch.run()` exposes and documents `cleanup_outputs: bool = True` right after `cleanup: bool = False`, forwards it via picklable `partial(_extract_dispatch, ..., cleanup_outputs=cleanup_outputs)`, and documents slot-overwrite/reseed behavior and `cleanup=True` precedence.
  - `_extract_dispatch` skips deletion when `cleanup_outputs=False`, uses `p.unlink(missing_ok=True)` so vanished files emit no warning, logs + returns `"cleanup_warnings"` on `OSError` without failing extraction, and `_record_success` appends them to `warns` while logging only when `log_q is None`.
  - Surviving `work_dir` after `_rmtree(work_dir)` appends `f"could not remove batch worker folder {work_dir}"` to `BatchResult.warnings`.
  - `_rmtree` normalizes `attempts = max(1, retries)`, returns early for missing paths, skips sleeping after the final attempt, and logs an English `WARNING` when `path.exists()` after exhausting attempts.
  - `_force_remove` guards `func not in (os.unlink, os.rmdir, os.remove)` and narrows `except Exception:` to `except OSError:`.
  - `WorkingFolderManager.cleanup()` logs `"Cleaned up working dir: ..."` only when `not self.working_dir.exists()`.
- **Minimal `try/except` & test hygiene:** `try/except OSError` exists only at the OS/filesystem boundary (`_extract_dispatch`, `_force_remove`). Zero `try/except` blocks in added tests (`tests/test_scenarios.py`, `tests/test_working_folder.py`). Zero `# noqa` or `# type: ignore` directives; no dead code or unrelated formatting churn.
- **Naming & runtime messages:** All new test functions, local helpers (`remove_output`), and parameters (`cleanup_outputs`, `cleanup_warnings`, `attempts`) use clean verb-first `snake_case`; all runtime log/warning strings are in English.
- **Scope & invariants:** 7 changed files match task/CEO/worker ownership cleanly (`spyswat/swat_calib/scenarios/batch.py`, `spyswat/swat_calib/core/workingFolder_manager.py`, `tests/test_scenarios.py`, `tests/test_working_folder.py`, `.agents/tasks/scen-cleanup-2.md`, `.agents/log/scen-cleanup-2.md`, `.agents/decisions/SCEN-CLEANUP-1.md`). `.agents/memory/published/`, `.ua/`, `BRANCHES.md`, `CHANGELOG.md`, and `pyproject.toml` are untouched. Shared invariants (picklable module-level callables, English runtime messages) are preserved.
- **Public-repo safety:** No secrets, real watershed data, or personal machine paths in the diff.
- **Verification evidence:** Log records TDD RED→GREEN progression, `python -B scripts/lint_harness.py` (`36 documents, 0 errors`), targeted suite (`61 passed, 1 skipped`), full Auditor suite (`741 passed, 15 skipped, 0 failed`, accounting for all 11 new test cases), and clean `git diff --check`.
