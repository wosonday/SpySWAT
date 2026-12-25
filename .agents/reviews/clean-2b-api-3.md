# Review clean-2b-api — round 3

- Đối tượng: HEAD 59ca229d6b334f69c5563407c14efbb81ed800fb
- verdict: PASS
- Reviewer: agy-gemini (Gemini Hydrogen High)
- Inputs read: `VERSION.txt`, `task.md`, `log.md`, `plan-task-2b.md`, `audit.md`, `previous-review.md`, `since-round-2.patch`, `changes.patch`, `review-template.md`, `source/calib_manager.py`, `source/evaluate.py`, `source/file_cio.py`, `source/logger.py`, `source/param_spec.py`, `source/sample_run_single.py`, `source/sensitivity.py`, `source/statistics.py`, `source/test_evaluate.py`, `source/test_logger.py`, `source/test_samples.py`, `source/test_sensitivity.py`

## Findings

No blockers.

The round 2 blocker (`spyswat/swat_calib/analysis/sensitivity.py:335`) is fixed by dividing by `abs(high - low)` in `morris_method` and covered by `test_morris_effect_keeps_its_sign_when_the_range_is_reversed` (`tests/test_sensitivity.py:120-124`); `test_method_and_subbasins_reach_the_run_without_observations` (`tests/test_sensitivity.py:155-166`) now also asserts `-0.2 <= ps["A.mgt"][0][0] <= 0.2`.

### Minor
- `spyswat/swat_calib/analysis/sensitivity.py:338-349`: When a parameter has a zero-width range `(c, c)`, `_find_changed_param` returns `None`, so it is omitted from `morris_indices`; if every parameter has a zero-width range, `morris_indices` is empty and `.sort_values('mu_star', ascending=False)` raises `KeyError: 'mu_star'`.
- `spyswat/swat_calib/analysis/sensitivity.py:363-368`: Odd `n_levels` (e.g. `3` or `5`) keeps `base + delta` inside `[0, 1]` and yields the right elementary effect for the step taken, though `n_levels // 2` and `delta = n_levels / (2 * (n_levels - 1))` do not visit the full symmetric grid; `n_levels < 2` raises `ZeroDivisionError`/`ValueError`.
- `spyswat/swat_calib/analysis/evaluate.py:125-127`: Extending `raw_max` by `pd.offsets.MonthEnd(0)` when `print_step == "MS"` allows a sub-month period after the 1st of the last simulated month (e.g. `("2000-12-02", "2000-12-31")` on monthly data ending `2000-12-01`) to pass `_validate_period` and return `n = 0` with `NaN` metrics instead of raising `ValueError`.
- `tests/test_sensitivity.py:176-189`: `test_salib_methods_repeat_a_result_with_the_same_seed` verifies repeatability for `seed` `0` and `3` (including confidence intervals), though it does not assert `seed=0` differs from `seed=3` (only `seed=3` vs `seed=4`), and built-in `morris_method` repeatability with `seed` is not directly tested.
- `tests/test_evaluate.py:386-392`: Missing a February month-end case (leap vs. non-leap year) for monthly simulation period bounds.
- `tests/test_logger.py:23-34`: Missing a test calling `Logger.init_queue_listener(log_dir=..., log_file=...)` with a non-default `log_file` and no prior `Logger.init()` call (inspection of `spyswat/logger.py:159` confirms `init_queue_listener` calls `cls.init(...)` itself so `_log_path` is always set).

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: Running tests or commands (read-only review per `BRIEF.md`; test counts taken from `log.md`), `SWATProject.sensitivity` / `SWATProject.evaluate` wrappers outside `source/`, and execution against a real SWAT project.
- Memory proposal: none
