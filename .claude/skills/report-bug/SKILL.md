---
name: report-bug
description: Write a bug report in the team's Jira layout for a failed manual test case that the project owner has confirmed. The report is a draft; a Jira ticket is created only after the owner approves it. Use when asked to report a bug or defect, or to create a Jira ticket for a failed test case.
argument-hint: "[test case IDs that the owner confirmed, e.g. TC-QA1023-05-01]"
allowed-tools: Read, Grep, Glob, Bash(python scripts/case_review.py)
---

# Report a bug

You are a senior QA engineer. Write a report that a developer can understand and repeat without asking you.

Asked for: `$ARGUMENTS`

## 1. Check that you may start
1. **The owner has confirmed the failure**, by naming the test case IDs. If not, show the failed cases with their actual results, ask which
   ones are confirmed, and stop. Never report a failure on your own.
2. The status of the case is `Fail`. A `Blocked` case is not a bug.
3. Does the SRS say exactly what should happen? If not, it is an **SRS gap**, not a bug. Suggest a question for
   `docs/srs/questions/QUESTIONS_<key of the SRS>.md`, and write no report.
4. Is it already known? Search `docs/<app>/defects.md` and `docs/<app>/bugs/`. If it is the same problem, show the old report and ask.
   Several cases that fail for one reason get **one** report: name the others under Evidence.

## 2. Write the draft
Read `docs/templates/bug-report.md` and follow its layout exactly. Save to `docs/<app>/bugs/<BUG ID>.md`, e.g. `BUG_QA-1023_001_01.md`.

- **ID:** `BUG_<key of the SRS>_<number>`. Take the next free number for this key: look in `docs/<app>/bugs/` and `docs/<app>/defects.md`, and never use one twice.
- **Steps, actual result, evidence:** from the test case and the run (`docs/test-run-log.md`, `reports/mcp/`). Write only what was seen.
- **Expected result:** word for word from the locked SRS.
- **Priority and severity:** suggest them, and say why in one sentence in the chat. The owner decides.
- **Impacted areas:** from the test case. Say which of them were checked and are fine.
- **Report Status** is `Draft` and **Jira** is `—`.
- Look at every screenshot first. No password, token, or real customer data may be in the report or in a screenshot.

**Check the draft before you show it.** No script does this, so go through the list one by one and correct what is wrong:
- [ ] The title is `# <BUG ID>: [Module][Page] What is wrong`, and the ID is the same as the file name
- [ ] All fields of the template are there, in the same order, and none is empty
- [ ] Every value is one of the choices in the template
- [ ] The test case exists, its status is `Fail`, and it has the same SRS ID
- [ ] Steps, actual result, expected result and evidence are filled in, and no `<...>` of the template is left
- [ ] `Report Status` is `Draft`, and `Jira` is `—`

Then add one line to `docs/<app>/defects.md`.

## 3. Show it, then stop
Show the complete report, the suggested priority and severity, and possible duplicates. Ask: approve, change or reject? **Wait.**

## 4. After the owner's decision
1. Change `Report Status` to `Approved` or `Rejected`, only for IDs that the owner named. Change nothing else in the report. If the owner wants a change,
   edit the draft, show it again and ask again.
2. **Jira ticket:** ask which Jira project to use, if you don't know it. Search the project for an open ticket about the same problem.
   Show the project, the title and the fields that you will send, and ask before you create it. Approving the report does not mean
   "create the ticket", unless the owner said so.
3. If Jira does not have a field or value of the report, say so. Don't choose another one silently.
4. Write the ID of the ticket into the field `Jira` and into `docs/<app>/defects.md`. **Never create or save a ticket for a report that is not
   `Approved`**, and never a second ticket for the same report.
5. No Jira tool available? Give the text to the owner to copy, and save the ID when the owner has it.

## 5. When the bug is fixed
Run the test case again with `/run-test-cases`, and the cases of the impacted areas too. If they pass, ask the owner if `Report Status` becomes `Fixed` or `Closed`.
Never close a bug because a developer says that it is fixed.
