# Template: SRS

One file per SRS: `docs/srs/SRS_<jira>_<number>.md`, e.g. `SRS_QA-1023_001.md`. The first line needs the version, the line `Jira:` the Jira number,
and every requirement is **one table row that starts with its ID**. Otherwise the scripts can't find it.

## Copy this

```markdown
# <App> — Software Requirements Specification (v0.1, <date>)

Jira: <Jira number, e.g. QA-1023>

> Given by: <who>, <file name and version of the original>. Anything that is not confirmed is marked **[verify]**.

## 1. Introduction
Purpose, sources (address of the app, API description), in scope, out of scope, terms.

## 2. Overall description
User classes and what they may do, constraints, assumptions, test accounts.

## 3. Functional requirements
P1 = must work for release · P2 = important · P3 = nice to have

### 3.1 <Area> (FR-<JIRA>-<AREA>)
| ID | Requirement | P | Acceptance criteria | Source | Related |
|---|---|---|---|---|---|
| FR-<JIRA>-<AREA>-01 | <one rule> | P1 | <condition> → <exact text, value or status> | Given: <section> | |

## 4. API requirements
| ID | Requirement | P | Acceptance criteria | Source | Related |
|---|---|---|---|---|---|
| API-<JIRA>-01 | <method and path> | P1 | <status and body> | Given: <section> | |

## 5. Non-functional requirements
| ID | Requirement | P | Acceptance criteria | Source | Related |
|---|---|---|---|---|---|
| NFR-<JIRA>-<AREA>-01 | <one rule> | P2 | <a number that can be measured> | Given: <section> | |

## 6. Open questions and observed differences

### 6.1 Open questions
- [ ] <question> (<SRS ID>)

### 6.2 Possible defects or SRS gaps
| # | Observation | Source | Affects |
|---|---|---|---|

## 7. Change history
| Version | Date | Author | Change |
|---|---|---|---|
```

`<JIRA>` in an ID is the Jira number without the hyphen: `QA-1023` becomes `FR-QA1023-PAY-01`. The lock is refused if the number is missing
or wrong. A second SRS with the same Jira number is `SRS_QA-1023_002.md`, and its IDs continue the numbers of the first.

**A change request** uses the same layout, with only the new and changed rules. Related then names the old ones: `replaces`, `removes`, `extends` or `depends on`.

The columns Source and Related are explained in [prompt 01](../../prompts/01-write-srs.md).
