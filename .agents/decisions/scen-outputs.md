# Decision scen-outputs: how a batch names the outputs of other files

- Date: 2026-12-25 · Author: coordinator (Claude Opus 5.6)
- Status: form of the call approved by the owner on 2026-12-25

## Decision

- Call: `outputs={"rch": {"FLOW_OUTcms": [1, 3]}, "sub": {"WYLD": "all"}, "hru": {"ET": "all"}}`. The old form
  `{"FLOW_OUTcms": [1, 3]}` still means `output.rch`; both forms may stand in one dict.
- Inside the batch every request has one flat name: `FLOW_OUTcms` for `output.rch`, `sub.WYLD`, `hru.ET`, `sed.SED_OUTtons`
  for the others. The columns are `<name>@<number>`, so files and signatures of older batches stay valid.
- One CSV file per job, as before: all files of one run have the same dates, and `resume` checks one file.
- `BatchResult.series("WYLD")` finds the file itself; a name that is in several files needs `file="sub"`.
- Metrics stay with `output.rch`: observations are made at reaches.

## Rejected

- One CSV per output file: `resume` and the clean-up after a failure would have to follow several files per job.
- A second method beside `run()`: two ways to run the same batch.

## Risk

- `"all"` HRUs with daily print gives wide files. The owner chooses the numbers; a list keeps them small.
