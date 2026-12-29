# Prompt 02: system design

Replace every `<...>` part, then paste the text into your AI chat (Claude Code or another tool).

```text
Read docs/srs/SRS_<jira>_<number>.md and the API description at <address>.

1. Create docs/<app>/system-design.md from a QA point of view, with the sections in docs/templates/app-documents.md:
   - Mermaid system context diagram
   - Table of EVERY endpoint: method | path | purpose | auth | key fields | SRS ID
   - How login works (how the token is obtained, header name, expiry if stated)
   - Main user flows mapped to SRS IDs
   - What we can test through (UI, API, network) and the risks
2. Add the real paths to src/api/endpoints.py, in their own section.
3. List SRS requirements the API does NOT support,
   and API features the SRS does NOT mention.

Rules: only use what is in the sources. Mark anything else [verify]. Do not edit the SRS.
```

**Next step:** `/architecture-designer`.
