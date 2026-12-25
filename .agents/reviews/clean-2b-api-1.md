# Review clean-2b-api — round 1

- Đối tượng: HEAD cdca75e649bfecf2a7781acb064b8b193eb493e4
- verdict: PASS
- Reviewer: agy-gemini (Gemini Hydrogen High)
- Inputs read: `task.md`, `log.md`, `plan-task-2b.md`, `audit.md`, `changes.patch`, `source/calib_manager.py`, `source/evaluate.py`, `source/file_cio.py`, `source/logger.py`, `source/param_spec.py`, `source/sample_run_single.py`, `source/sensitivity.py`, `source/statistics.py`, `source/test_evaluate.py`, `source/test_logger.py`, `source/test_samples.py`, `source/test_sensitivity.py`

## Findings

No blockers.

### Minor
- `spyswat/swat_calib/analysis/sensitivity.py:338-349`: When a parameter has a zero-width range `(c, c)`, `_find_changed_param` returns `None`, so it is omitted from `morris_indices`; if every parameter has a zero-width range, `morris_indices` is empty and `.sort_values('mu_star', ascending=False)` raises `KeyError: 'mu_star'`.
- `spyswat/swat_calib/analysis/sensitivity.py:363-368`: Odd `n_levels` (e.g. `3` or `5`) keeps `base + delta` inside `[0, 1]` and yields the right elementary effect for the step taken, though `n_levels // 2` and `delta = n_levels / (2 * (n_levels - 1))` do not visit the full symmetric grid; `n_levels < 2` raises `ZeroDivisionError`/`ValueError`.
- `spyswat/swat_calib/analysis/evaluate.py:125-127`: Extending `raw_max` by `pd.offsets.MonthEnd(0)` when `print_step == "MS"` allows a sub-month period after the 1st of the last simulated month (e.g. `("2000-12-02", "2000-12-31")` on monthly data ending `2000-12-01`) to pass `_validate_period` and return `n = 0` with `NaN` metrics instead of raising `ValueError` (matching `step="M"` on daily output and the documented `n = 0` -> `NaN` rule).
- `tests/test_sensitivity.py:120-169`: Missing test coverage for (a) the `observed=None` sequential path of `one_at_a_time` and `morris_method` with `((low, high), method, subbasins)` and explicit `baseline_params`, (b) `morris_method` repeatability with `seed`, and (c) asserting `seed=0` produces different samples from `seed=3` in `test_salib_methods_repeat_a_result_with_the_same_seed`.
- `tests/test_evaluate.py:386-392`: Missing a February month-end case (leap vs. non-leap year) for monthly simulation period bounds.
- `tests/test_logger.py:23-34`: Missing a test calling `Logger.init_queue_listener(log_dir=..., log_file=...)` without a prior `Logger.init()` call and with a non-default `log_file`.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: `log.md` states that the other handlers in `evaluate.py` and `sensitivity.py` are marked in a commit of their own, whereas `# boundary:` comments were added to existing `try:` blocks in `spyswat/swat_calib/analysis/evaluate.py:292,320,373` and `spyswat/swat_calib/analysis/sensitivity.py:74,169,296,479,617,707` in this commit.
- What this review did not cover: Running tests or commands (read-only review per `BRIEF.md`; test counts taken from `log.md`), `SWATProject.sensitivity` / `SWATProject.evaluate` wrappers outside `source/`, and execution against a real SWAT project.
- Memory proposal: none
