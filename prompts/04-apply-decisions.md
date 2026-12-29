# Prompt 04: apply your decisions after a review

Use A after a review of the SRS, B after a review of any other document, and C when the business analyst (BA) has answered.
**A locked SRS is never edited.** Write a new SRS with [prompt 01](01-write-srs.md) instead.
Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

## A. After a review of the SRS (`/review-srs`)

```text
My decisions: #1 accept, #2 reject: <reason>, #3 accept with change: <change>
You may edit docs/srs/SRS_<jira>_<number>.md in this task, but only for the accepted changes. If it is locked, stop and tell me.
1. Log every finding and decision in docs/ai-review-log.md as round <SRS-R number>
2. Apply only the accepted changes to docs/srs/SRS_<jira>_<number>.md. Keep all IDs; a new requirement gets a new ID
3. For a rule that I decided or confirmed, set Source to "Owner", and write the confirmed links in Related, if the table has these columns
4. Raise the SRS version and add a row to its change history
5. Show me the diff, then run python scripts/srs_review.py and tell me which tests to recheck
Do not run "srs_review.py mark" yet.
```

Check the diff. Then approve the requirements by name:

```text
Mark <ID>, <ID> as reviewed in round <SRS-R number>
```

If the SRS belongs to a customer, send them the accepted changes too. Otherwise their SRS and yours will differ.

## B. After a review of another document

```text
My decisions: #1 accept, #2 reject: <reason>, #3 accept with change: <change>
1. Log every finding and decision in docs/ai-review-log.md as round <NAME>
2. Apply only the accepted changes to the reviewed document
3. Show me the diff. Do not edit the SRS
```

Check the diff yourself before you commit.

## C. The business analyst has answered

```text
The BA answered. The Excel file is in docs/srs/questions/. (Or: the BA sent an updated SRS: <path>)
You may edit docs/srs/SRS_<jira>_<number>.md in this task, but only for these answers. If it is locked, stop and tell me.
1. Copy the answers with: python scripts/excel_tables.py import-answers docs/srs/questions/QUESTIONS_<jira>_<number>.md
   If it has no answers, stop and tell me. "As per SRS" is no answer if the SRS says two things or nothing
2. Check every answer: does it close the gap, and does it conflict with another requirement? Show me the ones that don't
3. Show me the planned changes to the SRS as a table: SRS ID | old text | new text | question. Wait for my "ok"
4. Apply them. Source: "BA: Q-<number>". Raise the version and add a row to the change history
5. Set the questions that are now in the SRS to Closed, and log the round in docs/ai-review-log.md
6. If the BA sent an updated SRS, also list every difference that no question asked for
Do not run "srs_review.py mark" or "lock" yet.
```

When no question is open, approve and lock:

```text
Mark <all IDs> as reviewed in round <SRS-R number>, then lock docs/srs/SRS_<jira>_<number>.md
```
