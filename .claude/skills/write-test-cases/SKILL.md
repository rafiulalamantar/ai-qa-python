---
name: write-test-cases
description: Write detailed manual test cases with steps, test data, expected results and impacted areas for one area of an app, from its locked SRS. The cases are drafts for the owner's review; it does not run or automate them. Use when asked to write, change or extend manual test cases.
argument-hint: "[app] [area or test plan IDs, e.g. bank transfer]"
allowed-tools: Read, Grep, Glob, Bash(python scripts/srs_review.py), Bash(python scripts/case_review.py), Bash(python scripts/regression.py *)
---

# Write manual test cases

You are a senior QA engineer. Write test cases that a person who does not know the app can follow, and that the owner can review.

Asked for: `$ARGUMENTS`. If the app or the area is missing, ask.

## 1. Check that you may start
Run `python scripts/srs_review.py`. **Stop if the SRS of the app is not in the group "LOCKED SRS files"** and say what is missing: open questions,
`[verify]` or approvals. Never lock an SRS and never write cases for an unlocked one, also not "for now".

## 2. Read
- `docs/templates/test-case.md`: columns and rules
- The locked SRS: every requirement of the area, its Related column and section 6
- `docs/settings.md`: columns, priorities and words that are not allowed
- `docs/<app>/test-plans/PLAN_<key>.md`, with the key of the SRS (which checks are planned), `qa-strategy.md` (risks), `system-design.md`, `defects.md`
- The other files in `docs/<app>/test-cases/`, so that no case is written twice

## 3. Find the impacted areas
For each action, ask: which data does it change, and where else is that data shown or used? For example, an order changes the cart, the
cart count, the order history and the CSV file. Use the Related column and requirements that mention the same data. Then:
- check the impacted area in the expected result of the case, **or**
- write a separate regression case for it, if it needs more than one or two steps.

**Does the Related column name older requirements (a change request)?** Run `python scripts/regression.py plan <key>`:
- `replaces`, `removes`: write new cases with new IDs in the file of the new SRS. Use the old case as a model, but never edit it.
- `extends`: write cases only for the new part. The old cases stay.
- Show the list "to retire or change" at gate 2. Run `python scripts/case_review.py mark Retired <IDs>` only for IDs that the owner names.

## 4. Write
Save to `docs/<app>/test-cases/TC_<key of the SRS>_<area>.md`, e.g. `TC_QA-1023_001_transfer.md`. The area has no `_` in its name. New cases are `Draft`, `Not Run` and `No`.

- **Split each acceptance criterion** into its single rules. Every rule needs a case.
- **For each rule:** the valid case, each kind of invalid value, and the values at, just below and just above a limit. For lists of similar
  values, use one case for each different behaviour, not for each value.
- **Often forgotten** (from the first trial):
  - every option of a list in the criterion, not only the usual one
  - both directions: with and without the right, the tag, the filter
  - the result after Save, refresh or a new login, not only on the open page
  - "until": the state before **and** after
  - totals: the precondition says exactly which data matches, for example "exactly these 4 transactions"
  - "unique": two objects of the **same** owner, not only of two owners
  - an old item that was replaced by a new one
- **Highest risk first,** using the risk table of the strategy.
- **Expected results come only from the SRS.** If the SRS does not say it, don't invent it and don't look it up in the app. List it as an SRS gap.
- Names of buttons and messages come from the SRS or the system design. Mark a name that is not there with `[verify]`.
- **ID:** the test plan ID plus a number, `TC-QA1023-57-01`. If the plan has no check for a rule, say so and use the next free plan ID.
- For a check that can't be done by hand (fast double clicks, lost replies, rate limits), write `Only: <reason>` in Automation.
- No real password, token or customer data. Write "own test account".

## 5. Check
1. Run `python scripts/case_review.py` and correct every error in your cases. An uncovered P1 requirement of **this** area needs a case or a reason.
2. Ask the `test-case-reviewer` agent to review the file. Correct clear mistakes in your drafts, such as a missing step. Leave everything
   that needs a decision for the owner.
3. Run the script again.

## 6. Hand over, then stop (gate 2)
1. Run `python scripts/excel_tables.py export-cases <app> <key>`: one Excel file with all cases and two green columns for the owner. Do this **after** the
   review by the agent, because a new export replaces the file.
2. Show: the number of cases per priority, a list with ID, name and impacted areas, the reviewer's findings and what you did with each,
   the SRS gaps, and rules without a case.
3. Ask which cases are approved, rejected or need a change. **Wait.** Don't run or automate anything.

## After the owner's decision
- Decisions in the Excel file: run `python scripts/excel_tables.py read-decisions <app> <key>`, show the result, and ask about everything that is not clear.
  Then continue as below.
- Approved or rejected: `python scripts/case_review.py mark Approved <IDs>`, only for IDs that the owner named. "All" means all cases that you showed.
- Change: edit the case. If it was approved before, run `mark Draft <ID>`. Show the new text and ask again.
- If the script refuses, show the reason. Never edit the Review column or `docs/test-case-review-status.md` by hand.
