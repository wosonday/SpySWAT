---
id: <ID>                    # lowercase a-z0-9_- (<= 27 chars) when spawning via agm/hc
branch: feat/<ID>
owner: worker-mid
tier: nhanh | vừa | mạnh    # SNC 0-6: nhanh/vừa -> deepseek-v4.1-flash (Go), mạnh -> deepseek-v4-pro / Codex
phase: implementation       # discovery | design | planning | implementation | review-fix | docs
work_type: feature          # feature | bugfix | review-fix | mechanical | docs
ponytail: compact           # lite/off (CEO) | full (Codex/agy impl/review) | compact (workers); never ultra
skills: <comma-separated; default 1 workflow + 1 domain per docs/SKILL-ROUTING.md>
skill_refs: <resolved runtime skill IDs, paths, or skill://<name>/SKILL.md URIs>
skill_reason: <required when adding >2 skills or overriding default>
docs_impact: yes | no       # yes -> lightweight agy docs (3.8-flash-medium / hydrogen-low) after Reviewer PASS
---

# <ID>: <short title>

## Goal
One or two sentences.

## Files in scope (`files_allowed`)
- `spyswat/...`
- `tests/...`
- `.agents/log/<ID>.md`

Anything else is out of scope: propose it in `.agents/log/<ID>.md` instead.

## Context refs
- `.ua/` targets / `.agents/memory/published/invariants.md`

## Constraints
- Follow the key design rules and minimal `try/except` / naming rules in `AGENTS.md` and `docs/ESLINT-CI-GUARDRAILS.md`.
- Runtime messages in English.
- Do not modify `.agents/memory/published/`, `.ua/`, or `BRANCHES.md`.

## Out of scope
- Unrelated refactors.

## Verify / Acceptance criteria
- [ ] `pytest tests/ -q`: all pass (record exact counts)
- [ ] `python -B scripts/lint_harness.py` (when `.md` files changed): 0 errors

## Previous blockers (only when reworking)
- none

## Report format
<= 300 words in `.agents/log/<ID>.md`: changes, files changed, checks run with PASS/FAIL counts, unverified items, `Long-term finding`.
