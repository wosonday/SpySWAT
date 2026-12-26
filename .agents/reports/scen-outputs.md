# Report scen-outputs

- Branch: `feat/scen-outputs`, reviewed at `c7f95a2644a680a89847414c779127cb6094574b`; merged into `main` as `ed40eba` by
  Copilot CLI at the owner's request. Audit on `main`: 960 passed, 5 skipped, 0 failed.
- Review: `agy` `gemini-4-hydrogen-high`, rounds 1 (91fd66b) and 2 PASS.

## What changed

- One call of `project.scenarios()` runs SWAT in parallel and extracts output.rch, sub, hru and sed:
  `outputs={"rch": {"FLOW_OUTcms": [1]}, "sub": {"WYLD": "all"}}`; `series("WYLD")` returns the table for the analysis.
- Wrong names, yearly print and monthly output.sed stop before SWAT starts. Rows whose dates do not fit `file.cio` fail the job.
- The old form for output.rch and older result folders still work.
- Withdrawn: the defect of monthly `read_hru` reported in clean-2c-gwno3 does not exist.

## Checks

| Check | Result |
|---|---|
| `tests/test_scenario_outputs.py`, new | 28 passed |
| `tests/test_scenarios.py`, unchanged | 38 passed |
| All other product tests, at 91fd66b | 706 passed, 5 skipped, 0 failed |
| 16 parallel runs with child processes, against single runs | 140,256 values equal |
| Guardrails, harness lint | 0 violations, 0 errors |

## Open

- Not tried on a real SWAT project.
- Tables of all HRUs by day are large; a stream needs two to three times the size of the file in memory while it reads.
