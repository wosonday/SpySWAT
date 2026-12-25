# Review clean-2c-gwno3 — round 2

- Đối tượng: HEAD 624b5115ee6dc21f6726ed0d33d8517a9122901a
- verdict: PASS
- Reviewer: Gemini (Antigravity)
- Inputs read: `.agents/tasks/clean-2c-gwno3.md`, `.agents/log/clean-2c-gwno3.md`, `changes.patch`, `since-round-1.patch`, `previous-review.md`, `source/*`, and `swat-source/*` (no worker chat history)

## Findings

All five Blockers from round 1 are fixed and verified, and `SubbasinMapping` (`LATNO3` at `195-205`, `GWNO3` at `205-215`, and columns 1–18) matches `swat-source/subday.f:67-84,134`, `swat-source/subaa.f:62-79,110`, `swat-source/header.f:64-73`, and `swat-source/headout.f:188`.

### Minor
- `scripts/check_real_project.py:229-239`: In `send_child_output_to`, `saved = os.dup(1), os.dup(2)` runs outside the `try...finally` block; if `open(path, "ab")` raises `OSError`, the two duplicated file descriptors are not closed before `main()` catches the exception.
- `scripts/check_real_project.py:277,311`: `find_reason_not_to_start` calls `any(args.work.iterdir())` outside `main()`'s `try...except` boundary, so an unreadable `--work` directory would raise `PermissionError` to stderr rather than returning exit code `2`.
- `tests/test_check_real_project.py:137-143`: `test_hru_numbers_may_touch` checks only the identifier regex rather than an end-to-end run with `OutputFileReader`, `test_split_numbers` covers `width=10` only (not `width=12` for adjacent 12-star fields in `output.rch`), and no test has the fake SWAT runner emit output to verify `send_child_output_to` writes to `swat.log` instead of the screen.

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none
- Changes missing from the log: none
- What this review did not cover: Runtime execution of `pytest` or `scripts/check_real_project.py` (read-only review); repository files not included in `source/` (such as `tests/test_outputs.py`, `spyswat/swat_calib/io/readers.py`, and `spyswat/swat_calib/core/workingFolder_manager.py`). Note also from `swat-source/hruaa.f:302,314` that SWAT rev 692 writes the trailing average-annual `output.hru` block with `i7` for `HRU` (format `1001`) while `hruday.f:542` uses `i5`; that affects SpySWAT's `OutputFileReader` / `_split_monthly` on monthly `output.hru`, which `check_real_project.py` would accurately surface as a problem.
- Memory proposal: none
