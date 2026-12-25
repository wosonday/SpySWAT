# Report clean-2a-inputs

- Branch: `fix/clean-2a-inputs` on top of `fix/clean-1-readers` · commits: `git log --oneline fix/clean-1-readers..fix/clean-2a-inputs`
- Who: the coordinator was also the author (one Claude Opus 5.6 session); reviewer `agy`

## Changed
- `setup()` of reused worker folders copies the inputs that changed in `TxtInOut` and removes those that are gone (F11).
- `calibration(resume=True)` refuses a session whose inputs changed. A session of 0.3.2 resumes with a warning (F11).
- A SWAT run no longer makes a stored scenario batch look changed (F14).

## Checks
- All product tests on Windows, Python 3.12: 684 passed, 5 skipped, 0 failed. Harness tests: 188 passed.
- `check_guardrails.py --base fix/clean-1-readers`: no finding. `lint_harness.py`: 0 errors.

## Verdicts
- Reviewer, `gemini-4-hydrogen-high`: round 1 FAIL at e578d1d (a renamed file was deleted in the worker folder), fixed;
  round 2 PASS at 970e3cd.
- Reviewer, Copilot CLI `mai-code-2-flash`, both branches: round 3 FAIL at 715f598, answered with evidence and a README
  sentence; round 4 PASS at b7c8d34. Later commits change only `.agents/`.
- Merge into `main`: 4a8e68f, made by Copilot CLI at the owner's request. Audit on `main`: see the log. Not pushed.

## Not verified
- An input replaced with the same size and the same modification time is not noticed; the READMEs say so.
- No real SWAT project: step 7 of plan task 2a stays with the owner. A file that SWAT writes and the list does not know would
  cause a refused resume with a message.

## Remaining work
- `output*.*` also skips an input file of the user whose name starts with `output`.
- `test_exception_mid_batch_saves_finished_rows_and_resume_skips` can fail on a slow computer.
