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
| `QUESTIONS` | Questions for the business analyst | `QUESTIONS_QA-1023_001.md`, and `.xlsx` for sending | `docs/srs/questions/`, `reports/excel/` |
| `PLAN` | Test plan | `PLAN_QA-1023_001.md` | `docs/<app>/test-plans/` |
| `TC` | Manual test cases, one file per area | `TC_QA-1023_001_transfer.md` | `docs/<app>/test-cases/` |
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
