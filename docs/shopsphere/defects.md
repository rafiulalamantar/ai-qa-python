# ShopSphere — Defects and SRS Gaps Found by Tests

These become GitHub Issues as soon as the `gh` tool is available (owner decision S3 in the [test plan](test-plan.md)).
Differences found before testing are in the [SRS](../srs/shopsphere.md), section 6.2; they are added here when a test confirms them.

| # | Severity | Finding | SRS ID | Type | Status |
|---|---|---|---|---|---|
| D1 | Low | Register, login and password reset share one limit of 30 requests per minute for all emails together. If it counts per IP address **[verify]**, people behind one office or school network can block each other. The API reference does not mention it | API-SHOP-20 | SRS gap | Open: owner decides if the SRS needs a rule |
| D2 | Low | The limit of 10 per minute for one email counts register, login and reset together. The SRS describes it as separate limits, and still says that no reset limit is documented | API-SHOP-20, FR-SHOP-PWD-04 | SRS gap | Open: SRS text to be corrected |
| D3 | Low | Opening an unknown product returns 404 with an internal class name in the message: "No query results for model [App\\Models\\Product] 999999". The trial showed the same kind of message for a deleted order (SRS 6.2 #19) | API-SHOP-21, FR-SHOP-PRD-08, API-SHOP-18 | Possible defect or SRS gap | Open: test TC-S26 is marked as an expected failure |
| D4 | Low | The `X-Powered-By` response header shows the PHP version (SRS 6.2 #17) | API-SHOP-21 | Possible defect or SRS gap | Open: test TC-S26 is marked as an expected failure |
