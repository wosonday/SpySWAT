# SpySWAT — Agent Guide

> Version: 0.3.1 | Updated: 2026-12-05 (team workflow v4.0)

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
└── swat_calib/
    ├── core/
    │   ├── txinout.py              ← TxInOut: path management for TxtInOut/
    │   ├── hru_manager.py          ← HRUManager: read/write parameters, validate_inputs()
    │   ├── output_manager.py       ← OutputFileManager: output.rch/hru/sub/sed, stamp-keyed cache
    │   ├── run_state.py            ← Atomic copies, output freshness, StaleOutputError
    │   └── workingFolder_manager.py← WorkingFolderManager, WorkerResult: parallel worker dirs
    ├── io/
    │   ├── parameters.py           ← SWATParam, SWATParamInfo
    │   ├── readers.py              ← Fixed-width file readers
    │   ├── writers.py              ← Strict fixed-width writer, SWATFileFormatError
    │   ├── mapping_file.py         ← Maps ext → file type
    │   ├── mapping_output.py       ← Output file layouts
    │   └── file_cio.py             ← FileCIO: sim dates, IPRINT, set(**values)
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
    │   └── fig_viewer.py           ← FigViewer: fig.fig → interactive HTML
    └── utils/                      ← DATAParameter, output mapping info, param_loader
docs/
├── sample_run_single.py / sample_run_parallel.py / sample_run_scenarios.py
├── SYSTEM_DESIGN_EN.md / _VI.md   ← historical design audit (see banner inside)
├── SETUP-WINDOWS.md               ← SpySWAT-only Windows setup and session tracking
├── README.md, HARNESS-LINT.md     ← harness index and lint guide (English)
├── OPENCODE-WORKERS-REVIEWER.md, NVIDIA-BACKGROUND.md, SKILL-ROUTING.md
│                                   ← model roles, background safety, skill routing
├── CLAUDE-ARCHITECT-CEO.md, CODEX-ENGINEERING.md, AGY-GEMINI-OPUS.md,
│   GEMINI-API-CLI.md, COPILOT-GIT.md, AGM-0.4.0-GUIDE.md,
│   WINDOWS-AGENT-RUNTIME.md, CONTEXT-ROTATION.md, ESLINT-CI-GUARDRAILS.md
│                                   ← per-model, API offload and runtime guides
└── superpowers/                   ← routing design + plan history (2026-11-20)
AGENTS-TUTORIAL.md, BOT-CEO.md,     ← team workflow (Vietnamese, v4.0) at the repository root,
HERDR-CORE-BOT.md, AGM-UPGRADE-SPEC.md   laid out like the shared harness
.opencode/agents/                   ← OpenCode role permissions (worker-*, auditor, reviewer,
                                       explore)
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
pip install -e .             # or: uv sync
pytest tests/ -q             # measured on main b7acadf: 721 passed, 15 skipped (~4 min on Windows)
python -m spyswat --help
```

On Windows the skipped tests are POSIX-only fake-executable tests (`tests/test_run.py`,
`tests/test_working_folder.py`)
and SALib tests when SALib is not installed.

Of the 721 passing tests on that baseline, 97 were harness lint tests (now **104** harness tests after the v4.0 sync: `tests/test_harness_*.py`, `tests/test_guardrail_examples.py`, `tests/test_skill_routing.py`) that check the harness documents; they stay in the repository but are excluded from the sdist.

---

## Agent team workflow

Full guide (Vietnamese, v4.0): [`AGENTS-TUTORIAL.md`](AGENTS-TUTORIAL.md);
background orchestration (`agm` 0.7.0 + `hc` + Understand-Anything `.ua/` + Shared Memory):
[`HERDR-CORE-BOT.md`](HERDR-CORE-BOT.md);
optional multi-lane scaling (`BOT-CEO` + `BRANCHES.md` if ever split into parallel lanes):
[`BOT-CEO.md`](BOT-CEO.md);
per-model startup, permissions, skill routing, code hygiene and quota guides:
[`docs/README.md`](docs/README.md);
Windows setup and session tracking:
[`docs/SETUP-WINDOWS.md`](docs/SETUP-WINDOWS.md).
SpySWAT currently uses the **single-lane** workflow below. The rules below are the binding
summary for this repo.

### Roles, Ponytail and permissions

| Role | Model / tool | Ponytail | Rights | Job |
|---|---|---|---|---|
| Architect / BOT-CEO | Opus 5.5 (extra effort) or Fable 5.2, Claude Code (`agm manage`) | `lite` / `off` | Read-only on source; **sole writer** of `.agents/memory/published/`, `HANDOFF.md`, `.ua/` (batch `/understand`), and `decisions/` | Plan, risks, acceptance criteria; hard diagnoses; approve/publish memory; `READY` before release. **Owns the AI budget**: checks `agm quota --refresh` & Go Console, never enables Extra Usage. **Only regular Claude Code role** |
| Sparring / Pre-review | Opus High via `agy` (`--mode plan --sandbox`, keep `conversation_id`) | `off` / `lite` (design), `full` (review) | Read-only; proposes/flags conflicts in `.agents/memory/inbox/` | Optional plan sparring and diff pre-check before formal review to conserve Claude tokens |
| Reviewer (default) | `agy` `gemini-4-hydrogen-high` (`--mode plan --sandbox`, `REVIEW-INPUT.md`; user decision 2026-11-24) → `gemini-4-neon-high` for high-risk or Hydrogen-authored code → Claude Opus only if Neon fails; OpenCode `opencode-go/deepseek-v4-pro` fallback | `full` | Read-only on product code; writes `.agents/reviews/` and `.agents/memory/inbox/` | `PASS` / `FAIL` with Critical / Major / Minor findings, `file:line`, code hygiene check, and `Đối tượng: HEAD <sha>`. Never self-reviews own model family on high-risk changes |
| Manager | Codex CLI (`codex-mgr`, `openai/gpt-6.1-sol`) | `lite` (plan), `full` (patch) | Coordination files (`tasks/`, `reports/`, `decisions/`, `memory/inbox/`), hard engineering/surgical patches | Score tasks with SNC rubric (`0–6`), resolve `skills:` & `skill_refs:`, dispatch workers, hand off verified branch + final SHA to Copilot |
| Technical Advisor & Harness Optimizer | Gemini Argon (`gemini-4-argon-medium`/`high` via `agy`, `argon-adv`) | `off` / `lite` (analysis), `full` (edit) | Read-only analysis; writes harness/coordination files in its own worktree when tasked | Independent technical advice; analyses recurring session issues to optimize harnessing between sessions |
| Git Version Manager | GitHub Copilot CLI (`copilot-git`, 1 instance) | `off` | Merge verified final SHA onto `main`, revert/rollback, clean merged/clean worktrees & branches | Serial integration of verified branches and post-merge audit re-run; rejects unauthorized edits to `published/` or `.ua/`. Never edits business logic; push/tag/release require user approval |
| Docs Updater | **Lightweight first:** `agy` `gemini-3.8-flash-medium` / `gemini-4-hydrogen-low` (`gemini-4-hydrogen-medium` only for long architecture docs) | `off` / `lite` | Docs files (`README*`, `docs/**`), `.agents/reports/<ID>.md` + append `log/<ID>.md` | Updates affected docs & final report **after Reviewer passes and before Copilot handoff**; commits `<ID>: docs: ...` on the task branch |
| Worker | OpenCode in `.wt/<ID>` (`w-<id>-<n>`); `worker-fast`/`worker-mid` → `opencode-go/deepseek-v4.1-flash`, `worker-strong` → `opencode-go/deepseek-v4-pro` after qualification; approved `:free`/local fallback | 5-line compact rules (no `ultra`) | Edit only `files_allowed` in `tasks/<ID>.md` + append `log/<ID>.md` | Implement scoped task + tests; escalate on 2 fails (`nhanh → vừa → mạnh` / Codex). Never spawns agents, merges, or edits `published/` / `.ua/` |
| Researcher & Log Summarizer | `agy` (`gemini-3.8-flash-low`) or `gemini-api`; OpenCode `explore` (`opencode-go/deepseek-v4.1-flash`) for repo/logs | `off` | Read-only | Locations and evidence (`file:line` or URLs); summarise long test/build logs |
| Auditor & Pre-check | Scripts/CI first (`pytest`, `lint_harness.py`, `git diff --check`); approved free/local model only to interpret output | `off` | Run commands, write `log/<ID>.md`, no product source edits | Run `pytest`, diff scope/hygiene checks (block `# noqa`/`# type: ignore`/bare `except:` and unauthorized `published/`/`.ua/` edits) before Reviewer |
| Background (optional) | NVIDIA Kimi / Mistral / Nemotron (`docs/NVIDIA-BACKGROUND.md`) | — | **Read-only, writes nothing**, at most 1 task, never a merge gate | Non-urgent synthesis of code/docs/logs; CEO re-checks SHA before using output |

- **Advisory offload (`gemini-api`):** `docs/GEMINI-API-CLI.md` runs on a separate `GEMINI_API_KEY` pool for heavy PDF/screenshot/log `analyze`, crawl summarization, `transcribe`, or background `deep-research`. Advisory only (never replaces `Reviewer` or `Audit`), and **never** send real watershed data or secrets via a free-tier key.
- **Skill routing (`docs/SKILL-ROUTING.md`):** Defaults to **one workflow + one domain skill** (not a hard 2-skill cap); score complexity with SNC (`0–6`), record `phase`, `work_type`, `ponytail`, comma-separated `skills:`, verified `skill_refs:`, and any `skill_reason:` in `tasks/<ID>.md`. Always retain `verification-before-completion`.
- **Context & Shared Knowledge:** Do not forward raw chat history between agents. Query **Understand-Anything (`.ua/`)** before deep code reads (workers receive scoped file lists or read-only MCP queries, never full JSON dumps). Only Claude CEO updates `.agents/memory/published/` and runs batch incremental `/understand` on `main`. Never turn on Ponytail `ultra` by default.

### Code hygiene & minimal `try/except` (`docs/ESLINT-CI-GUARDRAILS.md`)

- **Minimal `try/except`:** Allow `try/except` only at 4 core boundaries: (1) external I/O & config/file parsing (`TxtInOut`, CSV, `file.cio`), (2) explicit per-unit fault isolation at orchestrator/worker boundaries (`WorkingFolderManager`, `ScenarioBatch`, `RunLog`), (3) OS/process/signal/temp-file cleanup (`SWATRun`, `_backup_state`/`_restore_state`), and (4) edge library/UI error presentation. **Forbidden** in pure algorithmic/scoring/calibration logic (validate preconditions, use `.get()`, fail fast) and **forbidden in tests** (use `pytest.raises(...)`).
- **Zero dead code or speculative wrappers:** Reuse existing helpers (`swat_calib` core/io/scoring); reject unused imports/vars, unreachable branches, redundant `else` after `return`/`raise`, duplicate blocks, and unapproved `# noqa` / `# type: ignore` in feature diffs.
- **English function naming:** Start with a clear action verb (`get`, `fetch`, `create`, `update`, `calculate`, `validate`, `format`) or boolean prefix (`is`, `has`, `can`, `should`), use Python `snake_case`, avoid cryptic abbreviations or vague names (`handleData`, `doWork`), avoid repeating class/module prefixes, and match singular/plural consistently.

### Communication and session rules (`agm` 0.7.0 / `hc`)

- Send pointer (1–3 lines, no chat history): `agm send <terminal> --type GIAO|"BÁO CÁO"|LỖI|HỎI|CHẶN|ĐẠT|"CHƯA ĐẠT" --task <ID> "<1-3 lines>"` (English codes `ASSIGN|REPORT|ERROR|QUESTION|BLOCKED|PASS|FAIL` also accepted).
- Ask the user: `agm send user --type HỎI --task <ID> "<question>"`. Check inbox: `agm inbox --json`.
- Health, budget & `BRANCHES.md`: run `agm quota --refresh` and `agm sys --check` before dispatch; check delegated authority via `agm approval check`; update `BRANCHES.md` only via `agm branch set` / `agm_branch_update` (workers rejected; guard checks clean worktree, matching `head`, and `review=... @<sha>`).
- MCP scoping: managers/reviewers mount full `agm mcp` (10 tools + `skill://` resources); workers mount at most `agm mcp --role worker` (no `agm_spawn` or `agm_branch_update`).
- Context rotation (`docs/CONTEXT-ROTATION.md`): managed Claude CEO & Codex High sessions proactively call `agm rotate <terminal>` at **50%** (40% for long/heavy tasks; daemon `interactive_ctx_rotate = 50`); workers retain fallback `ctx_rotate = 70`. **Never run `agm kill` on Claude Code or Codex** — user-only with `y` confirmation.
- Terminal names (`agm` / `hc`): lowercase `a-z0-9_-`, max 32 chars (`arch`, `sparring`, `review`, `codex-mgr`, `argon-adv`, `docs-hyd`, `copilot-git`, `w-<id>-<n>`). Use lowercase task IDs when running via `agm`/`hc`.

### The `.agents/` notebook & shared memory

```
.agents/
  memory/
    published/          decisions.md, invariants.md, gotchas.md   (Claude CEO only)
    HANDOFF.md          <= 30 lines active session handoff         (Claude CEO only)
    inbox/              <ID>-<agent>.md proposals / conflicts     (Codex/agy; CEO deletes after triage)
  tasks/<ID>.md         spec: goal, files_allowed, tier, phase, ponytail, skills, skill_refs, verify
  log/<ID>.md           append-only work/audit/docs log + Long-term finding
  reviews/<ID>-<n>.md   review round n: PASS/FAIL, Đối tượng: HEAD <sha>, findings
  decisions/<ID>.md     design decisions, risks, harness tuning   (Architect / Manager / Argon)
  reports/<ID>.md       final branch report + quota/retro items   (Docs / Manager)
  templates/            copy these to start a file
```

*(Runtime-only dirs `.agents/handoff/` — auto-excluded via `git info/exclude` by `agm` — and `.agents/.runtime/` are never committed.)*

- **One writer per file.** Workers never edit `tasks/`, `memory/published/`, `.ua/`, or `BRANCHES.md`; they propose findings in `log/`.
- **Logs are append-only.** Correct by adding an entry, never by rewriting.
- **Commit early and small**, code/docs and the matching log entry together; messages start with `<ID>:` (docs updates use `<ID>: docs: ...`).
- **Durable content goes in files; messages are pointers** (1–3 lines, path to the file).

### Handoff check (every handoff)

1. `git status` is clean (including `.md` files).
2. `git diff --stat main...HEAD` and `git log --oneline main..HEAD` match `tasks/<ID>.md` scope and the "Files changed" list in `log/<ID>.md`, and touch neither `.agents/memory/published/` nor `.ua/` (non-CEO branches).
3. Auditor reruns the commands recorded in the log (`pytest tests/ -q`, `python -B scripts/lint_harness.py` if docs changed) and gets the same result.
4. Reviewer reads `tasks/<ID>.md`, `log/<ID>.md`, `git diff main...HEAD`, `.ua/` impact, and `.agents/memory/published/` (no worker chat history) and records `Đối tượng: HEAD <sha>`.
5. Docs Updater (`gemini-3.8-flash-medium` / `hydrogen-low`; `hydrogen-medium` for long architecture docs) commits affected doc edits, `.agents/reports/<ID>.md`, and `log/<ID>.md` on the branch before Manager hands off the final SHA to `copilot-git`.

### Release gate (in order)

Commit on the task branch → Audit `PASS ALL` (scripts/CI first) → *(optional: Sparring `agy` Opus High)* → Reviewer `PASS` (`agy` Hydrogen High / Neon High → Claude Opus escalation, OpenCode Pro fallback) → Docs & Report Update if affected → `copilot-git` merges exact final SHA into `main` & reruns Audit → CEO approves `.agents/memory/inbox/` into `published/`, updates `HANDOFF.md`, and runs batch incremental `/understand` when structure changed → **user approves the release** → verify on a real SWAT project. *(Post-session: Gemini Argon reviews major recurring issues to optimize the harness.)* A check that cannot run is reported with its reason, never as passed. Bots and workers never merge or release.

### Escalation

Use Sparring (`agy` Opus High) or `agy` Neon High before escalating routine reviews to Claude Code. Call the Architect (Claude Code) for structural changes, anything touching real data or security, a fix that failed twice (even after model-tier escalation), and before release. If it still fails after the Architect's diagnosis, stop and ask the user (`agm send user --type HỎI`).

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
