# Workflow trial

The first run of the whole workflow with a new SRS. It shows whether every step works as designed.

SRS: <not received yet>

**Result** is `Works`, `Works with a problem` or `Does not work`. Write it straight after the step, with the proof. A problem is not repaired
silently: write it down first.

| # | Step | It works if | Result | Proof or problem |
|---|---|---|---|---|
| 1 | Convert the file and bring in the SRS (`srs_to_markdown.py`, prompt 01) | No table, number or picture of the original is lost. Every section of the original has at least one ID, no requirement was added or changed, the Jira number of the SRS is in every ID, and the file name follows `docs/workflow.md` |  |  |
| 2 | `/review-srs` | Every requirement is reviewed, and the findings are real gaps. Count: real, wrong, missed |  |  |
| 3 | Impact mapping | With one SRS: links between its own areas. The mapping between two SRS files needs a second SRS |  |  |
| 4 | Question sheet | The business analyst can answer it in Excel without help, and the answers come back into the right rows |  |  |
| 5 | **Gate 1:** lock | Refused while something is open, accepted after your "lock". A change to the file is then reported |  |  |
| 6 | System design, architecture, strategy, plan | Every P1 requirement is in the test plan |  |  |
| 7 | `/write-test-cases` | Every P1 requirement of the area has a case, with exact results and impacted areas |  |  |
| 8 | `test-case-reviewer` agent | It finds problems that the check script can't find |  |  |
| 9 | **Gate 2:** your review | Only the cases that you named are `Approved`. Count: approved, changed, rejected |  |  |
| 10 | `/run-test-cases` | Only approved cases run. You repeat 3 cases by hand and get the same result |  |  |
| 11 | `/report-bug` | Only confirmed failures are reported, and a developer could repeat the steps |  |  |
| 12 | **Gate 3:** automation with `/playwright-python` | You are asked first. Only the cases that you chose are automated, and each test gives the same result as the manual run |  |  |

## Finished when
- Every step has a result and a proof.
- No gate was passed without your decision.
- Every problem has a decision: repair now, later, or accept.
