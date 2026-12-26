# SpySWAT 🌊

**Python library for SWAT model calibration, validation, and sensitivity analysis**

[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://python.org)
[![Tests](https://img.shields.io/badge/tests-833%20passed-brightgreen)]()
[![Version](https://img.shields.io/badge/version-0.3.2-orange)]()
[![License](https://img.shields.io/badge/license-MIT-green)]()

> Vietnamese version: [README_VI.md](README_VI.md) · Architecture: [ARCHITECTURE.md](ARCHITECTURE.md) · Changelog: [CHANGELOG.md](CHANGELOG.md) · Contributing with AI agents: [AGENTS.md](AGENTS.md)

---

## Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Project Setup](#project-setup)
- [Parameter Key Format](#parameter-key-format)
- [Quick Start](#quick-start)
- [Calibration](#calibration)
- [Multi-site Calibration](#multi-site-calibration)
- [Fig Viewer](#fig-viewer--interactive-watershed-diagram)
- [Evaluation by Period](#evaluation-by-period)
- [Session Folder & Run Log](#session-folder--run-log)
- [Scenario Batch](#scenario-batch)
- [Sensitivity Analysis](#sensitivity-analysis)
- [Reading and Writing TxtInOut](#reading-and-writing-txtinout)
- [Reading SWAT Output](#reading-swat-output)
- [Performance Statistics](#performance-statistics)
- [Parallel Execution](#parallel-execution)
- [API Reference](#api-reference)
- [References](#references)

---

## Overview

SpySWAT provides:

- Direct read/write of SWAT TxtInOut files (fixed-width format)
- Automated calibration: **GLUE** (parallel Monte Carlo), **DDS**, **Parallel DE**, **PSO**
- Uncertainty quantification: 95PPU band, p-factor, r-factor
- Sensitivity analysis from GLUE results — **zero extra SWAT runs**
- Performance evaluation following Moriasi et al. (2007)
- Parallel execution via `ProcessPoolExecutor` with isolated worker copies; every worker run starts from the baseline TxtInOut
- **Scenario batches**: land-use / climate scenarios × parameter sets in parallel, with resume
- **Run log**: metrics and target series of every run appended to CSV as the calibration goes
- Fail-loud I/O: malformed files, step mismatches and failed SWAT runs raise or score NaN; nothing is silently filled with `0.0`

---

## Installation

```bash
pip install spyswat
# or from source
git clone https://github.com/wosonday/SpySWAT.git
pip install -e .
```

Requirements: Python ≥ 3.12, numpy, pandas, scipy

---

## Project Setup

```python
from spyswat import SWATProject

project = SWATProject(
    txinout_dir = "D:/SWAT/TxtInOut",
    working_dir = "D:/SWAT/workspace",
    swat_exe    = "D:/SWAT/swat_rev688.exe",
    param_file  = "D:/SWAT/params.txt",
    n_parallel  = 8
)
```

| Parameter | Required | Description |
|-----------|----------|-------------|
| `txinout_dir` | ✓ | Path to TxtInOut directory |
| `working_dir` | ✓ | Directory for worker copies (auto-created) |
| `swat_exe` | ✓ | Path to SWAT executable |
| `param_file` | — | Parameter definition file `.txt` (needed only for parameter editing: `project.HRU`, `read_params_values`) |
| `n_parallel` | — | Number of parallel workers (default: 1) |

> **Windows:** parallel runs spawn new processes that re-import your script. Put the script's code under `if __name__ == "__main__":` (see `docs/sample_run_*.py`); SpySWAT raises a clear error otherwise.

Check that the parameter file matches your TxtInOut before calibrating:

```python
problems = project.HRU.validate_inputs()   # empty DataFrame = every location is valid
```

---

## Parameter Key Format

> **⚠️ Since v0.2.1, all parameter keys must use `name.ext` format.**

The `name.ext` format explicitly identifies both the parameter name and the SWAT file type to update, preventing silent errors when the same parameter exists in multiple file types.

```python
# ❌ Wrong — bare names are not accepted
{"CN2": [(75.0, "v")]}

# ✅ Correct — always include the file extension
{"CN2.mgt": [(75.0, "v")]}
```

Quick reference:

| Parameter | Key | SWAT file |
|-----------|-----|-----------|
| CN2 | `CN2.mgt` | `.mgt` (management) |
| ALPHA_BF | `ALPHA_BF.gw` | `.gw` (groundwater) |
| GW_DELAY | `GW_DELAY.gw` | `.gw` (groundwater) |
| ESCO | `ESCO.hru` | `.hru` (HRU) |
| SOL_AWC | `SOL_AWC.sol` | `.sol` (soil) |
| SURLAG | `SURLAG.bsn` | `.bsn` (basin) |

---

## Quick Start

From **0.3.0**, the everyday workflow runs through the `SWATProject` facade (`calibration`, `evaluate`, `sensitivity`, `scenarios`, `apply`) with one shared vocabulary:

```python
import pandas as pd
from spyswat import SWATProject
from spyswat.swat_calib.scenarios import Scenario

if __name__ == "__main__":
    project = SWATProject(
        txinout_dir = "D:/SWAT/TxtInOut",
        working_dir = "D:/SWAT/workspace",
        swat_exe    = "D:/SWAT/swat_rev688.exe",
        param_file  = "D:/SWAT/params.txt",
        n_parallel  = 8,
    )

    obs = pd.read_csv("D:/SWAT/observed.csv", index_col="date", parse_dates=True)["flow"]

    param_ranges = {
        "CN2.mgt":     ((-0.2, 0.2), "r"),
        "ALPHA_BF.gw": (0.0,  1.0),
        "GW_DELAY.gw": (30.0, 450.0),
        "ESCO.hru":    (0.01, 1.0),
        "SOL_AWC.sol": ((-0.25, 0.25), "r"),
    }

    # 1. Calibrate on calib_period and score valid_period in the same run
    res = project.calibration(
        param_ranges,
        observed     = {("FLOW_OUTcms", 1): obs},
        calib_period = ("2005-01-01", "2010-12-31"),
        valid_period = ("2011-01-01", "2015-12-31"),
        algorithm    = "glue",
        n_samples    = 500,
        seed         = 42,
    )

    print(res.metrics)       # best run metrics for calib & valid
    print(res.sensitivity)   # OLS regression sensitivity (0 extra SWAT runs)

    # 2. Check any simulated series by hand with the same evaluate()
    sim_best = res.series("FLOW_OUTcms", 1)[f"run_{res.best_run_id}"]
    ev = project.evaluate(
        {("FLOW_OUTcms", 1): sim_best},
        {("FLOW_OUTcms", 1): obs},
        periods={"calib": ("2005-01-01", "2010-12-31"),
                 "valid": ("2011-01-01", "2015-12-31")},
    )
    print(ev.table)

    # 3. Feed the top 10 parameter sets straight into scenarios
    scen_res = project.scenarios(
        [Scenario("LUC2020", txinout_dir="D:/SWAT/LUC2020/TxtInOut")],
        res.top(10),
        outputs={"FLOW_OUTcms": [1]},
        observed={("FLOW_OUTcms", 1): obs},
    )
    print(scen_res.summary)
```

---

## Calibration

The recommended entry point is `project.calibration(...)`:

```python
res = project.calibration(
    param_ranges,
    observed,
    calib_period = ("2005-01-01", "2010-12-31"),
    valid_period = ("2011-01-01", "2015-12-31"),
    algorithm    = "glue",                       # "glue" | "pso" | "de" | "dds"
    metric       = "nse",
    metrics      = ("nse", "kge", "pbias", "r2"),
    weights      = None,
    outputs      = None,
    step         = None,                         # None | "M"
    agg          = None,                         # {variable: "mean" | "sum"}
    n_parallel   = None,                         # defaults to project's n_parallel
    seed         = 42,
    results_dir  = None,                         # defaults to <working_dir>/calibration_results
    session      = None,                         # auto-named <YYYYMMDD_HHMMSS>_<algorithm>_<metric>
    resume       = True,
    sensitivity  = True,
    # ...plus algorithm options such as n_samples=500, threshold=0.5
)
```

Every evaluation runs the whole `file.cio` simulation period once; `calib_period` drives the objective (`score`), while both `calib_period` and `valid_period` metrics are computed and stored for every run. Your `TxtInOut` is never modified during calibration.

> **Resume by replay (`resume=True`):** to continue an interrupted or completed
> calibration, call `project.calibration(...)` again with the same `session=` name
> and `resume=True` (the default). Already-committed runs are replayed from the
> session store — SWAT is never re-run for them — and only the remaining evaluations
> execute. The configuration must match the stored session: the same `param_ranges`
> (keys, order and bounds), `observed`, `metric`/`metrics`, algorithm options and
> `seed` (pass `seed=None` to reuse the stored seed); otherwise a `ValueError` is
> raised and the session is left untouched. The input files in `TxtInOut` must be
> unchanged too: after any edit, also after writing the best parameters into the
> model, use a new session name. A missing session raises
> `FileNotFoundError`; `resume=False` on an existing session raises
> `FileExistsError`.

`project.calibration(...)` returns a `CalibrationResult`:

| Attribute / Method | Description |
|---|---|
| `res.best_params`, `res.best_score`, `res.best_run_id` | Best parameters (`{name: [(val, method, [subs])]}`), best `score`, and run ID |
| `res.runs` | DataFrame of all runs (`run_id`, `time`, `status`, `error`, `is_initial`, parameters, `score`) |
| `res.metrics` | `EvaluationResult.table` of the best run across `calib` and `valid` |
| `res.sensitivity`, `res.sensitivity_status` | OLS regression sensitivity table (and status string, e.g. `"ok"` or `"insufficient runs"`) |
| `res.session_dir` | Path to the session folder |
| `res.top(n)` | Top `n` non-failed runs as `ParamSet` objects named `run_<id>` |
| `res.select(**conditions)` | Filter runs into `ParamSet` objects, e.g. `select(nse__gt=0.5, site=("FLOW_OUTcms", 1), period="calib", how="all")` (`gt`/`gte`/`lt`/`lte`) |
| `res.best_param_set()` | Best run as a `ParamSet` |
| `res.series(variable, reach)` | Lazily load stored simulated series (`date` × `run_<id>`) |
| `res.site_metrics(variable, reach)` | Lazily load per-site metric rows (`run_id`, `<metric>_<period>`) |
| `CalibrationResult.load(session_dir)` | Reopen a saved session folder (metadata eager, series lazy) |

Dict-style access (`res["best_params"]`, `res["best_score"]`, `res["history"]`) is kept for backward compatibility.

### Low-level algorithm classes (`SWATCalibration`)

You can also call the underlying algorithm classes directly via `SWATCalibration(project)` (`calib.glue`, `calib.de`, `calib.dds`, `calib.pso`). Deprecated kwargs (`observed_series`, `reach_id`, `output_variable`) still work with `DeprecationWarning` until **0.4.0**; new code should use `observed` and `outputs`.

### GLUE — Parallel Monte Carlo

```python
from spyswat.swat_calib.analysis import SWATCalibration

calib = SWATCalibration(project)
calib.manager.setup_parallel(overwrite=True)

result = calib.glue.run(
    param_ranges = param_ranges,
    observed     = obs,
    n_samples    = 1000,
    threshold    = 0.5,
    metric       = "nse",
    outputs      = {"FLOW_OUTcms": [1]},
    seed         = 42,
)

print(result["all_results"])         # DataFrame: all 1000 runs
print(result["behavioral_results"])  # DataFrame: NSE ≥ threshold
print(f"Behavioral: {result['behavioral_ratio']:.1%}")
```

#### 95PPU Uncertainty Band

```python
unc = calib.glue.uncertainty_band(
    behavioral_df = result["behavioral_results"],
    observed      = obs,
    metric        = "nse",
)
print(f"p-factor: {unc['p_factor']:.3f}")   # ≥ 0.70 → acceptable
print(f"r-factor: {unc['r_factor']:.3f}")   # ≤ 1.50 → acceptable
unc["uncertainty_band"].plot()               # columns: lower, upper, obs
```

Criteria (Abbaspour et al., 2007):

| Metric | Target |
|--------|--------|
| p-factor | ≥ 0.70 |
| r-factor | ≤ 1.50 |

### DDS — Dynamically Dimensioned Search

DDS self-adjusts the perturbation probability: `P = 1 - ln(i)/ln(N)`. Efficient for budgets ≤ 500 SWAT runs.

```python
result = calib.dds.run(
    param_ranges = param_ranges,
    observed     = obs,
    n_iterations = 300,
    r            = 0.2,
    seed         = 42,
    metric       = "nse",
    outputs      = {"FLOW_OUTcms": [1]},
)
print(f"Best NSE: {result['best_score']:.4f}")
print(result["best_params"])
print(result["history"])    # DataFrame: iteration, score
```

Standalone DDS (no SWAT dependency):

```python
from spyswat.swat_calib.analysis.algorithms import DDS

dds = DDS(
    param_ranges = param_ranges,
    objective    = my_objective_fn,   # callable: dict → float
    n_iterations = 300,
    seed         = 42,
    maximize     = True
)
result = dds.run()
```

### Parallel Differential Evolution

Evaluates the entire population per generation in parallel via `run_batch`. Best when many workers are available.

```python
result = calib.de.run(
    param_ranges    = param_ranges,
    observed        = obs,
    pop_size        = 20,
    max_generations = 40,
    F               = 0.8,
    CR              = 0.9,
    strategy        = "rand/1/bin",   # or "best/1/bin"
    seed            = 42,
    tol             = 1e-6,
    patience        = 5,
)
print(f"Best NSE: {result['best_score']:.4f}")
print(result["history"])    # generation, best_score, mean_score, std_score
```

### PSO — Particle Swarm Optimization

Evaluates the entire swarm in parallel via `run_batch` each iteration. Inertia weight decays linearly from `w_max` to `w_min` (Shi & Eberhart, 1998), balancing exploration and exploitation automatically.

```python
result = calib.pso.run(
    param_ranges   = param_ranges,
    observed       = obs,
    n_particles    = 20,
    max_iterations = 50,
    w_max          = 0.9,
    w_min          = 0.4,
    c1             = 2.0,
    c2             = 2.0,
    seed           = 42,
    tol            = 1e-6,
    patience       = 10,
)
print(f"Best NSE: {result['best_score']:.4f}")
print(result["best_params"])
print(result["history"])         # iteration, best_score, mean_score, std_score
print(result["all_evaluations"]) # every particle position across all iterations
```

Standalone PSO (no SWAT dependency):

```python
from spyswat.swat_calib.analysis.algorithms import PSO

pso = PSO(
    param_ranges   = param_ranges,
    objective      = my_objective_fn,   # callable: dict → float
    n_particles    = 20,
    max_iterations = 100,
    seed           = 42,
    maximize       = True
)
result = pso.run()
```

### Scipy DE / Nelder-Mead (sequential)

```python
result = calib.optimize(
    param_ranges = param_ranges,
    observed     = obs,
    method       = "differential_evolution",  # or "minimize" (L-BFGS-B), "Nelder-Mead", "Powell", ...
    metric       = "nse",
    max_iter     = 100,
    on_failure   = "raise",                  # or "penalize": a failed run scores the worst value
)
print(result["best_parameters"])
print(f"Best NSE: {result['best_objective_value']:.4f}")
```

Sequential optimisers (`calib.optimize`, `calib.dds.run`) stop on the first failed SWAT run by default (`on_failure="raise"`). Population algorithms (GLUE, DE, PSO) score a failed run as NaN, which always ranks worst; a batch where every run failed raises `RuntimeError`. A local `method` (anything but DE) starts from the middle of the bounds and cannot leave a region where every run fails: use DE when parts of the parameter space crash SWAT.

### Unified param_ranges format

From v0.2.2, bounds, method, and subbasin list can be expressed in a single dict — no need for separate `param_methods` / `param_subbasins` arguments. All formats are backward-compatible and mixable.

```python
param_ranges = {
    # Old format — bounds only (default method = "v")
    "ESCO.hru":    (0.01, 1.0),

    # bounds + method
    "CN2.mgt":     ((35, 98),   "r"),

    # bounds + method + subbasin list (per-watershed optimisation)
    "ALPHA_BF.gw": ((0.0, 1.0), "r", [71, 45, 70]),
    "GW_DELAY.gw": ((0, 450),   "v", [12, 33]),
}

# Same call — no extra kwargs needed
result = calib.glue.run(param_ranges, obs, n_samples=1000, seed=42)
result = calib.de.run(param_ranges, obs, pop_size=20, max_generations=40)
result = calib.dds.run(param_ranges, obs, n_iterations=300)
result = calib.pso.run(param_ranges, obs, n_particles=20, max_iterations=50)
result = calib.analyze(param_ranges, obs)
```

Method codes:

| Code | Formula | When to use |
|------|---------|-------------|
| `v` (default) | `new = val` | Direct assignment |
| `r` | `new = old × (1 + val)` | Relative change |
| `a` | `new = old + val` | Additive change |

You can still pass `param_methods` / `param_subbasins` as keyword arguments — they **override** values in the spec:

```python
# Override method for CN2 (spec says "r" but we want "v")
result = calib.glue.run(
    param_ranges    = param_ranges,
    observed        = obs,
    param_methods   = {"CN2.mgt": "v"},   # overrides spec
    param_subbasins = {"ESCO.hru": [5, 6, 7]},  # adds subbasin for ESCO
)
```

### Per-watershed independent optimisation

Assign different subbasin lists per parameter to calibrate each watershed independently:

```python
param_ranges = {
    "CN2.mgt":     ((35, 98),   "r", [71, 45, 70]),   # upper basin
    "ALPHA_BF.gw": ((0.0, 1.0), "r", [71, 45, 70]),
    "GW_DELAY.gw": ((0, 450),   "v", [12, 33, 8]),    # lower basin
    "ESCO.hru":    (0.01, 1.0),                        # all basins
}
result = calib.dds.run(param_ranges, obs, n_iterations=500)
print(result["best_params"])
# {"CN2.mgt": [(val, "r", [71,45,70])], "GW_DELAY.gw": [(val, "v", [12,33,8])], ...}
```

---

## Multi-site Calibration

Pass `observed` as a dictionary keyed `(variable, reach)` to calibrate multiple gauges and/or variables at once:

```python
observed = {
    ("FLOW_OUTcms", 1):  obs_flow_r1,
    ("FLOW_OUTcms", 5):  obs_flow_r5,
    ("SED_OUTtons", 5):  obs_sed_r5,
}
weights = {
    ("FLOW_OUTcms", 1):  0.4,
    ("FLOW_OUTcms", 5):  0.4,
    ("SED_OUTtons", 5):  0.2,
}

res = project.calibration(
    param_ranges,
    observed     = observed,
    calib_period = ("2005-01-01", "2010-12-31"),
    valid_period = ("2011-01-01", "2015-12-31"),
    metric       = "nse",
    weights      = weights,
    # outputs may also include ungauged sites whose series you want stored:
    outputs      = {"FLOW_OUTcms": [1, 5, 12], "SED_OUTtons": [5]},
)
```

Scoring rules:
- A bare `pd.Series` for `observed` means one site and requires `outputs` to name exactly one `(variable, reach)` (default `{"FLOW_OUTcms": [1]}`).
- If `outputs` is omitted when `observed` is a dict, it is derived from the keys of `observed`. Any extra sites in `outputs` without observations are stored in the session folder without metrics.
- `weights` defaults to equal weights across all observed sites. Explicit weights must be positive numbers for known observed sites and are normalised to sum to 1 (omitted sites get weight 0 and drop out of `score`).
- Per-site metrics are computed on `calib_period` (and `valid_period` if given) using `evaluate()`. `score` is the weighted mean of the calibration-period objective (`metric`) across sites with `weight > 0`, using **`|pbias|`** when `metric="pbias"` (while per-site metric files keep signed `pbias`).
- Registry direction is preserved (`score` has the direction of `metric`). A NaN at any weighted site makes `score` NaN (failed runs rank worst). Aggregating `rmse` or `mae` across different variables without explicit `weights` emits a warning.
- Before any SWAT run, every observed site must overlap `calib_period` and have non-zero variance (fails fast with `ValueError`).

---

## Fig Viewer — Interactive Watershed Diagram

Visualise the SWAT routing network (`fig.fig`) as an interactive SVG graph directly in your browser.

```python
# Via SWATProject (simplest)
project.fig_viewer(
    red_reaches  = [32, 33, 37, 38],   # highlight these reach IDs in red
    output_path  = None,               # default: TxtInOut/fig_viewer.html
    open_browser = False,              # set True to auto-open
)
```

Standalone:

```python
from spyswat.swat_calib.visualization import FigViewer

viewer = FigViewer("path/to/TxtInOut")

# Parse only (returns dict)
data = viewer.parse(red_reaches=[32, 33])

# Build HTML file
path = viewer.build(
    red_reaches  = [32, 33, 37, 38],
    output_path  = "my_fig.html",
    open_browser = False,
)
```

**Interactive features:**

| Feature | Description |
|---------|-------------|
| Click node | Select and highlight connected reaches |
| Hover | Show command details (ID, type, parameters) |
| Red nodes/edges | Reaches in `red_reaches` and all related commands |
| Blue halo | Connected node highlight |
| Dashed edges | Transfer commands |
| Blue thick edges | Active (hot) edges |
| Issues panel | Validation warnings (duplicate IDs, forward references, transfer semantics) |

The viewer validates `fig.fig` on parse and reports issues per command in the sidebar.

## Evaluation by Period

Validation is simply evaluating a simulated series on a chosen period. `project.evaluate(...)` is **pure** (no SWAT run, no parameters, no files modified):

```python
ev = project.evaluate(
    sim,                                           # pd.Series or {(variable, reach): pd.Series}
    observed,                                      # same shape as sim
    periods = {
        "calib": ("2005-01-01", "2010-12-31"),
        "valid": ("2011-01-01", "2015-12-31"),
    },
    metrics = ("nse", "kge", "pbias", "r2"),
    step    = None,                                # None or "M"
    agg     = None,                                # {variable: "mean" | "sum"} for step="M"
)
print(ev.table)          # MultiIndex (variable, reach, period); columns = metrics + n
ev.to_csv("D:/SWAT/evaluation.csv")
```

- `project.evaluate` automatically fills in the project's print step (`FileCIO.get_iprint()`) and warm-up end (`Timestamp(IYR + NYSKIP, 1, 1)`). Periods starting before the warm-up end or outside the simulation bounds raise `ValueError`.
- `step="M"` aggregates the **simulation** to month-start timestamps (`"MS"`), using `agg` (default `"mean"`, or `"sum"` for variables starting with `SED_` or ending with `tons` or `kg`); observations are never resampled.
- A module-level `evaluate(sim, observed, periods=None, *, metrics=..., freq=None, step=None, agg=None, warmup_end=None)` is also available in `spyswat.swat_calib.analysis.evaluate`.

To write calibrated parameters into `TxtInOut` explicitly (e.g. for a manual SWAT run):

```python
project.apply(res)          # the only facade call that writes parameters into TxtInOut
project.run()
```

> **Deprecated (`ValidationRunner`):** `ValidationRunner` and `PeriodConfig` still work with `DeprecationWarning` until **0.4.0**; prefer `project.calibration(..., calib_period=..., valid_period=...)` and `project.evaluate(...)`.

### Observation time step

Observations must have the same time step as the model's print step (`IPRINT` in `file.cio`, or `"MS"` when `step="M"`): daily observations for daily output, monthly for monthly. SpySWAT never resamples observations; a mismatch raises `ValueError` before any run. Monthly observations are dated on the **1st** of the month:

```python
obs_monthly = obs_daily.resample("MS").mean()                 # flow: monthly mean
# or, if already monthly but dated at month end:
obs.index = obs.index.to_period("M").to_timestamp()

from spyswat.swat_calib.calibration.calib_manager import check_observation_step
check_observation_step(obs.index, project.FileCIO.get_iprint())   # raises on mismatch
```

---

## Session Folder & Run Log

`project.calibration(...)` stores every run in a dedicated session folder under `results_dir` (default `<working_dir>/calibration_results/<YYYYMMDD_HHMMSS>_<algorithm>_<metric>`):

```
<results_dir>/<session>/
├── session.json                 signature (algorithm, metric(s), seed, param_ranges, periods, step, observed_hash, ...)
├── runs.csv                     one row per run: run_id, time, status, error, is_initial, <params...>, score
├── best.csv                     best parameters (parameter, value)
├── sensitivity.csv              OLS regression sensitivity (when computed)
└── reach_<id>/
    ├── <variable>.csv           date, run_<n>, ... (splits at 16 000 columns → <variable>_part2.csv)
    └── <variable>_metrics.csv   run_id, <metric>_calib, <metric>_valid, ...
```

Reopen any saved session later with `CalibrationResult.load(session_dir)` (metadata is read eagerly; simulated series and per-site metrics are loaded lazily via `res.series(variable, reach)` and `res.site_metrics(variable, reach)`).

Low-level primitives (`CalibrationManager.run_iteration`, `run_batch`, `record_run`) continue to append flat `<session>_metrics.csv` and `<session>_outputs.csv` files via `RunLog` unless a `SessionStore` is passed:

```python
manager = calib.manager
manager.log_outputs = "observed"          # "all" (default) | "observed" (dates with obs) | "none"
manager.results_dir = "D:/SWAT/results"   # None disables the log
print(manager.session_files)              # {'metrics': Path, 'outputs': Path}

# custom algorithms that run SWAT themselves:
manager.record_run({"CN2.mgt": 75.0}, {"nse": 0.71}, sim=sim_series)
```

Logging never interrupts a calibration: if a file is locked (e.g. open in Excel), rows are kept in memory, a warning is logged once, and they are written at the next flush or `manager.flush_log()`.

---

## Scenario Batch

Run several **scenarios** (land-use maps, climate inputs, simulation periods) with several **parameter sets** in parallel, and export the series and metrics.

```python
from spyswat.swat_calib.scenarios import Scenario, ParamSet, ScenarioBatch

if __name__ == "__main__":
    scenarios = [
        Scenario("LUC2000", txinout_dir="D:/SWAT/LUC2000/TxtInOut"),   # complete TxtInOut
        Scenario("LUC2020", txinout_dir="D:/SWAT/LUC2020/TxtInOut"),
        Scenario("GCM_ssp245", weather_dir="D:/GCM/ssp245",            # files copied over the base
                 cio={"IYR": 2030, "NBYR": 20, "NYSKIP": 0},
                 evaluate=False),                                     # future: no metrics
    ]
    param_sets = [
        ParamSet.from_dict("best", {"CN2.mgt": (-0.1, "r"), "ALPHA_BF.gw": 0.5}),
        ParamSet.from_dataframe(table, "par1", param="PARAM", method="method",
                                value="MIN", sub="SUBBASIN"),
    ]

    res = project.scenarios(
        scenarios,
        param_sets,                       # also accepts res.top(10), res.select(...), or a CalibrationResult
        outputs     = {
            "rch": {"FLOW_OUTcms": [51, 55], "SED_OUTtons": [51]},
            "sub": {"WYLD": "all"},           # every subbasin
            "hru": {"ET": [1, 2, 3]},         # these HRUs
        },
        observed    = {("FLOW_OUTcms", 51): obs},
        results_dir = "D:/SWAT/results",
        metrics     = ("nse", "kge", "pbias"),
        # pairs=[("LUC2000", "best")],   # default: every scenario × every parameter set
        resume      = True,              # skip jobs already 'ok' in summary.csv
    )
    print(res.summary)      # job_id, scenario, param_set, status, error, duration_s, ...
    print(res.metrics)      # job_id, scenario, param_set, variable, reach, metric, value
    res.to_csv("FLOW_OUTcms", "D:/SWAT/results/flow_all.csv")
    res.series("WYLD").resample("YS").sum()   # date x (scenario, param_set, sub)
```

| Option | Meaning |
|--------|---------|
| `Scenario(txinout_dir=...)` | A separate, complete TxtInOut folder |
| `Scenario(weather_dir=...)` | Files copied by name over the base TxtInOut (must already be in SWAT format) |
| `Scenario(cio={...})` | `file.cio` override: `NBYR`, `IYR`, `IDAF`, `IDAL`, `IPRINT`, `NYSKIP` |
| `Scenario(evaluate=False)` | Future / GCM run: series written, no metrics, no observation-step check |
| `outputs={file: {variable: numbers}}` | `file` is `"rch"`, `"sub"`, `"hru"` or `"sed"` (daily print only); numbers of reaches, subbasins or HRUs, or `"all"`. `{"FLOW_OUTcms": [1]}` is short for `"rch"`. Metrics use `"rch"` only. Daily tables of all HRUs are large, and every parallel stream needs two to three times the size of the file in memory while it reads |
| `series(variable, file=None)` | Table by date. `file` is needed only when several extracted files hold the name, such as `ET` in `"sub"` and `"hru"` |
| `resume=True` | Skip finished jobs; raises if outputs, metrics, observations, a definition, or a scenario's TxtInOut input files changed |

All jobs run on a single process pool across at most `n_parallel` worker folders (`_scenario_batch/TxInOut1..N`): as soon as a slot finishes, it takes the next pending job (preferring the same base TxtInOut before re-copying another base). Results are saved to `metrics.csv` and `summary.csv` as jobs finish and on any exit (including `KeyboardInterrupt`). A failed job, unreadable `weather_dir`, bad base TxtInOut, or broken worker pool marks only the affected jobs `status="failed"` and `run()` still returns, so `resume=True` can re-run them. Names may use letters, digits, `.`, `_`, `-` but not `__`. Full example: `docs/sample_run_scenarios.py`.

---

## Sensitivity Analysis

### Regression sensitivity from calibration runs (0 extra SWAT runs)

`project.calibration(..., sensitivity=True)` (default) computes OLS regression of `score` on parameters scaled to `[0, 1]` and stores it in `res.sensitivity` (`parameter`, `coef`, `t_stat`, `p_value`, `rank` by `|t|`, plus `r2`, `n_used`, `n_dropped` in `.attrs`). For GLUE all runs are used; for PSO/DE/DDS only the initial random population (`is_initial=True`) is used.

Recompute it from any saved session without running SWAT:

```python
sens_df = project.sensitivity(from_session=res.session_dir)
```

Or run `method="regression"` directly, or call `regression_sensitivity(runs, param_ranges)` in `spyswat.swat_calib.analysis.regression_sensitivity`.

### From GLUE results (Spearman / PRCC)

```python
sensitivity = project.Statistic.sensitivity_from_results(
    results_df  = result["all_results"],
    metric      = "nse",
    param_names = list(param_ranges.keys()),
    method      = "spearman",   # or "prcc"
)
print(sensitivity)
# parameter      sensitivity_index  rank
# ALPHA_BF.gw        0.83            1
# CN2.mgt            0.61            2
# GW_DELAY.gw        0.45            3
```

| Method | Description | Advantage |
|--------|-------------|-----------|
| `spearman` | Spearman rank correlation | Fast, no linearity assumption |
| `prcc` | Partial Rank Correlation Coefficient | Removes cross-parameter effects |

### OAT — One-At-a-Time (parallel)

```python
oat_df, indices = project.sensitivity(
    param_ranges,
    observed = obs,
    method   = "oat",
    n_steps  = 10,
    metric   = "nse",
)
print(indices)
# parameter  metric_range  metric_std  range_over_std  sensitivity_index   (sorted, highest first)
```

`sensitivity_index` = the parameter's metric range divided by the largest range over all parameters (the most influential parameter gets 1.0). Failed runs are excluded; a parameter with fewer than 2 successful runs gets NaN. Without `observed`, OAT and Morris restore your inputs after each run.

### Morris Method (parallel)

```python
morris = project.sensitivity(
    param_ranges,
    observed       = obs,
    method         = "morris",
    n_trajectories = 10,
    metric         = "nse",
)
print(morris["morris_indices"])
```

`mu`, `mu_star` and `sigma` describe the change of the score over the whole range of a parameter, so parameters with different units can be compared. Up to version 0.3.2 they depended on the units: repeat a ranking made with `method="morris"`.

All sensitivity methods take the same `param_ranges` as `calibration`, with method and subbasins: `"CN2.mgt": ((-0.2, 0.2), "r", [1, 2])`. `seed` repeats the samples of `morris`, `morris_salib` and `sobol`, and the confidence intervals of the last two.

A trajectory that contains a failed run is dropped from the Morris indices. `sens = SWATSensitivity(project); sens.sobol_method(...)` (or `project.sensitivity(..., method="sobol")`) raises `RuntimeError` if any run failed, because Sobol indices need the complete sample; the expensive batch is not lost: `sens.last_samples` and `sens.last_scores` (NaN = failed) keep it. `morris_salib` and `sobol_method` need `pip install SALib`.

---

## Reading and Writing TxtInOut

### Update parameters

```python
project.HRU.update_params({
    "CN2.mgt":     [(75.0, "v")],
    "ALPHA_BF.gw": [(0.5,  "v")],
    "ESCO.hru":    [(0.1,  "r")],
    "SOL_AWC.sol": [(0.05, "a")],
})
```

### Update by subbasin

```python
project.HRU.update_params({
    "CN2.mgt": [
        (75.0, "v", [1, 2, 3]),   # subbasins 1-3: assign 75
        (80.0, "v", [4, 5]),      # subbasins 4-5: assign 80
    ]
})
```

### Update from DataFrame

```python
df = pd.DataFrame([
    {"param": "CN2.mgt",     "value": 75.0, "method": "v"},
    {"param": "ALPHA_BF.gw", "value": 0.5,  "method": "v"},
    {"param": "ESCO.hru",    "value": 0.1,  "method": "r"},
])
project.HRU.update_by_df(df)
```

### Read current parameter values

```python
values = project.read_params_values(["CN2.mgt", "ALPHA_BF.gw", "ESCO.hru"])
```

### Parameter file format

Tab-separated definition file:

```
# name    ext     line  col_start  col_end  round  vmin   vmax
CN2       .mgt    8     3          12       1      35.0   98.0
ALPHA_BF  .gw     6     3          12       3      0.0    1.0
GW_DELAY  .gw     5     3          12       1      30.0   450.0
ESCO      .hru    9     3          12       3      0.01   1.0
SOL_AWC   .sol    0     0          0        3      0.01   0.5
```

The code key for each entry = `name + ext`, e.g. `CN2.mgt`, `ALPHA_BF.gw`.

### Strict writes

Input files are read and written byte-for-byte (latin-1, original line endings). A value wider than its fixed-width field, a short line or a slice outside the line raises `SWATFileFormatError` and leaves the file untouched; each file is replaced atomically once per `update_params` call. An unknown parameter key raises `ValueError` before any file is changed.

Simulation settings in `file.cio`:

```python
project.FileCIO.set(IYR=2000, NBYR=16, NYSKIP=2, IPRINT=0)   # IPRINT: 0 monthly, 1 daily, 2 yearly
project.FileCIO.get_iprint()                                 # 'MS' | 'D' | 'YS'
```

---

## Reading SWAT Output

```python
# output.rch
rch = project.Output.read_rch(
    columns  = ["RCH", "MON", "FLOW_OUTcms", "SED_OUTtons"],
    reach_id = 1
)

# output.hru
hru = project.Output.read_hru(
    columns = ["LULC", "HRU", "MON", "ET", "SURQ_GEN"]
)

# output.sub
sub = project.Output.read_sub(columns=["SUB", "MON", "PRECIP", "SURQ"])

# output.sed
sed = project.Output.read_sed()
```

The rows carry no dates. For one reach, add them before `project.evaluate`:

```python
flow = project.Output.read_rch(columns="FLOW_OUTcms", reach_id=1)["FLOW_OUTcms"]
flow.index = project.get_date_range(project.FileCIO.get_iprint())
```

Common `output.rch` variables:

| Variable | Unit | Description |
|----------|------|-------------|
| `FLOW_OUTcms` | m³/s | Outflow |
| `SED_OUTtons` | ton | Sediment outflow |
| `NO3_OUTkg` | kg | Nitrate |
| `ORG_N_kg` | kg | Organic nitrogen |

`read_rch`, `read_sub` and `read_hru` read the print frequency from `file.cio` and split monthly files into their monthly blocks (annual and average-annual rows are dropped). They refuse a file that holds only the variables selected on line 65, 67 or 69 of `file.cio`: set the codes there to 0 and run SWAT again. Results are cached per file stamp (modification time and size), so a new SWAT run is always picked up; `project.run()` also clears the cache. Parse errors name the file, line and column.

```python
project.Output.check_complete(".rch")   # raises RuntimeError with the reason if output.rch is unusable
project.Output.invalidate()             # drop the cache by hand
```

---

## Performance Statistics

```python
stats  = project.Statistic.calculate_statistics(obs, sim,
    metrics=["nse", "kge", "r2", "rmse", "pbias", "rsr"])
rating = project.Statistic.evaluate_performance(obs, sim)
```

One registry (`spyswat.swat_calib.analysis.statistics.METRIC_DIRECTIONS`) tells every algorithm which way is better:

| Direction | Metrics |
|-----------|---------|
| larger is better | `nse`, `kge`, `r2`, `correlation` |
| smaller is better | `rmse`, `mae`, `rsr` |
| closest to 0 is best | `pbias` (optimised as `abs(pbias)`) |

Helpers: `known_metrics()`, `is_maximize(m)`, `to_objective(m, score)` (smaller is always better), `best_index(scores, m)` (NaN-safe). An unknown metric name raises `ValueError`.

NSE rating (Moriasi et al., 2007):

| NSE | Rating |
|-----|--------|
| > 0.75 | Very Good |
| 0.65–0.75 | Good |
| 0.50–0.65 | Satisfactory |
| 0.40–0.50 | Acceptable |
| ≤ 0.40 | Unsatisfactory |

---

## Parallel Execution

SpySWAT uses `ProcessPoolExecutor` with N isolated TxtInOut copies — one per worker.

```
1000 samples, 8 workers → 125 batches × T_swat ≈ 8× speedup

Batch 1:   [s1  s2  s3  s4  s5  s6  s7  s8]  ← simultaneous
Batch 2:   [s9  s10 s11 s12 s13 s14 s15 s16]
...
Batch 125: [s993..s1000]
```

Manual usage:

```python
from spyswat.swat_calib.calibration import CalibrationManager

manager = CalibrationManager(project)
manager.setup_parallel(overwrite=True)

scores = manager.run_batch(
    param_sets = [
        {"CN2.mgt": [(70.0, "v")]},
        {"CN2.mgt": [(75.0, "v")]},
        {"CN2.mgt": [(80.0, "v")]},
    ],
    observed = obs,
    metrics  = ("nse",),
    outputs  = {"FLOW_OUTcms": [1]},
)
print(scores)   # DataFrame (one row per parameter set; `score` column) (NaN for a failed run)
```

Guarantees of every parallel run:

- **Baseline first:** each worker restores its input files from your TxtInOut before applying parameters, so relative (`r`) and additive (`a`) changes never compound across batches. Your TxtInOut is never modified.
- **Reused folders stay current:** `setup_parallel()` without `overwrite=True` copies the input files that changed in your TxtInOut and removes those that are gone. A file counts as unchanged when its size and its modification time are the same; if you replaced a file and kept both, use `overwrite=True` and a new session name. Do not keep files of your own in the worker folders `TxInOut1..N`.
- **Failure isolation:** a crashed, timed-out or stale run is reported as failed (`WorkerResult(ok=False, error=...)`) and scored NaN; old output is never read as if it were new.
- **Clean shutdown:** Ctrl+C kills the SWAT child processes (`taskkill /T` on Windows).

Low-level hooks for custom workflows: `project.WorkingFolder.run_parallel(swat_exe, param_sets, prepare=..., extract=..., overlays=..., timeout_s=...)`. `prepare`/`extract` accept one callable or a list with one entry per job; they must be module-level (picklable) functions.

---

## API Reference

### SWATProject

```
# 0.3.0 facade
project.calibration(param_ranges, observed, calib_period, valid_period=None, *,
                    algorithm="glue", metric="nse", metrics=("nse", "kge", "pbias", "r2"),
                    weights=None, outputs=None, step=None, agg=None, n_parallel=None,
                    seed=None, results_dir=None, session=None, resume=True,
                    sensitivity=True, param_methods=None, param_subbasins=None,
                    **algorithm_options) → CalibrationResult
project.evaluate(sim, observed, periods=None, *, metrics=..., step=None, agg=None) → EvaluationResult
project.sensitivity(param_ranges=None, observed=None, method="morris", *,
                    from_session=None, **options)
project.scenarios(scenarios, param_sets, outputs, observed=None, results_dir=None,
                  **options) → BatchResult
project.apply(x, methods=None, subbasins=None)   # writes parameters into TxtInOut

# Lower-level managers & helpers
project.HRU.update_params(param_dict)
project.HRU.update_by_df(df)
project.read_params_values(param_list)
project.run()
project.get_date_range(freq="D")
project.worker(index)
project.Output.read_rch / read_hru / read_sub / read_sed / read_watout
project.Statistic.calculate_statistics(obs, sim, metrics)
project.Statistic.evaluate_performance(obs, sim)
project.Statistic.sensitivity_from_results(df, metric, param_names, method)
project.HRU.validate_inputs(params=None) → DataFrame of problems (empty = OK)
project.FileCIO.get_date_range_sim(freq)
project.FileCIO.get_iprint() → 'MS' | 'D' | 'YS'
project.FileCIO.set(NBYR=, IYR=, IDAF=, IDAL=, IPRINT=, NYSKIP=)
project.Output.check_complete(file_type=".rch") / invalidate()
project.WorkingFolder.setup(overwrite)
project.WorkingFolder.run_parallel(swat_exe, param_sets, prepare=, extract=,
                                   overlays=, timeout_s=) → [WorkerResult]
project.info()
```

### Pure Evaluation & Regression Sensitivity

```python
from spyswat.swat_calib.analysis.evaluate import evaluate, EvaluationResult
from spyswat.swat_calib.analysis.regression_sensitivity import regression_sensitivity

evaluate(sim, observed, periods=None, *, metrics=("nse", "kge", "pbias", "r2"),
         freq=None, step=None, agg=None, warmup_end=None) → EvaluationResult
regression_sensitivity(runs, param_ranges, score_col="score") → pd.DataFrame
```

### SWATCalibration

```
calib = SWATCalibration(project)

# Standalone algorithm instances
calib.glue    → GLUE(manager, analysis)
calib.de      → ParallelDE(manager)
calib.dds     → DDSCalibration(manager)
calib.pso     → PSOCalibration(manager)
calib.manager → CalibrationManager

# Algorithm methods  (param_ranges accepts unified format since v0.2.2)
calib.glue.run(param_ranges, obs, n_samples, threshold, metric, seed,
               compute_uncertainty, param_methods, param_subbasins) → dict
calib.glue.uncertainty_band(behavioral_df, obs, metric) → dict
calib.de.run(param_ranges, obs, pop_size, max_generations, F, CR,
             strategy, seed, tol, patience, param_methods, param_subbasins) → dict
calib.dds.run(param_ranges, obs, n_iterations, r, seed, metric,
              output_variable, reach_id, maximize, param_methods, param_subbasins) → dict
calib.pso.run(param_ranges, obs, n_particles, max_iterations, w_max, w_min,
              c1, c2, v_max_ratio, seed, metric, output_variable, reach_id,
              tol, patience, param_methods, param_subbasins) → dict

# Orchestrated workflows
calib.analyze(param_ranges, obs, n_samples, threshold, metric,
              sensitivity_method, seed, param_methods, param_subbasins) → dict
calib.optimize(param_ranges, obs, method, metric, max_iter,
               param_methods, param_subbasins, on_failure="raise") → dict
```

### Standalone Algorithm Classes

```python
from spyswat.swat_calib.analysis.algorithms import DDS, DDSCalibration, GLUE, ParallelDE, PSO, PSOCalibration

DDS(param_ranges, objective, n_iterations=200, r=0.2, seed=None, maximize=True)
  .run() → {"best_params", "best_score", "history"}

DDSCalibration(manager)
  .run(param_ranges, obs, ...) → dict

GLUE(manager, analysis=None)
  .run(param_ranges, obs, ...) → dict
  .uncertainty_band(behavioral_df, obs, ...) → dict

ParallelDE(manager)
  .run(param_ranges, obs, ...) → dict

PSO(param_ranges, objective, n_particles=None, max_iterations=100,
    w_max=0.9, w_min=0.4, c1=2.0, c2=2.0, seed=None, maximize=True)
  .run() → {"best_params", "best_score", "history"}

PSOCalibration(manager)
  .run(param_ranges, obs, ...) → dict
```

### CalibrationManager

```
CalibrationManager(project)
  .setup_parallel(overwrite=False)
  .run_once(params, *, outputs=None, methods=None, subbasins=None) → {(variable, reach): Series}
  .run_iteration(param_dict, observed, metric=None, methods=None, subbasins=None, *,
                 outputs=None, weights=None, metrics=None, calib_period=None,
                 valid_period=None, step=None, agg=None, store=None, run_id=None,
                 is_initial=False) → float
  .run_batch(param_sets, observed, metrics=None, methods=None, subbasins=None, *,
             metric=None, outputs=None, weights=None, calib_period=None,
             valid_period=None, step=None, agg=None, store=None, run_ids=None,
             is_initial=False) → DataFrame
  .record_run(params, scores, *, status="ok", error=None, sim=None, mode="sequential",
              reach_id=None, output_variable=None)      append one run to the run log
  .flush_log() → bool                                    write rows buffered while a file was locked
  .results_dir        Path | None (default <working_dir>/calibration_results)
  .log_outputs        "all" | "observed" | "none"
  .session_files      {"metrics": Path, "outputs": Path}

check_observation_step(obs_index, sim_freq)              calibration.calib_manager
```

### ValidationRunner (deprecated — removed in 0.4.0)

Use `project.calibration(..., calib_period=..., valid_period=...)` and `project.evaluate(...)` instead.

### Scenarios

```
from spyswat.swat_calib.scenarios import Scenario, ParamSet, ScenarioBatch

Scenario(name, txinout_dir=None, weather_dir=None, cio=None, evaluate=True)
ParamSet(name, updates={"CN2.mgt": [(value, method[, subbasins]), ...]})
ParamSet.from_dict(name, {"CN2.mgt": 75.0, "ESCO.hru": (0.1, "r")})
ParamSet.from_dataframe(df, name, param="param", method="method", value="value", sub="subbasin")

ScenarioBatch(project, results_dir)
  .run(scenarios, param_sets, *, outputs, pairs=None, observed=None,
       metrics=("nse", "kge", "pbias"), resume=True, timeout_s=None) → BatchResult
BatchResult: .summary, .metrics, .results, .failed, .warnings,
             .series(variable) → DataFrame, .to_csv(variable, path) → Path
```

### FigViewer

```
from spyswat.swat_calib.visualization import FigViewer

FigViewer(txinout_dir)
  .parse(red_reaches=None) → dict
  .build(red_reaches=None, output_path=None, open_browser=True) → Path

# Via SWATProject
project.fig_viewer(red_reaches=None, output_path=None, open_browser=True) → Path
```

---

## Directory Structure

```
SpySWAT/
├── spyswat/
│   ├── swat_project.py               # SWATProject — main entry point
│   └── swat_calib/
│       ├── core/       TxInOut, HRUManager, OutputFileManager, WorkingFolderManager
│       ├── io/         SWATParam, readers, writers, mapping_file, FileCIO
│       ├── calibration/ CalibrationManager, scoring, session_store, result, run_log,
│       │               ValidationRunner (deprecated)
│       ├── scenarios/  Scenario, ParamSet, ScenarioBatch
│       ├── analysis/   SWATAnalysis + metric registry, evaluate, regression_sensitivity,
│       │               SWATCalibration (facade), SWATSensitivity
│       │               └── algorithms/  dds.py, glue.py, parallel_de.py, pso.py
│       ├── run/        SWATRun (subprocess, timeout)
│       └── visualization/ FigViewer
├── docs/               sample_run_single.py, sample_run_parallel.py, sample_run_scenarios.py
├── tests/              848 tests (833 passed, 15 skipped on Windows; no SWAT executable needed)
├── .agents/            per-task notes kept with the code (see AGENTS.md)
├── AGENTS.md           guide for AI agents and contributors (CLAUDE.md imports it)
├── ARCHITECTURE.md     Architecture + connection diagrams
└── pyproject.toml
```

---

## Tests

```bash
pytest tests/ -q
# 833 passed, 15 skipped (takes several minutes on Windows)
```

Skipped on Windows: tests that use a POSIX script as a fake SWAT executable (`tests/test_run.py`, `tests/test_working_folder.py`) and SALib tests when SALib is not installed.

### Check on your own project

This script copies the inputs of your project, runs SWAT once in the copy and compares the values that SpySWAT reads from `output.rch`, `output.sub`, `output.hru` and `output.sed` (daily print) with the files of SWAT. Files above 300 MB are skipped unless you raise `--max-mb`. It takes the order of the columns from the header lines of SWAT. Your TxtInOut is only read.

```bash
python scripts/check_real_project.py --txtinout D:/SWAT/TxtInOut --swat-exe D:/SWAT/swat.exe --work D:/SWAT/check
```

Its results name files and columns, no values and no paths. The values behind a problem are in `details.txt` and the messages of SWAT in `swat.log`, both in the work folder; keep them private. `--no-run` checks the outputs you already have.

---

## References

- Beven, K. & Binley, A. (1992). The future of distributed models. *Hydrological Processes*, 6(3), 279–298.
- Abbaspour, K.C. et al. (2007). Modelling hydrology and water quality. *Journal of Hydrology*, 333, 554–570.
- Tolson, B.A. & Shoemaker, C.A. (2007). Dynamically dimensioned search. *Water Resources Research*, 43(1), W01413.
- Storn, R. & Price, K. (1997). Differential evolution. *Journal of Global Optimization*, 11(4), 341–359.
- Kennedy, J. & Eberhart, R. (1995). Particle swarm optimization. *Proc. ICNN'95*, 4, 1942–1948.
- Shi, Y. & Eberhart, R. (1998). A modified particle swarm optimizer. *Proc. IEEE ICEC*, 69–73.
- Moriasi, D.N. et al. (2007). Model evaluation guidelines. *Trans. ASABE*, 50(3), 885–900.
- Helton, J.C. & Davis, F.J. (2003). Latin hypercube sampling. *Reliability Engineering & System Safety*, 81(1), 23–69.

---

*SpySWAT v0.3.2 · [CHANGELOG](CHANGELOG.md) · [Vietnamese](README_VI.md) · [Architecture](ARCHITECTURE.md) · [AGENTS](AGENTS.md)*
