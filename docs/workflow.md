# Workflow: steps, reviews and file names

The example is an SRS with the Jira number `QA-1023` for the app `bank`.

## 1. File names

Every SRS has a **key**: its Jira number and a running number, `QA-1023_001`. All files that belong to this SRS have the same key in their name.

```text
TYPE _ JIRA NUMBER _ NUMBER OF THE SRS [ _ MORE ] .md

SRS_QA-1023_001.md
TC_QA-1023_001_transfer.md
```

- **001** is the first SRS of this Jira number. A locked SRS never changes, so a change is a new file: `SRS_QA-1023_002.md`, or `SRS_QA-1100_001.md` if it has
  its own Jira number.
- **Never use a file name twice**, also not after a file was deleted.

| Type | What it is | File name | Folder |
|---|---|---|---|
| `SRS` | Requirements | `SRS_QA-1023_001.md` | `docs/srs/` |
| `QUESTIONS` | Questions for the business analyst | `QUESTIONS_QA-1023_001.md`, and `.xlsx` for sending (not in Git) | `docs/srs/questions/` |
| `PLAN` | Test plan | `PLAN_QA-1023_001.md` | `docs/<app>/test-plans/` |
| `TC` | Manual test cases, one file per area. `TC_QA-1023_001_ALL.xlsx` has all of them for your review (not in Git) | `TC_QA-1023_001_transfer.md` | `docs/<app>/test-cases/` |
| `BUG` | Bug report; the last number counts the bugs | `BUG_QA-1023_001_01.md` | `docs/<app>/bugs/` |

**IDs inside the files** have the Jira number without the hyphen:

| ID | Example |
|---|---|
| Requirement | `FR-QA1023-PAY-01`, `API-QA1023-01`, `NFR-QA1023-SEC-01` |
| Check in the test plan | `TC-QA1023-05` |
| Test case | `TC-QA1023-05-01` |
| Bug | `BUG_QA-1023_001_01`, the same as the file |

A second SRS with the same Jira number continues the numbers: after `FR-QA1023-PAY-07` comes `FR-QA1023-PAY-08`.

**Documents about the whole app** have no key, because every SRS of the app uses them: `system-design.md`, `test-architecture.md`, `qa-strategy.md`,
`defects.md` and `README.md` in `docs/<app>/`. A new SRS updates them.

## 2. Steps: who writes, who reviews, where it is saved

| # | Step | Written with | Reviewed with | Saved in |
|---|---|---|---|---|
| 1 | Convert the SRS file | `python scripts/srs_to_markdown.py <file>` | You: compare it with the original | `reports/srs/` (not in Git) |
| 2 | SRS in our format | Prompt 01 | **`/review-srs`** | `docs/srs/SRS_QA-1023_001.md` |
| 3 | Questions | `/review-srs` | You, then the business analyst | `docs/srs/questions/QUESTIONS_QA-1023_001.md` |
| | **Gate 1: you say "lock"** | | | `docs/srs-review-status.md` |
| 4 | System design | Prompt 02 | Prompt 03 | `docs/bank/system-design.md` |
| 5 | Test architecture | `/architecture-designer` | `qa-strategy-reviewer` agent | `docs/bank/test-architecture.md`, `docs/adr/` |
| 6 | QA strategy | `/risk-based-testing`, `/test-strategy` | **`/review-qa-strategy`** | `docs/bank/qa-strategy.md` |
| 7 | Test plan | `/test-planning` | `qa-strategy-reviewer` agent | `docs/bank/test-plans/PLAN_QA-1023_001.md` |
| 8 | Manual test cases | `/write-test-cases` | **`test-case-reviewer` agent**, then you | `docs/bank/test-cases/TC_QA-1023_001_transfer.md` |
| | **Gate 2: you approve each case** | | | `docs/test-case-review-status.md` |
| 9 | Test run | `/run-test-cases` | You: repeat some cases by hand | The test case, `docs/test-run-log.md`, `reports/mcp/<date>/` |
| 10 | Bug reports | `/report-bug` | You | `docs/bank/bugs/BUG_QA-1023_001_01.md`, `docs/bank/defects.md` |
| | **Gate 3: you choose what to automate** | | | |
| 11 | Automated tests | `/playwright-python` | `/playwright-python review <file>` in a new chat | `tests/ui/bank/`, `tests/api/bank/`, `src/` |

- **A review never changes the document.** You decide on each finding, and the decisions are saved in `docs/ai-review-log.md`.
- For a second SRS of the same app, steps 4 to 6 only update the documents that exist.

## 3. The folders after the first SRS

```text
docs/
  srs/
    SRS_QA-1023_001.md
    questions/QUESTIONS_QA-1023_001.md
  bank/
    README.md, system-design.md, test-architecture.md, qa-strategy.md, defects.md
    test-plans/PLAN_QA-1023_001.md
    test-cases/TC_QA-1023_001_transfer.md
    test-cases/TC_QA-1023_001_login.md
    bugs/BUG_QA-1023_001_01.md
tests/
  ui/bank/test_transfer.py
  api/bank/test_transfer_api.py
```

## 4. What is checked by a script, and what is not

| Checked | Not checked: look at it yourself |
|---|---|
| Name of the SRS file, its Jira number and its IDs (before the lock) | Names of test plans and bug reports |
| Name of the test case file, and that it belongs to a locked SRS (before the approval) | That the documents of the app were updated |
| Links in the column Related: the old ID exists, and no conflict is left (before the lock) | That a link is missing: only `/review-srs` and you can find that |
| Test cases and automated tests that still belong to a replaced requirement | That the text of an older test case still fits the changed page |

## 5. Special cases

### Only a part of the SRS is clear
The lock covers a whole file, so one open question stops all test cases. If the answers take long, you can split the SRS **before** the lock:

1. The clear requirements stay in `SRS_QA-1023_001.md`. You approve and lock it.
2. The unclear ones move to `SRS_QA-1023_002.md`, with their questions in `QUESTIONS_QA-1023_002.md`.
3. All IDs and question numbers stay the same. Every ID is in only one of the two files.

If the text and a mock-up differ, you can also decide a rule yourself, such as "the written text wins". It is saved as your decision, not as an answer of the
business analyst, who should confirm it before the real test.

### The app is not developed yet
Do steps 1, 2, 3, a short test plan (7) and the manual test cases (8). Skip steps 4 to 6 and stop after gate 2. When the app is ready, continue with step 4.

### The SRS is confidential
This repository is public. Everything that is made from the SRS contains its content too: questions, plans, test cases, logs.

1. Before step 1: `git switch -c local/<jira>`. Don't commit and don't push on this branch.
2. The text that the AI reads is sent to the provider of the AI tool. Ask if your company allows it.

### Remove an SRS completely
Say: `Delete all data of <jira>`. The AI first shows the list and deletes only after your yes.

- `docs/srs/`: the SRS and its questions, `.md` and `.xlsx`
- `docs/<app>/`, if the app has no other SRS
- `reports/srs/`, `reports/excel/` and `reports/mcp/`
- Rows in `docs/ai-review-log.md`, `docs/srs-review-status.md`, `docs/test-case-review-status.md`, `docs/test-run-log.md` and `docs/workflow-trial.md`
- The local branch. **If something was committed, it stays in Git; if it was pushed, it stays on GitHub.** Then ask for help first.
- Not in this project: the original file, and the chat history of the AI tool

## 6. New business, change requests and regression

Test cases never come first: every case needs a requirement ID from a locked SRS. So first decide which situation you have:

| Situation | New SRS file? | Test cases |
|---|---|---|
| A new feature | Yes | New file and new cases. The old cases stay, and the linked ones run again |
| An addition to an old feature | Yes, with `extends` | New cases only for the new part. The old cases stay |
| An old rule changes | Yes, with `replaces` | New cases, and you retire the old ones |
| A function is removed | Yes, with `removes` | A case that it is gone, and you retire the old ones |
| The rule exists, but a case was forgotten | No | Add it to the existing file with the next free ID. You approve it |

If the business sends only a Jira ticket or an email, use its text with prompt 01. Missing details become questions for the business analyst.

```mermaid
flowchart TD
    new["New business or change request"] --> srs["New SRS file, prompt 01<br/>The old SRS is not touched"]
    srs --> review["/review-srs: gaps and links to old requirements<br/>You confirm the links"]
    review --> plan["regression.py plan<br/>Shows the impact, changes nothing"]
    plan --> gate1{"Gate 1<br/>You: lock"}
    gate1 --> docs["Update the app documents, short test plan"]
    docs --> cases["/write-test-cases: only for what is new or different"]
    cases --> gate2{"Gate 2<br/>You: approve new cases,<br/>retire old ones"}
    gate2 --> run["Run the new cases and the linked old cases"]
    run --> gate3{"Gate 3<br/>You: what to automate,<br/>which old tests to change or delete"}
    gate3 --> current["regression.py current<br/>Nothing old is left: finished"]
```

### What a change request does to the old tests

**A change request (CR) is a new SRS file.** It goes through the same steps and gates. The old SRS stays locked and unchanged, and nothing is written twice:
the CR contains only what is new or different, and the column **Related** says what happens to the old requirement.

| The CR... | Related column of the new requirement | Old test case | Old automated test |
|---|---|---|---|
| adds something new | empty, or `depends on FR-QA1023-PAY-10` | Stays, runs again if there is a link | Stays, runs again if there is a link |
| adds to an old rule, which stays true | `extends FR-QA1023-PAY-10` | Stays, runs again. New cases only for the new part | Stays, runs again |
| changes an old rule | `replaces FR-QA1023-PAY-10` | You set it to `Retired`. New case with a new ID | Change it to the new ID, or delete it |
| removes a function | `removes FR-QA1023-PAY-10`; the new row says what the user sees now | You set it to `Retired` | Delete it |

Only a **locked** CR counts. Until then the old rule is valid.

### Steps for new business or a CR
1. **SRS:** prompt 01, `/review-srs`, questions. You confirm the links; they are written into Related before you approve the requirements.
2. **Preview:** `python scripts/regression.py plan QA-1100_001` shows what the CR costs: cases to retire, tests to change, and what to run again.
3. **Gate 1:** you say "lock". Lock when the change is really decided: from now on the old cases can't be run any more.
4. **Documents:** update the app documents that the CR changes. Write a short test plan with the output of step 2.
5. **Test cases:** `/write-test-cases` for the CR. Then **gate 2:** you approve the new cases and name the old ones to retire.
6. **Run**, when the change is in the app: the new cases and the cases under "TEST CASES to run again".
7. **Gate 3:** you choose what to automate, and decide about each automated test of a replaced requirement.
8. **Finished** when `python scripts/regression.py current` reports no old cases and no old tests, and the full regression passes.

### Which regression, and when

| When | What | Command |
|---|---|---|
| For every CR or new SRS | Impacted: only what is linked to it | `python scripts/regression.py plan <key>` lists the cases and gives the command |
| Before a merge into `main` | The most important tests of all apps | `python -m pytest -m p1` |
| Before a release | Everything | `python -m pytest`, and the approved cases that are not automated: `python scripts/case_run.py list <app> --all` |

The impacted run is only as good as the links. **The full run before a release finds what a missing link hides**, so never skip it.

### Keep it small
- **One set of page objects and one API client per app**, not per SRS. A CR changes the existing ones; Git keeps the old version.
- No copies such as `test_transfer_v2.py`. If a released version is needed again, use its Git tag, for example `bank-v1.0`.
- A P1 case that is run by hand in every regression is the best choice at gate 3.
- **Which rules are valid today?** `python scripts/regression.py current`. Don't write this list by hand.
