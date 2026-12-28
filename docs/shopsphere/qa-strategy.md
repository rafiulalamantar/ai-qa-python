# QA Strategy: ShopSphere (v1.1)

v1.1, 28 Dec 2026: v1 plus all 10 findings of round SHOP-STRATEGY-R1. Owner: the project owner. Based on `docs/srs/shopsphere.md` v1.2, `docs/shopsphere/system-design.md`,
`docs/shopsphere/test-architecture.md`, ADR-0001 to ADR-0003 and CLAUDE.md. Status: reviewed by AI, findings approved by the owner.

## 1. Objective
Show, with tests traced to the SRS, that a user can register, log in, find a product, fill a cart, use a coupon, pay the right
price and manage only their own orders. Every difference between the SRS and the app is logged as a
**possible defect or SRS gap**.

**Order of work:** (1) accounts and the API suite, (2) P1 purchase journeys in the UI, (3) P2 and quality checks,
(4) exploratory testing, stability runs and the exit report. The dates and the number of testers are an owner decision (section 11).

## 2. Scope
**In:** all 85 requirements of the SRS (48 P1, 30 P2, 7 P3).
- Accounts: FR-SHOP-REG-01..06, FR-SHOP-AUTH-01..07, FR-SHOP-PWD-01..04
- Shopping: FR-SHOP-PRD-01..08, FR-SHOP-CART-01..06, FR-SHOP-CHK-01..11
- Orders: FR-SHOP-ORD-01..07
- API: API-SHOP-01..22
- Quality: NFR-SHOP-SEC-01..05, NFR-SHOP-PERF-01..02, NFR-SHOP-REL-01..02, NFR-SHOP-A11Y-01..03, NFR-SHOP-COMP-01..02

**Out:**
- Real payment, delivery, email and product administration (SRS §1).
- Load testing: this is a shared public site.
- Unit tests and database checks: we have no access to the code or the database.
- Password reset of the shared demo account (part of API-SHOP-07), because it would affect other people.

## 3. Test levels and types
A rule is tested once, at the lowest level that can prove it. The UI tests then check only what the user sees and does.

| Level / type | Focus | Tool | Share |
|---|---|---|---|
| API | Codes, messages, filters, cart, prices, coupons, order rules | `ShopApiClient` | 45% |
| UI journeys | Login, products, cart, checkout, orders, messages | Playwright + page objects | 30% |
| Security | Token required, private carts and orders, harmful input, headers, HTTPS | API tests, a few in the UI | 10% |
| Quality checks | Accessibility, keyboard, page speed, loader, network errors | Playwright + axe | 5% |
| Exploratory | 45-minute sessions: checkout, coupons, reset, two tabs | Manual + notes | 5% |
| Other browsers, small screen, challenge mode | P1 journeys (nightly) | pytest `--browser` / `--device` | 5% |

Shares are a planning guide for effort, not a target to measure.

**Techniques for the highest risks**
- **Price** (FR-SHOP-CART-03, FR-SHOP-CHK-03, API-SHOP-15): read the catalogue price from the API, calculate the expected amount in the test, and compare the checkout Total with the sum of the created orders. Use every coupon, and send a false price to check that it is ignored. Rounding cannot be tested while all prices are whole numbers.
- **Privacy** (FR-SHOP-ORD-03, API-SHOP-16..19, API-SHOP-22): user A creates the data, user B tries to read, change and delete it, then A checks that nothing changed. Expect exactly 403 for orders. The CSV has no id to try, so A and B both create orders, and each CSV may contain only its owner's orders.
- **Double order** (FR-SHOP-CHK-08): double-click, and also press Enter twice, while `page.route` delays the reply. Count the requests and the new orders.
- **Lost reply** (FR-SHOP-CHK-11): let create-order reach the server, drop the reply with `page.route`, press Place Order again and count the new orders.
- **Buy Now** (FR-SHOP-CHK-02): put 3 units of one product and a second product in the cart, buy one, then check the cart through the API.
- **Password never exposed** (NFR-SHOP-SEC-02): after register, login and reset, search the replies, page addresses, `localStorage` and `sessionStorage` for the test password. Report only yes or no, never the value.
- **Reset limit** (FR-SHOP-PWD-04): send 11 wrong attempts in one minute, with an account used only by this test.
- **All or nothing** (API-SHOP-14): send one valid and one invalid item, then check that the order list did not change.
- **Late search reply** (FR-SHOP-PRD-02): hold back the first reply until the second has arrived.
- **Session end** (FR-SHOP-AUTH-05, FR-SHOP-AUTH-06, API-SHOP-03, API-SHOP-06): use the old token again after Sign Out and after a password reset.

## 4. Risk-based priority
Priority = impact × likelihood, never lower than the SRS priority.
P1: automated plus exploratory. P2: automated where cheap. P3: spot check.

| Feature | Impact | Likelihood | Priority | SRS IDs | Evidence |
|---|---|---|---|---|---|
| Place an order | High | High | P1 | FR-SHOP-CHK-01, 02, 06, 07, 08, 11, API-SHOP-14 | Button not disabled; no protection against a repeated request; Buy Now with quantity above 1 still unknown |
| Price and coupon | High | Medium | P1 | FR-SHOP-CHK-03, API-SHOP-13, API-SHOP-15 | The UI and the API calculate the discount separately |
| Private carts and orders | High | Medium | P1 | FR-SHOP-ORD-03, API-SHOP-16..19, API-SHOP-22, NFR-SHOP-SEC-01 | Not tested yet: the trial used one account |
| Passwords and HTTPS | High | Low | P1 | NFR-SHOP-SEC-02, NFR-SHOP-SEC-03 | HTTPS redirect confirmed; password exposure not checked yet |
| Password reset | High | High | P1 | FR-SHOP-PWD-01, 02, 04, API-SHOP-07 | Needs only email and phone; no attempt limit documented |
| Login and session | High | Medium | P1 | FR-SHOP-AUTH-01..06, API-SHOP-02, 03, 06 | Page protection is only in the browser |
| Registration | High | Medium | P1 | FR-SHOP-REG-01..05, API-SHOP-01 | The 18+ rule exists only in the browser. If registration fails, no test can run |
| Cart | Medium | Medium | P1 | FR-SHOP-CART-01..04, API-SHOP-10..12 | Main rules confirmed in the trial |
| Product list and details | Medium | Medium | P1 (filters P2) | FR-SHOP-PRD-01..07, API-SHOP-08, 09 | A late reply can show old results |
| Order history | Medium | Low | P1 | FR-SHOP-ORD-01, 02, API-SHOP-17, 18 | Main rules confirmed in the trial |
| Error messages | Low | High | P2 | API-SHOP-21, FR-SHOP-PRD-08 | Internal class names are shown to the user |
| Accessibility | Medium | High | P2 | NFR-SHOP-A11Y-01..03 | Price filters without a label; many errors only in a short toast |

## 5. Environments and test data
- **Environment:** the public site, `/client` and `/api/ecom`, in Chromium at 1280×720. There is no separate test environment.
- **Accounts:** every worker creates its own (ADR-0002), 3 to 11 per full run. The three stability runs together may use up to 21, because the 5 tests that need a new account of their own run 3 times. No secrets in `.env` or on GitHub, and never the demo account.
- **Data:** the cart is emptied before and after each cart test. Orders are created by the test and deleted afterwards. Prices are read from the API.
- **Limits:** 300 requests per minute per user. Register, login and reset share 10 per minute for one email and 30 in total (test architecture, section 6). The limit test uses a made-up email.
- **Waiting:** web-first waits only, each at most 15 s.

## 6. Entry and exit criteria
**Entry:**
- SRS v1.2 is approved, and `python scripts/srs_review.py` lists no `SHOP` requirement as NEW or CHANGED.
- An account can be registered and logged in through the API.
- `python -m pytest --collect-only -n 0` loads every test.

**Exit (all must be true):**
1. All 48 P1 requirements are covered. Covered = **every rule** in the acceptance criteria has an executed test or a recorded reason, not only one test per requirement.
2. All P1 tests pass, except known differences marked `xfail` with a linked issue.
3. Every P1 test passes 3 runs in a row.
4. At least 24 of the 30 P2 requirements (80%) are covered, by an executed test or a recorded manual result. API-SHOP-19 (private CSV) and FR-SHOP-PWD-04 (reset limit) are among them; none of the privacy requirements may be blocked.
5. No open Critical or High defect, unless the owner has accepted it in writing. Accepted so far: the weak password reset (SRS §6.2 #1). This does not cover a missing limit on reset attempts.
6. Fewer than 2% flaky results over the last 5 GitHub runs. Flaky = passed only on retry, or different results for the same commit.
7. The ShopSphere tests take less than 10 minutes on GitHub.
8. axe reports 0 critical and 0 serious violations on the 10 pages, or each one has a linked issue and an owner decision.
9. The token check after 24 hours (NFR-SHOP-SEC-04) has a recorded manual result.
10. One recorded run each in Firefox, WebKit, at 375×667 and in challenge mode, with every failure explained.
11. Every P3 requirement has a recorded check.

**Stop testing if** the site is down for more than 30 minutes, registration fails, or 429 replies continue for more than 2 minutes.

## 7. Quality gates
| Gate | When | Must pass |
|---|---|---|
| Pull request | Every push | All API tests and Chromium UI tests; no new `xfail` without an issue |
| Nightly | Once a night (still to be set up) | P1 journeys in Firefox and WebKit, small screen, challenge mode |
| Release | Before the exit report | All exit criteria in section 6 |

## 8. Defect management
| Severity | Definition | Example |
|---|---|---|
| Critical | Private data exposed, wrong price charged, or ordering impossible | User B reads user A's order |
| High | A P1 requirement fails without a workaround | A double click creates two sets of orders |
| Medium | A P2 requirement fails, or P1 with a workaround | An old search result replaces a newer one |
| Low | Cosmetic, or P3 | `$ 10.5` instead of `$ 10.50` |

- Defects are GitHub Issues with the labels `severity:*`, `srs:<ID>`, `shopsphere`, and `srs-gap` when the SRS and the app disagree.
- Each issue has steps, expected and actual result, and a screenshot. Never a token or password.
- The owner decides each `srs-gap`: fix the app or change the SRS. The test stays `xfail` until then.

## 9. Metrics
| Metric | Target | How often |
|---|---|---|
| P1 requirements with every rule tested | 48 of 48 | Every run |
| P2 requirements covered | At least 24 of 30 | Weekly |
| Pass rate, without known differences | 100% for P1 | Every run |
| Flaky results | Below 2% over 5 runs | Weekly |
| Run time on GitHub | Below 10 minutes | Every run |
| Open Critical and High defects not accepted by the owner | 0 at exit | Weekly |
| New accounts | At most 11 per run, 21 for the three stability runs | Weekly |

## 10. Risks to testing
| Risk | Mitigation |
|---|---|
| Registration fails, so nothing can run | One clear message; report it as a P1 defect first |
| Many test accounts on the public site | Count them (section 9); fallback in ADR-0002: reuse accounts |
| No official API contract | Check the reply fields in the API tests |
| Tests and SRS were written from the same app, so both can share a mistake | Some SRS rules were confirmed only by the trial, so their tests can only show that the app has not changed. The owner checks the P1 ones for business sense (test plan, section 7) |
| Shared public site is slow or changes without notice | Time limits up to 15 s, retries reported as flaky, no speed test as a gate |
| `[verify]` points still open | Test what the SRS says and log the difference; never weaken a check |

## 11. Open decisions for the owner
1. Open: start date, end date and number of testers.
2. Decided (28 Dec 2026): the GitHub run may take up to 10 minutes. This is a first limit without a measurement; check it after the first full run.
