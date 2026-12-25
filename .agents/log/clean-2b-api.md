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

## 2026-12-25 · Claude Code (Opus 5.6) · review round 1
- `agy` `gemini-4-hydrogen-high` at cdca75e: PASS, no Blocker, six Minor.
- Done: a test of `one_at_a_time` and `morris_method` without observations, with method, subbasins and `baseline_params`. It
  fails on the old code and passes now. `tests/test_sensitivity.py` → 33 passed. With the unchanged files: 708 passed / 5 skipped.
- No change: a range of zero width gives no effect, as before; odd `n_levels` stay inside the range; a period inside the
  last month but after its first day gives `n` = 0 and NaN, as `step="M"` on daily output does; `MonthEnd` of pandas needs no
  test of February; `init_queue_listener` calls `init` itself when nothing did.
- The review calls the boundary marks unlogged: they are in commit 4911be4, as the entry above says. It saw one joint diff.
- Harness tests on this branch → 188 passed.
- Long-term finding: none

## 2026-12-25 · Claude Code (Opus 5.6) · review round 2, rework 1
- `agy` `gemini-4-hydrogen-high` at dfa1428: FAIL, one Blocker that round 1 had missed. With a reversed range, such as
  `(1.0, 0.0)`, `mu` changed its sign without a message; `mu_star` and the ranking were right. The old code had the right sign.
- Fixed: the step is divided by the width of the range, `abs(high - low)`. New test
  `test_morris_effect_keeps_its_sign_when_the_range_is_reversed`: failed before (-1.0), passes now.
- Minor, done: the test without observations also checks the bounds. The other Minor findings repeat round 1.
- Checks: `tests/test_sensitivity.py` → 34 passed; the known function gives the same numbers as before.
- Long-term finding: a new divisor needs a test of its sign, not only of its size.

## 2026-12-25 · Claude Code (Opus 5.6) · review round 3
- `agy` `gemini-4-hydrogen-high` at 59ca229: PASS, no Blocker. The Minor findings repeat rounds 1 and 2, whose answers stay.
- All product tests at 59ca229 on Windows, Python 3.12, SALib installed → 709 passed / 5 skipped / 0 failed.
- Long-term finding: none

## 2026-12-25 · Claude Code (Opus 5.6) · merge and audit on main
- Copilot CLI merged the branch at the owner's request: 15a8fc7. The tree of `main` equals the reviewed branch (d29063f).
- Full suite on `main`, Windows, Python 3.12, SALib installed, processor at 100 % because of other programs → 895 passed /
  5 skipped / 2 failed, both in `tests/test_scenarios.py`; this branch changes neither that file nor the scheduler. Before the
  merge, with less load, the same code gave 709 + 188 passed, 0 failed.
- `test_all_jobs_overlap_across_two_bases` needs four jobs of 0.6 s to overlap; their processes started up to 5 s apart.
  Rerun of the file → passed.
- `test_exception_mid_batch_saves_finished_rows_and_resume_skips` failed again in the rerun (37 passed / 1 failed): the first
  job ended after 17.3 s, the save interval is 10 s. With the interval raised to 3600 s it passes on `main`.
- Open for a later task: make both tests independent of the speed of the computer.
- Long-term finding: tests that compare clock times fail on a busy computer; let jobs wait for each other instead.
