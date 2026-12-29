# Template: the 6 documents of an app

Every app has the same files in `docs/<app>/`, with these sections. Leave a section out only if it has no content for this app.

| File | Sections |
|---|---|
| `README.md` | What the app is · the flow, with a link to each file · test accounts and limits · results · how to run the tests |
| `system-design.md` | Overview · system context (diagram) · every endpoint: method, path, token, request and response, SRS ID · data model · login and session · main user flows with SRS IDs · where tests can check the system · risks for testing · gaps between the SRS and the app |
| `test-architecture.md` | What the tests need · overview · folders · fixtures · login · rules for stable tests · **limits of the app** · traceability · runs · security of test data · risks · owner decisions |
| `qa-strategy.md` | Objective · scope · test levels and types · risk-based priority · environments and test data · entry and exit criteria · quality gates · defect management, with the severity levels · metrics · risks to testing · open decisions |
| `test-plan.md` | Scope · test cases in batches · order of work · schedule · environment and test data · expected failures · decisions for the owner · start and finish · risks |
| `defects.md` | One table with all defects and SRS gaps |

## Table in `test-plan.md`

One row is one check. The manual test cases split it into single steps and values: check `TC-BANK-05` becomes
`TC-BANK-05-01`, `TC-BANK-05-02` and so on. The code of the app is in every ID, so that no ID is used twice.

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|

## Table in `defects.md`

| # | Severity | Finding | SRS ID | Type | Status |
|---|---|---|---|---|---|

**Type** is "Defect" with the bug ID, "SRS gap", or "Possible defect or SRS gap" until the owner decides.
