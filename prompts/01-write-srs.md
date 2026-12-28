# Prompt 01: add the SRS

Usually you **get** an SRS from the customer, a product owner or an analyst. Then use A. Use B only if there is no SRS.
Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

## A. You have an SRS

This brings your SRS into the format of the framework. It does not change what the SRS asks for.

```text
Read the SRS at <path or pasted text> and save it as docs/srs/<app>.md.
Use the same layout as docs/srs/shopsphere.md, with one more column at the end of each requirement table: Source.
IDs: FR-<CODE>-<AREA>-01, API-<CODE>-01, NFR-<CODE>-<AREA>-01.

- One table row per requirement, starting with its ID. Split a requirement that contains several rules.
- Keep the meaning and every number of the original. Do not add, remove or correct a requirement.
- Source: "Given" plus the ID or section in the original, e.g. "Given: 3.2.1".
- If a priority (P1 to P3) or a testable result is missing, suggest one and mark it [verify].
- List unclear, missing or conflicting rules as open questions in their own section. Do not answer them yourself.
- Do not use the app to fill gaps. If you know that the app differs, log it as "possible defect or SRS gap".
- At the end, show me a table: original ID or section | new ID(s). Nothing from the original may be missing.
```

If the SRS is confidential, check who can see this repository before you commit it.

## B. There is no SRS

The AI writes a first version from the app. **Be careful:** an SRS written from the app also contains the app's mistakes, and
tests based on it only show that the app has not changed.

```text
Write docs/srs/<app>.md for the app at <address>. API description: <address, or "none">.
Use the same layout as docs/srs/shopsphere.md, with one more column at the end of each requirement table: Source.
IDs: FR-<CODE>-<AREA>-01, API-<CODE>-01, NFR-<CODE>-<AREA>-01.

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

Set the final source **before** you run `srs_review.py mark`. The script reads the whole row, so a later change shows the
requirement as CHANGED. The two example SRS files are older and have no Source column.

**Next step:** `/review-srs docs/srs/<app>.md`
