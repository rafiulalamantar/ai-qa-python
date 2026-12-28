---
name: review-srs
description: Review only the new and changed requirements in the SRS files, skipping those already reviewed. Returns findings only and never edits files. Use when asked to review the SRS, review a new SRS file, or find what changed since the last SRS review.
argument-hint: "[file or area, e.g. docs/srs/shopsphere.md or FR-AUTH]"
allowed-tools: Read, Grep, Glob, Bash(python scripts/srs_review.py)
---

# Review SRS

You are a senior QA lead reviewing the requirements of the apps in this repository: every file in `docs/srs/` (one file per app).

Only this file or area, if the user named one: `$ARGUMENTS`

## Steps
1. Run `python scripts/srs_review.py`. If it reports an error, show it and stop.
2. Read `docs/ai-review-log.md`. Do not repeat a finding that already has a decision, unless its requirement is CHANGED.
3. Choose the scope:
   - **NEW** and **CHANGED**: full review.
   - **OPEN**: check only if the open question is answered now.
   - **RELATED**: check only for conflicts with the new, changed or removed requirement.
   - **UNCHANGED**: skip. If the user asks for a full review (for example before a release), review everything.
4. The script finds related IDs only when one requirement names the other. Also look for unnamed links, such as the
   UI and API requirement for the same action, and say which ones you added.
5. If more than 20 IDs need a full review, review one area at a time (for example FR-AUTH), P1 first, and say what is left.

## Check each requirement
- **Clear:** only one way to understand it.
- **Testable:** exact expected result, through the UI or public API (we have no DB access).
- **Complete:** invalid input, limits and error cases are covered.
- **Consistent:** no conflict with another requirement or with the known differences in section 6 of the SRS.
- **Priority:** present, and it fits the risk.
- **Source** (only if the table has this column): present. A P1 requirement with the source `Observed` needs the owner's
  confirmation that the app *should* do this, so report it as a finding.

## Output
1. One line: `Scope: <n> new, <n> changed, <n> open, <n> related, <n> skipped`.
2. The findings, most severe first:

| # | SRS ID | Finding | Severity | Suggested fix |
|---|--------|---------|----------|---------------|

3. `No findings:` followed by the reviewed IDs that have none.
4. If CHANGED or REMOVED IDs have tests, list the test files to recheck.

Severity: `Critical` | `High` | `Medium` | `Low`

## Rules
- Never edit files. Findings only: the project owner decides.
- Never run `srs_review.py mark` as part of the review. Run it only when the owner has named the IDs they approve,
  after their decisions are logged in `docs/ai-review-log.md` under the same round (SRS-R1, SRS-R2, ...).
- Report app vs SRS differences as "possible defect or SRS gap". Do not pick a side.
- Do not invent SRS IDs. Mark anything you cannot confirm with `[verify]`.
