# TicketTrail — Defects and SRS Gaps Found by Tests

The numbers start with `TD`, because `D1` to `D5` are owner decisions in the [test plan](test-plan.md). Severity uses the levels of
the [QA strategy](qa-strategy.md), section 7; the owner has not rated these yet. The 20 differences found before testing are in the
[SRS](../srs/tickettrail.md), section 6.3; they are added here when a test confirms them.

| # | Severity | Finding | SRS ID | Type | Status |
|---|---|---|---|---|---|
| TD1 | Not rated | A wrong password shows "Invalid credentials", but an unknown email shows "No account found for this email…". This reveals which accounts exist | FR-AUTH-02, NFR-SEC-04 | Possible defect or SRS gap | Open: the test follows the SRS and is marked as an expected failure |
| TD2 | Not rated | The API accepts passwords of 6 characters. The UI requires 8 or more, with an uppercase letter, a number and a symbol | FR-REG-04, API-01 | Possible defect or SRS gap | Open: UI and API are tested separately |
| TD3 | Not rated | The app saves `tt_token_expires`, but its JavaScript never reads it. The 24-hour limit in the browser may never apply **[verify]** | FR-AUTH-06 | Possible defect or SRS gap | Open: a test is planned |
| TD4 | Not rated | Validation errors include `details[]`, as the SRS says. Only the OpenAPI file leaves it out | API-01, API-08 | Gap in the OpenAPI file | The app agrees with the SRS; the tests check `details[]` |
| TD5 | Not rated | Login is limited to 10 requests per window for one email. The SRS does not say how many or for how long | API-15, NFR-SEC-05 | SRS gap | Open: the tests log in once per run |
| TD6 | Not rated | The same user id is called `user.id` at login, but `user.userId` in `/auth/me` | API-02, API-03 | Possible defect or SRS gap | Open |
| TD7 | Not rated | A manual check reported "incorrect email" for a wrong password. The app's code and the live API show "Invalid credentials" | FR-AUTH-02 | Not confirmed by the tests | A test checks that the message names no field; it passes |
