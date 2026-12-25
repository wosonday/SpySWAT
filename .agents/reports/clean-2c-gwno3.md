# Report clean-2c-gwno3

- Branch: `fix/clean-2c-gwno3`, reviewed at `9ce9287d5b0b3e8cfdf2c395eb41272c32caf711`; merged into `main` as
  `22220cc` by Copilot CLI at the owner's request, not pushed. Audit on `main`: see the log.
- Review: `agy` `gemini-4-hydrogen-high`, round 1 FAIL (five Blockers in the script), rounds 2 and 3 PASS.

## What changed

- `read_sub("GWNO3")` returned the nitrate of the lateral flow (LATNO3). It now returns GWNO3; `LATNO3` is a new column.
  Results that used `GWNO3` have to be looked at again.
- `scripts/check_real_project.py` compares what SpySWAT reads with what SWAT wrote, on a project of the owner. The screen shows
  no value and no path; `details.txt` and `swat.log` in the work folder are private.

## Checks

| Check | Result |
|---|---|
| Tests of the script, last version | 35 passed |
| Other product tests without `test_scenarios.py`, at 6f299a2 (the library did not change after it) | 686 passed, 5 skipped, 0 failed (count includes the first 15 tests of the script) |
| `tests/test_scenarios.py` at 624b511 | 37 passed, 1 failed: a test with a 10 s limit at 100 % CPU, passes with a longer interval, fails on `main` too |
| Guardrails, harness lint | 0 violations, 0 errors |

## Open

- Not tried on a real SWAT project; this is the purpose of the script.
- `read_hru` with monthly print may stop with an error: SWAT revision 692 prints the last block of `output.hru` two characters
  wider. Not fixed here.
- The test with the 10 s limit in `tests/test_scenarios.py`.
