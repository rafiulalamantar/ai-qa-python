# ADR-0003: Test ShopSphere in this repository, with its own client and page objects

## Status
Proposed (28 Dec 2026), waiting for the project owner's review.

## Context
ShopSphere is a second app on the same site as TicketTrail. The tools, coding rules, reports and review process can be the same,
but the APIs differ:

| | TicketTrail | ShopSphere |
|---|---|---|
| Error body | `{success, error, details[]}` | `{message, errors{}}` |
| Invalid input | 400 | 422 |
| Login data in the browser | `tt_token`, `tt_user`, `tt_token_expires` | `token`, `userId`, `userEmail` |
| Accounts | One, from `.env` | Created by the tests (ADR-0002) |

## Decision
Keep both apps in this repository and reuse pytest, Playwright, the rules and the scripts. Keep the app-specific code apart:

- A separate `ShopApiClient`. It does not inherit from `ApiClient`, and `ApiClient` is not changed.
- Page objects in `src/pages/shop/`, and tests in `tests/ui/shop/` and `tests/api/shop/`.
- Paths in the existing `src/api/endpoints.py`, in classes starting with `Shop`, because the project keeps all paths in that file.
- Fixtures in the existing `conftest.py`, in their own section, with `shop` in every fixture name except `empty_cart`.

## Consequences

### Positive
- One setup, one report and one set of rules. Nothing new to install.
- A change for one app does not break the other app's client or pages.
- One app can be run alone: `python -m pytest tests/api/shop tests/ui/shop`.

### Negative
- A few lines, such as building an address and headers, exist in both clients.
- `conftest.py` and `endpoints.py` get longer.
- `python -m pytest` runs both apps, so a full run takes longer.
- The repository name mentions only TicketTrail.

## Alternatives considered

| Option | Why not |
|---|---|
| A separate repository | Clean split, but the setup, rules, scripts and skills would be copied and drift apart |
| One client for both apps | Every method would need to know which app it talks to, which is harder for a junior QA to read |
| A shared base class | Saves about 15 lines, but adds inheritance to code that is simple today. Reconsider if a third app is added |
