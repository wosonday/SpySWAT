# Review harn-4 — round 1

- Đối tượng: HEAD 33125cf72eb888404cc08c8a0bbe9a2982baa243
- Reviewer: agy gemini-4-hydrogen-high
- Sparring pre-review: none
- Diff: git diff main...feat/harn-4 at 33125cf
- Inputs read: tasks/harn-4.md, log/harn-4.md, key diffs, .agents/memory/published/* (from scratch `REVIEW-INPUT.md`)

## Verdict: PASS

## Findings

| # | Severity | Location | Problem | Fix |
|---|---|---|---|---|
| 1 | Minor | `.agents/log/harn-4.md` (step 1/3) | Step 1/3 states `47 v4.0 harness files + .agents/tasks/harn-4.md, .agents/log/harn-4.md`, whereas commit `083db5d` and `git diff --stat main...HEAD` contain 46 changed files total. | Non-blocking; step 2/3 already records the accurate `46 files in 083db5d` count. |

## Code hygiene & scope check
- **Scope (`files_allowed`):** All 46 files in `git diff --stat main...HEAD` (`2374 insertions(+), 293 deletions(-)`) fall within `.agents/tasks/harn-4.md` `files_allowed`. Zero `spyswat/` product files were modified. (Three files listed in `files_allowed`—`docs/superpowers/plans/2026-11-23-skill-routing-plan.md`, `docs/superpowers/specs/2026-11-23-skill-routing-design.md`, and `tests/test_skill_routing.py`—are unmodified on this branch.)
- **Authorization for `.agents/memory/published/`:** `.agents/tasks/harn-4.md` (`owner: ceo-acting`) and `.agents/log/harn-4.md` document explicit user approval for Gemini 4 Neon High (acting Architect/CEO) to initialize `.agents/memory/published/{decisions,invariants,gotchas}.md` and `.agents/memory/inbox/.gitkeep`. `.opencode/agents/worker-{fast,mid,strong}.md` and `auditor.md` now enforce read-only protection of `.agents/memory/published/`, `.ua/`, and `BRANCHES.md` on non-CEO branches.
- **Code & test hygiene (`scripts/harness_routing.py`, `scripts/lint_harness.py`, `tests/test_harness_routing.py`):**
  - `CODE_HYGIENE` contract enforcement is wired into `CONTRACTS["ESLINT-CI-GUARDRAILS.md"]` and covered by 5 targeted tests (`POLICY004`, `POLICY005`, and canonical dict match).
  - `SECRET` regex in `scripts/harness_routing.py` extends redaction/detection to Google API keys (`AIza[0-9A-Za-z_-]{35}`), tested with synthetic `"AIza" + "X" * 35` without `try/except` in tests or lint bypasses (`# noqa`, `# type: ignore`).
  - `IGNORED` in `scripts/lint_harness.py` cleanly excludes `.venv-windows`, `.pytest_cache`, `.ruff_cache`, `outputs`, and `dist`, with test coverage.
- **Public-repo safety:** No real secrets, real watershed data, or personal machine paths appear in any inspected diff or document (`docs/GEMINI-API-CLI.md` uses `<YOUR_GEMINI_API_KEY>`, warns against sending `.env*` secrets or proprietary data on free-tier keys, and uses relative/placeholder paths; `docs/SETUP-WINDOWS.md` uses `%APPDATA%\herdr-core\templates\`).
- **Verification & review coverage note:** This review is strictly read-only based on `REVIEW-INPUT.md` (no shell commands run). Auditor results recorded in `.agents/log/harn-4.md` (`33125cf`) report `python -B scripts/lint_harness.py` (`Harness lint: 36 documents, 0 errors.`), `pytest` (`104 passed, 28 subtests passed in 8.05s`), and `git diff --check main...HEAD` (empty). Full diffs for files omitted from `REVIEW-INPUT.md` (`Key diffs` subset), such as the `agm` phase 2–4 specs and remaining root/guide docs, were not inline-inspected beyond the `git diff --stat` scope check and logged lint/test results.
