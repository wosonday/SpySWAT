# Report clean-2a-inputs

- Branch: `fix/clean-2a-inputs` on top of `fix/clean-1-readers` · commits: `git log --oneline fix/clean-1-readers..fix/clean-2a-inputs`
- Who: the coordinator was also the author (one Claude Opus 5.6 session); reviewer `agy`

## Changed
- `setup()` of reused worker folders copies the inputs that changed in `TxtInOut` and removes those that are gone (F11).
- `calibration(resume=True)` refuses a session whose inputs changed. A session of 0.3.2 resumes with a warning (F11).
- A SWAT run no longer makes a stored scenario batch look changed (F14).

## Checks
- All product tests on Windows, Python 3.12: 684 passed, 5 skipped, 0 failed. Harness tests were not run: no harness code changed.
- `check_guardrails.py --base fix/clean-1-readers`: no finding. `lint_harness.py`: 0 errors.

## Verdicts
- Reviewer, `gemini-4-hydrogen-high`: round 1 FAIL at e578d1d (a renamed file was deleted in the worker folder), fixed;
  round 2 PASS at 970e3cd. Later commits change only `.agents/`.
- Merge into `main`: pending, the owner decides

## Not verified
- No real SWAT project: step 7 of plan task 2a stays with the owner. A file that SWAT writes and the list does not know would
  cause a refused resume with a message.

## Remaining work
- The full suite with the harness tests, before the merge.
- `output*.*` also skips an input file of the user whose name starts with `output`.
