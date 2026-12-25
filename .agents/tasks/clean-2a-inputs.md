# clean-2a-inputs: Parallel runs and resumed sessions see changed input files

```text
task_id: clean-2a-inputs
branch: fix/clean-2a-inputs
owner: coordinator
snc: 2/1/1
tier: mạnh
phase: implementation
work_type: bugfix
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/swat_calib/core/workingFolder_manager.py, spyswat/swat_calib/core/run_state.py, spyswat/swat_calib/calibration/calib_manager.py, spyswat/swat_calib/scenarios/signature.py, spyswat/swat_calib/scenarios/batch.py, spyswat/swat_project.py, tests/test_working_folder.py, tests/test_scenario_signature.py, tests/test_facade_resume.py, README.md, README_VI.md, CHANGELOG.md, .agents/tasks/clean-2a-inputs.md, .agents/log/clean-2a-inputs.md, .agents/reviews/clean-2a-inputs-1.md, .agents/reviews/clean-2a-inputs-2.md, .agents/reviews/clean-2a-inputs-3.md, .agents/reviews/clean-2a-inputs-4.md, .agents/reports/clean-2a-inputs.md
refs: docs/superpowers/plans/2026-12-24-source-cleanup.md (task 2a), docs/superpowers/specs/2026-12-24-source-audit.md (F11, F14), AGENTS.md (key design rules 4, 5 and 9)
goal: A reused worker folder and a resumed session never use other inputs than TxtInOut holds now, and a SWAT run in between does not count as a change.
out_of_scope: Morris, SALib and the other sensitivity changes of the trial (task 2b), and every other finding of the audit.
verify: python -m pytest tests/test_working_folder.py tests/test_scenario_signature.py tests/test_facade_resume.py tests/test_scenarios.py -q
docs_impact: yes
```

## Context

- The owner approved F11 on 2026-12-25. F14 belongs to the same task of the plan: both need one list of the files that
  SWAT itself writes.
- The branch starts from `fix/clean-1-readers`; the gate uses that branch as its base.
- The coordinator is the author, and the code starts from the trial of 2026-12-24, also written by Claude: the
  reviewer has to be `agy-gemini` or Codex.
- Sessions and scenario batches stored by 0.3.2 must still resume.

## Constraints

- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Runtime messages in English.
- Synthetic folders only.

## Acceptance criteria

- [ ] All product tests pass on Windows; counts in the log
- [ ] `check_guardrails.py` as in `AGENTS.md` prints no finding
- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] Independent review by `agy-gemini` or Codex

## Previous blockers (only when reworking)

- none
