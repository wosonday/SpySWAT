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
