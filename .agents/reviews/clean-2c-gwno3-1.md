# Review clean-2c-gwno3 — round 1

- Đối tượng: HEAD 6f299a25c4adc3d89ef812835ecae878ccfd277e
- verdict: FAIL
- required_skills: tdd
- Reviewer: Gemini (Antigravity)
- Inputs read: `tasks/clean-2c-gwno3.md`, `log/clean-2c-gwno3.md`, `git diff main...HEAD`, `source/*`, and `swat-source/*` (no worker chat history)

## Findings

### Blocker 1: Five-digit `SUB` in `output.hru` breaks identifier matching and reports a false problem
- class: spec
- Location: `scripts/check_real_project.py:33-34`
- Problem: In SWAT's `output.hru` format `(a4,i5,1x,a5,a4,i5,1x,i4,1x,i4,e10.5,...)`, `GIS` occupies columns 9–19 and `SUB` occupies columns 19–24 with no separator space. For a valid line with a 5-digit subbasin number (e.g. `SUB = 10000`, `"AGRR    9 00007000210000    0    3.15968E+01..."`), `OutputFileReader` reads `GIS=70002` and `SUB=10000` correctly using fixed-width slices, but `_FILES["output.hru"]` requires `\s+` between `GIS` and `SUB`, so `id_pattern.match(line)` returns `None`, `read_raw` raises `ValueError`, and the script exits `1` with `PROBLEM  output.hru: could not be read`.
- Fix: Change `\s+` between `GIS` and `SUB` in `_FILES["output.hru"]` to match fixed-width columns or `\s*` when `GIS` is 9 digits / `SUB` is 5 digits (or slice the fixed identifier columns directly instead of `\s+`).

### Blocker 2: `split_numbers` merges adjacent `**********` fields or `**********` touching a number, shifting columns
- class: spec
- Location: `scripts/check_real_project.py:67-82`
- Problem: In `output.rch`, `ReachMapping` leaves 23 columns between `MINP_OUTkg` and `TOT_Nkg` unread (`spyswat/swat_calib/utils/output_mapping_info.py:90-95`). On a valid `output.rch` line where two adjacent unread fields overflow to `"************************"` (24 consecutive asterisks) followed by `TOT_Nkg=1.0`, `TOT_Pkg=2.0`, `WTMPdegc=15.0`, `OutputFileReader` skips the unread columns and reads `TOT_Nkg`, `TOT_Pkg`, and `WTMPdegc` accurately. `split_numbers` treats `"************************"` as one whitespace-delimited token with `token.count(".") == 0`, emitting a single `NaN` instead of two and shifting every subsequent column left by 1, causing `check_real_project.py` to falsely report `PROBLEM  output.rch: values of TOT_Nkg, TOT_Pkg, WTMPdegc` and exit `1`. Similarly, a `**********` touching a number with one decimal point (e.g. `"**********-1234.567"` or `"123456.789**********"`) has `token.count(".") == 1` and collapses both fields into a single `NaN`.
- Fix: Split `**********` runs by the file's field width (10 for `output.sub`/`output.hru`, 12 for `output.rch`/`output.sed`) or extract fixed-width slices in `read_raw` using the column positions from the header line instead of whitespace splitting.

### Blocker 3: Missing outputs, size-skipped outputs, and uncompared columns still report OK and exit 0
- class: spec
- Location: `scripts/check_real_project.py:171-205`, `scripts/check_real_project.py:284-296`
- Problem: When `--no-run` is passed on a `TxtInOut` folder with no output files (only `file.cio`), or when all existing outputs exceed `--max-mb`, every file in `_FILES` is `SKIPPED` and zero outputs are verified, yet `main()` prints `Result: SpySWAT reads the same as SWAT wrote.` and exits `0`. Likewise, if `find_variable` fails to find columns in a header (leaving them in `missing`), `check_output` still calls `report.ok(f"{name}: values of {compared} columns agree")` and exits `0` without checking the uncompared columns.
- Fix: Track how many output files were actually checked; return a failure/non-zero status (or refuse to print `"Result: SpySWAT reads the same as SWAT wrote."`) when zero files were verified or when mapped SpySWAT columns could not be matched to the SWAT header.

### Blocker 4: Yearly print (`IPRINT=2`) falsely reports `PROBLEM` for all outputs
- class: spec
- Location: `scripts/check_real_project.py:178-206`
- Problem: On a valid SWAT project with `IPRINT = 2` (`freq == "YS"`), `OutputFileManager.read_rch` (`spyswat/swat_calib/core/output_manager.py:137-139`) intentionally raises `NotImplementedError`, which `check_output` catches and reports as `PROBLEM  output.rch: could not be read (NotImplementedError, see details.txt)` instead of skipping it like `output.sed` for non-daily runs. For `output.sub` and `output.hru`, `read_sub` and `read_hru` (`spyswat/swat_calib/core/output_manager.py:169-197`) return the yearly rows plus the trailing average-annual row without stripping it, so `check_dates` fails on row count and on comparing `MON` (the year, e.g. `2000`) against `dates.dayofyear` (`1`), exiting `1` even for a correct project.
- Fix: Either skip yearly print (`freq == "YS"`) in `check_output` with `report.skipped(...)` matching `output.sed` on non-daily print, or handle `YS` explicitly in `OutputFileManager` and `check_dates`.

### Blocker 5: Uncaught exceptions outside `try...except` can leak the owner's `TxtInOut` path and values to stderr
- class: security
- severity: high
- Location: `scripts/check_real_project.py:178`, `scripts/check_real_project.py:202`, `scripts/check_real_project.py:283`
- Problem: `SWATProject(folder, work / "parallel", exe)` at `scripts/check_real_project.py:283`, `project.FileCIO.get_iprint()` at `scripts/check_real_project.py:178`, and `check_dates(...)` at `scripts/check_real_project.py:202` run outside any `try...except` boundary. Under `--no-run`, `folder` is the owner's `--txtinout` path. If `file.cio` has an invalid `IPRINT` code (e.g. `3`), `FileCIO.get_iprint()` (`spyswat/swat_calib/io/file_cio.py:166-170`) raises `ValueError(f"Unknown IPRINT code {iprint} in {self.file_path}; ...")`, and Python prints the raw path (`<txtinout>/file.cio`) and value directly to stderr on the screen.
- Fix: Wrap `SWATProject(...)`, `get_iprint()`, `select_months(...)`, and `check_dates(...)` in `# boundary: ui` exception handling that writes `str(exc)` only to `details.txt` and prints only `type(exc).__name__` to the screen.

### Minor
- `scripts/check_real_project.py:97-102`: `find_variable` matches by `startswith(wanted)` and picks the shortest header name. If a variable is missing from a file's header, `find_variable` can match a different variable sharing the prefix (e.g. `SNO` matching `SNOFALLmm`, `GW_Q` matching `GW_Q_Dmm`), and `LATQ` matches both `LATQGENmm` and `LATQCNTmm` with equal plain length 9, relying on list order.
- `scripts/check_real_project.py:33-34, 85-94`: `read_header` uses a fixed `width = 10` for `output.hru`, whereas `BACTP` and `BACTL` data columns are 11 characters wide (`spyswat/swat_calib/utils/output_mapping_info.py:259-262`, `tests/test_check_real_project.py:76`). If a real `output.hru` header formats `BACTPct` and `BACTLPct` as 11 characters, columns from `BACTL` through `TVAP` will be mis-sliced.
- `scripts/check_real_project.py:280-292`: `os.chdir(work)` and `logging.disable(logging.CRITICAL)` are not guarded with `try...finally`, leaving global logging disabled and cwd changed if an exception interrupts `main()`.
- `scripts/check_real_project.py:250-258`: `find_reason_not_to_start` checks `args.work.exists()`, which is `False` for a broken symlink, so `work.mkdir(parents=True, exist_ok=True)` raises `FileExistsError` instead of returning exit code `2`.
- `README.md:1150-1160`, `README_VI.md:1115-1125`, `CHANGELOG.md:27-28`: The READMEs state the script "compares every value that SpySWAT reads", but `watout.dat` (`OutputFileManager.read_watout` / `WatoutMapping`) is not checked and `--max-mb` skips large files; `CHANGELOG.md:27-28` says "its results show no value and no path" without mentioning `details.txt`.
- `tests/test_check_real_project.py:66-78, 109, 152-182`: `write_outputs` only exercises 2 units, 1 year (`NYSKIP=0`), small positive numbers, and 10-char `HRU_NAMES` headers; `test_the_screen_shows_no_value_and_no_path` only checks `capsys.readouterr().out` (ignoring `stderr`); and no tests cover 5-digit IDs, touching `**********`, `IPRINT=2`, `NYSKIP > 0`, missing/uncompared columns, `--work` inside `--txtinout`, or swapping `LATNO3`/`GWNO3` in `check_real_project.py`.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: `README.md`, `README_VI.md`, and `CHANGELOG.md` are modified in the diff but not mentioned in `.agents/log/clean-2c-gwno3.md`
- What this review did not cover: Direct verification of `SubbasinMapping` (`LATNO3`, `GWNO3`, and the remaining columns) against `swat-source/subday.f` and `swat-source/header.f`, because all 8 files in `swat-source/` (`header.f`, `headout.f`, `hruaa.f`, `hruday.f`, `rchaa.f`, `rchday.f`, `subaa.f`, `subday.f`) are empty (0 bytes) in this review folder; runtime execution of tests or `check_real_project.py`; repository files not present in `source/` (e.g., `txinout.py`, `swat_run.py`, `readers.py`, `workingFolder_manager.py`, `tests/test_outputs.py`).
- Memory proposal: none
