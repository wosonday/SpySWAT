# Log clean-2b-api

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

## 2026-12-25 · Claude Code (Opus 5.6), coordinator as author · step 1/1
- Done: plan task 2b, steps 1 to 7. The code starts from the trial of 2026-12-24. Added to it: SALib's analysis gets the
  seed too (it draws the confidence intervals; its Sobol analysis ignores the seed 0), and `parse_spec` takes numpy numbers.
- Files changed: `analysis/sensitivity.py`, `analysis/evaluate.py`, `calibration/param_spec.py`, `logger.py`, the sample,
  four test files (two new), both READMEs, `CHANGELOG.md`
- Checks before the fix: 22 new tests → 14 failed as expected; the 8 about numpy ranges passed and guard today's behaviour.
- Checks after: all product tests on Windows, Python 3.12, SALib installed → 706 passed / 5 skipped / 0 failed.
  Harness tests not run: no harness code changed.
- Known function, 400 trajectories, true `mu_star` 9.5 / 4 / 3.5 / 1 for CN2, GW_DELAY, ESCO, SOL_K: old code 0.16 / 0.008 /
  4.1 / 2.5; new code 9.66 / 4.00 / 3.36 / 1.00; SALib 9.47 / 4.00 / 3.52 / 1.00.
- Removed the handler in `_metric_value`: `AGENTS.md` allows none in scoring, and 43,424 calls with zeros, NaN, infinity and
  one-element series raised nothing. The other handlers of the two modules are marked in a commit of their own.
- skills_applied: tdd
- Not verified: no real SWAT project.
- Long-term finding: a seed for the samples is not enough for a repeatable result; compare the whole result in the test.
- Previous commit: b076a6f
