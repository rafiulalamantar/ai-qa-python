# ShopSphere: the complete example

ShopSphere is an online shop practice app. It is the second example app of this framework. For the framework itself, see the
[main README](../../README.md).

- App: https://www.qapracticelabs.com/client/auth/login
- API: `https://www.qapracticelabs.com/api/ecom` ([API reference](https://www.qapracticelabs.com/docs/api))

| File | Content |
|---|---|
| [SRS](../srs/shopsphere.md) | Requirements (IDs with `SHOP`): source of truth |
| [system-design.md](system-design.md) | Endpoints, data model, flows, risks |
| [test-architecture.md](test-architecture.md) | Folders, fixtures, limits, runs |
| [ADR-0002](../adr/0002-shopsphere-account-per-worker.md), [ADR-0003](../adr/0003-shopsphere-in-same-framework.md) | One account per worker; same repository |
| [qa-strategy.md](qa-strategy.md) | Scope, risks, entry and exit criteria |
| [test-plan.md](test-plan.md) | Test cases with their requirements and status |
| [defects.md](defects.md) | Defects and SRS gaps found by the tests |

**Extra files**, the same design files as TicketTrail has. They are in [extra/design/](extra/design/):

| File | Content |
|---|---|
| [data-model.md](extra/design/data-model.md) | Data flows, entities and rules |
| [interfaces.md](extra/design/interfaces.md) | Every interface with its errors and tests |
| [compliance-review.md](extra/design/compliance-review.md) | Does the design cover the SRS? Findings wait for the owner |

They were written after step 8 below. In a new project, write them together with the system design (step 3).

## The flow

ShopSphere is a different app with different rules. It shows that the framework works for more than one app: the tools,
rules and reviews are shared, and only the app's own files are new.

```mermaid
flowchart TD
    srs["1. SRS written from the live app<br/>docs/srs/shopsphere.md, 85 requirements"]
    r1["2. /review-srs, one area at a time<br/>rounds SRS-R1 to SRS-R5"]
    design["3. System design<br/>endpoints, data, flows, risks"]
    arch["4. /architecture-designer<br/>ADR-0002: one account per worker<br/>ADR-0003: same repository"]
    trial["Trial with one throwaway account<br/>checks the facts marked [verify]"]
    strategy["5. /test-strategy<br/>docs/shopsphere/qa-strategy.md"]
    r2["6. qa-strategy-reviewer agent<br/>10 findings, all applied"]
    plan["7. /test-planning<br/>74 test cases in batches 1 to 6"]
    tests["8. /playwright-python<br/>batches 0 to 2: 125 tests"]
    defects["9. docs/shopsphere/defects.md<br/>D1 to D4"]

    srs --> r1 --> design --> arch --> trial --> strategy --> r2 --> plan --> tests --> defects
```

**How to read this diagram:** follow the numbers. After every step the AI stopped, the owner checked the result, and only
then the next step started.

## What was different from TicketTrail

| Topic | TicketTrail | ShopSphere | What we did |
|---|---|---|---|
| API description | OpenAPI file | A web page only | Wrote the SRS from that page, the site and a trial |
| Requirement IDs | `FR-AUTH-01` | `FR-SHOP-AUTH-01` | Every new app gets its own code, so IDs never clash |
| Accounts | One, from `.env` | Created by the tests | [ADR-0002](../adr/0002-shopsphere-account-per-worker.md): each worker has its own account, because an account has only one cart |
| Invalid input | 400 | 422 | A separate `ShopApiClient` ([ADR-0003](../adr/0003-shopsphere-in-same-framework.md)) |
| Another user's data | 404 | 403 | The tests check the status from the SRS of that app |
| Login limit | 10 for one email | 10 for one email **and** 30 in total, per minute | Run the tests in [four groups](#run-the-tests) |

## Results (28 Dec 2026)

| Batch | What it checks | Tests | Result, the same in 3 runs |
|---|---|---|---|
| 0 | Setup: fixtures, API client, test data | — | Done |
| 1 | Register, login, logout, password reset, limits | 62 | 62 passed |
| 2 | Products, cart, coupons, orders, CSV, security | 63 | 61 passed, 2 expected failures |
| 3 to 6 | UI, accessibility, other browsers, manual checks | — | Not started |

43 of the 85 requirements have at least one test, including all 22 API requirements. Many of them still need UI tests.

| # | Severity | What we found |
|---|---|---|
| D1 | Low | Register, login and password reset share one limit of 30 requests per minute, for all emails together |
| D2 | Low | The limit of 10 per minute for one email is also shared by these three |
| D3 | Low | The error for an unknown product shows an internal class name (expected failure) |
| D4 | Low | A response header shows the PHP version (expected failure) |

Details: [defects.md](defects.md) and [test-plan.md](test-plan.md).

## Run the tests

The site allows 30 register, login and password reset requests per minute. So run these four groups, and **wait one minute
between them**:

```bash
python -m pytest tests/api/shop/test_shop_register.py
```
```bash
python -m pytest tests/api/shop/test_shop_login.py tests/api/shop/test_shop_password_reset.py
```
```bash
python -m pytest tests/api/shop/test_shop_limits.py
```
```bash
python -m pytest tests/api/shop/test_shop_products.py tests/api/shop/test_shop_cart.py tests/api/shop/test_shop_orders.py tests/api/shop/test_shop_security.py
```

Expected result: 17 passed, 43 passed, 2 passed, and 61 passed with 2 xfailed. Every run creates a few throwaway accounts with
made-up details. They can't be deleted, so don't run the tests more often than you need.
