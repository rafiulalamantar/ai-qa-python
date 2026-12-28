# Prompts used in this project

**This is a history, not a guide.** To test your own app, copy the prompts in [prompts/](prompts/) instead.
The prompts below are quoted as they were typed, so they use the file names of that time. On 28 Dec 2026 the TicketTrail files moved:
`docs/srs.md` → `docs/srs/tickettrail.md`, `docs/architecture.md` → `docs/tickettrail/system-design.md`, and `docs/design/`,
`docs/qa-strategy.md`, `docs/test-plan.md` and `docs/traceability.md` → `docs/tickettrail/` (extra documents are in its `extra/` folder).

These are the prompts from the Claude Code session, in order, worded for the Python version of the project. Shell commands run with `!` and answers
to multiple-choice questions are listed in short notes; their output is not repeated. No credentials appear here.
The earlier system-design prompt is in [docs/tickettrail/extra/system-design-prompt.md](docs/tickettrail/extra/system-design-prompt.md).

---

## 1. Architecture: first attempt

```
/architecture-designer
```
Note: no arguments; interrupted by the user before any file was written.

## 2. Architecture: test automation plan and ADR

```
/architecture-designer Read CLAUDE.md, docs/srs.md and docs/architecture.md.
Plan the test automation architecture. Do not write code yet.
1. Folder structure (tree)
2. Auth strategy: token via API once (session fixture), reused by API tests;
   UI login only in login tests, storage_state for other UI tests
3. Test data: create bookings via API, cancel them in teardown;
   avoid seat conflicts between parallel workers
4. Handling slow async flows, dialogs and pagination without hard waits
5. Traceability: how each test references an SRS ID
6. At least 3 framework options with pros/cons and a recommendation
7. GitHub Actions outline (secrets for TT_EMAIL / TT_PASSWORD)
8. Top 5 risks of this plan and mitigations
Then write docs/adr/0001-playwright-python-pom.md (status: Accepted).
```
Result: plan approved; `docs/adr/0001-playwright-python-pom.md` written.

## 3. Design review: compliance matrix

```
Act as a design reviewer. Check docs/architecture.md, docs/design/data-model.md,
docs/design/interfaces.md and docs/adr/ against docs/srs.md.
Return a compliance matrix:
SRS ID | Covered by (design element) | Status (Compliant / Partial / Missing / Conflict) |
Evidence | Action
Cover every P1 functional, API and non-functional requirement.
Then list design elements that no requirement asks for (gold plating).
Do NOT edit any file.
```

## 4. Design review: decisions, log and fixes

```
My decisions: <ID> fix design: <how>, <ID> accept as is: <reason>, ...
1. Save the matrix with my decisions as docs/design/compliance-review.md
2. Log every Partial, Missing or Conflict row in docs/ai-review-log.md
   as Round "DESIGN-R1"
3. Apply only the design fixes I accepted, and show me the diff
```
Note: the placeholders were not filled in; Claude proposed defaults.

## 5. Accepting the proposed defaults

```
defaults OK
```
Result: `docs/design/compliance-review.md` and `docs/ai-review-log.md` (DESIGN-R1) created; architecture, data model,
interfaces and ADR-0001 updated.

## 6. Implementation: framework, page objects and first tests

```
Implement the approved plan:
- auth session fixture that logs in via API and saves the token / storage_state
- src/api/api_client.py (login, list_events, get_seats, create_booking, cancel_booking)
- page objects: LoginPage, EventsPage, EventDetailsPage, MyTicketsPage
- tests/ui/auth/test_login.py: FR-AUTH-01, 02, 03, 04
- tests/api/test_auth.py: API-01, API-02 (no token, bad token)
Use type hints + docstrings. Every test name starts with its SRS ID.
Run python -m pytest and report.
If a test fails, check the real app. Never weaken an assertion just to
make it pass - report SRS vs app differences instead.
```
Note: stopped because `.env` held the shared demo account.

## 7–14. Fixing the test account in `.env`

```
.env file is updated now. Please go with implementation
```
```
yes, start
```
Note: Claude wrote the code while `.env` still held the demo account; tests that need an account were blocked by the
guard in `src/utils/env.py`.
```
.env updated with my own account, run the suite
```
Note: the user then ran a `sed` command to set `TT_EMAIL`, and a command-line check of `.env` (twice).
```
.env fixed, run the suite
```
```
done
```
```
option 1, I'll register a new account
```

## 15. Running the suite on the new account

```
.env updated with new account, run the suite
```
Result for the Python suite (27 Dec 2026): 17 passed, 1 skipped, 1 expected failure. The same in 3 spaced runs in a row
(the login rate limit is 10 per window).

## 16. QA strategy v1

```
Using CLAUDE.md, docs/srs.md, docs/architecture.md and docs/adr/,
write docs/qa-strategy.md v1:
Objective, Scope in/out (by SRS section), Test levels and types with tool and % share,
Risk-based priority table: feature | impact | likelihood | P1-P3 | SRS IDs
(registration, login, events/pagination, seat map and seat checks, booking,
double submit, My Tickets, cancellation, data isolation, API auth),
Environments and test data, measurable Entry/Exit criteria, Defect management,
Metrics, Tools, Risks to testing.
Constraints: 2 weeks, 1-2 testers, own sandbox account, no DB access,
intentionally slow flows. Specific to TicketTrail. Max 2 pages.
```
Note: the user chose "Back up v2, then write v1", so the approved v2 was kept as `docs/qa-strategy-v2-approved.md`.

## 17. QA strategy review

```
/review-qa-strategy Act as a senior QA lead reviewing a junior engineer's QA strategy.
Review docs/qa-strategy.md against docs/srs.md and docs/architecture.md.
Return only: # | Section | Finding | Severity | Suggested fix | SRS ID
Check: P1 SRS requirements with no planned coverage, seat conflicts and
double booking, negative/boundary/security tests (no token, expired token,
other user's booking), accessibility (NFR-A11Y), flakiness from slow flows,
exit criteria that can't be measured, anything impossible without DB access.
Max 10 findings, highest severity first. Do NOT edit any file.
```

## 18. Applying review findings

```
Apply findings 1, 4, 5 and 6 and log as STRATEGY-R2
```
Result: `docs/qa-strategy.md` is now v1.1; STRATEGY-R2 logged in `docs/ai-review-log.md`.

## 19. Strategy v2, commit and README

```
My decisions on your findings:
#1 Accepted, #2 Rejected: <reason>, #3 Accepted with change: <change>, ...
1. Add each finding to docs/ai-review-log.md:
   # | Round | Document | Finding | Severity | Decision | Reason
2. Update docs/qa-strategy.md to v2 with ONLY the accepted changes
3. Show me the diff, then commit: "docs: QA strategy v2 after AI review"
4. Add a README section on how to run the tests; make sure .env is not tracked
```
Note: the placeholders were not filled in, and the folder is not a git repository. Waiting for decisions, approval
for `git init`, and the v2 naming choice.

## 20. This file

```
write all prompt in prompt.md file
```

## 21. SRS review tracking (28 Dec 2026)

```
my confusion this. if i review all my SRS and use multiple srs at a time if previously srs are there how the framwork
understand that previously this is already reviewd. think as Principle SQA Engineer
```
Result: `scripts/srs_review.py`, `docs/srs-review-status.md` and the `/review-srs` skill.

## 22. ShopSphere: the full flow for a second app (28 Dec 2026)

The owner answered each step with one short message. The next step started only after that.

| Step | Prompt | Result |
|---|---|---|
| New SRS | `nope for new branch i need new srs and full flow`, then the address of the app and "Stop after each step" | `docs/srs/shopsphere.md` |
| SRS review | `yes` (run `/review-srs` on the draft) | Rounds SRS-R1 to SRS-R4 |
| Decisions | `apply all and mark SRS-R1 as reviewed` (the same for SRS-R2) | `docs/ai-review-log.md`, `docs/srs-review-status.md` |
| System design | `apply all, mark SRS-R3 and SRS-R4 as reviewed, start system design` | `docs/shopsphere/system-design.md` |
| Test architecture | `approve, use one account per worker, start architecture` | `docs/shopsphere/test-architecture.md`, ADR-0002, ADR-0003 |
| QA strategy | `approve all, start QA strategy` | `docs/shopsphere/qa-strategy.md` |
| Strategy review | `approve, mark SRS-R5, run the review` | Round SHOP-STRATEGY-R1, by the `qa-strategy-reviewer` agent |
| Test plan | `apply all, update the SRS, start test plan` | `docs/shopsphere/test-plan.md` |
| Tests, batches 0 and 1 | `approve, rules are correct, use GitHub Issues, start batch 0 and 1` | `tests/api/shop/` (accounts) |
| Tests, batch 2 | `start batch 2 when the runs pass` | `tests/api/shop/` (products, cart, orders, security) |

## 23. Generic framework (28 Dec 2026)

```
need to make generic readme and all md files. i want to change repo to name its ai-qa-python. is it possible?
```
Result: one folder per app in `docs/`, a README about the framework only, a guide for each example app, and reusable prompts in `prompts/`.

## 24. Review of the whole framework (28 Dec 2026)

```
Act as Principle AI QA Engineer. Please go through this repo and share your findings which need to improve. if i accept this improvement then we will work intonew branch
```
```
okay thats fine. but the framework procedure and updated md files needs any update as Principle AI QA Engineer
```
Result: findings only. They are logged as round FRAMEWORK-R1 in [docs/ai-review-log.md](docs/ai-review-log.md).

## 25. Starting from a given SRS (28 Dec 2026)

The owner copied the rows about prompt 01, prompt 04 and the three skills from the findings and added:

```
p1: Usually new SRS given to the framwork
we are not think about pipeline.
do now
```
Result: prompt 01 for a given SRS, prompt 04 for SRS reviews, and three skills that read the files of this project.

## 26. Records and test reliability (28 Dec 2026)

```
this is another part we will do next . apart from this anyhting need to do for improvement
```
The owner then copied five of the suggested improvements and added `do this`.

Result: this log, round FRAMEWORK-R1, one stability rule, two better ShopSphere tests, and a history of the test reports.
