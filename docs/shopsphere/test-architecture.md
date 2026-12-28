# ShopSphere — Test Architecture

> Approved by the project owner on 28 Dec 2026. Based on `docs/srs/shopsphere.md` v1.2 and
> `docs/shopsphere/system-design.md`. Decisions: `docs/adr/0002-shopsphere-account-per-worker.md` and
> `docs/adr/0003-shopsphere-in-same-framework.md` (both accepted). ADR-0001 (pytest + Playwright + page objects) also applies here.
> The API part is built (batches 0 to 2 of the test plan). `src/pages/shop/` and `tests/ui/shop/` are planned. Anything not confirmed is marked **[verify]**.

## 1. What the tests need

| Need | Comes from | Answer |
|---|---|---|
| UI and API tests of the same rules | FR-SHOP-*, API-SHOP-* | One framework for both, set up through the API |
| Tests that don't change each other's cart | System design R1 | One account per parallel worker (ADR-0002) |
| Two users in one test | API-SHOP-16..18, API-SHOP-22, FR-SHOP-ORD-03 | A second account, created only when a test asks for it |
| Slow, late and failed replies | FR-SHOP-PRD-02, NFR-SHOP-PERF-02, NFR-SHOP-REL-01 | `page.route`, no fixed waits |
| Stay under 10 logins and 300 requests per minute | SRS §2 | One login per worker, and the rules in "Limits" (section 6) |
| Three browsers and a small screen | NFR-SHOP-COMP-01, NFR-SHOP-COMP-02 | Browser options of pytest-playwright, in the nightly run |

## 2. Overview

```mermaid
flowchart TD
    tests["Tests<br/>tests/ui/shop and tests/api/shop"]
    fixtures["Fixtures<br/>conftest.py"]
    pages["Page objects<br/>src/pages/shop"]
    client["ShopApiClient<br/>src/api/shop_api_client.py"]
    data["Test data<br/>src/data/shop_factories.py"]
    paths["Paths<br/>src/api/endpoints.py"]
    app["ShopSphere<br/>web UI and API"]

    tests --> fixtures
    tests --> pages
    tests --> client
    fixtures --> client
    fixtures --> data
    pages --> paths
    client --> paths
    pages --> app
    client --> app
```

## 3. Folders

Only new files are listed. The TicketTrail files stay where they are.

```text
conftest.py                     + a "ShopSphere" section with the fixtures from section 4
src/api/shop_api_client.py      one method per API request
src/data/shop_factories.py      new account data: unique email, 10-digit phone, strong password
src/utils/shop_helpers.py       small checks used by several test files
src/pages/shop/  (planned)      login, register, reset_password, products, product_details,
                                cart, checkout, thank_you, orders, order_details, menu
tests/api/shop/                 test_shop_register, test_shop_login, test_shop_password_reset, test_shop_limits,
                                test_shop_products, test_shop_cart, test_shop_orders, test_shop_security
tests/ui/shop/   (planned)      test_shop_auth, test_shop_products, test_shop_cart, test_shop_checkout, test_shop_orders
```

`src/api/endpoints.py` already has the ShopSphere paths. The menu (cart count, Sign Out) is on every dashboard page, so it is one shared class.

## 4. Fixtures

| Fixture | Lives for | What it gives |
|---|---|---|
| `shop_user` | the worker | A new account, logged in once: email, password, user id, token. Its printed text hides the values |
| `shop_other_user` | the worker | A second account, created only when a test uses it |
| `own_shop_user` | one test | A new account for this test only, e.g. to change its password |
| `anon_shop_api` | one test | API client without a login |
| `shop_api` | one test | API client logged in as `shop_user` |
| `empty_cart` | one test | Empties the cart of `shop_user` before and after the test |
| `empty_orders` | one test | Deletes the orders of `shop_user` before and after the test |
| `shop_other_api` | one test | API client logged in as `shop_other_user`; its cart and orders are removed afterwards |
| `shop_page` | one test | Browser page already logged in as `shop_user` |

```mermaid
sequenceDiagram
    participant W as Worker
    participant API as ShopSphere API
    participant T as Test
    W->>API: register a new account
    W->>API: log in once
    API-->>W: token and userId
    loop every test in this worker
        W->>API: empty the cart
        W->>T: run the test
        T->>API: use the app
        W->>API: delete orders, empty the cart
    end
```

UI tests that place an order through the screen delete it afterwards using the ids from the create-order reply.

## 5. Login

1. `shop_user` logs in through the API and keeps the token in memory. It is not written to a shared file.
2. `shop_page` starts with `token`, `userId` and `userEmail` in `localStorage`. The API reference describes this way of
   skipping the login page, and the trial confirmed it.
3. Only login, registration and password reset tests use the forms.
4. Sign Out tests log in again for a token of their own. Sign Out ends only that token, so the other
   tests of the worker are not affected (confirmed in the trial).
5. The login limit test uses a made-up email. Password reset tests create their own account, because they change its password.

## 6. Rules for stable tests

| Topic | Rule |
|---|---|
| Waiting | `expect(...)`, `page.expect_response`, `page.route`. Never `wait_for_timeout` or `time.sleep` |
| Toasts | Check straight after the action, because they disappear after about 3.5 s |
| Prices | Read them from the API in the test; never write a product price into a test |
| Repeated buttons | Find the row by product name or order id first, then the button |
| Element ids | Not used, because challenge mode can change them |
| Late replies (FR-SHOP-PRD-02) | `page.route` holds the first reply until the second one has arrived |
| Double click (FR-SHOP-CHK-08) | Count the create-order requests and the new orders in the API |
| Lost reply (FR-SHOP-CHK-11) | `page.route` sends create-order to the server and then drops the reply. Press Place Order again and count the new orders in the API |
| Harmful text (NFR-SHOP-SEC-05) | Type HTML that would open a dialog. Fail the test if a dialog opens |
| Known differences | Test what the SRS says, with `xfail(raises=SrsGapError, strict=True)` and an `srs-gap` note |

**Limits** (measured on 28 Dec 2026; the API reference mentions only the first one, and only for login):

| Limit | Counts | Reply |
|---|---|---|
| 10 per minute for one email | Register, login and password reset **together** | 429 "Too Many Attempts." with `Retry-After` |
| 30 per minute in total | The same three endpoints, for all emails together. Probably per IP address **[verify]** | The same |

- The shop tests (products, cart, orders, security) need about 14 of these requests, so they fit into one run.
- The account tests need about 69 of these requests, so they don't fit into one minute. They are split into files that do:
  `test_shop_register`, `test_shop_login` with `test_shop_password_reset`, and `test_shop_limits`. Leave one minute between these groups.
- **Running all of them at once fails with 429.** How to pace them automatically is an open owner decision (test plan S4).

## 7. Traceability

- Names: `test_fr_shop_cart_01_should_<result>_when_<condition>`.
- Markers: `srs("FR-SHOP-CART-01")`, priority, `ui` or `api`.
- `python scripts/srs_review.py` finds the tests through the `srs` marker, so it can name the ShopSphere tests to recheck
  when a requirement changes.

## 8. Runs

| Run | What | Workers |
|---|---|---|
| Every push and pull request | All API tests, and UI tests in Chromium | 2 on GitHub, 3 on a laptop |
| Nightly | P1 UI tests in Firefox and WebKit, one after the other; small screen; challenge mode | 2 |
| Manual | Token after 24 hours (NFR-SHOP-SEC-04) | — |

ShopSphere needs no secrets on GitHub, because the tests create their accounts. The nightly run does not exist yet for either app.

**Challenge mode (planned, batch 6):** one pytest option, `--shop-chaos`, in `conftest.py`. With it, `shop_page` opens pages with
`?chaos=1`, and `ShopApiClient` adds the header `X-Chaos-Mode: 1`. Without it nothing changes. Tests never switch it on themselves.
Whether `?chaos=1` stays on after a click to the next page is **[verify]**. The API tests still run in the groups from section 6.

**Other browsers and small screen:** until a nightly run exists, run them once by hand in batch 6 and record the result (TC-S71).

## 9. Security of test data

- Accounts use made-up names and `@example.com` addresses. No real person's data is used.
- Tokens and passwords are never printed. `ShopUser` hides them, as `Credentials` does today.
- Playwright traces of failed UI tests can contain a token or password. Both belong to a throwaway account, and the token
  expires after 24 hours. Reports are still kept only for a short time.
- Never reset the password of an account that the tests did not create.

## 10. Risks

| # | Risk | How we notice | Response |
|---|---|---|---|
| A1 | Registration is broken or refused, so **every** ShopSphere test fails | `shop_user` stops with one clear message | Registration is P1, so this is a real finding. Report it first |
| A2 | Many accounts pile up on the public site | About 3 to 11 new accounts per run (ADR-0002) | They expire after 30 days. If the site owner objects, reuse accounts between runs |
| A3 | `@example.com` addresses are refused one day (accepted in the trial) | Registration returns 422 | Use another address pattern, chosen by the project owner |
| A4 | Setting `localStorage` stops logging the browser in (it worked in the trial) | `shop_page` lands on the login page | Log in once through the form and save the browser session |
| A5 | Both apps run at the same time and the site slows down | More timeouts than usual | Lower the number of workers |

## 11. Owner decisions (28 Dec 2026)

1. **New package:** `axe-playwright-python` is approved for NFR-SHOP-A11Y-01. It is added together with the tests.
2. **CLAUDE.md:** the credentials rule now allows throwaway accounts for ShopSphere.
