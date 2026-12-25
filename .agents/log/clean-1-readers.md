# Log clean-1-readers

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

## 2026-12-25 06:53 · Claude Code (Opus 5.6), coordinator as author · step 1/1
- Done: plan task 1, steps 1 to 8. Code and tests start from the trial of 2026-12-24. Different from the trial:
  the width of the object number comes from the column table in use, not from a constant, and a table without
  `dtype` or without the object number works. Otherwise a table that a user registered for revision 695 would be
  shifted twice.
- Files changed: `utils/output_mapping_info.py`, `io/mapping_output.py`, `io/file_cio.py`,
  `core/output_manager.py`, `tests/test_output_layouts.py` (new), `tests/test_outputs.py`,
  `tests/test_scenarios.py`, both READMEs, `CHANGELOG.md`
- Checks before the fix: `tests/test_output_layouts.py tests/test_outputs.py` → 31 passed / 12 failed, the 12 that
  the plan names.
- Checks after: the same files → 43 passed. All product tests on Windows, Python 3.12, SALib installed → 676 passed /
  5 skipped / 0 failed.
- A starter project outside the repository (17 tests of read values against the text of the files, daily and monthly)
  passes with 0.3.2 and with this branch. Its first version relied on the yearly rows and stopped with an error.
- skills_applied: tdd
- Decision: Q4 answered with yes by the owner on 2026-12-25.
- Not verified: no real SWAT project, no real `output.sed`; plan step 9 stays with the owner.
- Long-term finding: test a changed reader with a project that already works around the old behaviour.
- Previous commit: a732eb9

## 2026-12-25 07:01 · Claude Code (Opus 5.6) · review round 1
- `agy` `gemini-4-hydrogen-high` at 0243b2c: PASS, no Blocker, six Minor findings. No code change:
  - Variable codes separated by commas in `file.cio`: SWAT writes and reads this line as `20i4`; not a layout to support.
    A digit such as a superscript still stops with an error.
  - `read_sub` and `read_hru` accept yearly print and read `file.cio` twice: older behaviour, out of scope.
  - A registered table whose id column includes a leading space: the table has to follow the Fortran format.
  - More tests (last columns, a single printed unit, lines 67 and 69): the tests cover every colspec boundary the plan
    names; candidates for a later test task.
  - The CHANGELOG names the 6-character case for `output.sed`, the only one seen in the Fortran source.
- Long-term finding: none
