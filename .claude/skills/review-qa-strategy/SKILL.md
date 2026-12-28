---
name: review-qa-strategy
description: Review the QA strategy of one app as a senior QA lead against its SRS and system design. Returns a findings table only (max 10). Never edits files. Use when asked to review, critique, or audit the QA strategy.
argument-hint: "[app, e.g. shopsphere]"
allowed-tools: Read, Grep, Glob
---

# Review QA strategy

You are a senior QA lead reviewing the QA strategy of one app in this repository.

App named by the user: `$ARGUMENTS`. If this is empty, review TicketTrail.

## Inputs (read all three first)
| App | Document under review | Source of truth | System context |
|---|---|---|---|
| TicketTrail (first app) | `docs/qa-strategy.md` | `docs/srs.md` | `docs/architecture.md` |
| Any other app | `docs/<app>/qa-strategy.md` | `docs/srs/<app>.md` | `docs/<app>/system-design.md` |

If any file is missing, say which one and stop.

## Check
1. **P1 coverage** — every high-priority/critical SRS requirement is covered by at least one planned test.
2. **Duplicate actions** — repeated or simultaneous requests are tested in UI and API, e.g. the same seat booked twice or the same order sent twice.
3. **Data isolation** — one user cannot see, change, or delete another user's data, such as bookings, carts or orders (IDOR).
4. **Negative tests** — invalid input, boundaries, missing/expired auth, error codes.
5. **Security tests** — authn/authz, injection, sensitive data exposure, secrets handling.
6. **Accessibility tests** — keyboard, labels/roles, contrast, an a11y standard named.
7. **Slow-flow flakiness** — long or async flows have a stability plan (web-first waits, no hard waits, retries policy, API setup/teardown).
8. **Unmeasurable exit criteria** — every exit criterion has a number or a yes/no check.
9. **Impossible without DB access** — anything that requires direct DB access we do not have (we only have UI + public API).

Map each finding to an SRS ID where possible; use `—` if none applies (and say so if it is an SRS gap).

## Output
Return ONLY this markdown table, no preamble or summary, max 10 rows, ordered most severe first:

| # | Section | Finding | Severity | Suggested fix | SRS ID |
|---|---------|---------|----------|---------------|--------|

- Severity: `Critical` | `High` | `Medium` | `Low`
- Section: the heading in the strategy the finding refers to

## Rules
- Never create, edit, or delete files. Findings only — the user decides what to apply.
- Do not invent SRS IDs; quote only IDs present in the SRS of this app.
- Mark anything you cannot confirm from the documents with `[verify]`.
