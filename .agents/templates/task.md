# <ID>: <short title>

<!--
Copy to .agents/tasks/<ID>.md, fill in, then run:
  python -B templates/check_brief.py .agents/tasks/<ID>.md
The gates read one "key: value" per line in the block below. Keep every list on one line, separated by
commas; never put a comment after a value; write exact file paths (no globs or braces).
- task id: lowercase a-z0-9_-, at most 27 characters
- snc: spread/novelty/centrality, each 0-2. Sum 0-1 with centrality 0 is nhanh; centrality 2, a hotspot or a
  sum of 4 or more is mạnh; anything else is vừa
- phase: planning | implementation | review-fix | docs | verification
- work_type: feature | bugfix | review-fix | mechanical | docs (mechanical work has no skills)
- ponytail: off or lite (coordinator), full (Codex and agy), compact (worker-fast); never ultra
- skills: names that `agm skills resolve` finds on this machine, normally one workflow and one domain skill
-->

```text
task_id: <ID>
branch: feat/<ID>
owner: worker-mid
snc: 1/1/0
tier: vừa
phase: implementation
work_type: feature
ponytail: full
skills: tdd
skill_refs: skill://tdd/SKILL.md
files_allowed: spyswat/<file>.py, tests/<test file>.py, .agents/log/<ID>.md
refs: AGENTS.md (key design rules <n>), .agents/memory/published/invariants.md
goal: <one sentence with a result the reviewer can check>
out_of_scope: Unrelated refactors.
verify: python -m pytest tests/<test file>.py -q
docs_impact: no
```

## Context
What the worker cannot see in the files: decisions, `file:line` of callers, known traps.

## Constraints
- Follow the key design rules and "Code hygiene" in `AGENTS.md`. Runtime messages in English.
- Do not modify `.agents/memory/published/`, `.ua/`, `BRANCHES.md` or lint/test/CI configuration.
- Anything outside `files_allowed`: propose it in `.agents/log/<ID>.md` instead.

## Acceptance criteria
- [ ] The commands in `verify:` pass; exact counts recorded in the log
- [ ] `python -B scripts/check_guardrails.py --base main --head HEAD --files-allowed .agents/tasks/<ID>.md --commit-prefix "<ID>:" --check-test-try --check-try-boundary` prints no finding
- [ ] `python -B scripts/lint_harness.py`: 0 errors (when `.md` files changed)

## Previous blockers (only when reworking)
- none
