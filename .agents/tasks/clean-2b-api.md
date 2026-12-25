# clean-2b-api: Sensitivity, monthly periods, the sample and the log file do what the documents say

```text
task_id: clean-2b-api
branch: fix/clean-2b-api
owner: coordinator
snc: 2/1/1
tier: mạnh
phase: implementation
work_type: bugfix
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/swat_calib/analysis/sensitivity.py, spyswat/swat_calib/analysis/evaluate.py, spyswat/swat_calib/calibration/param_spec.py, spyswat/logger.py, docs/sample_run_single.py, tests/test_sensitivity.py, tests/test_evaluate.py, tests/test_samples.py, tests/test_logger.py, README.md, README_VI.md, CHANGELOG.md, .agents/tasks/clean-2b-api.md, .agents/log/clean-2b-api.md, .agents/reviews/clean-2b-api-1.md, .agents/reviews/clean-2b-api-2.md, .agents/reviews/clean-2b-api-3.md, .agents/reports/clean-2b-api.md
refs: docs/superpowers/plans/2026-12-24-source-cleanup.md (task 2b), docs/superpowers/specs/2026-12-24-source-audit.md (F12, F13, F15, F16), AGENTS.md (key design rules 2, 3, 8 and 12)
goal: The Morris ranking does not depend on units, the sensitivity methods take the ranges of calibration and a seed, monthly periods may end on the last simulated day, the sample runs to its end, and parallel runs use the chosen log file.
out_of_scope: every other finding of the audit, and the parts of plan task 2 (F7) in other files.
verify: python -m pytest tests/test_sensitivity.py tests/test_evaluate.py tests/test_samples.py tests/test_logger.py tests/test_calibration.py -q
docs_impact: yes
```

## Context

- The owner approved task 2b on 2026-12-25: a branch of its own, reviewed by `agy`, not pushed.
- The coordinator is the author, and the code starts from the trial of 2026-12-24, also written by Claude: the
  reviewer has to be `agy-gemini` or Codex.
- Two additions to the plan, found while reading the trial again:
  - SALib draws the confidence intervals with a seed of its own, and its Sobol analysis ignores the seed 0. Without
    passing the seed there too, `ci_95`, `S1_conf` and `ST_conf` differ between two runs with the same seed.
  - `parse_spec` refuses numpy numbers such as `np.int64`, which the sensitivity methods accept today.

## Constraints

- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Runtime messages in English.
- Synthetic projects only.

## Acceptance criteria

- [ ] All product tests pass on Windows with SALib installed; counts in the log
- [ ] `check_guardrails.py` as in `AGENTS.md` prints no finding
- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] Independent review by `agy-gemini` or Codex

## Previous blockers (only when reworking)

- none
