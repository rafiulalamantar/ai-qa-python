# Prompt 01: write the SRS

Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

```text
Write docs/srs/<app>.md for the app at <address>. API description: <address, or "none">.
Use the same layout as docs/srs/shopsphere.md.
IDs: FR-<CODE>-<AREA>-01, API-<CODE>-01, NFR-<CODE>-<AREA>-01.

- One table row per requirement, starting with its ID.
- Every requirement has a priority (P1 to P3) and a result that can be tested through the UI or the API.
- Keep app vs SRS differences and open questions in their own section.
- Mark everything you cannot confirm with [verify].
- Do not create accounts or change data in the app without asking me.
```

**Next step:** `/review-srs docs/srs/<app>.md`
