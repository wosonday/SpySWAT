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
