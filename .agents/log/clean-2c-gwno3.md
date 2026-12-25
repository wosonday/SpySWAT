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
