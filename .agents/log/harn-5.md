# Log harn-5

Append-only. Correct a mistake by adding a new entry below it.

## 2026-12-24 09:00 · Claude Opus 5.6 (coordinator, single session) · step 1/1
- Done: synced the shared harness (`main` at `ef1f60c`, tutorial v4.2) and wrote the source audit and the cleanup plan. No file under `spyswat/` changed. Nothing is committed.
- Checks (Windows, in a copy of the working tree):
  - `python -m pytest tests/`, one process per file → 833 passed / 15 skipped / 0 failed
  - mirrored files equal the source; only `scripts/agm_run.sh` differs, on purpose (no personal path)
  - `check_guardrails.py --allow-config-change` in a scratch clone → exit 1, 30 findings: GUARD001 ×15, GUARD006 ×1, GUARD007 ×14, all in files mirrored unchanged from the harness; none in project files, scope or commit prefix
- skills_applied: writing-plans, tech-debt
- friction: gate-false-positive (the mirrored harness scripts do not pass their own gate)
- Decision: the acceptance criterion on the gate now excludes mirrored files; editing them here would break the mirror.
- Not verified: independent review (none ran), a run on a real SWAT project, the workflow on GitHub.
- Long-term finding: output files are laid out by `file.cio` lines 65, 67 and 69; readers must check them.
- Previous commit: e7db67d

## 2026-12-24 12:30 · Claude Opus 5.6 (coordinator, single session) · correction to step 1/1
- Done: reviewed the plan against the code and tried all six tasks for 0.3.3 together in a throw-away clone. Rewrote the plan and corrected the audit.
- Corrected in the plan: the table of boundary kinds was missing; `swat_base/` in the wheel holds only `Weather.py`; untracked files must be backed up before the merge; lint and workflow settings are now given in full, with pinned actions.
- Found by the trial: a first version of the check on `file.cio` line 65 failed on text after or instead of numbers (24 scenario tests). It now takes only the numbers at the start of the line.
- Checks in the clone (Windows, one process per file, SALib 1.6.0): product tests → 763 passed / 0 skipped / 0 failed; ruff → no finding; `check_guardrails.py --allow-config-change` → 0 violations.
- Checks here: `python -B scripts/lint_harness.py` → 44 documents, 0 errors; `git diff HEAD -- spyswat` → empty.
- Not verified: a real SWAT project, the workflow on GitHub, independent review.
- Long-term finding: none
- Previous commit: e7db67d

## 2026-12-24 12:45 · Claude Opus 5.6 (coordinator, single session) · commit and review
- Done: the user approved the commit and the `agy` review. Created `feat/harn-5` and committed in three parts: mirrored harness, project files, audit and plan.
- Files changed: `.gitignore` also ignores `/reports/`, where the local HTML report of this batch goes.
- Checks: secret and personal-data scan of the staged changes → clean. The tests run again on the committed tree while the review runs; the result follows in the next entry.
- Not verified: independent review (next step).
- Previous commit: e7db67d

## 2026-12-24 12:55 · Claude Opus 5.6 (coordinator, single session) · tests and review round 1
- Checks on a clean clone of `e9e7014` (Windows, one process per file): `python -m pytest tests/` → 833 passed / 15 skipped / 0 failed.
- Review round 1, `agy` `gemini-4-hydrogen-high`: PASS, no Blocker, 6 Minor (`.agents/reviews/harn-5-1.md`). Checked against the code:
  1. "13 planned tests fail, not 11": 11 fail when run. `test_rch_keeps_the_minus_sign[5]` passes; the reviewer counted one character off. `test_unknown_layout_is_refused` passes for the wrong reason: its temporary folder name contains `layout`. The plan now matches `expected layout`, which fails on the current code and passes on the trial code: 12 must fail first.
  2. `_id_shift` and `.dat` files: rule added to the plan.
  3. `except TypeError`: no change. A mock without a folder should fail.
  4. `AGENTS.md` tree: removed `SWATParamInfo` (no such class), added three missing entries.
  5. `AGENTS.md` reviewer row: says who reviews code written by `agy-gemini`.
  6. `.opencode/agents/reviewer.md`: reports to the coordinator.
- Files changed: `AGENTS.md`, `.opencode/agents/reviewer.md`, the plan, and this task's notes.
- friction: tool-error (`agy` on WSL is a snap and cannot read `/tmp`; the review ran with `agy` on Windows, same model)
- Next: files outside `.agents/` changed, so the reviewer confirms the new SHA (round 2).
- Not verified: a real SWAT project, the workflow on GitHub.
- Long-term finding: with `tmp_path`, a `match=` word must not occur in the test's own name; the path in the message satisfies it.
- Previous commit: e9e7014

## 2026-12-24 17:28 · Claude Opus 5.6 (coordinator, single session) · review round 2, findings F11 to F15
- Review round 2 at `6e06d21`, same reviewer: PASS, 1 Minor (`.agents/reviews/harn-5-2.md`). It is right: the 12:55 entry left out `.agents/reviews/harn-5-1.md` and `.agents/tasks/harn-5.md`, which that commit also changed.
- Done: used every step of the documented 0.3.2 API on a synthetic project, with daily and with monthly print. Five new findings, F11 to F15; two give wrong numbers without an error (old inputs in parallel runs, Morris ranking by units). Extended the audit; added tasks 2a and 2b to the plan.
- Tried in the throw-away clone on top of tasks 1 to 6 (Windows, one process per file, SALib 1.6.0): product tests → 780 passed / 0 skipped / 0 failed; ruff → no finding; `check_guardrails.py` → 0 violations. The same changes placed directly after tasks 1 and 2, the order in the plan: 117 passed in the six test files they touch.
- Files changed: the audit, the plan, `.agents/reviews/harn-5-2.md`, the report, the task (`files_allowed`), this log.
- Next: files outside `.agents/` changed, so the reviewer confirms the new SHA (round 3).
- Not verified: a real SWAT project, the workflow on GitHub, installation from GitHub.
- Long-term finding: a program that stands in for SWAT must also write `input.std`, `hyd.out` and the other files SWAT rewrites at every run; without them a test about changed inputs proves nothing.
- Previous commit: 6e06d21

## 2026-12-24 18:04 · Claude Opus 5.6 (coordinator, single session) · review round 3, finding F16
- Review round 3 at `f5199c0`, same reviewer: PASS, 3 groups of Minor (`.agents/reviews/harn-5-3.md`). Checked against the code and by measurement:
  1. Interfaces and step 5 of task 2a: right, now spelled out.
  2. List of written files: right. `project.fig_viewer()` writes `fig_viewer.html` into `TxtInOut`, and the program of revision 695 also names `sw_data.out` and `sw_output.dat`. All added; task 2a gets a check on a real project.
  3. `_sync_inputs`: right, and more than minor. Copying back the parameter files of the last job took 37 s for 4,000 files in one folder; they are now left to the next job (1.8 s). A read-only file stopped `setup()`: corrected. One comparison per worker stays: 0.6 s for 10,000 files.
  4. Sessions of 0.3.2: no change. They hold no fingerprint, so the library can only warn or refuse all of them.
- New finding F16, seen when example scripts ran in a folder without `logs/`: parallel runs ignore the folder given to `Logger.init`. Added to the audit and to task 2b, now `clean-2b-api`.
- Trial again: product tests → 783 passed / 0 skipped / 0 failed; ruff → no finding; `check_guardrails.py` → 0 violations. In the order of the plan: 120 passed in the seven test files of tasks 2a and 2b.
- Files changed: the audit, the plan, `.agents/reviews/harn-5-3.md`, the report, the task (`files_allowed`), this log.
- Next: the reviewer confirms the new SHA (round 4).
- Not verified: a real SWAT project, the workflow on GitHub, installation from GitHub.
- Long-term finding: run example scripts in an empty folder and from another current folder; leftovers of earlier runs hide a missing folder.
- Previous commit: f5199c0

## 2026-12-24 18:09 · Claude Opus 5.6 (coordinator, single session) · review round 4
- Review round 4 at `42fe0cf`, same reviewer: PASS, no Blocker (`.agents/reviews/harn-5-4.md`). It confirms that a job never runs with an old parameter file when `setup()` leaves these files to the next job.
- Minor, both without a change:
  1. Task 2b does not name `_X_to_param_sets`. The implementer meets it where the samples become parameter sets, and the tests for `morris_salib` and `sobol_method` check the result.
  2. A locked file in a worker folder gives a plain `PermissionError`. It names the file and stops the call before any run, and `_copy_over` already tries four times.
- Files changed: `.agents/reviews/harn-5-4.md`, the report, this log.
- Not verified: a real SWAT project, the workflow on GitHub, installation from GitHub.
- Next: the owner decides on the merge, on Q1 to Q7 and on who carries out the plan.
- Previous commit: 42fe0cf

## 2026-12-24 22:15 · Claude Opus 5.6 (coordinator, single session) · merge into main
- The owner approved the merge and its commit and chose Copilot CLI for them. `copilot -p` (1.0.129) got a merge task with the exact SHA and one git command per step; push, reset, rebase, branch, tag and file writes were denied.
- Merge commit `8c19218`: parents `e7db67d` and `78a175d`, tree equal to the tree of the branch, no conflict, `git diff e7db67d -- spyswat` empty.
- Copilot stopped after the merge, because its permissions refused the last read-only check, `git log -1 --format="..."`, although `shell(git log)` was allowed. The coordinator ran the last two checks.
- Audit on `main` (Windows, one process per file, `test_scenarios.py` in two halves): `python -m pytest tests/` → 833 passed / 15 skipped / 0 failed; `lint_harness.py` → 44 documents, 0 errors; `check_guardrails.py --allow-config-change` → the 30 known findings in mirrored files, and GUARD005 for the subject of the merge commit, which has the form of the earlier merges.
- Files changed: the report and this log.
- friction: tool-error (see the refused `git log` above)
- Not pushed. The branch `feat/harn-5` still exists. The cleanup has not started.
- Not verified: a real SWAT project, the workflow on GitHub.
- Long-term finding: in a task for `copilot -p`, check SHAs with `git rev-parse`, which worked, not with `git log --format`.
- Previous commit: 8c19218
