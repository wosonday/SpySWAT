# Log <ID>

Append-only. Correct a mistake by adding a new entry below it. At most 300 words per entry.

<!--
Add these two lines only when they apply. The ratchet report counts every occurrence, so never write "none":
- friction: brief-ambiguous | wrong-tier | context-bloat | tool-error | gate-false-positive | missing-ref | skill-mismatch
- rework: <number of rounds>
-->

## YYYY-MM-DD HH:MM · <agent name and model> · step n/N
- Done: ...
- Files changed: `path/a.py`, `path/b.py`
- Checks: `python -m pytest tests/<file> -q` → N passed / M skipped / 0 failed
- skills_applied: tdd
- Decision: ... (reason)
- Not verified: ...
- Blocked / question: ...
- Long-term finding: none | <reusable decision, invariant or gotcha for the coordinator>
- Previous commit: <short hash>
