# harn-5: Sync the team harness to workflow v4.2 and plan the source cleanup

```text
task_id: harn-5
branch: feat/harn-5
owner: coordinator
snc: 2/0/0
tier: vừa
phase: docs
work_type: docs
ponytail: lite
skills: none
skill_refs: none
files_allowed: .agents/README.md, .agents/log/harn-5.md, .agents/reports/harn-5.md, .agents/reviews/harn-5-1.md, .agents/reviews/harn-5-2.md, .agents/reviews/harn-5-3.md, .agents/reviews/harn-5-4.md, .agents/tasks/harn-5.md, .agents/templates/decision.md, .agents/templates/log.md, .agents/templates/report.md, .agents/templates/review.md, .agents/templates/task.md, .gitattributes, .gitignore, .opencode/agents/auditor.md, .opencode/agents/explore.md, .opencode/agents/reviewer.md, .opencode/agents/worker-fast.md, .opencode/agents/worker-mid.md, .opencode/agents/worker-strong.md, AGENTS-TUTORIAL.md, AGENTS.md, AGM-UPGRADE-SPEC.md, BOT-CEO.md, CHANGELOG.md, CLAUDE.md, HERDR-CORE-BOT.md, README.md, README_VI.md, archive/superpowers/agm-release-history.md, archive/superpowers/plans/2026-11-20-model-routing-plan.md, archive/superpowers/plans/2026-11-22-agm-mcp-branch-phase1.md, archive/superpowers/plans/2026-11-23-skill-routing-plan.md, archive/superpowers/specs/2026-11-20-model-routing-design.md, archive/superpowers/specs/2026-11-23-skill-routing-design.md, archive/superpowers/specs/2026-11-30-agm-phase2-workflow-design.md, archive/superpowers/specs/2026-11-30-agm-phase3-skills-mcp-design.md, archive/superpowers/specs/2026-11-30-agm-phase4-design.md, archive/superpowers/specs/2026-12-08-agm-ready-verdict-and-lock-spec.md, docs/AGM-0.4.0-GUIDE.md, docs/AGM-TEAM.md, docs/AGY-GEMINI-OPUS.md, docs/CLAUDE-ARCHITECT-CEO.md, docs/CODEX-ENGINEERING.md, docs/CONTEXT-ROTATION.md, docs/COPILOT-GIT.md, docs/DIRECT-MODE.md, docs/ESLINT-CI-GUARDRAILS.md, docs/GEMINI-API-CLI.md, docs/HARNESS-LINT.md, docs/NVIDIA-BACKGROUND.md, docs/OPENCODE-WORKERS-REVIEWER.md, docs/README.md, docs/SETUP-WINDOWS.md, docs/SKILL-ROUTING.md, docs/VERIFICATION-LAYERS.md, docs/WINDOWS-AGENT-RUNTIME.md, docs/superpowers/plans/2026-11-20-model-routing-plan.md, docs/superpowers/plans/2026-11-22-agm-mcp-branch-phase1.md, docs/superpowers/plans/2026-11-23-skill-routing-plan.md, docs/superpowers/plans/2026-12-24-source-cleanup.md, docs/superpowers/specs/2026-11-20-model-routing-design.md, docs/superpowers/specs/2026-11-23-skill-routing-design.md, docs/superpowers/specs/2026-11-30-agm-phase2-workflow-design.md, docs/superpowers/specs/2026-11-30-agm-phase3-skills-mcp-design.md, docs/superpowers/specs/2026-11-30-agm-phase4-design.md, docs/superpowers/specs/2026-12-24-source-audit.md, pyproject.toml, scripts/agm_run.sh, scripts/check_guardrails.py, scripts/codex_profiles.py, scripts/harness_routing.py, scripts/lint_harness.py, scripts/wsl_agent.sh, templates/AGENTS.md, templates/check_brief.py, templates/check_review.py, templates/ratchet_report.py, tests/test_codex_profiles.py, tests/test_guardrail_examples.py, tests/test_harness_routing.py, tests/test_snc.py, tests/test_templates.py, tests/test_verification_layers.py, tests/test_wsl_agent_impl.py
refs: AGENTS.md (Agent team workflow, Public repository rules), CLAUDE.md, .agents/tasks/harn-4.md
goal: The mirrored harness files equal the shared harness at ef1f60c, the project files describe workflow v4.2, and a source audit with a cleanup plan is ready for the owner's decisions.
out_of_scope: Any change in spyswat/ or in a product test; carrying out the cleanup plan.
verify: python -B scripts/lint_harness.py && python -m pytest tests/ -q
docs_impact: yes
```

## Context

- Source: the shared harness repository, `main` at `ef1f60c` (2026-12-21, tutorial v4.2, `agm` 0.12.0).
- Same approach as `harn-4`: mirrored files are copied unchanged, project files are adapted by hand.
- The harness moved its design history to `archive/superpowers/`; this repository follows it.
- `scripts/agm_run.sh` is the one deliberate difference: the source holds a personal Windows path, so the
  copy finds `agm.exe` on `PATH` or through `AGM_EXE`.

## Constraints

- Public repository rules: no secrets, no watershed data, no personal paths in new files.
- The harness `README.md`, its map, its Obsidian folder and its `.gitattributes` are not copied.

## Acceptance criteria

- [ ] `python -B scripts/lint_harness.py`: 0 errors
- [ ] `python -m pytest tests/ -q`: 0 failed; the count equals the one in `AGENTS.md`
- [ ] Mirrored files equal the source, `scripts/agm_run.sh` excepted
- [ ] `git diff HEAD -- spyswat` is empty
- [ ] `check_guardrails.py` with `--allow-config-change`: no finding outside the mirrored harness files
      (the gate script itself and `pyproject.toml` are part of this change)
- [ ] Independent review by `agy-gemini` or Codex (the sync was written by Claude)

## Previous blockers (only when reworking)

- none
