# CLAUDE.md

Claude Code reads this file; Codex and OpenCode read `AGENTS.md`. The project rules and the
binding team-workflow summary live in `AGENTS.md`, imported here so both stay in one place:

@AGENTS.md

## Claude Code specifics

- **Primary role for Claude (conserve quota, Ponytail `lite`/`off`):** **Architect** (Opus 5.5 extra effort, or
  Fable 5.2) — read-only on source code; writes `.agents/decisions/` and is the **sole writer**
  for `.agents/memory/published/` (`decisions.md`, `invariants.md`, `gotchas.md`),
  `.agents/memory/HANDOFF.md`, and batch incremental `/understand` updates to `.ua/`. Never enable
  Ponytail `ultra` by default. This is the **only** regular Claude Code session (in optional
  multi-lane mode, 1 BOT-CEO per lane per `BOT-CEO.md`).
- **Escalation-only Reviewer:** Default review uses `agy` Gemini 4 Hydrogen High (`--mode plan --sandbox`,
  `REVIEW-INPUT.md`); hard analysis or Hydrogen-authored code goes to Gemini 4 Neon High (`agy`);
  OpenCode `opencode-go/deepseek-v4-pro` is the fallback (user decision 2026-11-24). Claude Code Opus 5.5
  (high effort) is opened as Reviewer **only** when Neon cannot resolve high-risk changes (security,
  real data, format/schema migrations, major architecture) or after 2 consecutive `FAIL`s; writes
  `.agents/reviews/` and `.agents/memory/inbox/`.
- **Communication & lifecycle (`agm` 0.7.0):**
  - Send to another agent: `agm send <terminal> --type GIAO|"BÁO CÁO"|LỖI|HỎI|CHẶN|ĐẠT|"CHƯA ĐẠT" --task <ID> "<1-3 lines>"`
  - Ask the user: `agm send user --type HỎI --task <ID> "<question>"`
  - Check inbox / health / branch: `agm inbox --json`, `agm sys --check`, `agm approval check <action>`, `agm branch get|set`
  - Mount full `agm mcp` (10 tools + `skill://` resources) for manager/reviewer; workers mount at most `agm mcp --role worker` (no `agm_spawn` or `agm_branch_update`).
  - Context rotation (`docs/CONTEXT-ROTATION.md`): proactively call `agm rotate <terminal>` at **50%** (40% for heavy tasks; `interactive_ctx_rotate = 50`). Never run `agm kill` on Claude or Codex sessions (user-only).
- **AI budget (v4.0):** as Architect/BOT-CEO, allocate per task and keep a review/rework
  reserve; check Go in its console and `agm quota --refresh` before dispatch; never enable Extra Usage.
  Offload heavy PDF/screenshot/log analysis or external `deep-research` to `gemini-api`
  (`docs/GEMINI-API-CLI.md`, separate `GEMINI_API_KEY` pool; never send real data/secrets on free tier).
  Model guide: `docs/CLAUDE-ARCHITECT-CEO.md`.
- **Skill routing (`docs/SKILL-ROUTING.md`):** default to **one workflow + one domain skill** (not a hard cap;
  keep `verification-before-completion` and client-mandated workflows). Record `phase`, `work_type`,
  `ponytail`, `skills:`, `skill_refs:`, and any `skill_reason:`.
- **When one Claude session plays every role** (no Codex/OpenCode/`agy`/`copilot` available),
  follow the roles in order: write `tasks/<ID>.md`, implement (minimal `try/except` at 4 core boundaries
  only, banned in tests), log, run the audit commands, review the diff against the task, update
  affected docs, then write `reports/<ID>.md`. Say so in the report.
- **Commits and pushes** only when the user asks. The repository is public: apply the
  public repository rules in `AGENTS.md` before every commit.
