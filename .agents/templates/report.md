# Report <ID>

- Branch: `<branch>` · commits: `git log --oneline main..<branch>`
- Who: <role → session / model>, including model or session switches

## Changed
- ...

## Checks
- `python -m pytest tests/ -q` → N passed / M skipped / 0 failed (Windows)
- `check_guardrails.py`: no finding | list
- `git status`: clean

## Verdicts
- Auditor (scripts): PASS | FAIL
- Reviewer: PASS (round n, <model>, HEAD <sha>)
- Docs update: none | <updated docs + commit SHA>
- Merge into `main`: <merged SHA> | pending
- Shared memory (coordinator): pending | done

## Quota and model usage
- Sources, allocations, actual tokens: ...

## Retro
- Repeated blockers or friction to turn into a script or test: none | ...

## Not verified
- ...

## Remaining work
- ...
