# Template: manual test cases

One file per area: `docs/<app>/test-cases/TC_<jira>_<number>_<area>.md`, for example `docs/shop/test-cases/TC_QA-1023_001_checkout.md`.
Columns, priorities and results come from `docs/settings.md`.
The AI writes the cases, the owner reviews them, and only then are they run.

## Copy this

```markdown
# Test cases: <App>, <area>

SRS: docs/srs/SRS_<jira>_<number>.md, version <locked version>
Test plan: docs/<app>/test-plans/PLAN_<jira>_<number>.md, cases <first ID> to <last ID>

| ID | SRS ID | Priority | Feature | Name | Precondition | Steps | Test Data | Expected Result | Status | Actual Result | Impacted Areas | Review | Automation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
```

## The columns

| Column | What to write |
|---|---|
| **ID** | The ID of the check in the test plan plus a number: `TC-QA1023-57-01`. Never reuse an ID |
| **SRS ID** | The requirement that the case proves. No SRS ID, no test case |
| **Priority** | `P1`, `P2` or `P3`, the same as in the SRS |
| **Feature** | The area of the app, such as Checkout |
| **Name** | What is checked, in one short sentence |
| **Precondition** | What must be true before step 1: login, data, settings |
| **Steps** | Numbered, one user action per step |
| **Test Data** | Exact values. Never a real password, token or customer data |
| **Expected Result** | Starts with the number of the step it belongs to. Exact text, value or status |
| **Status** | `Not Run`, `Pass`, `Fail` or `Blocked` |
| **Actual Result** | What really happened. Required for `Fail` and `Blocked` |
| **Impacted Areas** | Other areas that this action can change, with their SRS IDs. "None" if there are none |
| **Review** | `Draft`, `Approved`, `Rejected` or `Retired`. **Only the owner's decision changes it**, with `python scripts/case_review.py mark` |
| **Automation** | `No`, `Yes: <test name>`, or `Only: <reason>` for a check that can't be run by hand or MCP |

The columns Feature to Actual Result are the team's own pattern. The others connect a case with the SRS, the reviews and the automation.

## Rules
- **One case, one behaviour.** Write separate cases for valid, invalid and limit values.
- **The expected result is exact.** "The correct status is shown" is not allowed. If the SRS does not give the exact result, that is an
  SRS gap: put it on the question sheet.
- **Every impacted area is checked:** in the expected result of this case, or in another case that you name.
- **The case can be repeated:** it prepares its own data and does not need another case to run first.
- **A changed case goes back to `Draft`** and `Not Run`, except when only Status, Actual Result or Automation changed.
- Use `<br>` for a new line inside a cell. Don't use the character `|` in a cell.

Check the file with `python scripts/case_review.py`. It finds missing cells, wrong IDs, vague results and cases that were changed after the
approval.

## Example

This shows the format only. The shop is made up.

| ID | SRS ID | Priority | Feature | Name | Precondition | Steps | Test Data | Expected Result | Status | Actual Result | Impacted Areas | Review | Automation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TC-QA1023-57-01 | FR-QA1023-CHK-07 | P1 | Checkout | Place an order with a valid country | Logged in with an own account. The cart has 1 unit of one product. Your Orders is empty | 1. Open the cart<br>2. Click Checkout<br>3. Type the country and choose it from the list<br>4. Click Place Order<br>5. Open Your Orders | Product: the first one in the list<br>Country: Bangladesh | 2. The order page shows 1 summary row<br>4. The page `/thanks` opens with the toast "Order Placed Successfully" and 1 order id<br>5. The same order id is in the list. The cart is empty | Not Run |  | Cart: count and content (FR-QA1023-CART-01, FR-QA1023-CART-05)<br>Order history (FR-QA1023-ORD-01) | Draft | No |
| TC-QA1023-56-01 | FR-QA1023-CHK-06 | P1 | Checkout | Refuse an order without a country | Logged in with an own account. The cart has 1 unit of one product. Your Orders is empty | 1. Open the cart<br>2. Click Checkout<br>3. Leave the country empty<br>4. Click Place Order<br>5. Open Your Orders | Product: the first one in the list<br>Country: empty | 4. The toast "Please Enter Full Shipping Information" is shown<br>5. The list is still empty | Not Run |  | Cart: the product is still there (FR-QA1023-CART-01) | Draft | No |
