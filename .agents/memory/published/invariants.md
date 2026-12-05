# SpySWAT Shared Invariants (Published)

> **Owner:** Claude CEO only. Non-CEO branches must never edit this file; propose updates via `.agents/memory/inbox/<ID>-<agent>.md`.

Binding invariants live in `AGENTS.md` ("Key design rules" 1–12 and "Public repository rules"):
- Parameter keys always use `name.ext` (never bare `CN2`).
- Sequential runs use `CalibrationManager.run_once()` composed with `sandbox(names=...)`; `TxtInOut` is never left mutated.
- Parallel workers restore baseline inputs before each batch and run under `if __name__ == "__main__":` with picklable module-level callables.
- Metric directions come solely from `spyswat.swat_calib.analysis.statistics.METRIC_DIRECTIONS`.
- TxtInOut I/O uses `latin-1` with `newline=""` and atomic `os.replace`.
- Runtime messages and exceptions are English; never commit secrets, real watershed data, or personal machine paths.
