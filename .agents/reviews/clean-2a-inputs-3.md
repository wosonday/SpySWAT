# Review clean-1-readers and clean-2a-inputs — round 3 (Copilot CLI)

- Đối tượng: HEAD 715f598b5742d93f5f585710b81d1ad6a4cd837f
- verdict: FAIL
- required_skills: tdd
- Reviewer: Copilot CLI, model `auto` (`mai-code-2-flash`), independent review session
- Inputs read: `BRIEF.md`, task and plan/log/audit files, `changes.patch`, source and tests

## Findings

### Blocker 1: Same-size, kept-mtime input changes are missed
- class: spec
- severity: critical
- Location: `source/workingFolder_manager.py:135-152`, `source/signature.py:15-29`
- Problem: `_sync_inputs()` and `txinout_fingerprint()` compare only `(size, mtime_ns)`. Concrete input: replace `pcp1.pcp` with equal-length rain text and preserve the old mtime. A reused `TxInOut` retains the old file because `_sync_inputs()` sees equal stats, and resumed sessions/batches accept the changed input because the fingerprint is unchanged, returning wrong results.
- Fix: Fingerprint input contents (or use cryptographic content hashes), and make `_sync_inputs()` compare content rather than size and mtime alone.

### Blocker 2: Output cache and freshness checks trust preserved mtimes
- class: spec
- severity: critical
- Location: `source/mapping_output.py:31-54,241-255`, `source/run_state.py:47-77`
- Problem: The reader cache and `output.rch` freshness check use `(mtime_ns, size)`. Concrete input: rewrite `output.rch` with equal-size values and restore its previous mtime; `read_rch()` returns the cached old values, and `check_fresh_output_rch()` can mistake the rewrite for no rewrite.
- Fix: Add content-based stamps or invalidate/verify output independently of mtime, and test preserved-mtime rewrites.

### Minor
- `source/test_working_folder.py:151`: `_sync_inputs` coverage changes mtimes/sizes but not equal-size kept-mtime input.
- `source/test_scenario_signature.py:54-75`: Fingerprint tests rewrite extra ignored files, but do not cover equal-size, kept-mtime input changes.
- `source/test_facade_resume.py:124`: Resume coverage changes `pcp1.pcp` but uses normal new mtimes and different or unguarded content signatures.
- `source/test_outputs.py:86`: Stale-cache coverage explicitly changes mtime, so it would miss the preserved-mtime cache failure.
- `source/output_manager.py:69`: `_split_monthly()` is structurally strict and rejects valid layouts when the unit count or block count differs from the assumed 13-block-per-year format; no synthetic test covers a simulation-year count or unit count outside the tested two-year/three-unit case.
- `source/file_cio.py:52`: Variable-code parsing is positional and may silently miss malformed short or comma-separated lines rather than refusing a known selected-output layout.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: Real SWAT executables or real 695/670 output files; runtime execution was not possible under the requested read-only constraint.
- Memory proposal: none

