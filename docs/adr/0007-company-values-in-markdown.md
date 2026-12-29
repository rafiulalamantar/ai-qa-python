# ADR-0007: Company values in Markdown, Python only for locks

## Status
Accepted by the project owner (29 Dec 2026).

## Context
People who don't know Python should be able to adapt the framework to their company. Columns, priorities and results were fixed in the scripts.
At the same time, an instruction in a Markdown file can be forgotten by an AI, so it can't protect an approval.

## Decision
- How the AI works is in skills and agents. What a document looks like is in templates. Company values are in `docs/settings.md`.
- A script exists only if it proves something (locked, approved, unchanged) or does what Markdown can't do (Word, PDF, Excel).
- `bug_review.py` was removed. It mostly checked company-specific fields; its rules are now in the skill `/report-bug`.

## Consequences
- **Good:** another company changes only Markdown files.
- **Good:** wrong settings are reported in plain words.
- **Bad:** a bug report is no longer checked automatically, and nothing but the rule in the skill prevents a Jira ticket without an approval.
- **Bad:** a few names, such as `Approved`, `Pass` and `SRS ID`, can't be changed.

## Alternatives considered

| Option | Why not |
|---|---|
| Only Markdown, no scripts | Nobody would notice a changed approval or a changed locked SRS for sure |
| All values in the scripts | People without Python knowledge can't adapt it |
