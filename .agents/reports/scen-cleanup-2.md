# Report scen-cleanup-2

- Branch: `feat/scen-cleanup-2` · commits: `327f7b7`, `d8fc6b3`, `9ccb08b`, `a9b9043`, `768a2dd`, `cfdd77a` (+ docs commit)
- Who: Gemini 4 Neon High (acting Architect/CEO, replacing Claude Opus per user approval) · `codex-mgr` (`codex exec --sandbox read-only`, `gpt-6.2-sol`) · OpenCode `worker-mid` (`openai/gpt-6.1-sol`) · Auditor (scripts/CI) · Reviewer (`agy` `gemini-4-neon-high`) · `copilot-git` (merge)

## Changed
- `spyswat/swat_calib/scenarios/batch.py`: added `cleanup_outputs: bool = True` to `ScenarioBatch.run()` and `_extract_dispatch()`, `p.unlink(missing_ok=True)` with `OSError` warning capture (`cleanup_warnings`, parent `log_q is None` fallback logging, `BatchResult.warnings`), and warning when `cleanup=True` leaves `work_dir` intact.
- `spyswat/swat_calib/core/workingFolder_manager.py`: `_rmtree()` normalizes retry count, exits early if missing, skips final sleep, logs `WARNING` when directory survives; `_force_remove()` skips non-deletion callbacks (`os.open`) and catches `OSError`; `WorkingFolderManager.cleanup()` logs `"Cleaned up"` only if `working_dir` was deleted.
- `tests/test_scenarios.py`, `tests/test_working_folder.py`: added 11 tests covering output retention, vanished/locked `unlink`, queued vs listener-less warnings, surviving batch folder, `_rmtree` retries/warnings, `_force_remove` callback guard, and `cleanup()` failure logging (zero `try/except` in tests).
- `.agents/decisions/SCEN-CLEANUP-1.md`: aligned ADR defaults (`cleanup=False`, `cleanup_outputs=True`) and warning behavior.
- `CHANGELOG.md`: added `## [Unreleased]` entry (left `[0.3.1]` untouched).
- Preceding wave (`harn-4`) merged v4.0 harness sync into `main` at `89bbea496a0fe8ed7c8551010a8898755d0a60d0` (`agy` Hydrogen High `PASS`, `copilot-git` merge).

## Checks
- `python -m pytest tests/ -q -p no:cacheprovider` (on `a9b9043`) → `741 passed, 15 skipped, 14 warnings, 28 subtests passed in 248.83s`
- `python -m pytest -q -p no:cacheprovider tests/test_scenarios.py tests/test_working_folder.py` → `61 passed, 1 skipped`
- `python -B scripts/lint_harness.py` → `Harness lint: 36 documents, 0 errors.`
- Handoff git check: clean (`git diff --check` empty; scope matches `.agents/tasks/scen-cleanup-2.md`)

## Verdicts
- Auditor: PASS ALL (`768a2dd`)
- Sparring (`agy` Opus High): none (`codex-mgr` read-only pre-dispatch review completed)
- Reviewer: PASS (round 1, `agy` `gemini-4-neon-high`, `Đối tượng: HEAD 768a2dd6ceb80ff11b04fc9371dfb8117e43e68c`, 1 non-blocking Low)
- Docs update: `CHANGELOG.md` (`[Unreleased]`) + `.agents/reports/scen-cleanup-2.md` + `.agents/log/scen-cleanup-2.md`
- Git integration (`copilot-git`): pending merge onto `main`
- Shared memory publish & batch `/understand` (CEO): `.agents/memory/published/` initialized in `harn-4`; `.ua/` not initialized yet
- Architect: acting Architect/CEO (`Gemini 4 Neon High`)

## Quota & model usage
- Routed both `codex-mgr` (`gpt-6.2-sol` via `codex exec`) and OpenCode `worker-mid` (`openai/gpt-6.1-sol`) to OpenAI account `"OpenAI"` per user approval, avoiding OpenCode Go's ~13% monthly remaining allowance.
- Reviews ran on `agy` (`gemini-4-hydrogen-high` for `harn-4`, `gemini-4-neon-high` for `scen-cleanup-2`); Claude Code was not opened (Claude 7d at 93%).

## Harness retro (for Gemini Argon)
- On Windows PowerShell, `codex exec` also hangs reading stdin unless prefixed with `$null | codex exec ...` (same pattern as `opencode run`).
- `verification-before-completion` is not installed in OpenCode skills on this machine (`agm skills ls` showed `tdd` only); OpenCode task briefs should specify `skills: tdd` and record the explicit verification playbook in `skill_refs:` so `worker-mid` does not block.
- `tests/test_guardrail_examples.py` invokes Git Bash (`bash.exe` / MSYS2), which fails inside the restricted sandbox with `NtCreateDirectoryObject ... 0xC0000022` and requires running outside the sandbox.

## Not verified
- Real SWAT project execution (`data/TxtInOut` / `src/swat_695.exe`); tests use fake runners (`15` POSIX/SALib tests skipped on Windows).
- Parent `log_q is None` warning path in `ScenarioBatch.run()` was exercised via `ThreadPoolExecutor` monkeypatch rather than a spawned `ProcessPoolExecutor` with `log_queue=None` (noted as non-blocking Low in review).

## Remaining work
- User decision on cutting release `0.3.2` (`pyproject.toml` / `CHANGELOG.md` / `uv build` / GitHub Release), cleaning up `.wt/scen-cleanup-2` and merged `feat/*` branches, initializing `.ua/`, and running the real SWAT check (`data/TxtInOut`).
