# ShopSphere: Design Compliance Review (SHOP-DESIGN-R1)

> Date: 28 Dec 2026. Reviewer: Claude Code (AI design review). Decisions: the project owner ("apply all", 28 Dec 2026).
> Checked: `docs/shopsphere/system-design.md` (SD), `docs/shopsphere/test-architecture.md` (TA), ADR-0002 and ADR-0003, against `docs/srs/shopsphere.md` v1.2.
> `docs/shopsphere/extra/design/interfaces.md` (IF) and `docs/shopsphere/extra/design/data-model.md` (DM) were written on the same day and are used as references.
> Scope: all 28 P1 functional requirements, all 22 API requirements and all 14 quality requirements (P2 and P3 are marked).
>
> **Limits of this review:** it was made after the strategy and the API tests, not before them. The same AI wrote the design and
> this review, so an independent check by a person is still useful.

**Status legend:**
- **Compliant:** the design covers the requirement and agrees with it.
- **Partial:** the design covers it, but something is missing, can't be tested now, or is `[verify]`.
- **Missing:** no part of the design covers it.
- **Conflict:** the app differs from the SRS. Every Conflict is a possible defect or SRS gap; no side is picked.

The status and the evidence show the result **before** the changes. The Decision column says what was done.
The status is about the **design**, not about test results. TC numbers are in the [test plan](../../test-plan.md).

## 1. Functional requirements (P1)

| SRS ID | Covered by | Status | Evidence | Suggested action | Decision |
|---|---|---|---|---|---|
| FR-SHOP-REG-01 | SD F1; IF-01 | Compliant | Form, endpoint and success page are described. TC-S01, TC-S36 | — | — |
| FR-SHOP-REG-02 | SD F1; IF-01 | Compliant | TC-S37 counts the requests. The 18+ rule exists only in the UI (SRS §6.2 #2, already logged) | — | — |
| FR-SHOP-REG-03 | SD §3; IF-01 | Compliant | 400 for an existing email. TC-S02 | — | — |
| FR-SHOP-REG-04 | SD §3; IF-01 | Compliant | 422 with the field. TC-S03, TC-S38 | — | — |
| FR-SHOP-REG-05 | SD §3; IF-01 | Compliant | `confirmPassword` is in the request. TC-S03, TC-S38 | — | — |
| FR-SHOP-AUTH-01 | SD §5, F2; IF-02 | Compliant | The stored values are listed. TC-S29 | — | — |
| FR-SHOP-AUTH-02 | SD §3; IF-02 | Compliant | One 401 message; TC-S30 simulates the 429 reply | — | — |
| FR-SHOP-AUTH-03 | SD F2; IF-02 | Compliant | TC-S31 | — | — |
| FR-SHOP-AUTH-04 | SD §5; IF-03 | Compliant | The page addresses are in `src/api/endpoints.py`. TC-S32 | — | — |
| FR-SHOP-AUTH-05 | SD §5; IF-03 | Compliant | "Any API call returns 401" leads to LoggedOut. TC-S33 | — | — |
| FR-SHOP-AUTH-06 | SD §5; TA §5; IF-05 | Compliant | Ends one token only. TC-S08, TC-S34 | — | — |
| FR-SHOP-PWD-01 | SD F3, §5; IF-06 | Compliant | Ends all tokens. TC-S09, TC-S39. The weak reset is accepted by the owner (SRS §6.2 #1) | — | — |
| FR-SHOP-PWD-02 | SD §3; IF-06 | Compliant | 404 without a match. TC-S10, TC-S40 | — | — |
| FR-SHOP-PRD-01 | SD F4; IF-07 | Conflict | The app shows `$ 10.5`, the SRS wants `$ 10.50` (SRS §6.2 #15). SD does not mention the price format | Keep TC-S43 as an expected failure | **Applied:** stays an expected failure (TC-S43) |
| FR-SHOP-PRD-07 | SD F4; IF-08 | Compliant | TC-S15, TC-S47 | — | — |
| FR-SHOP-CART-01 | SD F5; IF-09 | Compliant | The count is in units (SD §10). TC-S16, TC-S49 | — | — |
| FR-SHOP-CART-02 | SD F5; IF-09 | Partial | The maximum quantity is still an open question in the SRS (§6.1) | Owner: is "no maximum" the rule? | **Open:** SRS question for the owner |
| FR-SHOP-CART-03 | SD F5; IF-10 | Conflict | The same price format problem as FR-SHOP-PRD-01 | As FR-SHOP-PRD-01 | **Applied:** as FR-SHOP-PRD-01 |
| FR-SHOP-CART-04 | SD F5; IF-11 | Compliant | The whole line is removed. TC-S17, TC-S50 | — | — |
| FR-SHOP-CHK-01 | SD F6; IF-13 | Compliant | "One order line per unit" is in the sequence diagram. TC-S52 | — | — |
| FR-SHOP-CHK-03 | SD F6, §10; IF-12 | Partial | The rounding rule can't be tested with today's whole-number prices (SRS §6.2 #22) | Accept; test it when a price has cents | **Accepted** |
| FR-SHOP-CHK-06 | SD F6; IF-18 | Partial | SD does not say where the country list comes from, or if the API accepts `bangladesh` | Answer Q1 in IF §3 before batch 5 | **Applied:** Q1 is answered before batch 5 |
| FR-SHOP-CHK-07 | SD F6, §10; IF-13, IF-20 | Compliant | TC-S57 | — | — |
| FR-SHOP-CHK-08 | SD §7; TA §6 | Compliant | Requests and orders are counted. TC-S58 | — | — |
| FR-SHOP-CHK-11 | — (only strategy §3 and TC-S59) | Missing | The requirement is new in SRS v1.2. SD flow F6 ends at CHK-10, and SD §7 and TA §6 don't mention the lost reply | Add it to SD F6 and §7, and to TA §6 | **Applied:** SD F6, §7; TA §6 |
| FR-SHOP-ORD-01 | SD F7; IF-14 | Compliant | TC-S23, TC-S61. Who sorts the list is open (IF Q3) | — | — |
| FR-SHOP-ORD-02 | SD F7; IF-15 | Compliant | TC-S23, TC-S61 | — | — |
| FR-SHOP-ORD-03 | SD §3, R6; TA §4 | Compliant | 403 and a second account. TC-S22, TC-S62 | — | — |

## 2. API requirements

P1 unless marked.

| SRS ID | Covered by | Status | Evidence | Suggested action | Decision |
|---|---|---|---|---|---|
| API-SHOP-01 | SD §3; IF-01 | Compliant | TC-S01 to TC-S03 | — | — |
| API-SHOP-02 | SD §3; IF-02 | Compliant | TC-S04, TC-S05 | — | — |
| API-SHOP-03 | SD §3; IF-03 | Partial | Missing and invalid tokens are done (TC-S06). An expired token needs the manual check TC-S73 | Choose a person for TC-S73 (test plan S2) | **Open:** no person chosen yet |
| API-SHOP-04 (P3) | SD §5; IF-03 | Compliant | TC-S07 | — | — |
| API-SHOP-05 (P2) | SD §3; IF-04 | Compliant | TC-S07 | — | — |
| API-SHOP-06 | SD §5; IF-05 | Compliant | TC-S08 | — | — |
| API-SHOP-07 | SD §3; IF-06 | Partial | The 403 for the demo account is never tested, on purpose | Accept (already in strategy §2) | **Accepted** |
| API-SHOP-08 | SD §3; IF-07 | Partial | SD lists no 422. No test uses `productSubCategory[]`, although "each filter" is part of the rule | Add 422 to SD §3; add the filter to TC-S14 | **Applied:** SD §3; new test in TC-S14 |
| API-SHOP-09 | SD §3; IF-08 | Compliant | TC-S15 | — | — |
| API-SHOP-10 | SD §3; IF-09 | Partial | SD lists no 422 for an unknown or missing product. TC-S16 checks it | Add 422 to SD §3 | **Applied:** SD §3 |
| API-SHOP-11 | SD §3; IF-10 | Compliant | TC-S16 | — | — |
| API-SHOP-12 | SD §3; IF-11 | Compliant | TC-S17 | — | — |
| API-SHOP-13 | SD §3; IF-12 | Compliant | TC-S18 | — | — |
| API-SHOP-14 | SD §3, §10; IF-13 | Partial | The 422 is in SD §10 but not in the endpoint table. TC-S19, TC-S20 | Add 422 to SD §3 | **Applied:** SD §3 |
| API-SHOP-15 | SD §6, §10; IF-13 | Partial | The price rule is covered (TC-S21), rounding can't be tested now | As FR-SHOP-CHK-03 | **Accepted** |
| API-SHOP-16 | SD §3; IF-14 | Compliant | TC-S22, TC-S23 | — | — |
| API-SHOP-17 | SD §3; IF-15 | Compliant | TC-S22, TC-S23 | — | — |
| API-SHOP-18 | SD §3; IF-16 | Partial | SD lists no 404 for an unknown or deleted order. TC-S23 checks it | Add 404 to SD §3 | **Applied:** SD §3 |
| API-SHOP-19 (P2) | SD §3; IF-17 | Compliant | TC-S24 | — | — |
| API-SHOP-20 (P2) | SD R3; TA §6; IF-22 | Partial | TA has both measured limits. SD R3 has only the 10 per email, and not that three endpoints share it (D1, D2) | Correct SD R3 | **Applied:** SD R3 |
| API-SHOP-21 (P2) | SD §7 | Conflict | Internal class name (D3) and PHP version (D4) are visible | Keep TC-S26 as an expected failure | **Applied:** stays an expected failure (TC-S26) |
| API-SHOP-22 | SD R1, R6; TA §4 | Compliant | TC-S25 | — | — |

## 3. Non-functional requirements

| SRS ID | Covered by | Status | Evidence | Suggested action | Decision |
|---|---|---|---|---|---|
| NFR-SHOP-SEC-01 (P1) | SD R6; ADR-0002; TA §4 | Compliant | Two own accounts. TC-S22, TC-S24, TC-S25 | — | — |
| NFR-SHOP-SEC-02 (P1) | SD §7 | Partial | SD names only the browser storage. The SRS also wants API replies and page addresses. TC-S41 has all three | Add both places to SD §7 | **Applied:** SD §7 |
| NFR-SHOP-SEC-03 (P1) | SD §7 | Partial | TC-S28 checks only the login page. The API carries the token, and `http://` for the API is not checked | Add one check with an API address, without a real token | **Applied:** new test in TC-S28 |
| NFR-SHOP-SEC-04 (P2) | SD §5, §7; TA §8 | Partial | The 24 hours are `[verify]`, manual check TC-S73 | As API-SHOP-03 | **Open:** as API-SHOP-03 |
| NFR-SHOP-SEC-05 (P2) | SD §7 | Partial | The API part is done (TC-S27: no 5xx). **"Never executed" can only be seen in a browser, and no test case checks it** | Add a UI case: harmful text in search, coupon and country must not run | **Applied:** SD §7, TA §6; new case TC-S75, to do in batch 5 |
| NFR-SHOP-PERF-01 (P2) | SD §7 | Compliant | TC-S70, reported only | — | — |
| NFR-SHOP-PERF-02 (P2) | SD §7; TA §1 | Compliant | TC-S66 | — | — |
| NFR-SHOP-REL-01 (P2) | SD §7; TA §1 | Compliant | TC-S66 | — | — |
| NFR-SHOP-REL-02 (P2) | SD §7; TA §8; IF-23 | Partial | No design for switching it on: neither the fixtures nor `ShopApiClient` can do it. The API tests also need the four groups | Design one switch, e.g. a pytest option, before batch 6 | **Applied:** designed in TA §8, not built yet |
| NFR-SHOP-A11Y-01 (P2) | SD §7; TA §11 | Compliant | Package approved. TC-S67 | — | — |
| NFR-SHOP-A11Y-02 (P2) | SD §7 | Compliant | TC-S68 | — | — |
| NFR-SHOP-A11Y-03 (P2) | SD §7 | Conflict | Price filters have no label, and many errors disappear (SRS §6.2 #18) | Keep TC-S69 as an expected failure | **Applied:** stays an expected failure (TC-S69) |
| NFR-SHOP-COMP-01 (P3) | TA §1, §8 | Partial | The nightly run does not exist yet | Set it up, or run it once by hand in batch 6 | **Applied:** once by hand in batch 6 (TA §8) |
| NFR-SHOP-COMP-02 (P3) | TA §1, §8 | Partial | As NFR-SHOP-COMP-01 | As NFR-SHOP-COMP-01 | **Applied:** as NFR-SHOP-COMP-01 |

## 4. Totals (before the changes)

| Group | Compliant | Partial | Missing | Conflict |
|---|---|---|---|---|
| FR P1 (28) | 22 | 3 | 1 | 2 |
| API (22) | 13 | 8 | 0 | 1 |
| NFR (14) | 6 | 7 | 0 | 1 |
| **All (64)** | **41** | **18** | **1** | **4** |

**The three most important findings:**
1. NFR-SHOP-SEC-05: no test case checks that harmful text is not executed in the browser.
2. FR-SHOP-CHK-11 (P1): the lost reply is in the strategy and the test plan, but not in the design.
3. NFR-SHOP-REL-02: nobody has designed how challenge mode is switched on.

## 5. Cross-document inconsistencies

| # | Finding | Suggested action | Decision |
|---|---|---|---|
| C1 | SD says it was read against SRS v1.0. The SRS is now v1.2 | Update SD to v1.2 | **Applied** |
| C2 | SD flow F6 lists FR-SHOP-CHK-01..10. CHK-11 is missing | Update SD F6 | **Applied** |
| C3 | SD §9 says that SRS §6.2 has 20 more differences. It has 22 | Update the number, or leave it out | **Applied:** number left out |
| C4 | SD §9.1 and SRS §6.2 #11 say that no reset limit is documented. That is still true for the API reference, but TC-S12 showed that a limit exists | Add the test result to SD §9.1. The SRS text is an owner decision (D2) | **Applied** in SD §9.1. SRS text (D2): **open** |
| C5 | SD R3 and strategy §5 give the limit as "10 logins per minute per email". TA §6 has the measured limits: 10 for one email and 30 in total, shared by register, login and reset | Point both to TA §6 | **Applied** |
| C6 | SD §4 shows an order without `productOrderedId`, but the API returns it. The discount from the CSV is also missing | Add the first; mark the second `[verify]` | **Applied:** SD §4 |
| C7 | The "Where" line of batch 2 in the test plan leaves out `test_shop_security.py` | Add the file name | **Applied** |
| C8 | The SRS does not say what happens to the cart when an order is refused | Owner: add a rule to API-SHOP-14? | **Open:** SRS question for the owner |

## 6. Gold plating

Parts of the design without a requirement:

| Element | Suggested action | Decision |
|---|---|---|
| `productOrderId[]` in the create-order reply (SD §9.2) | Keep as a note, no test | **Applied:** note only |
| Thank-you page opened without an order (SD §9.2) | Keep as a note. Look at it in the exploratory session TC-S74 | **Applied:** note only |
| DM: TOKEN and COUPON as tables | Keep as `[verify]`, no test may depend on them | **Applied:** note only |

## 7. Open owner decisions

The SRS was not changed in this round, because the owner has to ask for SRS changes explicitly.

1. Is "no maximum quantity" the rule (FR-SHOP-CART-02)?
2. Should the SRS say that the cart stays unchanged when an order is refused (C8)?
3. Should the SRS text about the limits be corrected (D1, D2, C4)?
4. Who does the manual check TC-S73 (test plan S2)?
