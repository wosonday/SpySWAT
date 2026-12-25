# Report clean-1-readers

- Branch: `fix/clean-1-readers` from `main` at `8c95f82` · commits: `git log --oneline main..fix/clean-1-readers`
- Who: the coordinator was also the author (one Claude Opus 5.6 session); reviewer `agy`

## Changed
- The readers of `output.rch`, `.sed`, `.sub` and `.hru` use the exact columns of the Fortran formats, also when the
  object number is wider (F1).
- `read_sub` and `read_hru` return only the months of a monthly file, as `read_rch` did (Q4, answered with yes).
- A file with only selected output variables is refused instead of read at wrong columns.

## Checks
- All product tests on Windows, Python 3.12: 676 passed, 5 skipped, 0 failed. Harness tests were not run: no harness code changed.
- `check_guardrails.py`: no finding. `lint_harness.py`: 0 errors.

## Verdicts
- Reviewer: PASS (round 1, `gemini-4-hydrogen-high`, HEAD 0243b2c); later commits change only `.agents/`
- Merge into `main`: 56dffad, made by Copilot CLI at the owner's request. Not pushed.

## Not verified
- No real SWAT project and no real `output.sed`: step 9 of plan task 1 stays with the owner.

## Remaining work
- `clean-2a-inputs` builds on this branch.
