# CLAUDE.md

Claude Code reads this file; Codex, OpenCode and `agy` read `AGENTS.md`. The project rules and the
binding team-workflow summary live in `AGENTS.md`, imported here so both stay in one place:

@AGENTS.md

## Claude Code specifics

- **Default role: Coordinator / Architect** (Opus with extra effort, or Fable 5.2; Ponytail `off`/`lite`).
  Read-only on product source. Writes `.agents/tasks/` and `.agents/decisions/`, and is the **sole
  publisher** of `.agents/memory/published/` (`decisions.md`, `invariants.md`, `gotchas.md`),
  `.agents/memory/HANDOFF.md` and batch `/understand` updates to `.ua/`, unless the user names another
  coordinator for the session. This is the only regular Claude Code session. Model guide:
  `docs/CLAUDE-ARCHITECT-CEO.md`.
- **Reviewer only as the last escalation** (user decision 2026-11-24): `agy` Hydrogen High, then Neon High,
  then read-only Codex come first. Claude Opus reviews only when they cannot resolve a high-risk change
  (security, real data, format or schema migration, major architecture) or after 2 failed rounds; it writes
  `.agents/reviews/` and `.agents/memory/inbox/`. Claude never reviews Claude-authored code, including code
  written through `agy-3p`.
- **`agm` 0.12.0:**
  - Send to another agent: `agm send <terminal> --type ASSIGN|REPORT|ERROR|QUESTION|BLOCKED|PASS|FAIL --task <ID> "<1-3 lines>"`
  - Ask the user: `agm send user --type QUESTION --task <ID> "<question>"`
  - Check inbox / health / approvals / branch: `agm inbox --json`, `agm sys --check`, `agm approval check <action>`, `agm branch get|set`
  - Mount full `agm mcp` for the coordinator and reviewers; workers mount at most
    `agm mcp --role worker --skills <csv>`.
  - Context rotation (`docs/CONTEXT-ROTATION.md`): call `agm rotate <own-terminal>` at **50%** (40% for heavy
    tasks). Never run `agm kill` on Claude or Codex sessions (user-only).
- **AI budget:** run `agm quota --refresh` and `agm quota --account wsl --refresh` before each dispatch, keep a
  reserve for review and rework, and never enable Extra Usage. Offload long PDFs, screenshots, logs and
  external research to `gemini-api` (`docs/GEMINI-API-CLI.md`, separate `GEMINI_API_KEY` pool; never send
  real data or secrets on the free tier).
- **Skill routing (`docs/SKILL-ROUTING.md`):** default to **one workflow + one domain skill** (not a hard cap;
  keep `verification-before-completion` and client-mandated workflows). Record `phase`, `work_type`,
  `ponytail`, `skills:`, `skill_refs:` and any `skill_reason:` in the brief, then run
  `python -B templates/check_brief.py .agents/tasks/<ID>.md`.
- **When one Claude session plays every role** (no Codex, OpenCode or `agy` available), follow the roles in
  order: write `tasks/<ID>.md`, implement, log, run the gates, review the diff against the task, update
  affected docs, then write `reports/<ID>.md`. Say in the report that no independent review ran.
- **Commits and pushes** only when the user asks. The repository is public: apply the
  public repository rules in `AGENTS.md` before every commit.
