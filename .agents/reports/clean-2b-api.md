# Report clean-2b-api

- Branch: `fix/clean-2b-api` on top of `main` (b076a6f) · commits: `git log --oneline main..fix/clean-2b-api`
- Who: the coordinator was also the author (one Claude Opus 5.6 session); reviewer `agy`

## Changed
- The Morris ranking no longer depends on the units of the parameters, and no run is wasted (F12).
- The sensitivity methods take the ranges of `calibration`; `morris_salib` and `sobol_method` take a `seed` that also
  repeats the confidence intervals; `docs/sample_run_single.py` runs to its end (F13).
- A period may end on the last simulated day of a monthly simulation (F15).
- Parallel runs write to the log file that the main process opened (F16).

## Checks
- All product tests on Windows, Python 3.12, SALib installed: 709 passed, 5 skipped, 0 failed. Harness tests: 188 passed.
- `check_guardrails.py`: no finding. `lint_harness.py`: 0 errors.
- A function with known effects 9.5 / 4 / 3.5 / 1: old code 0.16 / 0.008 / 4.1 / 2.5; new code 9.66 / 4.00 / 3.36 / 1.00.

## Verdicts
- Reviewer, `gemini-4-hydrogen-high`: round 1 PASS at cdca75e; round 2 FAIL at dfa1428 (sign of `mu` for a reversed range),
  fixed; round 3 PASS at 59ca229. Later commits change only `.agents/`.
- Merge into `main`: 15a8fc7, made by Copilot CLI at the owner's request. Audit on `main`: see the log. Not pushed.

## Not verified
- No real SWAT project.

## Remaining work
- Rankings made with `sensitivity(method="morris")` up to 0.3.2 have to be repeated by the owner.
- Two timing tests in `tests/test_scenarios.py` can fail on a busy computer.
