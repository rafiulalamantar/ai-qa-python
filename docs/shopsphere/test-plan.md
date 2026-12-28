# Test Plan: ShopSphere

v1, 28 Dec 2026. Status: approved by the owner on 28 Dec 2026. Batches 0 to 2 are done; batches 3 to 6 are not started.
Based on [the SRS](../srs/shopsphere.md) v1.2, [the QA strategy](qa-strategy.md) v1.1, [the test architecture](test-architecture.md)
and round SHOP-STRATEGY-R1 in [ai-review-log.md](../ai-review-log.md).

**Goal:** check every rule of every P1 requirement, all P2 requirements, and record a check for each P3 requirement.
**Who:** Claude Code writes and runs the automated tests in batches. People review each batch and do the manual checks.

## 1. Scope

| Requirements | Total | Planned here | At least one test exists |
|---|---|---|---|
| P1 | 48 | 48 | 31 |
| P2 | 30 | 30 | 10 |
| P3 | 7 | 7 | 2 |
| **All** | **85** | **85** | **43** |

The last column counts requirements named in an `srs(...)` marker. It does not mean that every rule of them is tested:
many also need the UI cases of batches 3 to 5. All 22 `API-SHOP` requirements have a test.

Out of scope: see the strategy, section 2. **Two rules can't be tested now:** rounding of prices with cents (SRS §6.2 #22) and the
password reset of the shared demo account (it would affect other people).

## 2. Test cases

75 test cases. A case is a group of checks: it becomes one or more tests, because every test checks one behaviour.
**Risk** comes from the strategy, section 4. **Status:** To do, Done, Failed or Blocked.

### Batch 1: Accounts API

Where: `tests/api/shop/test_shop_register.py`, `test_shop_login.py`, `test_shop_password_reset.py`, `test_shop_limits.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S01 | API-SHOP-01, FR-SHOP-REG-01, FR-SHOP-REG-06 | A new account, without occupation and gender, returns 201 and can log in | API | High | Done |
| TC-S02 | API-SHOP-01, FR-SHOP-REG-03 | An existing email returns 400, also in upper case; the old password still works | API | High | Done |
| TC-S03 | API-SHOP-01, FR-SHOP-REG-04, FR-SHOP-REG-05 | 422 with the right field for: each missing field, bad email, phone with 9 and 11 digits, each of the 5 weak passwords, different passwords | API | High | Done |
| TC-S04 | API-SHOP-02 | Valid login returns token, user id and message, also with the email in upper case | API | High | Done |
| TC-S05 | API-SHOP-02, FR-SHOP-AUTH-02 | Wrong password and unknown email give the same 401; empty and badly formed data give 422; never a token | API | High | Done |
| TC-S06 | API-SHOP-03 | All 14 protected endpoints return 401 without a token and with an invalid one | API | High | Done |
| TC-S07 | API-SHOP-04, API-SHOP-05 | `/auth/me` returns the 4 user fields with both token formats, and no password data | API | Low | Done |
| TC-S08 | API-SHOP-06, FR-SHOP-AUTH-06 | Logout ends this token; another login of the same account keeps working | API | High | Done |
| TC-S09 | API-SHOP-07, FR-SHOP-PWD-01 | Reset works: the new password logs in, the old one fails, earlier logins are ended | API | High | Done |
| TC-S10 | API-SHOP-07, FR-SHOP-PWD-02, FR-SHOP-PWD-03 | No match returns 404 and invalid data 422; the old password still works | API | High | Done |
| TC-S11 | API-SHOP-20 | The 11th login in one minute returns 429 with `Retry-After` (made-up email) | API | Medium | Done |
| TC-S12 | FR-SHOP-PWD-04 | The 11th wrong reset attempt in one minute returns 429 | API | High | Done |

### Batch 2: Shop API

Where: `tests/api/shop/test_shop_products.py`, `test_shop_cart.py`, `test_shop_orders.py`, `test_shop_security.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S13 | API-SHOP-08 | Without filters all products are returned and `count` matches; Min above Max gives none; bad price and unknown category give 422 | API | Medium | Done |
| TC-S14 | API-SHOP-08, FR-SHOP-PRD-03, FR-SHOP-PRD-04 | Name, price limits, sub category, one group (OR) and two groups (AND) return exactly the matching products | API | Medium | Done |
| TC-S15 | API-SHOP-09 | Details equal the list data; an unknown id returns 404 | API | Medium | Done |
| TC-S16 | API-SHOP-10, API-SHOP-11 | Adding raises quantity and count; both count endpoints agree; an unknown or missing product gives 422 and changes nothing | API | Medium | Done |
| TC-S17 | API-SHOP-12 | Removing a line with 2 units removes it all; a second removal returns 404 | API | Medium | Done |
| TC-S18 | API-SHOP-13 | The 3 valid coupons give 10, 25 and 5 percent, also in lower case; expired and unknown codes give 404 | API | High | Done |
| TC-S19 | API-SHOP-14 | Valid order returns one id per item. Each invalid case, and one valid + one invalid item, gives 422 and no new order | API | High | Done |
| TC-S20 | API-SHOP-14 | The same request sent twice creates two sets of orders (records the current rule) | API | Medium | Done |
| TC-S21 | API-SHOP-15, FR-SHOP-CHK-03 | The order price is right without a coupon and with each coupon; a false price is ignored; a code works a second time | API | High | Done |
| TC-S22 | API-SHOP-16, API-SHOP-17, API-SHOP-18, NFR-SHOP-SEC-01 | User B gets 403 for A's list, details and delete; A's order is still there | API | High | Done |
| TC-S23 | API-SHOP-16, API-SHOP-17, API-SHOP-18 | Own orders can be listed, opened and deleted; unknown and deleted ids return 404 | API | High | Done |
| TC-S24 | API-SHOP-19, NFR-SHOP-SEC-01 | A and B both have orders; each CSV contains only its owner's orders | API | High | Done |
| TC-S25 | API-SHOP-22, NFR-SHOP-SEC-01 | B adds, reads and removes products; A's cart does not change | API | High | Done |
| TC-S26 | API-SHOP-21 | Error replies and headers show no internal details. **Expected to fail (`xfail`): SRS §6.2 #17 and #19** | API | Medium | Done |
| TC-S27 | NFR-SHOP-SEC-05 | HTML and SQL text in search, names, coupon and country never causes a 5xx. Names are checked only with a rejected registration, so no account with such a name is created | API | Medium | Done |
| TC-S28 | NFR-SHOP-SEC-03 | `http://` redirects to `https://`, for a page and for the API | API | Medium | Done |

### Batch 3: Accounts UI

Where: `tests/ui/shop/test_shop_auth.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S29 | FR-SHOP-AUTH-01 | Valid login opens the dashboard with "Login Successfully" and stores the 3 session values | UI | High | To do |
| TC-S30 | FR-SHOP-AUTH-02 | Wrong password and unknown email show the same toast; a 429 reply (simulated) shows "Too Many Attempts." | UI | High | To do |
| TC-S31 | FR-SHOP-AUTH-03 | Empty fields show their messages and send no request; a badly formed email shows its toast | UI | High | To do |
| TC-S32 | FR-SHOP-AUTH-04 | Each of the 7 dashboard pages without a token goes to login with "Please login to continue" | UI | High | To do |
| TC-S33 | FR-SHOP-AUTH-05 | An invalid token goes to login with "Session expired, please login again"; the session values are removed | UI | High | To do |
| TC-S34 | FR-SHOP-AUTH-06 | Sign Out goes to login with its toast; the session values are removed; the old token gets 401 | UI | High | To do |
| TC-S35 | FR-SHOP-AUTH-07 | A logged-in user who opens the login page lands on the dashboard | UI | Low | To do |
| TC-S36 | FR-SHOP-REG-01 | Registration through the form shows the success page, and the account can log in | UI | High | To do |
| TC-S37 | FR-SHOP-REG-02 | Each invalid field shows its message; no request is sent | UI | High | To do |
| TC-S38 | FR-SHOP-REG-03, FR-SHOP-REG-04, FR-SHOP-REG-05 | Existing email, weak password, empty password and different passwords each show the right toast | UI | High | To do |
| TC-S39 | FR-SHOP-PWD-01 | Reset through the form returns to login with "Password Changed Successfully"; the new password works | UI | High | To do |
| TC-S40 | FR-SHOP-PWD-02, FR-SHOP-PWD-03 | Each invalid reset case shows its toast; empty email or password sends no request | UI | High | To do |
| TC-S41 | NFR-SHOP-SEC-02 | Checked during TC-S29, TC-S36 and TC-S39 (no extra account): the password is in no reply, address or browser storage | UI | High | To do |

### Batch 4: Products and cart UI

Where: `tests/ui/shop/test_shop_products.py`, `test_shop_cart.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S42 | FR-SHOP-PRD-01 | Cards, "Showing N results" and the API count agree; prices have the right format | UI | Medium | To do |
| TC-S43 | FR-SHOP-PRD-01, FR-SHOP-CART-03 | A price with cents (simulated reply) shows 2 decimals. **Expected to fail (`xfail`): SRS §6.2 #15** | UI | Low | To do |
| TC-S44 | FR-SHOP-PRD-02 | Typing sends one request after the pause; upper and lower case give the same result | UI | Medium | To do |
| TC-S45 | FR-SHOP-PRD-02 | A late reply to an older search does not replace the newer result. **Likely to fail: SRS §6.2 #13** | UI | Medium | To do |
| TC-S46 | FR-SHOP-PRD-03, FR-SHOP-PRD-04, FR-SHOP-PRD-05, FR-SHOP-PRD-06 | Price and category filters narrow the list; no match shows its message; Clear filters shows all again | UI | Medium | To do |
| TC-S47 | FR-SHOP-PRD-07 | The details page equals the API data | UI | Medium | To do |
| TC-S48 | FR-SHOP-PRD-08 | An unknown product shows a lasting "not found" message. **Expected to fail (`xfail`): SRS §6.2 #16** | UI | Low | To do |
| TC-S49 | FR-SHOP-CART-01, FR-SHOP-CART-02 | Add to cart from the list and the details page; the count changes; the same product twice shows "Quantity: 2" | UI | Medium | To do |
| TC-S50 | FR-SHOP-CART-03, FR-SHOP-CART-04 | Line amounts and Total are right for two products; Delete removes the whole line and updates both | UI | High | To do |
| TC-S51 | FR-SHOP-CART-05, FR-SHOP-CART-06 | An empty cart shows its message and no Checkout; a filled cart is still there after a new login | UI | Medium | To do |

### Batch 5: Checkout and orders UI

Where: `tests/ui/shop/test_shop_checkout.py`, `test_shop_orders.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S52 | FR-SHOP-CHK-01 | The order page shows one row per unit, the cart Total as Subtotal, and the account email | UI | High | To do |
| TC-S53 | FR-SHOP-CHK-02 | Buy Now with 3 units and a second product: 1 order; 2 units and the other product stay in the cart | UI | High | To do |
| TC-S54 | FR-SHOP-CHK-03, FR-SHOP-CHK-04 | Each valid coupon changes Discount and Total; invalid and expired codes give none; an empty code shows its toast | UI | High | To do |
| TC-S55 | FR-SHOP-CHK-05 | Country list: at most 12 matches; mouse, arrow keys with Enter, and Esc work | UI | Medium | To do |
| TC-S56 | FR-SHOP-CHK-06 | Empty, unknown and lower-case country names show the toast and create no order | UI | High | To do |
| TC-S57 | FR-SHOP-CHK-07 | Placing an order shows one id per unit; the same ids are in Your Orders; the cart is empty | UI | High | To do |
| TC-S58 | FR-SHOP-CHK-08 | Double click, and Enter pressed twice, with a slow reply: one request and one set of orders | UI | High | To do |
| TC-S59 | FR-SHOP-CHK-11 | Lost reply, then Place Order again: still one set of orders. **May fail: SRS §6.2 #21** | UI | High | To do |
| TC-S60 | FR-SHOP-CHK-09, FR-SHOP-CHK-10 | An empty checkout goes back to the cart; an order works without CVV and card name, and no payment data is sent | UI | Medium | To do |
| TC-S61 | FR-SHOP-ORD-01, FR-SHOP-ORD-02 | Your Orders shows own orders, newest first; the details equal the API data | UI | High | To do |
| TC-S62 | FR-SHOP-ORD-03 | User B opening A's order sees only the "not authorize" message | UI | High | To do |
| TC-S63 | FR-SHOP-ORD-04, FR-SHOP-ORD-05 | Delete removes the row, also after a reload; without orders the message and link are shown | UI | Medium | To do |
| TC-S64 | FR-SHOP-ORD-06 | The CSV download has the right name, columns and order ids | UI | Medium | To do |
| TC-S65 | FR-SHOP-ORD-07 | After Sign Out, the next user in the tab sees no old order ids. **Expected to fail (`xfail`): SRS §6.2 #12** | UI | Medium | To do |
| TC-S75 | NFR-SHOP-SEC-05 | HTML text typed in search, coupon and country is shown as text and never runs. Added in round SHOP-DESIGN-R1 | UI | Medium | To do |

### Batch 6: Quality and manual checks

Where: `tests/ui/shop/test_shop_quality.py`, or a recorded result

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-S66 | NFR-SHOP-PERF-02, NFR-SHOP-REL-01 | The loader shows during a slow reply; a failed request shows "Network error, please retry" and hides the loader | UI | Medium | To do |
| TC-S67 | NFR-SHOP-A11Y-01 | axe finds no critical or serious problem on the 10 pages | UI | Medium | To do |
| TC-S68 | NFR-SHOP-A11Y-02 | A full purchase using only the keyboard | UI | Medium | To do |
| TC-S69 | NFR-SHOP-A11Y-03 | Every field has a visible label; errors stay next to their field. **Expected to fail (`xfail`): SRS §6.2 #18** | UI | Medium | To do |
| TC-S70 | NFR-SHOP-PERF-01 | Login form and first product within 3 s, middle value of 5 loads (reported, does not block) | UI | Low | To do |
| TC-S71 | NFR-SHOP-COMP-01, NFR-SHOP-COMP-02 | P1 UI tests in Firefox and WebKit; one purchase at 375×667 | UI | Low | To do |
| TC-S72 | NFR-SHOP-REL-02 | P1 tests 3 times in challenge mode | API, UI | Medium | To do |
| TC-S73 | NFR-SHOP-SEC-04, API-SHOP-03 | A saved token gets 401 after 24 hours | Manual | Medium | To do |
| TC-S74 | FR-SHOP-CHK-07, FR-SHOP-CHK-03, FR-SHOP-PWD-01 | Four 45-minute sessions: checkout in two tabs, coupons, password reset, free exploration. The SRS has no rule for two tabs, so record what happens as an SRS gap | Manual | High | To do |

## 3. Order of work

| Batch | Content | Cases | IDs | Finished when |
|---|---|---|---|---|
| 0 | Setup: fixtures, `ShopApiClient`, account data | — | — | An account is created, used and cleaned up; the TicketTrail tests give the same result as before |
| 1 | Accounts API | 12 | TC-S01 to TC-S12 | All tests ran 3 times in a row with the same result; differences are logged |
| 2 | Shop API | 16 | TC-S13 to TC-S28 | All tests ran 3 times in a row with the same result; differences are logged |
| 3 | Accounts UI | 13 | TC-S29 to TC-S41 | All tests ran 3 times in a row with the same result; differences are logged |
| 4 | Products and cart UI | 10 | TC-S42 to TC-S51 | All tests ran 3 times in a row with the same result; differences are logged |
| 5 | Checkout and orders UI | 15 | TC-S52 to TC-S65, TC-S75 | All tests ran 3 times in a row with the same result; differences are logged |
| 6 | Quality and manual checks | 9 | TC-S66 to TC-S74 | All results are recorded |

- The API comes first: UI tests use it to prepare and clean up data, and it shows price and privacy problems early.
- The owner reviews each batch before the next one starts.
- **If time is short,** leave out Low-risk cases first, then Medium-risk P2 cases. Never leave out a High-risk case.

## 4. Schedule

Start date, end date and the number of testers are still open (section 7). Known minimum times:

| Activity | Time |
|---|---|
| Exploratory sessions (TC-S74) | 4 × 45 minutes for one person |
| Token check (TC-S73) | A few minutes, but at least 24 hours after the token was saved. Start it with batch 1 |
| Reserve for defects and retests | Keep 20–30% of the available time free |

## 5. Environment and test data

- **Site:** the public site, Chromium at 1280×720. No secrets are needed.
- **Accounts:** created by the tests, 3 to 11 per run. Only TC-S01, TC-S09, TC-S12, TC-S36 and TC-S39 create an account for one test.
- **Data:** empty the cart before and after each cart test; delete created orders; read prices from the API.
- **Account limits:** see "Limits" in the [test architecture](test-architecture.md), section 6. TC-S11 uses a made-up email. TC-S12 uses an account of its own.
- **New package:** `axe-playwright-python` is installed with batch 6, for TC-S67.

## 6. Expected failures

Cases marked "Expected to fail" are known differences between the SRS and the app. They run as `xfail` with an `srs-gap` note and a
linked issue. Cases marked "May fail" or "Likely to fail" run as normal tests first. If they fail, log a possible defect and ask
the owner before marking them `xfail`.

## 7. Decisions and checks for the owner

| # | Question | If there is no answer |
|---|---|---|
| S1 | Start date, end date and number of testers? | Work goes batch by batch, without a promised end date |
| S2 | Who does the manual checks TC-S73 and TC-S74? | They stay open, and testing can't be finished |
| S3 | **Decided (28 Dec 2026):** defects become GitHub Issues. The `gh` tool is not installed yet, so they are kept in [defects.md](defects.md) until then | — |
| S4 | May the API client wait when the site's limit of 30 account requests per minute is reached? CLAUDE.md forbids `time.sleep` | The account tests must be run in groups, one minute apart |

**Business check.** These P1 rules were confirmed only by what the app does today. The owner confirmed on 28 Dec 2026 that each one is what the shop *should* do:
- [x] The coupon lowers the price of every order, and the server decides the price (API-SHOP-15, FR-SHOP-CHK-03)
- [x] The ordered products leave the cart (FR-SHOP-CHK-07)
- [x] One invalid item stops the whole order (API-SHOP-14)
- [x] The cart count shows units, not lines (API-SHOP-11)
- [x] A password reset ends all logins; Sign Out ends only one (FR-SHOP-PWD-01, FR-SHOP-AUTH-06)

## 8. Start and finish

**Start when:**
- [x] The owner has approved this plan
- [x] `python scripts/srs_review.py` lists no `SHOP` requirement as NEW or CHANGED
- [x] An account can be registered and logged in through the API

**Finish when** all exit criteria of the strategy (section 6) are met. The ones most likely to be missed:
- [ ] Every rule of the 48 P1 requirements was tested, or has a recorded reason
- [x] The privacy cases TC-S22, TC-S24 and TC-S25 passed (28 Dec 2026)
- [ ] The manual results TC-S73 and TC-S74 are recorded
- [ ] One run each in Firefox, WebKit, small screen and challenge mode is recorded
- [ ] No open Critical or High defect, unless the owner accepted it in writing

## 9. Risks to this plan

| Risk | What we do |
|---|---|
| Registration stops working | Stop, report it as a P1 defect, continue when it is fixed |
| 429 replies | Fewer workers; never more than one full run at a time |
| Too many accounts on the public site | Count them per run; fallback in ADR-0002 |
| Duplicate order cases TC-S58 and TC-S59 fail | Report as High; the owner decides |
| The AI that wrote the SRS also writes the tests | The owner's business check above, and a review of every batch |
