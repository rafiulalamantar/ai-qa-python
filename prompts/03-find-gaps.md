# Prompt 03: find gaps in a document

Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

```text
Review docs/<app>/<document>.md against docs/srs/SRS_<jira>_<number>.md. Act as a senior QA reviewer.
Return only this table:
SRS ID | Covered by | Status (Compliant / Partial / Missing / Conflict) | Evidence | Suggested fix
Cover every P1 functional requirement, every API requirement and every NFR.
Then list anything in the document that no requirement asks for.
Mark anything you cannot confirm with [verify].
Do NOT edit any file.
```

**Next step:** decide on every finding, then use [prompt 04](04-apply-decisions.md).
