# scen-outputs: scenarios extract output.sub, output.hru and output.sed too

```text
task_id: scen-outputs
branch: feat/scen-outputs
owner: coordinator
snc: 1/1/1
tier: vừa
phase: implementation
work_type: feature
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/swat_calib/scenarios/batch.py, spyswat/swat_calib/scenarios/outputs.py, spyswat/swat_project.py, tests/test_scenario_outputs.py, docs/sample_run_scenarios.py, README.md, README_VI.md, ARCHITECTURE.md, CHANGELOG.md, .agents/tasks/scen-outputs.md, .agents/decisions/scen-outputs.md, .agents/log/scen-outputs.md, .agents/log/clean-2c-gwno3.md, .agents/reviews/scen-outputs-1.md, .agents/reviews/scen-outputs-2.md, .agents/reviews/scen-outputs-3.md, .agents/reports/scen-outputs.md, .agents/reports/clean-2c-gwno3.md
refs: .agents/decisions/scen-outputs.md, spyswat/swat_calib/scenarios/batch.py, AGENTS.md (key design rules)
goal: one call of project.scenarios runs swat.exe in parallel and returns tables of output.rch, sub, hru and sed.
out_of_scope: metrics for sub, hru and sed; output.sed with monthly print; yearly print; run_parallel; calibration.
verify: python -m pytest tests/test_scenario_outputs.py tests/test_scenarios.py tests/test_outputs.py -q
docs_impact: yes
```

## Context

- The owner runs `swat.exe` in many parallel streams and then extracts and analyses the outputs; approved on 2026-12-25.
- `ScenarioBatch` reads `output.rch` only: `outputs={"WYLD": [1]}` fails after SWAT has run, with "Column not in mapping".
- The coordinator is the author: the reviewer has to be `agy-gemini` or Codex.

## Constraints

- `outputs={"FLOW_OUTcms": [1]}`, the column names in `series/<job>.csv` and `resume=True` on older results stay as they are.
- Wrong names and impossible requests raise before SWAT starts. No date may be attached to a row of another date.
- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Synthetic data only.

## Acceptance criteria

- [ ] Existing tests of `tests/test_scenarios.py` pass unchanged
- [ ] All product tests pass on Windows with SALib installed; counts in the log
- [ ] `check_guardrails.py` as in `AGENTS.md` prints no finding; `lint_harness.py`: 0 errors
- [ ] Independent review by `agy-gemini` or Codex

## Previous blockers (only when reworking)

- none
