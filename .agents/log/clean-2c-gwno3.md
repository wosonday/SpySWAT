# Log clean-2c-gwno3

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

## 2026-12-25 · Claude Code (Opus 5.6), coordinator as author · step 1/1
- Done: `GWNO3` of `output.sub` moved to characters 205-215, new column `LATNO3` at 195-205; script
  `scripts/check_real_project.py`, also in the sdist because its test is there.
- Evidence: `subday.f` and `header.f` of SWAT 2012 (revision 692) print LATNO3 as variable 17 and GWNO3 as 18; both names are
  in the program of revision 695. Compared with these headers, every other column of rch, sub, hru and sed is right.
- Checks before the fix: 4 failed / 23 passed (both files of tests); after: 27 passed.
- The script from the command line, with a child process in place of SWAT, on Python 3.12 and 3.13: it reported `GWNO3` on
  the old table and nothing else. 29 MB of `output.rch` take 3 s.
- `except Exception` stands twice in the script, at `# boundary: ui`: one unreadable file must not hide the results of the others.
- skills_applied: tdd
- Not verified: no real SWAT project. A simulation that does not cover whole years is reported as a problem of the dates,
  because `get_date_range` counts whole years.
- Long-term finding: the expected value of a reader test has to come from the program that writes the file.
- Previous commit: f1f6c11

## 2026-12-25 · Claude Code (Opus 5.6) · review round 1, rework 1
- `agy` `gemini-4-hydrogen-high` at 6f299a2: FAIL, five Blockers, all about the script, all right. The session id was removed
  from the stored file. The SWAT source files in the review folder were empty (my mistake); round 2 gets them.
- Fixed, each with a test that failed before: (1) GIS and a five-digit SUB touch in `output.hru`; (2) fields of stars that
  touch; (3) success although nothing was compared; a column that SWAT does not name is now a problem; (4) yearly print is
  skipped; (5) any unexpected error shows its type only, its text goes to `details.txt`.
- Beyond the review: the messages of SWAT itself go to `swat.log`, because they may hold names and paths.
- Minor, done: a SpySWAT name matches only itself plus a known unit; folder and logging are restored after an error; an unusable
  work folder gives exit code 2; README, CHANGELOG; tests of skipped years, `--work` inside the project, and stderr.
- Minor, no change: the header names of `output.hru` are all a10 (`headout.f`, format 1020), only the values of BACTP and BACTL
  stand behind an extra blank; `watout.dat` has no named columns, the README lists the four files that are compared.
- Files changed besides the script: both READMEs, `CHANGELOG.md`, `pyproject.toml`, two test files.
- Checks: 32 tests of the script pass. All product tests at 6f299a2 except `tests/test_scenarios.py` → 686 passed / 5 skipped; that
  file was stopped after 15 minutes on a busy computer and runs again in the next step.
- Long-term finding: a check script has to fail when it compared nothing.

## 2026-12-25 · Claude Code (Opus 5.6) · review round 2, small fixes
- `agy` `gemini-4-hydrogen-high` at 624b511: PASS, three Minor; it checked all `SubbasinMapping` columns against the SWAT source.
- Done: an unreadable `--work` folder showed its path on the screen (test failed before); file descriptors are saved after the
  log file is open; tests for `swat.log` and for fields of 12 stars.
- Checks: 35 tests of the script pass. At 624b511: `tests/test_scenarios.py` 37 passed / 1 failed; the other files of round 1
  686 passed / 5 skipped at 6f299a2, and only the script and its tests changed since.
- The failed test, `test_exception_mid_batch_saves_finished_rows_and_resume_skips`, needs its batch to end within the 10 s of
  `_SAVE_INTERVAL_S`; it took 12 s at 100 % CPU, alone as well, and passes with a longer interval. It failed on `main` too.
- New finding, not fixed (out of scope): `hruaa.f` of revision 692 prints the HRU number of the last block with i7 (format 1001,
  the default branch), the other blocks with i5. With such a file `read_hru` stops with an error for monthly print. Whether
  revision 695 does the same is not known; a monthly run of the check script on a real project shows it.
- Previous commit: 624b511

## 2026-12-25 · Claude Code (Opus 5.6) · merge and audit on main
- `agy` `gemini-4-hydrogen-high` round 3 at 9ce9287: PASS. Copilot CLI merged the branch at the owner's request: 22220cc. The
  tree of `main` equals the branch (d70cd07).
- Full suite on `main`, Windows, Python 3.12, SALib installed, processor at 100 % because of other programs → 930 passed /
  5 skipped / 2 failed. Guardrails: 0 violations. Harness lint: 0 errors.
- The two failures are the clock tests of `tests/test_scenarios.py` named in the log of clean-2b-api
  (`test_all_jobs_overlap_across_two_bases`, `test_exception_mid_batch_saves_finished_rows_and_resume_skips`); this branch
  changes neither that file nor the scheduler. The first one passed at 624b511.
- Long-term finding: none

## 2026-12-25 · Claude Code (Opus 5.6) · correction
- The "New finding" of review round 2 is wrong: SWAT revision 692 never uses format 1001 (i7) of `hruaa.f`. `readfile.f` sets
  `ipdvas(ii) = ii` when no variable is selected, so the condition `ipdvas(1) > 0` is always true. Monthly `read_hru` is right.
