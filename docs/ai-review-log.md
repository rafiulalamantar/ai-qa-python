# AI Review Log

AI reviews return findings only. The project owner decides what to apply, and each decision is logged here (CLAUDE.md).
One section per review round.

**Columns:**
- **Status:** the reviewer's verdict.
- **Decision:** the owner's call.
- **Applied in:** where a fix landed, or "—" if nothing changed.

The rounds of the two example apps were removed with the apps on 29 Dec 2026. They are in Git, in commit `1a1571e`.
The files of those apps that round FRAMEWORK-R1 names are there too.

## FRAMEWORK-R1 (28 Dec 2026): review of the whole repository

- Reviewer: Claude Code. It also wrote most of the repository, so this is not an independent review.
- Scope: code, tests, settings, documents, skills and the GitHub run history (all 16 runs had failed).
- Owner decisions (28 Dec 2026): the pipeline is not part of this work; the SRS is usually given to the framework, not written by it.
- **Open** means: not decided yet. **Later** means: the owner wants it, but not now.

| # | Severity | Finding | Decision | Applied in |
|---|---|---|---|---|
| 1 | Critical | The GitHub workflow has never passed: no settings, and both apps run together | **Postponed**: no pipeline work now | — |
| 2 | Critical | TicketTrail events, seats, booking and cancelling have no tests | **Later** | — |
| 3 | High | `test_auth.py` registers the owner's email with a fixed password. After the account expires (about 21 Jan 2027) this could create it again | **Postponed**: "no need to fix now" | — |
| 4 | High | ShopSphere has no UI tests | **Later** | — |
| 5 | High | The limit of 30 account requests per minute is handled by hand (test plan S4) | **Open** | — |
| 6 | High | Every run overwrites `reports/report.html` | **Applied** | `conftest.py` |
| 7 | High | The repository is public, but ADR-0001 asks for a private one if reports are uploaded | **Postponed** with the pipeline | — |
| 8 | Medium | The reset limit test could pass because of the site-wide limit | **Applied** | `test_shop_limits.py` |
| 9 | Medium | `--reruns 1` on GitHub hides flaky tests | **Postponed** with the pipeline | — |
| 10 | Medium | The traceability table and test counts are typed by hand and get out of date | **Open** | — |
| 11 | Medium | The TicketTrail requirements are not reviewed; its strategy and test plan are drafts | **Open** | — |
| 12 | Medium | Nothing checks the coding rules automatically | **Open** | — |
| 13 | Medium | The quality of the AI reviews is not measured | **Open** | — |
| 14 | Medium | API replies are not checked against the OpenAPI file | **Open** | — |
| 15 | Low | Old file paths in both SRS files | **Open**: needs permission to edit the SRS | — |
| 16 | Low | The test with a harmful country has no clean-up | **Applied** | `test_shop_security.py` |
| 17 | Low | Three page objects are not used by any test | **Later**, with the booking UI tests | — |
| 18 | High | An SRS written by the AI from the app can repeat the app's mistakes | **Applied with a change**: a given SRS is the usual case | prompt 01, `/review-srs`, `README.md` |
| 19 | High | No review step for the test plan and the test code | **Later** | — |
| 20 | High | No step for a release decision or for later SRS changes | **Later** (the CI part is postponed) | — |
| 21 | Medium | The trial run is missing in the steps | **Later** | — |
| 22 | Medium | "Done" is defined only for a test, not for a step or batch | **Later** | — |
| 23 | Medium | Prompt 04 forbids editing the SRS, so it can't apply SRS findings | **Applied** | prompt 04 |
| 24 | Medium | Three skills read a context file that does not exist | **Applied** | `test-strategy`, `test-planning`, `risk-based-testing` |
| 25 | Medium | `CLAUDE.md` and the Playwright skill had different stability rules | **Applied** | `CLAUDE.md`, `README.md`, `playwright-python` |
| 26 | Medium | Expected failures have no GitHub issue; TD1 to TD7 have no severity | **Open** | — |
| 27 | Medium | Both strategies have targets that need a working pipeline | **Postponed** with the pipeline | — |
| 28 | Low | The main README is long, and the installation is near the end | **Open** | — |
