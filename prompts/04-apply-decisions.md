# Prompt 04: apply your decisions after a review

Use A after a review of the SRS, and B after a review of any other document.
Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

## A. After a review of the SRS (`/review-srs`)

```text
My decisions: #1 accept, #2 reject: <reason>, #3 accept with change: <change>
You may edit docs/srs/<app>.md in this task, but only for the accepted changes.
1. Log every finding and decision in docs/ai-review-log.md as round <SRS-R number>
2. Apply only the accepted changes to docs/srs/<app>.md. Keep all IDs; a new requirement gets a new ID
3. For a rule that I decided or confirmed, set Source to "Owner", if the table has that column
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
