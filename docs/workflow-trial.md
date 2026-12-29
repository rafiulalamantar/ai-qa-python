# Workflow trial

The first run of the whole workflow with a new SRS. It shows whether every step works as designed.

SRS: first trial on 29 Dec 2026 with a confidential company SRS, up to step 8. All its data was deleted afterwards. **The next SRS continues from here.**

**Result** is `Works`, `Works with a problem`, `Does not work`, `Not finished` or `Not tried`. Write it straight after the step, with the proof. A problem is not repaired
silently: write it down first.

| # | Step | It works if | Result | Proof or problem |
|---|---|---|---|---|
| 1 | Convert the file and bring in the SRS (`srs_to_markdown.py`, prompt 01) | No table, number or picture of the original is lost. Every section of the original has at least one ID, no requirement was added or changed, the Jira number of the SRS is in every ID, and the file name follows `docs/workflow.md` | Works with a problem | A PDF: letters and tables were mixed up, pictures were not converted, and the mock-ups contained rules. Repaired in prompt 01 |
| 2 | `/review-srs` | Every requirement is reviewed, and the findings are real gaps. Count: real, wrong, missed | Works | The owner accepted all findings. Most conflicts were between the text and the mock-ups. Added to `/review-srs` |
| 3 | Impact mapping | With one SRS: links between its own areas. The mapping between two SRS files needs a second SRS | Works | Links inside one SRS. Two SRS files: not tried |
| 4 | Question sheet | The business analyst can answer it in Excel without help, and the answers come back into the right rows | Not finished | The Excel file came back without answers. Now the import reports this. Real answers: not tried |
| 5 | **Gate 1:** lock | Refused while something is open, accepted after your "lock". A change to the file is then reported | Works | The lock was refused before the approval and accepted after "lock". One open question blocked everything, so the SRS was split: `docs/workflow.md`, section 5 |
| 6 | System design, architecture, strategy, plan | Every P1 requirement is in the test plan | Not finished | Only a short test plan, because the app was not developed yet |
| 7 | `/write-test-cases` | Every P1 requirement of the area has a case, with exact results and impacted areas | Works | Every requirement had a case, and the script found no errors |
| 8 | `test-case-reviewer` agent | It finds problems that the check script can't find | Works | 15 useful findings that the script could not see. The typical ones are now in `/write-test-cases` |
| 9 | **Gate 2:** your review | Only the cases that you named are `Approved`. Count: approved, changed, rejected | Not tried | The trial was stopped before the decision |
| 10 | `/run-test-cases` | Only approved cases run. You repeat 3 cases by hand and get the same result |  |  |
| 11 | `/report-bug` | Only confirmed failures are reported, and a developer could repeat the steps |  |  |
| 12 | **Gate 3:** automation with `/playwright-python` | You are asked first. Only the cases that you chose are automated, and each test gives the same result as the manual run |  |  |
| 13 | New business or a change request (`docs/workflow.md`, section 6) | `/review-srs` finds the links to the first SRS, `regression.py plan` lists the right cases and tests, and nothing is retired or deleted without your decision |  | Tried only with a made-up example |

## Finished when
- Every step has a result and a proof.
- No gate was passed without your decision.
- Every problem has a decision: repair now, later, or accept.
