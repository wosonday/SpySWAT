# SpySWAT — Agent Guide

> Version: 0.3.2 | Updated: 2026-12-24 (team workflow v4.2)

Orientation for AI agents (Claude Code, Codex, OpenCode, GitHub Copilot, Gemini via `agy`)
and developers working in the SpySWAT codebase. **Project rules in this file win over the
general team workflow** (`AGENTS-TUTORIAL.md` at the repository root). This repository is **public**:
see [Public repository rules](#public-repository-rules).

---

## Project overview

SpySWAT is a Python library for calibration, validation, sensitivity analysis and
scenario runs of SWAT hydrological models. It wraps the SWAT executable and the
TxtInOut file format with a Python API.

- **Package root:** `spyswat/`
- **Main entry point:** `SWATProject` in `spyswat/swat_project.py`
- **CLI entry point:** `spyswat/__main__.py` (runs SWAT once; `python -m spyswat --help`)

---

## Quick orientation

```
spyswat/
├── swat_project.py                 ← SWATProject: top-level facade (param_file optional)
├── logger.py                       ← Logger: file/console logging, queue listener for workers
├── swat_base/                      ← Weather, DBUtils, Parameters: separate tools, not used by the facade
└── swat_calib/
    ├── core/
    │   ├── txinout.py              ← TxInOut: path management for TxtInOut/
    │   ├── hru_manager.py          ← HRUManager: read/write parameters, validate_inputs()
    │   ├── output_manager.py       ← OutputFileManager: output.rch/hru/sub/sed, stamp-keyed cache
    │   ├── run_state.py            ← Atomic copies, output freshness, StaleOutputError
    │   └── workingFolder_manager.py← WorkingFolderManager, WorkerResult: parallel worker dirs
    ├── io/
    │   ├── parameters.py           ← SWATParam: reads the parameter file
    │   ├── readers.py              ← Fixed-width file readers
    │   ├── writers.py              ← Strict fixed-width writer, SWATFileFormatError
    │   ├── mapping_file.py         ← Maps ext → file type
    │   ├── mapping_output.py       ← Output file layouts
    │   ├── file_cio.py             ← FileCIO: sim dates, IPRINT, set(**values)
    │   └── observed_data.py        ← ObservedData: observations from CSV (not used by the facade)
    ├── calibration/
    │   ├── calib_manager.py        ← CalibrationManager: run_once, sandbox, run_iteration, run_batch,
    │   │                             check_observation_step()
    │   ├── param_spec.py           ← Pure parameter parsing, formatting and log columns
    │   ├── replay.py               ← Ordered cursor replay cache for resume=True (API-5)
    │   ├── result.py               ← CalibrationResult: top, select, load, series, site_metrics
    │   ├── run_log.py              ← RunLog: CSV sessions, buffered writes, per-run results
    │   ├── scoring.py              ← Multi-site scoring: normalise_observed, check_weights, score_sites
    │   ├── session_store.py        ← SessionStore: per-session folder (runs.csv, reach_<id>/...)
    │   └── validation_runner.py    ← ValidationRunner, PeriodConfig (deprecated; removed in 0.4.0)
    ├── scenarios/
    │   ├── model.py                ← Scenario, ParamSet, Job, RunResult
    │   ├── batch.py                ← ScenarioBatch, BatchResult
    │   ├── scheduler.py            ← Scheduler, Slot: single-pool job queue & slot state
    │   └── signature.py            ← txinout_fingerprint(): per-scenario TxtInOut input stats
    ├── analysis/
    │   ├── statistics.py           ← SWATAnalysis + metric registry (METRIC_DIRECTIONS, ...)
    │   ├── evaluate.py             ← Pure evaluate(), EvaluationResult (periods, step="M", warm-up guard)
    │   ├── regression_sensitivity.py ← Pure OLS regression sensitivity on runs DataFrame
    │   ├── calibration.py          ← SWATCalibration: facade (optimize, analyze)
    │   ├── sensitivity.py          ← SWATSensitivity: OAT, Morris, SALib (Morris, Sobol)
    │   └── algorithms/
    │       ├── dds.py              ← DDS (standalone) + DDSCalibration
    │       ├── glue.py             ← GLUE + 95PPU
    │       ├── parallel_de.py      ← ParallelDE (Differential Evolution)
    │       └── pso.py              ← PSO (standalone) + PSOCalibration
    ├── run/
    │   └── run.py                  ← SWATRun: subprocess wrapper (timeout, kill on interrupt)
    ├── visualization/
    │   ├── fig_viewer.py           ← FigViewer: fig.fig → interactive HTML
    │   └── visualization.py        ← SWATVisualization: matplotlib figures
    └── utils/                      ← DATAParameter, output mapping info, param_loader
docs/
├── sample_run_single.py / sample_run_parallel.py / sample_run_scenarios.py
├── SYSTEM_DESIGN_EN.md / _VI.md   ← historical design audit (see banner inside)
├── SETUP-WINDOWS.md               ← SpySWAT-only Windows setup and session tracking
├── superpowers/                   ← SpySWAT designs and plans
└── other *.md                     ← shared harness guides (index: docs/README.md)
AGENTS-TUTORIAL.md, BOT-CEO.md,     ← team workflow (Vietnamese, v4.2), laid out like the
HERDR-CORE-BOT.md                      shared harness
scripts/, templates/                ← harness gates: check_guardrails.py, lint_harness.py,
                                       check_brief.py, check_review.py, ratchet_report.py
archive/superpowers/                ← harness design history, for reference only
.opencode/agents/                   ← OpenCode role permissions (worker-fast, explore, ...)
.agents/                            ← per-task notebook, shared memory & bot.env (see below)
```

---

## Key design rules

**1. Parameter keys use `name.ext`.**
`CN2.mgt`, `ALPHA_BF.gw`, `ESCO.hru`, never bare `CN2`. An unknown key raises before
any file is touched or any worker starts.

**2. No shared mutable state for methods/subbasins.**
`CalibrationManager` passes `methods` and `subbasins` as local arguments through
`run_iteration(..., methods=None, subbasins=None)` and `_format_params(raw, methods, subbasins)`.
Algorithms (GLUE, DE, DDS, PSO) parse `param_ranges` at the start of `run()`.

**3. Unified `param_ranges` format.**
```python
param_ranges = {
    "ESCO.hru":    (0.01, 1.0),                        # bounds only → method "v"
    "CN2.mgt":     ((35, 98),   "r"),                  # bounds + method
    "ALPHA_BF.gw": ((0.0, 1.0), "r", [71, 45, 70]),   # bounds + method + subbasins
}
```
`_parse_spec()` raises `ValueError` if an old-format tuple has more than 2 elements.

**4. TxtInOut is never left modified by a sequential run.**
All sequential callers use `CalibrationManager.run_once()` for update → stamp → run →
freshness check → read. This primitive does not back up inputs: compose it with
`sandbox(names=...)` for restoration on any exit. `run_iteration()` keeps the equivalent
explicit backup/restore to preserve its combined run/restore error message.
`_backup_state()` copies only the parameter **input** files (never outputs, never the
whole folder) to a temp dir. `_restore_state()` runs in `finally`; the backup is deleted
only after every file was copied back. A failed restore keeps the backup and the next
`_backup_state()` finishes it first. Deliberately keeping parameters, as with
`ValidationRunner.run(restore=False)`, does not use the sandbox.

**5. Workers always start from the baseline.**
`WorkingFolderManager.run_parallel()` restores input files from the base TxtInOut before
applying parameters, so `r`/`a` changes never compound across batches. A failing job
returns `WorkerResult(ok=False, error=...)` and is scored NaN; it never raises.

**6. Observation step must match the simulation print step.**
The simulation frequency comes from `IPRINT` in `file.cio` (not from the observations).
`check_observation_step(obs.index, freq)` raises on daily vs monthly mismatch and on
month-end dated monthly observations. Observations are never resampled.
`_align_series` assigns model dates to `sim` and intersects with `obs`.

**7. One metric registry.**
`analysis/statistics.py::METRIC_DIRECTIONS` defines direction for every metric
(`nse`, `kge`, `r2`, `correlation` max; `rmse`, `mae`, `rsr` min; `pbias` min |x|).
Use `is_maximize`, `to_objective`, `best_index`, `sanitize_scores`; never hard-code
"higher is better". NaN scores rank worst; an all-failed batch raises.

**8. Failures are explicit.**
Sequential optimisers take `on_failure="raise"` (default) or `"penalize"`. Failed runs
never enter sensitivity indices (Morris drops the trajectory, Sobol raises, OAT skips).

**9. Input files are written strictly and atomically.**
Read/write TxtInOut as latin-1 with `newline=""`. Invalid slices, short lines or values
wider than the field raise `SWATFileFormatError` and leave the file untouched. Each file
is written once per update via temp file + `os.replace`.

**10. Every run is logged, and logging never breaks a calibration.**
`CalibrationManager` delegates to `RunLog` to append `<session>_metrics.csv` and
`<session>_outputs.csv` under
`<working_dir>/calibration_results` after each run (sequential, parallel, validation,
GLUE uncertainty, sensitivity via `record_run`). Files are created only when the first row
is written. Locked files are buffered (`flush_log()`); errors are warned once.
The raw `run_once()` primitive does not log or compute metrics; custom callers use
`record_run()`. Sensitivity and GLUE uncertainty runs record after restoration, so a
restore failure is logged as a failed run.

**11. Parallel code must be picklable and `__main__`-guarded.**
`ProcessPoolExecutor` spawns workers on Windows. Worker functions, `prepare`, `extract`
and `runner` callables must be module-level. Scripts must run under
`if __name__ == "__main__":`; `setup()`, `run_parallel()` and `ScenarioBatch.run()` refuse
to run inside a spawned child.

**12. All runtime messages are in English.**
Log messages and exception strings. Some older docstrings/comments are still Vietnamese.

---

## Common tasks

### Read parameter values
```python
project.read_params_values(["CN2.mgt", "ALPHA_BF.gw"])
project.HRU.validate_inputs()          # empty DataFrame = layout matches the param file
```

### Run one SWAT iteration (backup/restore included)
```python
from spyswat.swat_calib.calibration import CalibrationManager
manager = CalibrationManager(project)
score = manager.run_iteration(
    {"CN2.mgt": 75.0, "ALPHA_BF.gw": 0.5},
    obs,
    metric="nse",
    outputs={"FLOW_OUTcms": [1]},
)
```

For a raw simulated series with restoration (no metrics or automatic run log):
```python
with manager.sandbox(names=["CN2.mgt"]):
    sim = manager.run_once({"CN2.mgt": 75.0}, outputs={"FLOW_OUTcms": [1]})
```

### Run a calibration and evaluate via the facade
```python
res = project.calibration(
    param_ranges,
    observed={("FLOW_OUTcms", 1): obs},
    calib_period=("2005-01-01", "2010-12-31"),
    valid_period=("2011-01-01", "2015-12-31"),
    algorithm="glue",
    n_samples=500,
    seed=42,
)
ev = project.evaluate(sim, obs, periods={"valid": ("2011-01-01", "2015-12-31")})
```

### Run scenarios × parameter sets
```python
from spyswat.swat_calib.scenarios import Scenario
res_scen = project.scenarios(
    [Scenario("LUC2000", txinout_dir="D:/SWAT/LUC2000/TxtInOut")],
    res.top(5),
    outputs={"FLOW_OUTcms": [51]},
    observed={("FLOW_OUTcms", 51): obs},
)
```
See `docs/sample_run_scenarios.py`.

### Add a new calibration algorithm
1. Create `spyswat/swat_calib/analysis/algorithms/myalgo.py`: class with
   `__init__(self, manager)` and `run(param_ranges, observed_series, ...) -> dict` returning
   `{"best_params", "best_score", "history"}`.
2. Use `self._manager.run_batch()` for population evaluation (template: `pso.py`), and the
   metric registry for ranking (`best_index`, `to_objective`).
3. Export from `algorithms/__init__.py`; register in `SWATCalibration.__init__`.
4. Add `tests/test_myalgo.py` (mock `manager.run_batch`).

---

## Commands

```bash
pip install -e .                    # or: uv sync
python -m pytest tests/ -q          # 833 passed, 15 skipped on Windows (2026-12-24, one process per file)
python -m spyswat --help
python -B scripts/lint_harness.py   # after any .md change: 0 errors
```

- 645 tests cover the library. The other 188 check the harness (`tests/test_harness_*.py`,
  `test_guardrail_examples.py`, `test_skill_routing.py`, `test_snc.py`, `test_templates.py`,
  `test_verification_layers.py`, `test_codex_profiles.py`, `test_wsl_agent_impl.py`) and are left out
  of the sdist. `test_wsl_agent_impl.py` starts WSL `Ubuntu-D` and skips when it is missing.
- The skipped tests on Windows are POSIX-only fake-executable tests (`tests/test_run.py`,
  `tests/test_working_folder.py`) and SALib tests when SALib is not installed.
- `test_scenarios.py`, `test_calib_manager.py` and `test_working_folder.py` start worker processes and
  take minutes. Run test files in separate processes at the same time.

---

## Agent team workflow (v4.2)

SpySWAT uses the harness's default **four-role, single-stream** mode. This section is the binding
summary for this repo. Each topic has one source; open it when you need it:

| Topic | Source |
|---|---|
| Rules, permissions, release gate (Vietnamese) | [`AGENTS-TUTORIAL.md`](AGENTS-TUTORIAL.md) |
| Four-role flow on Windows and WSL (Vietnamese) | [`docs/AGM-TEAM.md`](docs/AGM-TEAM.md) |
| Roles and models, OpenCode Free-only policy | [`docs/OPENCODE-WORKERS-REVIEWER.md`](docs/OPENCODE-WORKERS-REVIEWER.md) |
| `agy` models and reviewer order | [`docs/AGY-GEMINI-OPUS.md`](docs/AGY-GEMINI-OPUS.md) |
| Native Codex on Windows and WSL | [`docs/CODEX-ENGINEERING.md`](docs/CODEX-ENGINEERING.md) |
| Skills, SNC tiers, Task Brief format | [`docs/SKILL-ROUTING.md`](docs/SKILL-ROUTING.md) |
| Verification layers and ratchet | [`docs/VERIFICATION-LAYERS.md`](docs/VERIFICATION-LAYERS.md) |
| `agm` 0.12.0, `hc`, context rotation | [`docs/AGM-0.4.0-GUIDE.md`](docs/AGM-0.4.0-GUIDE.md), [`HERDR-CORE-BOT.md`](HERDR-CORE-BOT.md), [`docs/CONTEXT-ROTATION.md`](docs/CONTEXT-ROTATION.md) |
| Setup and session tracking on this project | [`docs/SETUP-WINDOWS.md`](docs/SETUP-WINDOWS.md) |
| Opt-in modes: one person with `agy`; several lanes with `copilot-git` | [`docs/DIRECT-MODE.md`](docs/DIRECT-MODE.md); [`BOT-CEO.md`](BOT-CEO.md), [`docs/COPILOT-GIT.md`](docs/COPILOT-GIT.md) |

### Roles and permissions

| Role | Model / tool | May write | Job |
|---|---|---|---|
| Coordinator / Architect | Opus (Claude Code, or `agy-3p` `claude-opus-5-5-high`) or an `agy` Orchestrator, as the user chooses. Ponytail `off`/`lite` | `.agents/tasks/`, `.agents/decisions/`; only publisher of `.agents/memory/published/`, `.agents/memory/HANDOFF.md` and `.ua/` | Plans, briefs, acceptance criteria, AI budget, hard diagnoses. Read-only on product source |
| Integrator | Codex Windows (`openai/gpt-6.3-astra`, terminal `codex-mgr`). Ponytail `full` | `main` (merge of the reviewed SHA), `BRANCHES.md` through `agm branch set` | Merges, reruns the audit on Windows, removes merged worktrees; may coordinate one stream to save quota |
| Worker, tier `vừa` / `mạnh` | `agy` effort `medium` (`gemini-4-hydrogen-medium`, `gemini-4-neon-medium`, `claude-sonnet-5-5-medium`) or Codex on WSL / Windows. Ponytail `full` | `files_allowed` and `.agents/log/<ID>.md` | Scoped change with tests. A Linux run never replaces the Windows run: SWAT runs on Windows |
| Worker, tier `nhanh` | OpenCode Free (`opencode/deepseek-v4.1-flash-free`, `.opencode/agents/worker-fast.md`) | same | 1–2 leaf files that already have tests (SNC 0–1, `C = 0`) |
| Explore | OpenCode Free `explore`, or `agy` | nothing | `file:line` evidence, log summaries |
| Auditor | Scripts/CI; a model may only explain a failure | `.agents/log/<ID>.md` | The deterministic gate, before any review |
| Reviewer | `agy` `gemini-4-hydrogen-high` → `gemini-4-neon-high` → read-only Codex → Claude Opus; code written by `agy-gemini` goes to `agy-3p` or Codex. Ponytail `full` | `.agents/reviews/`, `.agents/memory/inbox/` | Fresh read-only session at the exact SHA; every Blocker carries a `class:` |
| Docs | `agy` `gemini-4-hydrogen-low` (`gemini-4-hydrogen-medium` for long docs) | docs, `.agents/reports/<ID>.md` | Updates affected docs after the review passes |

- **Independent review means another model family, not another account.** `agy-gemini` code goes to
  `agy-3p` or Codex; Claude code (Claude Code or `agy-3p`) goes to `agy-gemini` or Codex; Codex code goes
  to `agy`. OpenCode Free never reviews.
- **Budget:** run `agm quota --refresh` and `agm quota --account wsl --refresh` before a dispatch or a
  review. Below 30% left, use another pool; below 20%, keep the rest for blockers. Extra Usage stays off.
  OpenCode Go is cancelled: never drop the `-free` suffix, never run `openai/*` through OpenCode.
- **Skills:** the coordinator resolves `skills:` to `skill_refs:` in the brief (`agm skills resolve`),
  normally one workflow plus one domain skill. Workers use only those and record `skills_applied:`.
  `verification-before-completion` always stays. Ponytail `ultra` is never the default.
- **Unfamiliar feature (`N = 2`):** compare 2–3 established open-source implementations, licence
  included, and record the choice in `.agents/decisions/<ID>.md` before coding.
- **Messages are pointers** (1–3 lines, no chat history):
  `agm send <terminal> --type ASSIGN|REPORT|ERROR|QUESTION|BLOCKED|PASS|FAIL --task <ID> "<summary; see file>"`.
  Ask the user with `agm send user --type QUESTION --task <ID> "<question>"`.
- **MCP:** the coordinator and reviewers mount `agm mcp`; workers mount
  `agm mcp --role worker --skills <csv>`.
- **Sessions:** managed Claude and Codex sessions call `agm rotate <terminal>` at 50% context (40% for
  heavy work). Never run `agm kill` on Claude Code or Codex; only the user does.
- **`gemini-api`** (separate quota) may read long PDFs, screenshots and logs. It is advisory, and never
  receives real watershed data or secrets.

### Code hygiene

- **`try/except` only at four boundaries, marked on the `try:` line** so the gate can check it (`GUARD007`):
  - `# boundary: io` or `# boundary: parse`: TxtInOut, CSV and `file.cio` files;
  - `# boundary: orchestration`: `WorkingFolderManager`, `ScenarioBatch`, `RunLog`, where one failed unit
    must not stop the others;
  - `# boundary: process`: `SWATRun`, backup/restore, temp-file cleanup;
  - `# boundary: ui`: errors shown to the user.

  Never in scoring, calibration or other pure logic (check inputs first, use `.get()`, fail fast), and
  never in tests (use `pytest.raises`, `GUARD006`). The gate reads every `try` in a changed file, and older
  modules are not marked yet: mark the blocks of a file you touch in a separate commit.
- **No dead code or speculative wrappers:** reuse the helpers in `core/`, `io/` and `calibration/scoring.py`.
  Remove unused imports and variables, unreachable branches and commented-out code.
- **Names:** English, verb first (`get`, `create`, `calculate`, `validate`) or `is`/`has`/`can`/`should`,
  `snake_case`, no cryptic abbreviations, no repeated class or module prefix.
- **No new suppressions** (`# noqa`, `# type: ignore`) and no edits to `[tool.pytest]`, `[tool.ruff]`, CI
  files or `scripts/check_guardrails.py` on a feature branch.

### The `.agents/` notebook

```
.agents/
  tasks/<ID>.md         brief: machine-read fields, goal, files_allowed, verify
  log/<ID>.md           append-only: changes, checks with counts, skills_applied, friction, rework
  reviews/<ID>-<n>.md   Đối tượng: HEAD <sha>, verdict, Blockers with class:
  decisions/<ID>.md     design decisions and risks
  reports/<ID>.md       final branch report
  memory/published/     decisions.md, invariants.md, gotchas.md (coordinator only)
  memory/HANDOFF.md     at most 30 lines of open state (coordinator only)
  memory/inbox/         <ID>-<agent>.md proposals and conflicts, deleted after triage
  templates/            copy one of these to start a file
```

- One writer per file. Workers never edit `tasks/`, `memory/published/`, `.ua/` or `BRANCHES.md`.
- Correct a log by adding an entry, never by rewriting. Durable content goes in files, not in messages.
- Task IDs are lowercase `a-z0-9_-`, at most 27 characters. Worktrees live in `.wt/<ID>`, branches are
  `feat/<ID>` or `fix/<ID>`, and commit messages start with `<ID>:`.

### Gate order

1. **Brief** from `.agents/templates/task.md`; `python -B templates/check_brief.py .agents/tasks/<ID>.md` passes.
2. **Work** in small commits, code and its log entry together; `git status` is clean at handoff.
3. **Audit** by scripts, with the same counts as the log: the tests named in the brief (the full suite
   before a merge), `python -B scripts/lint_harness.py` when docs changed, and

   ```bash
   python -B scripts/check_guardrails.py --base main --head HEAD --files-allowed .agents/tasks/<ID>.md --commit-prefix "<ID>:" --check-test-try --check-try-boundary
   ```

4. **Review** at that SHA, checked with
   `python -B templates/check_review.py .agents/reviews/<ID>-<n>.md --expected-sha <sha> --require-pass`.
   After two failed rounds, escalate to the coordinator, then to the user.
5. **Docs and report** on the branch. If a file outside `.agents/` changed, the reviewer confirms the new SHA.
6. **Merge** that exact SHA into `main`, rerun the audit, remove the worktree.
7. **Knowledge:** the coordinator moves approved `inbox/` items to `published/` and updates `HANDOFF.md`.
   At the end of a batch, `python -B templates/ratchet_report.py .agents/reviews --logs .agents/log` shows
   which repeated findings should become a script or a test.
8. **Release:** the user approves every push, tag and release, after a check on a real SWAT project.

A check that cannot run is reported with its reason, never as passed.

---

## Public repository rules

This repository is public on GitHub. In every committed file (code, docs, `.agents/`, commit
messages):

- No secrets: API keys, tokens, `auth.json`, `.env`. Model provider keys live only in the
  user's environment.
- No real watershed data, observation files or model outputs (`data/` and `logs/` are
  ignored). Test fixtures are synthetic.
- No personal machine paths or names in new docs; samples use placeholder paths such as
  `D:/SWAT/TxtInOut`.
- Tasks that touch confidential data run only on local models, or with the user's approval
  before code is sent to a cloud provider.

---

## Important notes

- **Do not restore `swat_toolkit/`**: the package is `spyswat/` and all imports use `spyswat.*`.
- **Tests** in `tests/` are real pytest tests. Do not delete or overwrite them without
  running the suite. Fixtures that write CRLF files must use `newline=""` (Windows
  translates `\n` otherwise).
- **Windows paths** appear in samples and fixtures; SWAT runs on Windows.
- **TxtInOut mutation:** never call `project.HRU.update_params()` outside
  `CalibrationManager` without your own backup/restore. `ValidationRunner.run()` keeps the
  best parameters in TxtInOut by default (`restore=True` to undo).
- **Worktrees** live in `.wt/` (ignored). Do not search or edit inside `.wt/` from the repo root.
