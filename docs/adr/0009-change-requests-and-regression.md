# ADR-0009: Change requests are linked, and the regression comes from the links

## Status
Accepted by the project owner (29 Dec 2026).

## Context
New SRS files and change requests arrive all the time. Documents, test cases and tests grow. A locked SRS never changes, so it must be clear which old
rule is still valid, and which tests to run, change or delete.

## Decision
- A change request is a new SRS file. Its column Related says `replaces`, `removes`, `extends` or `depends on` with the old ID.
- A requirement is valid until a **locked** SRS replaces or removes it.
- `scripts/regression.py` reads these links and shows the impact. It changes nothing; the owner decides what is retired or deleted.
- Three levels: impacted tests for each change, `p1` before a merge, everything before a release.

The steps are in [docs/workflow.md, section 6](../workflow.md#6-new-business-change-requests-and-regression).

## Consequences
- **Good:** the old SRS stays as proof of what was agreed, and the list of valid rules is never out of date.
- **Good:** no second list to maintain. The links are part of the reviewed and locked SRS.
- **Bad:** a missing link is not found by the script. `/review-srs` compares the meaning, and the full run before a release is the safety net.
- **Bad:** to read all rules of an app, you need several SRS files. `regression.py current` shows the IDs and titles in one place.

## Alternatives considered

| Option | Why not |
|---|---|
| Change the old SRS and raise its version | Breaks the lock, and nobody sees what was agreed before |
| A traceability matrix that is written by hand | Is out of date after a few changes |
| Always run everything | Slow for manual cases, and it does not say which tests are wrong now |
| A folder of tests per SRS version | The same code several times, and every fix is needed in all copies |
