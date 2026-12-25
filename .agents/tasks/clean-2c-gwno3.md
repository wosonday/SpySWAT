# clean-2c-gwno3: read_sub returns the groundwater nitrate, and a script checks a real project

```text
task_id: clean-2c-gwno3
branch: fix/clean-2c-gwno3
owner: coordinator
snc: 1/1/1
tier: vừa
phase: implementation
work_type: bugfix
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/swat_calib/utils/output_mapping_info.py, scripts/check_real_project.py, tests/test_check_real_project.py, tests/test_output_layouts.py, pyproject.toml, README.md, README_VI.md, CHANGELOG.md, .agents/tasks/clean-2c-gwno3.md, .agents/log/clean-2c-gwno3.md, .agents/reviews/clean-2c-gwno3-1.md, .agents/reviews/clean-2c-gwno3-2.md, .agents/reviews/clean-2c-gwno3-3.md, .agents/reports/clean-2c-gwno3.md
refs: spyswat/swat_calib/utils/output_mapping_info.py, AGENTS.md (gate order, step 8; public repository rules)
goal: read_sub("GWNO3") returns GWNO3, LATNO3 is a column of its own, and the owner can compare SpySWAT with SWAT on a real project without showing any data.
out_of_scope: columns 19 to 24 of output.sub, partial years in get_date_range, every other finding of the audit.
verify: python -m pytest tests/test_check_real_project.py tests/test_output_layouts.py tests/test_outputs.py -q
docs_impact: yes
```

## Context

- The owner approved this on 2026-12-25: a branch of its own, reviewed by `agy`, not pushed.
- `output.sub` of SWAT 2012: `subday.f` prints `sub_latq`, `sub_latno3`, `sub_gwno3` as variables 16, 17 and 18, and
  `header.f` names them `LAT Q(mm)`, `LATNO3kg/h`, `GWNO3kg/ha`. SpySWAT 0.3.2 reads variable 17 as `GWNO3`.
- The older test of `GWNO3` took its expected value from the table of the library, so it could not see this.
- The coordinator is the author: the reviewer has to be `agy-gemini` or Codex.

## Constraints

- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Runtime messages in English.
- The screen output of the script holds no value and no path of the owner's project.
- Synthetic projects only.

## Acceptance criteria

- [ ] All product tests pass on Windows with SALib installed; counts in the log
- [ ] `check_guardrails.py` as in `AGENTS.md` prints no finding
- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] Independent review by `agy-gemini` or Codex

## Previous blockers (only when reworking)

- none
