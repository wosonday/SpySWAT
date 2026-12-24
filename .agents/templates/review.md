# Review <ID> — round <n>

<!--
Check with: python -B templates/check_review.py .agents/reviews/<ID>-<n>.md --expected-sha <sha> --require-pass
Every Blocker needs a class: try-except-scope | try-except-in-tests | silent-catch-or-bare-except |
dead-code-and-unused | redundant-abstraction | function-naming-intent | function-naming-consistency |
lint-bypass-directives | spec | security | scope | concurrency | other
Add "- severity: high" or "- severity: critical" right below the class when it applies.
Add "- required_skills: <csv>" below the verdict only on FAIL, when the fix needs a skill.
-->

- Đối tượng: HEAD <sha>
- verdict: <PASS, FAIL or CONFLICT>
- Reviewer: <model and session; not the family that wrote the code>
- Inputs read: `tasks/<ID>.md`, `log/<ID>.md`, `git diff main...HEAD`, callers and tests (no worker chat history)

## Findings

### Blocker 1: <title>
- class: <tag>
- Location: `file.py:123`
- Problem: ...
- Fix: ...

### Minor
- `file.py:45`: ...

## Scope and hygiene
- Files outside `files_allowed`, `published/` or `.ua/` touched: none | list
- Changes missing from the log: none | list
- What this review did not cover: ...
- Memory proposal: none | `.agents/memory/inbox/<ID>-<agent>.md`
