# Review clean-2b-api — round 2

- Đối tượng: HEAD dfa14283df90f7ff165949112869c669409445c6
- verdict: FAIL
- Reviewer: agy-gemini (Gemini Hydrogen High)
- Inputs read: `VERSION.txt`, `task.md`, `log.md`, `plan-task-2b.md`, `audit.md`, `previous-review.md`, `since-round-1.patch`, `changes.patch`, `source/calib_manager.py`, `source/evaluate.py`, `source/file_cio.py`, `source/logger.py`, `source/param_spec.py`, `source/sample_run_single.py`, `source/sensitivity.py`, `source/statistics.py`, `source/test_evaluate.py`, `source/test_logger.py`, `source/test_samples.py`, `source/test_sensitivity.py`

## Findings

### Blocker 1: Reversed range in `morris_method` flips the sign of `mu` without raising an error
- class: spec
- Location: `spyswat/swat_calib/analysis/sensitivity.py:333-336`
- Problem: On `param_ranges={"A.mgt": (1.0, 0.0), "B.gw": (0.0, 1.0)}` with score `10 * A + B`, `morris_method` does not reject `low > high`. In `_generate_morris_trajectories` (`spyswat/swat_calib/analysis/sensitivity.py:383-387`), increasing `current[i]` by `+delta` moves `A.mgt` from `1.0 - u` to `1.0 - u - delta` (`params_list[s]["A.mgt"] - params_list[s-1]["A.mgt"] = -delta`), so `metrics[s] - metrics[s-1] = -10 * delta`. Dividing by `(high - low) = -1.0` sets `delta_p = +delta`, yielding `ee = -10.0` and `mu = -10.0` instead of `+10.0` (the previous value and true derivative sign), with no error raised.
- Fix: Divide by `abs(high - low)` in `morris_method` (so `delta_p` keeps the sign of `params_list[s][changed] - params_list[s-1][changed]`), or reject `low >= high` with `ValueError` (matching `morris_salib` and `sobol_method`), and add a test for a reversed range.

### Minor
- `spyswat/swat_calib/analysis/sensitivity.py:338-349`: When a parameter has a zero-width range `(c, c)`, `_find_changed_param` returns `None`, so it is omitted from `morris_indices`; if every parameter has a zero-width range, `morris_indices` is empty and `.sort_values('mu_star', ascending=False)` raises `KeyError: 'mu_star'`.
- `spyswat/swat_calib/analysis/sensitivity.py:363-368`: Odd `n_levels` (e.g. `3` or `5`) keeps `base + delta` inside `[0, 1]` and yields the right elementary effect for the step taken, though `n_levels // 2` and `delta = n_levels / (2 * (n_levels - 1))` do not visit the full symmetric grid; `n_levels < 2` raises `ZeroDivisionError`/`ValueError`.
- `tests/test_sensitivity.py:150-160`: `test_method_and_subbasins_reach_the_run_without_observations` covers the `observed=None` sequential path of `one_at_a_time` and `morris_method` with `((low, high), method, subbasins)` and `baseline_params` (and would fail on the old code), though it does not assert value bounds (`-0.2 <= val <= 0.2`). Still missing: `morris_method` repeatability with `seed`, and asserting `seed=0` produces different samples from `seed=3` in `test_salib_methods_repeat_a_result_with_the_same_seed` (`tests/test_sensitivity.py:173-185`, which only compares `seed=3` against `seed=4`).
- `tests/test_logger.py:23-34`: Still no test calling `Logger.init_queue_listener(log_dir=..., log_file=...)` with a non-default `log_file` and no prior `Logger.init()` call, though inspection of `spyswat/logger.py:159` confirms `init_queue_listener` calls `cls.init(...)` itself so `_log_path` is always set.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none (`log.md` accounts for the `# boundary:` commit `4911be4` in the first entry and the round 1 test addition in the second entry; the round 1 note about `evaluate.py` matching `step="M"` on daily output and `MonthEnd` behaviour is also accurate)
- What this review did not cover: Running tests or commands (read-only review per `BRIEF.md`; test counts taken from `log.md`), `SWATProject.sensitivity` / `SWATProject.evaluate` wrappers outside `source/`, and execution against a real SWAT project.
- Memory proposal: none
