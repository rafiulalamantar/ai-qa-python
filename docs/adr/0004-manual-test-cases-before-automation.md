# ADR-0004: Lock the SRS and review manual test cases before automation

## Status
Accepted by the project owner (29 Dec 2026) as a process. Parts 1 to 5 are built. For part 6 (automation), the
owner decided to use the existing skill `/playwright-python` instead of a new one.

## Context
- The first two apps went from one-line checks in the test plan straight to automated tests. The owner could not review the steps, the
  test data or the impacted areas before the code was written.
- An SRS could still change after its review, so tests could be based on different versions.
- A new SRS is usually given to us, and can affect rules in an older SRS without naming them.
- Questions about the SRS are answered by a business analyst (BA), who does not work in this repository.
- Not every test case is worth automating.

## Decision
Three gates, and the owner decides at each one:

| Gate | Decision | Nothing after it starts before |
|---|---|---|
| 1. SRS | "Lock" | every question is answered by the BA and every requirement is approved |
| 2. Test cases | Approve, change or reject each case | the case is `Approved` |
| 3. Automation | `p1`, `all`, chosen IDs or none | the approved cases were run and the owner has seen the results |

- **A locked SRS never changes.** A change comes as a new SRS with new IDs. It names the old requirements that it replaces.
- **Manual test cases** are written by the AI in the format of `docs/templates/test-case.md`, with their impacted areas.
- **The first run** is done by the AI through Playwright MCP in a real browser. Only approved cases are run.
- **A failed case** becomes a bug draft in the format of `docs/templates/bug-report.md`, after the owner confirms the failure.
- **Automation** follows ADR-0001 and links every test to its case.
- The lock and "run approved cases only" are checked by scripts, because an AI can forget or misread a rule. Gate 3 is only a rule in `CLAUDE.md`.

The two example apps and their tests were removed on 29 Dec 2026. The next SRS is the first one that uses the new process from the start.

## Consequences

### Positive
- Business questions are answered before testing starts.
- The owner sees every step and its result before any test code is written.
- Every bug, test case, automated test and requirement is linked by an ID.

### Negative
- More review work for the owner, and testing waits for the BA.
- A mistake in a locked SRS can only be corrected by a new SRS. Until then it is logged as an SRS gap.
- A run through MCP is slower and less repeatable than pytest. Fast double clicks, lost replies and rate limits can't be checked that way;
  these cases are marked `Only: <reason>`.

## Alternatives considered

| Option | Why not |
|---|---|
| Keep automating directly from the test plan | The owner can't review the details before the code exists |
| Unlock single requirements when they change | More flexible, but the owner wants one fixed version for all later steps |
| Excel as the main file for test cases | Familiar to testers, but changes are hard to review in Git. Excel files are made from the Markdown files for sharing |
| Automate every approved case | More upkeep, also for cases that are rarely run |
