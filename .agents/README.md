# .agents/ — per-task notebook & shared memory (v4.2)

Committed together with the code on the working branch. Git records *what* changed; these
files record *why*, cross-task invariants, and *what was checked*. Rules: `AGENTS.md` →
"Agent team workflow"; full guide: `AGENTS-TUTORIAL.md` (v4.2) and `docs/AGM-TEAM.md`; skill routing
and brief format: `docs/SKILL-ROUTING.md`.

| Folder / File | Target | Writer | Content |
|---|---|---|---|
| `memory/published/` | `decisions.md`, `invariants.md`, `gotchas.md` | **Coordinator only** | Approved cross-task decisions, invariants, and gotchas |
| `memory/HANDOFF.md` | — | **Coordinator only** | `<= 30` lines of open session state |
| `memory/inbox/` | `<ID>-<agent>.md` | Codex / `agy` (coordinator deletes after triage) | Proposals (`proposal`) or memory conflicts (`conflict`) |
| `tasks/` | `<ID>.md` | Coordinator | Brief: machine-read fields, context, acceptance criteria |
| `log/` | `<ID>.md` | Worker / Auditor / Docs | Append-only entries, one per step or commit |
| `reviews/` | `<ID>-<n>.md` | Reviewer | Round n: `Đối tượng: HEAD <sha>`, `verdict:`, Blockers with `class:` |
| `decisions/` | `<ID>.md` | Coordinator | Decisions, risks, reasons, open-source comparisons |
| `reports/` | `<ID>.md` | Docs / Coordinator | Final branch report, quota and retro items |
| `templates/` | — | — | Copy a template to start a file |

Checks for these files (run from the repository root):

```bash
python -B templates/check_brief.py .agents/tasks/<ID>.md
python -B templates/check_review.py .agents/reviews/<ID>-<n>.md --expected-sha <sha> --require-pass
python -B templates/ratchet_report.py .agents/reviews --logs .agents/log
```

Files written before v4.2 (2026-12-24) use the older layout and do not pass these checks. Leave them as they are.

Also kept in `.agents/`: `bot.env` (non-secret git/worktree settings for wrapper scripts).
Not committed (see `.gitignore` and `git info/exclude`): `.agents/.runtime/` (bot scratch),
`.agents/locks/` (directory locks), `.agents/handoff/` (session rotation handoffs), and
`.wt/` (worktrees).

Task IDs: lowercase `a-z0-9_-`, at most 27 characters, so `w-<id>-<n>` stays within the 32-character
terminal limit. Branch: `feat/<ID>` or `fix/<ID>`. Commit messages start with `<ID>:`.

This repository is public: never write secrets, real watershed data or personal paths here.
