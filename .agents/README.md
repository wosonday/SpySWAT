# .agents/ — per-task notebook & shared memory (v4.0)

Committed together with the code on the working branch. Git records *what* changed; these
files record *why*, cross-task invariants, and *what was checked*. Rules: `AGENTS.md` →
"Agent team workflow"; full guide: `AGENTS-TUTORIAL.md` (v4.0) and `HERDR-CORE-BOT.md` at the
repository root, optional multi-lane scaling in `BOT-CEO.md`, skill routing in
`docs/SKILL-ROUTING.md`, code hygiene in `docs/ESLINT-CI-GUARDRAILS.md`, and per-model guides
in `docs/`.

| Folder / File | Target | Writer | Content |
|---|---|---|---|
| `memory/published/` | `decisions.md`, `invariants.md`, `gotchas.md` | **Claude CEO only** | Approved cross-task ADRs, invariants, and gotchas |
| `memory/HANDOFF.md` | — | **Claude CEO only** | `<= 30` lines active session state |
| `memory/inbox/` | `<ID>-<agent>.md` | Codex / `agy` (CEO deletes after triage) | Proposals (`proposal`) or memory conflicts (`conflict`) |
| `tasks/` | `<ID>.md` | Manager / Architect | Goal, `files_allowed`, `tier`, `phase`, `work_type`, `ponytail`, `skills`, `skill_refs`, `verify` |
| `log/` | `<ID>.md` | Worker / Auditor / Docs Updater | Append-only entries, one per step / commit + `Long-term finding` |
| `reviews/` | `<ID>-<n>.md` | Reviewer / Sparring | Review round n: PASS / FAIL, `Đối tượng: HEAD <sha>`, findings |
| `decisions/` | `<ID>.md` | Architect / Manager / Gemini Argon | Decisions, risks, reasons, harness tuning |
| `reports/` | `<ID>.md` | Docs Updater / Manager | Final branch report + quota/retro items |
| `templates/` | — | — | Copy a template to start a file |

Also kept in `.agents/`: `bot.env` (non-secret git/worktree settings for wrapper scripts).
Not committed (see `.gitignore` and `git info/exclude`): `.agents/.runtime/` (bot scratch),
`.agents/locks/` (directory locks), `.agents/handoff/` (session rotation handoffs), and
`.wt/` (worktrees).

Task IDs: short `<AREA>-<n>` (or lowercase `a-z0-9_-`, max 27 chars, when spawning via
`agm`/`hc` so `w-<id>-<n>` stays within the 32-char lowercase terminal limit). Branch:
`feat/<ID>` or `fix/<ID>`. Commit messages start with `<ID>:`.

This repository is public: never write secrets, real watershed data or personal paths here.
