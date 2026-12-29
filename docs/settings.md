# Settings

> The values of your company. The scripts read them from this table, so you never have to change Python. Separate values with a comma.

| Setting | Value |
|---|---|
| Test case columns | ID, SRS ID, Priority, Feature, Name, Precondition, Steps, Test Data, Expected Result, Status, Actual Result, Impacted Areas, Review, Automation |
| Priorities | P1, P2, P3 |
| Test results | Not Run, Pass, Fail, Blocked |
| Words not allowed in expected results | appropriate, as expected, correctly, properly, works, etc. |

## What you may change

| Setting | Free to change | Must stay, because the gates need it |
|---|---|---|
| Test case columns | Add, move or remove a column, such as "Browser" or "Feature" | ID, SRS ID, Priority, Name, Steps, Expected Result, Status, Actual Result, Impacted Areas, Review, Automation |
| Priorities | All names. The most important one comes first; every requirement with it needs a test case | At least one |
| Test results | Add your own, such as "Skipped" | Not Run, Pass, Fail |
| Words not allowed | All words, also in your language | — |

## After a change
1. **Columns:** change the table in `docs/templates/test-case.md` too. Test cases that exist need the new column and a new approval, so
   change the columns before you write test cases.
2. **Priorities:** use the same names in the SRS, and add them in small letters to `markers` in `pytest.ini`.
3. Run `python -m pytest scripts`. It tells you in plain words if something does not fit together.

Other things are changed elsewhere: **how the AI works** in `.claude/skills/` and `.claude/agents/`, **what a document looks like** in `docs/templates/`,
**the fields of a bug report** in `docs/templates/bug-report.md`.
