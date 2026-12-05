# SpySWAT Technical Gotchas (Published)

> **Owner:** Claude CEO only. Non-CEO branches must never edit this file; propose updates via `.agents/memory/inbox/<ID>-<agent>.md`.

- **Windows runtime (`docs/WINDOWS-AGENT-RUNTIME.md`):** `opencode run` needs `$null | opencode run --standalone ...` in PowerShell to avoid stdin hangs; `agy -p --mode plan --sandbox` rejects shell commands and exits 0 empty if given no readable `REVIEW-INPUT.md` snapshot.
- **OpenCode permissions (`HARN-1`, `HARN-2`):** Read-only/scoped profiles must start with `"*": deny` + `execute: deny`; denying `execute` alone exposes ~30 plugin tools.
- **IDE auto-formatting:** Never commit black/isort reformatting diffs inside unrelated tasks.
- **Public repo CRLF:** Fixtures writing SWAT files on Windows must use `newline=""`.
