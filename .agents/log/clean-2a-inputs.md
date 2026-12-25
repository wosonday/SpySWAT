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
