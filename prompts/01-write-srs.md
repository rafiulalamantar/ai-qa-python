# Prompt 01: add the SRS

**Jira number:** every SRS has its own, and it is written in the SRS that you received. It makes the file and all IDs unique:

| Jira number | File | IDs |
|---|---|---|
| `QA-1023`, first SRS | `docs/srs/SRS_QA-1023_001.md` | `FR-QA1023-PAY-01`, `API-QA1023-01`, `NFR-QA1023-SEC-01` |

A later SRS gets its own file. If it has the same Jira number, it is `SRS_QA-1023_002.md`, and its IDs continue the numbers of the first.
**A change request (CR) is a later SRS too.** Never add it to an older SRS: a locked SRS does not change. All file names are explained in [docs/workflow.md](../docs/workflow.md).

Usually you **get** an SRS from the customer, a product owner or an analyst. Then use A. Use B only if there is no SRS.
Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

## First: convert the file

Is your SRS a Word, PDF, Excel or HTML file? Convert it on your computer (terminal):

```bash
python scripts/srs_to_markdown.py "<path of the SRS file>"
```

The text is saved in `reports/srs/`. **Read the part "Compare with the original"** and look at the text yourself, above all at tables and numbers.
Use the Word file if you can get it: the tables of a PDF get mixed up. Pictures are not converted, but **mock-ups often contain rules**, such as notes, messages
and limits. So give the AI the original file too, not only the text.

## A. You have an SRS

This brings your SRS into the format of the framework. It does not change what the SRS asks for.

```text
Read the SRS at <path of the text in reports/srs/> and save it as docs/srs/SRS_<jira>_<number>.md.
Use the layout in docs/templates/srs.md.
Leave Related empty; it is filled in after the review.
Write the line "Jira: <Jira number>" under the title. IDs: FR-<JIRA>-<AREA>-01, API-<JIRA>-01, NFR-<JIRA>-<AREA>-01,
where <JIRA> is the Jira number without the hyphen, e.g. QA1023.

- <number> is 001, or the next free number if docs/srs/ already has an SRS with this Jira number.
- Write the name of the app into the title.
- Find the Jira number in the original, and compare it with the file name. If there is none, or more than one that could be it, ask me. Never invent one.
- One table row per requirement, starting with its ID. Split a requirement that contains several rules.
- The original file is <path>. If a table, a picture or a sentence in the text looks incomplete, tell me. Do not repair it by guessing.
- Look at the pages of the original too. Rules that are only in a mock-up are requirements as well: Source "Given: <section>, mock-up".
- If the text and a mock-up differ, write both into the row, mark it [verify], and add an open question. Do not choose.
- Keep the meaning and every number of the original. Do not add, remove or correct a requirement.
- Source: "Given" plus the ID or section in the original, e.g. "Given: 3.2.1".
- If a priority (P1 to P3) or a testable result is missing, suggest one and mark it [verify].
- List unclear, missing or conflicting rules as open questions in their own section. Do not answer them yourself.
- Do not use the app to fill gaps. If you know that the app differs, log it as "possible defect or SRS gap".
- If it is a change request: write only what is new or different. Do not copy unchanged rules from the older SRS. For a function that is
  removed, write a row that says what the user sees now.
- At the end, show me a table: original ID or section | new ID(s). Nothing from the original may be missing.
```

If the SRS is confidential, check who can see this repository before you commit it.

## B. There is no SRS

The AI writes a first version from the app. **Be careful:** an SRS written from the app also contains the app's mistakes, and
tests based on it only show that the app has not changed.

```text
Write docs/srs/SRS_<jira>_<number>.md for the app at <address>. API description: <address, or "none">.
Use the layout in docs/templates/srs.md.
Leave Related empty; it is filled in after the review.
Write the line "Jira: <Jira number>" under the title. IDs: FR-<JIRA>-<AREA>-01, API-<JIRA>-01, NFR-<JIRA>-<AREA>-01,
where <JIRA> is the Jira number without the hyphen, e.g. QA1023.

- Jira number of this SRS: <Jira number>. If I did not fill it in, ask me first.
- One table row per requirement, starting with its ID.
- Every requirement has a priority (P1 to P3) and a result that can be tested through the UI or the API.
- Source: "Documented" (written in the API description or on a page) or "Observed" (only seen in the app).
- Keep app vs SRS differences and open questions in their own section.
- Mark everything you cannot confirm with [verify].
- Do not create accounts or change data in the app without asking me.
- At the end, list every P1 requirement with the source "Observed", so that I can confirm it.
```

## The Source column

| Source | Meaning | Before the requirement is approved |
|---|---|---|
| `Given: <section>` | It is in the SRS that you received | Normal review |
| `Documented` | It is in the API description or on a page of the app | Normal review |
| `Observed` | We only saw the app do it | For P1: the owner confirms that the app **should** do this |
| `Owner` | The owner confirmed or decided it | Normal review |
| `BA: Q-<number>` | The business analyst answered this question | Normal review |

Set the final source **before** you run `srs_review.py mark`. The script reads the whole row, so a later change shows the
requirement as CHANGED.

## The Related column

It names the older requirements that this one affects, for example `replaces FR-QA1023-PAY-10; extends FR-QA1023-PAY-11`. `/review-srs`
suggests the links and the owner confirms them. The script then shows those requirements, and their tests, as impacted.
The older SRS is not edited, also when one of its requirements is replaced.

| Word | The old requirement |
|---|---|
| `replaces` | Is not valid any more; the new one counts |
| `removes` | Is not valid any more; the function is gone |
| `extends` | Stays valid; the new one adds something |
| `depends on` | Stays valid; its tests run again |
| `duplicates` | Says the same. Ask the owner if the new one is needed |
| `conflicts with` | A question for the business analyst. The lock is refused until it is answered |

Several links: `replaces FR-QA1023-PAY-10, FR-QA1023-PAY-12; extends FR-QA1023-PAY-11`. The scripts read exactly these words, in small letters.

**Next step:** `/review-srs docs/srs/SRS_<jira>_<number>.md`
