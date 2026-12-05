# Review <ID> — round <n>

- Đối tượng: HEAD <sha>
- Reviewer: <agy gemini-4-hydrogen-high (default) | agy gemini-4-neon-high (high-risk/Hydrogen-authored) | OpenCode opencode-go/deepseek-v4-pro (fallback) | Claude Opus High (escalation)>
- Sparring pre-review: none | <agy Opus High notes>
- Diff: `git diff main...<branch>` at <short hash>
- Inputs read: `tasks/<ID>.md`, `log/<ID>.md`, the diff, `.ua/` impact, `.agents/memory/published/` (no worker chat history)

## Verdict: PASS | FAIL | CONFLICT

## Findings

| # | Severity | Location | Problem | Fix |
|---|---|---|---|---|
| 1 | Critical / Major / Minor | `file.py:123` | ... | ... |

## Code hygiene & scope check
- Minimal `try/except` (core boundaries only, none in pure logic/tests), no dead/redundant code, English verb-first naming, no `# noqa`/`# type: ignore` bypasses: PASS | FAIL
- Files changed outside `tasks/<ID>.md` scope or touching `published/`/`.ua/`: none | list
- Changes not mentioned in the log: none | list
- Memory conflict / inbox proposal: none | `.agents/memory/inbox/<ID>-<agent>.md`
