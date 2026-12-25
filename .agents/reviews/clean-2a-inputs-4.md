# Review clean-1-readers and clean-2a-inputs — round 4 (Copilot CLI)

- Đối tượng: HEAD b7c8d347f99c59685b6f625f53450116f706a268
- verdict: PASS
- Reviewer: Copilot CLI, model `auto` (`mai-code-2-flash`), independent review session
- Inputs read: `BRIEF.md`, task and plan/log/audit files, complete `changes-*.patch`, `previous-review.md`, source and tests

## Findings

### Minor
- `source/output_manager.py:67-105`: `_split_monthly()` determines block size by the repeated first unit number. With only one subbasin or HRU, every row repeats that number, so it does not identify 12-month blocks and a valid monthly one-unit file can be refused. The existing monthly test uses three units.
- `source/test_working_folder.py:143-187`, `source/test_scenario_signature.py:62-98`: Equal-size, equal-mtime input replacement remains untested; the README documents this as a kept-statistics limitation and requires `overwrite=True` or a new session for that case.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: Real SWAT executables or real revision-670/695 output files
- Memory proposal: none

