# ADR-0008: File names with type, Jira number and running number

## Status
Accepted by the project owner (29 Dec 2026).

## Decision
Files that belong to one SRS are named `TYPE_JIRA-NUMBER_001`, for example `SRS_QA-1023_001.md` and `TC_QA-1023_001_transfer.md`. All rules are in
[docs/workflow.md](../workflow.md). Documents about the whole app keep their plain names.

## Consequences
- **Good:** a file name shows what it is and which SRS it belongs to. A search for `QA-1023` finds everything.
- **Good:** a change with the same Jira number is possible: it gets the number `002`.
- **Bad:** the name does not show the app. The folder and the title of the SRS do.

## Alternatives considered

| Option | Why not |
|---|---|
| App and Jira number, `bank-qa-1023.md` | Does not show the type, and has no number for a second SRS |
| The key also for the documents of the app | One system design per SRS would say the same thing several times |
