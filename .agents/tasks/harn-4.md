---
id: harn-4
branch: feat/harn-4
owner: ceo-acting
tier: vừa
phase: docs
work_type: docs
ponytail: lite
skills: verification-before-completion
skill_refs: verification-before-completion
docs_impact: no
---

# harn-4: Sync SpySWAT harness to team workflow v4.0

## Goal
Land the uncommitted v4.0 team-workflow harness sync (2026-12-05) on `feat/harn-4`: Understand-Anything (`.ua/`), Shared Memory (`.agents/memory/published/` & `inbox/`), Ponytail policy, `gemini-api` CLI offload docs, ESLint/CI guardrails, `agm` 0.7.0+/phase specs, updated OpenCode agent profiles, and expanded harness lint/tests.

## Authorization note
Acting Architect/CEO (Gemini 4 Neon High, replacing Claude Opus whose 7d quota is 93% used) with explicit user approval to commit the v4.0 harness sync and initialize `.agents/memory/published/{decisions,invariants,gotchas}.md` and `.agents/memory/inbox/.gitkeep`.

## Files in scope (`files_allowed`)
- `AGENTS.md`, `AGENTS-TUTORIAL.md`, `AGM-UPGRADE-SPEC.md`, `BOT-CEO.md`, `CLAUDE.md`, `HERDR-CORE-BOT.md`
- `.gitignore`, `.agents/README.md`, `.agents/bot.env`, `.agents/templates/{log,report,review,task}.md`
- `.agents/memory/inbox/.gitkeep`, `.agents/memory/published/{decisions,gotchas,invariants}.md`
- `.opencode/agents/{auditor,explore,reviewer,worker-fast,worker-mid,worker-strong}.md` (and deletion of `.opencode/agents/gitnexus-sync.md`)
- `docs/{AGM-0.4.0-GUIDE,AGY-GEMINI-OPUS,CLAUDE-ARCHITECT-CEO,CODEX-ENGINEERING,CONTEXT-ROTATION,COPILOT-GIT,ESLINT-CI-GUARDRAILS,GEMINI-API-CLI,HARNESS-LINT,OPENCODE-WORKERS-REVIEWER,README,SETUP-WINDOWS,SKILL-ROUTING,WINDOWS-AGENT-RUNTIME}.md`
- `docs/superpowers/plans/2026-11-23-skill-routing-plan.md`, `docs/superpowers/specs/{2026-11-23-skill-routing-design,2026-11-30-agm-phase2-workflow-design,2026-11-30-agm-phase3-skills-mcp-design,2026-11-30-agm-phase4-design}.md`
- `scripts/{harness_routing,lint_harness}.py`, `tests/{test_harness_routing,test_skill_routing}.py`
- `.agents/tasks/harn-4.md`, `.agents/log/harn-4.md`, `.agents/reviews/harn-4-*.md`

## Constraints
- No secrets, real watershed data, or personal machine paths (`C:\Users\...` or API keys).
- Do not modify any `spyswat/` product code.

## Out of scope
- `SCEN-CLEANUP-1` follow-up (deferred to `scen-cleanup-2`).
- Re-running full SWAT product suite (docs/harness-only branch).

## Verify / Acceptance criteria
- [ ] `python -B scripts/lint_harness.py` -> 0 errors
- [ ] `python -m pytest -q -p no:cacheprovider tests/test_harness_markdown.py tests/test_harness_routing.py tests/test_guardrail_examples.py tests/test_skill_routing.py` -> all pass
- [ ] `git diff --check main...HEAD` -> empty
- [ ] Independent review by `agy` `gemini-4-hydrogen-high` -> `PASS`

## Report format
<= 300 words in `.agents/log/harn-4.md`: changes, files changed, checks run with PASS/FAIL counts, unverified items, `Long-term finding`.
