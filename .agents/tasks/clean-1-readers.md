# clean-1-readers: Read every output file at its exact columns

```text
task_id: clean-1-readers
branch: fix/clean-1-readers
owner: coordinator
snc: 1/1/1
tier: vừa
phase: implementation
work_type: bugfix
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/swat_calib/utils/output_mapping_info.py, spyswat/swat_calib/io/mapping_output.py, spyswat/swat_calib/io/file_cio.py, spyswat/swat_calib/core/output_manager.py, tests/test_output_layouts.py, tests/test_outputs.py, tests/test_scenarios.py, README.md, README_VI.md, CHANGELOG.md, .agents/tasks/clean-1-readers.md, .agents/log/clean-1-readers.md, .agents/reviews/clean-1-readers-1.md, .agents/reviews/clean-1-readers-2.md, .agents/reports/clean-1-readers.md
refs: docs/superpowers/plans/2026-12-24-source-cleanup.md (task 1), docs/superpowers/specs/2026-12-24-source-audit.md (F1), AGENTS.md (key design rules 6 and 9)
goal: read_rch, read_sub, read_hru and read_sed return the value of the asked variable for the layouts of revisions 670 and 695, or raise an error that names the file and the line.
out_of_scope: Parallel runs (clean-2a-inputs), watout.dat, yearly print, unmarked try blocks in other files.
verify: python -m pytest tests/test_output_layouts.py tests/test_outputs.py tests/test_scenarios.py -q
docs_impact: yes
```

## Context

- The owner approved the change on 2026-12-25, with the answer yes to Q4 of the audit: monthly `read_sub` and
  `read_hru` drop the yearly and average annual rows, as `read_rch` does.
- The owner asked this session to write the code, so the coordinator is the author. The code starts from the trial of
  2026-12-24, also written by Claude: the reviewer has to be `agy-gemini` or Codex.
- Users register their own column tables in `OutputFileReader.MAPPING_CLASSES`. Such a table may state another width
  of the reach number, has no `dtype`, and may leave out the reach number.

## Constraints

- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Runtime messages in English.
- Synthetic lines only, laid out by the Fortran formats inside the SWAT program.

## Acceptance criteria

- [ ] All product tests pass on Windows; counts in the log
- [ ] `check_guardrails.py` as in `AGENTS.md` prints no finding
- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] Independent review by `agy-gemini` or Codex

## Previous blockers (only when reworking)

- none
