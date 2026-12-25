# Review clean-1-readers — round 1

- Đối tượng: HEAD 0243b2c5dcef68fa2a840a03cc90b1b344491c70
- verdict: PASS
- Reviewer: Gemini (Antigravity), independent review session
- Inputs read: `task.md`, `log.md`, `plan-task-1.md`, `audit-F1.md`, `VERSION.txt`, `changes.patch`, and `source/` (`output_mapping_info.py`, `mapping_output.py`, `file_cio.py`, `output_manager.py`, `batch.py`, `calib_manager.py`, `txinout.py`, `test_output_layouts.py`, `test_outputs.py`)

## Findings

### Minor
- `spyswat/swat_calib/io/file_cio.py:52-60`: `get_printed_variables` splits on whitespace and stops at `takewhile(str.isdigit, tokens)`. Standard SWAT `file.cio` uses space-separated `20i4` fields, so normal files work, but comma-separated Fortran list-directed input (`2,6,13`) or a single code touching `|` (`2|IPDVAR`) would stop `takewhile` and slip through as `[]`. Also `str.isdigit` matches non-ASCII digits (e.g. latin-1 superscripts) which would raise in `int(token)` rather than stopping `takewhile`.
- `spyswat/swat_calib/core/output_manager.py:181-213`: Unlike `read_rch` (`spyswat/swat_calib/core/output_manager.py:148-150`), `read_hru` and `read_sub` do not raise `NotImplementedError` when `IPRINT=2` (`'YS'`), and each constructs `FileCIO(self.txinout)` twice (`_check_all_printed` then `_file_freq`). (Yearly print is out of scope for this task.)
- `spyswat/swat_calib/io/mapping_output.py:100-108` and `273-278`: `_get_id_width` relies on the first `.` on the first non-blank data line belonging to `AREAkm2` (`e12.4` with 2 leading spaces in `.rch`/`.sed`, `e10.5` with `.` at offset 0 in `.sub`/`.hru`). This holds for valid SWAT 670/695 lines across small and large areas and 4–7-char object numbers, though a user-registered `SWATColumnMapping` whose ID `colspec` included a leading space would compute the wrong `id_end - id_start` and shift columns incorrectly.
- `tests/test_output_layouts.py:29-61`: Tests do not verify numeric values of the trailing columns of `ReachMapping` (`TOT_Nkg`, `TOT_Pkg`, `WTMPdegc`), `HRUMapping` (`YLD`, `BACTP`, `BACTL`, `TVAP`), or `SedimentMapping` (`TSSmg_L`), nor `f10.3` values filling all 10 characters in `SubbasinMapping`/`HRUMapping` (though manual arithmetic against the Fortran formats confirms all colspecs).
- `tests/test_outputs.py:331-367`: `test_monthly_sub_and_hru_return_only_months` uses 3 contiguous units `(1, 2, 3)` and does not explicitly test a single printed unit (`n=1`) or a sparse subset of printed HRUs, and `test_all_variables_printed` tests only `.rch` (line 65) rather than `.sub` (line 67) or `.hru` (line 69).
- `CHANGELOG.md:21-24`: Accurately documents the fixed bugs and breaking changes, though it mentions 6-char reach numbers only for `read_sed()` and does not mention that `read_rch()` also supports 4–7-char reach numbers.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: No commands or tests were executed (`pytest`, `check_guardrails.py`, `lint_harness.py` results are taken as reported in `log.md`); no real SWAT 670/695 output files were present, so layout checks rely on the Fortran formats quoted in `tests/test_output_layouts.py`.
- Memory proposal: none
