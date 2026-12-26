# Log scen-outputs

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

## 2026-12-25 · Claude Code (Opus 5.6), coordinator as author · step 1/1
- Done: `project.scenarios()` extracts output.rch, sub, hru and sed; new module `scenarios/outputs.py` checks the request before SWAT
  starts and builds the table of a run; every file is read once. `series()` and `to_csv()` take `file=`.
- New checks for all four files, output.rch included: the same numbers for every date, and MON fits the dates of `file.cio`.
- `_prepare_dispatch` deletes the output.sub, hru and sed of the job before: only output.rch is checked for its age.
- Checks: new tests 17 failed / 3 passed before, 20 passed after. `tests/test_scenarios.py`, unchanged: 38 passed.
- Whole flow with child processes in place of SWAT: 2 scenarios x 8 parameter sets on 4 streams, 140,256 values equal single runs.
- 61 MB of `output.hru`: 1.0 s and 243 MB of memory; written into the READMEs.
- Correction of clean-2c-gwno3: there is no defect in monthly `read_hru`. `readfile.f` fills `ipdvas` when no variable is selected,
  so `hruaa.f` always takes format 1000 (i5); format 1001 (i7) is never used. A new test covers monthly output.hru.
- skills_applied: tdd
- Not verified: no real SWAT project.
- Long-term finding: before a FORMAT statement counts as evidence, follow the condition that selects it.
- Previous commit: beb0b6f

## 2026-12-25 · Claude Code (Opus 5.6) · review round 1, small fixes
- `agy` `gemini-4-hydrogen-high` at 91fd66b: PASS, no Blocker. It confirmed the withdrawal about format 1001.
- Done: yearly print stops before SWAT starts, for all files; a file without rows gets a clear message (both tests failed before);
  tests for a skipped year, `Scenario.cio` with IPRINT, one subbasin, changed numbers, a variable given twice.
- No change: floats and booleans as numbers behave as before this branch; memory: 243 MB is the whole process, about 90 MB of it
  Python and pandas; registered mappings with a dot in a name do not exist.
- Files changed besides those named above: `swat_project.py` (docstring), `ARCHITECTURE.md`, `CHANGELOG.md`, both READMEs, the sample.
- Checks: `tests/test_scenario_outputs.py` 28 passed, `tests/test_scenarios.py` (unchanged) 38 passed; all other product tests at
  91fd66b 706 passed / 5 skipped / 0 failed.
- Long-term finding: check the settings that make a long run useless before the run.
- Previous commit: 91fd66b

## 2026-12-26 · Claude Code (Opus 5.6) · merge and audit on main
- `agy` `gemini-4-hydrogen-high` round 2 at c7f95a2: PASS. Copilot CLI merged the branch at the owner's request: ed40eba. The
  tree of `main` equals the branch (56a15c6).
- Full suite on `main`, Windows, Python 3.12, SALib installed → 960 passed / 5 skipped / 0 failed, the two clock tests of
  `tests/test_scenarios.py` included. Guardrails: 0 violations. Harness lint: 0 errors.
- The owner approved the push of `main`; no tag, no release.
- Long-term finding: none
