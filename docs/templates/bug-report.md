# Template: bug report

One file per bug: `docs/<app>/bugs/<BUG ID>.md`. The layout is the same as in Jira, so that it can be copied.
The AI writes a draft after a failed test case. **It becomes a Jira ticket only after the owner approves it.**

## Copy this

```markdown
# BUG-<number>: [<Module>][<Page>] <What is wrong>

## Details

| Field | Value |
|---|---|
| Type | QA-Bug |
| Priority | High / Medium / Low |
| Bug Severity | Critical / High / Medium / Low |
| Bug Category | Functional / UI / Security / Performance / Accessibility |
| Affects Version/s | <version, or None> |
| Environment | <environment> |
| Test Type | Feature / Regression |
| Labels | SQA |
| Test Case | <TC ID> |
| SRS ID | <SRS ID> |
| Impacted Areas | <areas> |
| Report Status | Draft / Approved / Rejected / Fixed / Closed |
| Jira | <ticket ID, after it is created> |

## Description

**Steps to Reproduce:**
1. <step>

**Actual Result:**
<what happened, with the exact text or status>

**Expected Result:**
<what the SRS says, with the exact text or status>

**Evidence:** <screenshot or response>
```

## Rules
- **Title:** the module, the page, and what is wrong. Not the cause, unless it is proven.
- **Steps:** start from a known state, so that a developer can repeat them. Say how often it happens if it is not always.
- **Expected result:** exact, and from the SRS. Not "the appropriate status", but the name of the status.
- **Severity** is the damage; use the levels in `docs/<app>/qa-strategy.md`. **Priority** is how soon to fix it. The owner decides both.
- **The SRS does not say what should happen?** Then it is not a bug report. Log an SRS gap and ask the business analyst.
- **No secrets:** no password, token or real customer data, also not in a screenshot.
- **The number** is unique for all apps. Never reuse it.
- **Report Status** is changed only by `python scripts/bug_review.py mark`, after the owner's decision.
- Add one line to `docs/<app>/defects.md`, so that all defects of an app are in one list.

Check the reports with `python scripts/bug_review.py`.

## Example

The known difference D3 of ShopSphere in this format. No Jira ticket was created.

# BUG-01: [ShopSphere][Product API] Error message shows an internal class name

## Details

| Field | Value |
|---|---|
| Type | QA-Bug |
| Priority | Low |
| Bug Severity | Low |
| Bug Category | Security |
| Affects Version/s | None |
| Environment | Public practice site |
| Test Type | Feature |
| Labels | SQA |
| Test Case | TC-S26 |
| SRS ID | API-SHOP-21 |
| Impacted Areas | Product details page (FR-SHOP-PRD-08) |
| Report Status | Draft |
| Jira | — |

## Description

**Steps to Reproduce:**
1. Log in through the API with an own account.
2. Send `GET /product/get-product-detail/999999` with the token.

**Actual Result:**
Status 404. The message is "No query results for model [App\\Models\\Product] 999999".

**Expected Result:**
Status 404, with a message that contains no stack trace, SQL, file path or internal class name.

**Evidence:** `tests/api/shop/test_shop_security.py`, expected failure D3.
