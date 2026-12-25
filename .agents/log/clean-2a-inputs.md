# Log clean-2a-inputs

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

## 2026-12-25 07:01 · Claude Code (Opus 5.6), coordinator as author · step 1/1
- Done: plan task 2a, steps 1 to 6. The product code is the trial of 2026-12-24 without the parts of task 2b.
- Files changed: `core/workingFolder_manager.py`, `core/run_state.py`, `calibration/calib_manager.py`,
  `scenarios/signature.py`, `scenarios/batch.py`, `swat_project.py`, their three test files, both READMEs,
  `CHANGELOG.md`
- Checks before the fix: the seven new tests → 6 failed / 1 passed, as the plan says.
- Checks after: the seven → passed. All product tests on Windows, Python 3.12, SALib installed → 683 passed /
  5 skipped / 0 failed. Harness tests not run: no harness code changed.
- Two starter projects outside the repository (extraction, calibration) → 17 and 4 passed.
- Checked: the library puts no other file into a worker folder, and `swat.exe` runs from its own place, so removing files that
  TxtInOut does not have cannot remove something the library needs. Files that a user keeps there are removed: README.
- A locked worker file stops `setup()` with the `PermissionError` of Windows, which names the file.
- skills_applied: tdd
- Not verified: no real SWAT project. The list of files that SWAT writes comes from the source of revision 692 and the names
  inside the program of revision 695; plan step 7 stays with the owner.
- Long-term finding: none
- Previous commit: 51dd694

## 2026-12-25 07:12 · Claude Code (Opus 5.6) · review round 1, rework 1
- `agy` `gemini-4-hydrogen-high` at e578d1d: FAIL, one Blocker, six Minor. The session id was removed from the stored file.
- Blocker fixed. A file whose name changed only its case was copied and then deleted in the worker folder, because
  Windows treats both names as one file. Files are now removed first, and a parameter file is left to the next job only
  when the folder has it. New test `test_setup_follows_names_that_change_only_their_case`: failed before, passes after.
- Minor, done: the refusal test also checks that the stored session is unchanged.
- Minor, no change: `null` lists in the manifest or the batch signature (the library writes both files atomically and
  always as lists); worker folders are updated before a resume is refused (harmless, the session is untouched);
  `setup_parallel()` in the README is the method of the example above it; `output*.*` also covers `output2.std` and
  `outputb.hru`; restoring edited parameter files and missing manifests have older tests.
- Checks: all product tests on Windows, Python 3.12, SALib installed → 684 passed / 5 skipped / 0 failed.
- The branch was put on top of the review commit of `fix/clean-1-readers`; the earlier 51dd694 is now 56f2630.
- Long-term finding: file names that differ only in case are one file on Windows; remove before copying.

## 2026-12-25 07:17 · Claude Code (Opus 5.6) · review round 2
- `agy` `gemini-4-hydrogen-high` at 970e3cd: PASS, no Blocker. The five Minor findings repeat round 1, whose answers stay.
- Open for a later task: `output*.*` also skips an input file of the user whose name starts with `output`; add tests of
  `setup()` without a manifest and of an edited parameter file.
- Long-term finding: none

## 2026-12-25 07:28 · Claude Code (Opus 5.6) · review round 3 (Copilot CLI, at the owner's request)
- Copilot `mai-code-2-flash` (the account offers only `auto`) at 715f598, both branches: FAIL, two Blockers.
- Blocker 1, input replaced with the same size and the same modification time: true, and a decision of the approved plan
  (task 2a, step 4). Before this branch nothing was compared. 6,000 small files and five of 60 MB in one folder: size and
  time 0.17 s, contents 6.4 s from the warm cache, for the base and for every worker folder. Now stated in both READMEs, with the way out.
- Blocker 2, output cache and freshness: not reachable. These lines are not changed by the branches; `stamp_output_rch` ages
  the file before each run, SWAT writes the current time, nothing in the library copies an output file, and a wrong
  guess raises `StaleOutputError` instead of returning a number.
- Minor: tests of the same-size, same-time case would only fix the documented limit; `_split_monthly` takes any number of units and
  years; comma-separated codes were answered in round 1 of `clean-1-readers`.
- Harness tests at 715f598: 188 passed. With the 684 product tests: 872 passed, 5 skipped, 0 failed.
- Files changed: both READMEs, the brief (review files). Long-term finding: none

## 2026-12-25 07:30 · Claude Code (Opus 5.6) · review round 4 (Copilot CLI)
- Rounds 1 and 3 had failed, so the coordinator decided: one confirming round with the evidence of the last entry.
- Copilot `mai-code-2-flash` at b7c8d34, both branches: PASS, no Blocker. Rounds 1 and 2 were `agy`.
- Minor, a monthly file with a single unit could be refused: checked, not so. The first number repeats in the next row, the block
  size is 1, and two years give the 24 months. A test of this case is a candidate for later.
- Long-term finding: give a reviewer the diff in parts below about 30 KB; round 3 could not read one file of 79 KB.

## 2026-12-25 07:46 · Claude Code (Opus 5.6) · merge and audit on main
- Copilot CLI merged both branches at the owner's request, in two merge commits; the last one is 4a8e68f. The tree of `main` equals the reviewed branch.
- Full suite on `main`, Windows, Python 3.12, SALib installed, four processes on a busy computer → 871 passed / 5 skipped /
  1 failed: `test_exception_mid_batch_saves_finished_rows_and_resume_skips`. Rerun of `tests/test_scenarios.py` → 38 passed.
- Cause of the failure: the test needs both jobs to end within the save interval of 10 s. With the interval set to 0 it fails in the same
  way on 8c95f82, before the merge. A weak test on a slow computer, not a change of behaviour.
- Open for a later task: make this test independent of the speed of the computer.
- Long-term finding: rerun a failed timing test on the old code with the time limit forced before calling it flaky.
