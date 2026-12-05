---
id: scen-cleanup-2
branch: feat/scen-cleanup-2
owner: worker-mid
tier: vừa
phase: implementation
work_type: feature
ponytail: compact
skills: tdd
skill_refs: tdd (verification-before-completion not installed in OpenCode; approved verification playbook in Verify section + worker-mid.md)
skill_reason: tdd is installed in OpenCode; verification-before-completion is unavailable in OpenCode skills so the explicit verification playbook applies per docs/SKILL-ROUTING.md.
docs_impact: yes
---

# scen-cleanup-2: SCEN-CLEANUP-1 follow-up (0.3.2)

## Goal
Resolve the three deferred follow-up items from `.agents/log/SCEN-CLEANUP-1.md` (SNC 3/6: spread 1, novelty 1, centrality 1; `tier: vừa`, `worker-mid`): make per-slot removal of `output.*` and `watout.dat` configurable via `cleanup_outputs: bool = True`, log explicit warnings (and record `BatchResult.warnings`) when cleanup removals fail instead of failing silently, and keep `.agents/decisions/SCEN-CLEANUP-1.md` aligned (already updated by acting Architect/CEO).

## Files in scope (`files_allowed`)
- `spyswat/swat_calib/scenarios/batch.py`
- `spyswat/swat_calib/core/workingFolder_manager.py`
- `tests/test_scenarios.py`
- `tests/test_working_folder.py`
- `.agents/log/scen-cleanup-2.md`

Anything else is out of scope: propose it in `.agents/log/scen-cleanup-2.md` instead.

## Context refs
- `.agents/memory/published/invariants.md`
- `.agents/memory/published/gotchas.md`
- `.agents/log/SCEN-CLEANUP-1.md`

## Detailed Specification
1. **`spyswat/swat_calib/scenarios/batch.py`**:
   - Add keyword argument `cleanup_outputs: bool = True` to `ScenarioBatch.run(...)` right after `cleanup: bool = False`, and document both `cleanup` and `cleanup_outputs` in the docstring (explaining that `cleanup_outputs=True` deletes `output.*` and `watout.dat` per worker slot after extracting the series even when `cleanup=False`, while `cleanup_outputs=False` retains raw SWAT outputs such as `output.std`/`output.hru` for debugging only until that slot is overwritten or reseeded, and `cleanup=True` still removes the whole batch folder at batch end).
   - Add `cleanup_outputs: bool = True` to `_extract_dispatch(...)` and pass `cleanup_outputs=cleanup_outputs` in `partial(_extract_dispatch, ...)`.
   - Inside `_extract_dispatch`: only delete `output.*` and `watout.dat` when `cleanup_outputs` is `True`. Use `p.unlink(missing_ok=True)` inside `try: ... except OSError as exc:` so vanished files emit no spurious warning; on `OSError`, format `msg = f"could not remove {p}: {exc}"`, append to `cleanup_warnings: List[str]`, and call `logger.warning("[Scenarios] %s", msg)`. Include `"cleanup_warnings": cleanup_warnings` in the returned payload dict.
   - Inside `_record_success` (in `ScenarioBatch.run`): for each `msg` in `p.get("cleanup_warnings", ())`: append `msg` to `warns`, and if `log_q is None`, also call `logger.warning("[Scenarios] %s", msg)` so warnings surface in main-process logs even when no `QueueListener` is running (without duplicating logs when `log_q` is active).
   - At the end of `ScenarioBatch.run()` after `_rmtree(work_dir)` (when `cleanup and work_dir.exists()`): if `work_dir.exists()` is still `True`, append `f"could not remove batch worker folder {work_dir}"` to `warns`.

2. **`spyswat/swat_calib/core/workingFolder_manager.py`**:
   - In `_rmtree(path: Path, retries: int = 4, **kw) -> None`: set `attempts = max(1, retries)`; return immediately when `not path.exists()`; sleep `0.2 * (attempt + 1)` only if `attempt < attempts - 1`; if `path.exists()` is still `True` after exhausting all attempts, log an explicit English warning:
     `logger.warning("Could not remove directory %s after %d attempt(s); files may still be locked.", path, attempts)`
   - In `_force_remove(func, path, _)`: guard `if func not in (os.unlink, os.rmdir, os.remove): return` before `os.chmod(path, stat.S_IWRITE); func(path)` inside `try: ... except OSError: pass` (prevents `TypeError` on POSIX if `shutil.rmtree` passes `os.open`).
   - In `WorkingFolderManager.cleanup()`: log `logger.info(f"Cleaned up working dir: {self.working_dir}")` only when `not self.working_dir.exists()` after `_rmtree(self.working_dir)`.

3. **Tests (`tests/test_scenarios.py`, `tests/test_working_folder.py`)**:
   - **No `try/except` in tests** (use `pytest.raises` / `monkeypatch` / `caplog`).
   - `tests/test_scenarios.py`:
     - Test `cleanup_outputs=False` (with `cleanup=False`) preserves `output.rch`, `output.hru`, `output.sub`, `watout.dat` in the slot directory, while default `cleanup_outputs=True` deletes them.
     - Test `_extract_dispatch` logs a warning (`caplog`) and returns `"cleanup_warnings"` when `Path.unlink` raises `OSError`, without failing extraction (and verify `missing_ok=True` avoids warnings on vanished files).
     - Test `ScenarioBatch.run(..., cleanup=True)` appends a warning to `out.warnings` and logs a warning when `work_dir` survives `_rmtree`.
   - `tests/test_working_folder.py`:
     - Test `_rmtree` logs a warning (`caplog`) when `path` still exists after all retries (monkeypatch `shutil.rmtree` and `time.sleep`, `retries=2`), and logs no warning when removal succeeds.
     - Test `_force_remove` safely ignores non-deletion callbacks (e.g. `os.open`) without raising `TypeError`.
     - Test `WorkingFolderManager.cleanup()` does not log `"Cleaned up"` when `_rmtree` fails to delete `working_dir`.

## Constraints
- Follow key design rules, minimal `try/except` (core boundaries only, banned in tests), and English verb-first `snake_case` naming in `AGENTS.md` and `docs/ESLINT-CI-GUARDRAILS.md`.
- Runtime messages in English.
- Do not modify `.agents/memory/published/`, `.ua/`, or `BRANCHES.md`.
- Do not reformat unrelated lines (no black/isort churn).

## Out of scope
- Unrelated refactors or `CHANGELOG.md` / `pyproject.toml` version bumps (handled after Reviewer PASS).

## Verify / Acceptance criteria
- [ ] `python -m pytest -q -p no:cacheprovider tests/test_scenarios.py tests/test_working_folder.py`: all pass
- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] Full `python -m pytest tests/ -q -p no:cacheprovider` (Auditor): all pass (`0 failed`)

## Previous blockers
- none

## Report format
<= 300 words in `.agents/log/scen-cleanup-2.md`: changes, files changed, checks run with PASS/FAIL counts, unverified items, `Long-term finding`.
