# ShopSphere — Interfaces and Integration Points (QA view)

> Written on 28 Dec 2026, after the QA strategy and the API tests, so that both example apps have the same design files.
> Sources: `docs/srs/shopsphere.md` v1.2, `docs/shopsphere/system-design.md`, `docs/shopsphere/test-architecture.md`, `docs/shopsphere/defects.md`
> and the API tests in `tests/api/shop/`. There is no OpenAPI file. Anything not confirmed is marked **[verify]**.
> Paths are relative to the API base `https://www.qapracticelabs.com/api/ecom`. In code they live only in `src/api/endpoints.py`.

## 0. Conventions used below

| Item | Value |
|---|---|
| Login | `Authorization: Bearer <token>` or `Authorization: <token>` (API-SHOP-04) |
| Works without a token | Only register, login and password reset |
| Missing or invalid token | 401 `{"message":"Unauthenticated."}` |
| Error body | `{"message": "..."}`; for 422 also `errors.<field>[]` |
| Another user's order | **403**, not 404 (TicketTrail uses 404) |
| Invalid input | **422**, not 400 (TicketTrail uses 400). Exception: an email that is already registered gives 400 |
| Too many requests | 429 "Too Many Attempts." with `Retry-After` |
| Not documented | 5xx replies, and the reply above 300 requests per minute **[verify]** |
| External services | None known. Payment and email are out of scope (SRS §1) |

## 1. Interface catalogue

Types: **UI→API** = a page calls the API. **UI only** = no request is sent. **API→data** = the API changes its own data; tests see
it only through other requests. **External** = a switch or document around the app.

"401" applies to every row with login "Token" and is not repeated.

| ID | Interface | Type | Endpoint or page | Request | Response | Login | Error cases | SRS IDs |
|---|---|---|---|---|---|---|---|---|
| IF-01 | Register | UI→API | `/client/auth/register` → `POST /auth/register` | `firstName`, `lastName`, `userEmail`, `userMobile`, `userPassword`, `confirmPassword`, optional `occupation`, `gender`. The 18+ box is not sent | 201 `message` | none | 400 email exists; 422; 429 | FR-SHOP-REG-01..06, API-SHOP-01 |
| IF-02 | Login | UI→API | `/client/auth/login` → `POST /auth/login` | `userEmail`, `userPassword` | 200 `token`, `userId`, `message` | none | 401 same message for wrong password and unknown email; 422; 429 | FR-SHOP-AUTH-01..03, API-SHOP-02, API-SHOP-20 |
| IF-03 | Token handling | UI→API | `localStorage` → `Authorization` header of every protected call | Token | — | Token | 401 → the UI goes to login and clears the storage | FR-SHOP-AUTH-04, FR-SHOP-AUTH-05, FR-SHOP-AUTH-07, API-SHOP-03, API-SHOP-04 |
| IF-04 | Current user | UI→API **[verify that a page uses it]** | `GET /auth/me` | — | 200 `userId`, `firstName`, `lastName`, `userEmail` | Token | — | API-SHOP-05 |
| IF-05 | Sign out | UI→API | Sign Out → `POST /auth/logout` | — | 200 "Logout Successfully" | Token | — | FR-SHOP-AUTH-06, API-SHOP-06 |
| IF-06 | Password reset | UI→API | `/client/auth/password-new` → `POST /auth/password-new` | `userEmail`, `userMobile`, `userPassword`, `confirmPassword` | 200 "Password Changed Successfully" | none | 404 no match; 422; 429; 403 demo account (never test) | FR-SHOP-PWD-01..04, API-SHOP-07 |
| IF-07 | List and filter products | UI→API | `/client/dashboard/dash` → `POST /product/get-all-products` | all optional: `productName`, `minPrice`, `maxPrice`, `productCategory[]`, `productSubCategory[]`, `productFor[]` | 200 `data[]`, `count` | Token | 422 bad price or unknown category | FR-SHOP-PRD-01..06, API-SHOP-08 |
| IF-08 | Product details | UI→API | `/client/dashboard/product-details/{id}` → `GET /product/get-product-detail/{id}` | id in the path | 200 `data` | Token | 404 (shows a class name, D3) | FR-SHOP-PRD-07, FR-SHOP-PRD-08, API-SHOP-09 |
| IF-09 | Add to cart | UI→API | List or details page → `POST /user/add-to-cart` | `productId` (number) | 200 `message`, `count` | Token | 422 unknown or missing product | FR-SHOP-CART-01, FR-SHOP-CART-02, API-SHOP-10 |
| IF-10 | Read cart and count | UI→API | `/client/dashboard/cart` and the menu → `GET /user/get-cart-products`, `GET /user/get-cart-count` | — | 200 `products[]` with `quantity`, `count`; 200 `count` | Token | — | FR-SHOP-CART-03, FR-SHOP-CART-05, FR-SHOP-CART-06, API-SHOP-11, API-SHOP-22 |
| IF-11 | Remove from cart | UI→API | Cart page → `DELETE /user/remove-from-cart/{productId}` | id in the path | 200, the whole line is gone | Token | 404 not in the cart | FR-SHOP-CART-04, API-SHOP-12 |
| IF-12 | Check a coupon | UI→API | `/client/dashboard/order` → `POST /order/apply-coupon` | `couponCode` | 200 `discountPercent` | Token | 404 "Invalid Coupon" | FR-SHOP-CHK-03, FR-SHOP-CHK-04, API-SHOP-13 |
| IF-13 | Create order | UI→API | `/client/dashboard/order` → `POST /order/create-order` → `/client/dashboard/thanks` | `orders[{country, productOrderedId}]`, optional `couponCode` | 201 `orders[]`, `productOrderId[]`, `message` | Token | 422, and nothing is created; lost reply → "Network error, please retry" | FR-SHOP-CHK-01, FR-SHOP-CHK-02, FR-SHOP-CHK-06..11, API-SHOP-14, API-SHOP-15 |
| IF-14 | List orders | UI→API | `/client/dashboard/myorders` → `GET /order/get-orders-for-customer/{userId}` | user id in the path | 200 `data[]`, `count` | Token | 403 another user | FR-SHOP-ORD-01, FR-SHOP-ORD-05, API-SHOP-16 |
| IF-15 | Order details | UI→API | `/client/dashboard/order-details/{id}` → `GET /order/get-orders-details?id={orderId}` | order id | 200 `data` | Token | 403 another user; 404 unknown | FR-SHOP-ORD-02, FR-SHOP-ORD-03, API-SHOP-17 |
| IF-16 | Delete order | UI→API | Your Orders → `DELETE /order/delete-order/{orderId}` | order id | 200 "Orders Deleted Successfully" | Token | 403 another user; 404 unknown or already deleted | FR-SHOP-ORD-04, API-SHOP-18 |
| IF-17 | Download CSV | UI→API | Thank-you page → `GET /order/download-csv` | — | 200 `text/csv` as attachment | Token | — | FR-SHOP-ORD-06, API-SHOP-19 |
| IF-18 | Country list | UI only **[verify]** | Country field on the order page | Typed text | At most 12 matching countries | page | Not on the list → toast, no request | FR-SHOP-CHK-05, FR-SHOP-CHK-06 |
| IF-19 | Browser storage | UI only | `localStorage`: `token`, `userId`, `userEmail`. `sessionStorage`: `shop.flash` and the last order ids | — | — | — | Order ids stay after Sign Out (SRS §6.2 #12) | FR-SHOP-AUTH-06, FR-SHOP-ORD-07, NFR-SHOP-SEC-02 |
| IF-20 | Ordered items leave the cart | API→data | Inside `POST /order/create-order` | — | Seen through IF-10 | — | Buy Now with a quantity above 1 **[verify]** | FR-SHOP-CHK-02, FR-SHOP-CHK-07 |
| IF-21 | Automatic clean-up | API→data | Accounts after 30 days, orders after 7 days, carts **[verify]** | — | — | — | Old test data disappears | FR-SHOP-CART-06, SRS §2 |
| IF-22 | Request limits | API→data | Register, login and reset: 10 per minute for one email and 30 in total, counted together. All requests: 300 per minute per user | — | 429 + `Retry-After` | — | Tests block each other (D1, D2) | API-SHOP-20, FR-SHOP-PWD-04 |
| IF-23 | Challenge mode | External | `?chaos=1` in the UI, `X-Chaos-Mode: 1` in the API | — | Same replies, but slower | — | Timeouts | NFR-SHOP-REL-02 |
| IF-24 | API reference | External | https://www.qapracticelabs.com/docs/api | — | Web page | none | Differs from the real API without notice | — (source of the SRS) |

All 17 endpoints are in the table: IF-10 has two, and IF-01, IF-02, IF-04 to IF-09 and IF-11 to IF-17 have one each.

## 2. Contract tests per interface

A contract test checks the status, the fields and the errors of one interface. The test case (TC) shows where it is.
"Done" means that the API test exists. UI cases are planned (batches 3 to 6).

### IF-01 Register
- **Status:** 201 for valid data, 400 for an existing email (also in upper case), 422 with the right field for invalid data. Done: TC-S01 to TC-S03.
- **UI:** no request is sent when a field, the age box or the password confirmation is wrong. Planned: TC-S37, TC-S38.
- **UI rule missing in the API:** the API does not know the 18+ rule. **Possible defect or SRS gap** (SRS §6.2 #2).

### IF-02 Login
- **Status and fields:** 200 with `token` and `userId`; 401 and 422 without a token. Done: TC-S04, TC-S05.
- **Same answer:** wrong password and unknown email give the same status and message. Done: TC-S05.
- **Limit:** the 11th login in a minute gives 429 with `Retry-After`. Done: TC-S11.

### IF-03 Token handling
- **Login needed:** all 14 protected endpoints give 401 without a token and with an invalid one. Done: TC-S06.
- **Both formats:** with and without `Bearer`. Done: TC-S07.
- **Expired token:** 401 after 24 hours **[verify]**. Manual: TC-S73.
- **UI:** each of the 7 dashboard pages without a token goes to login; an invalid token clears the storage. Planned: TC-S32, TC-S33.

### IF-04 Current user
- **Fields:** exactly the 4 user fields, no password data. Done: TC-S07.

### IF-05 Sign out
- **One login only:** this token gets 401, another login keeps working. Done: TC-S08.

### IF-06 Password reset
- **Success:** the new password works, the old one fails, earlier logins are ended. Done: TC-S09.
- **Errors:** 404 for no match and 422 for invalid data; the old password still works. Done: TC-S10.
- **Limit:** the 11th wrong attempt in a minute gives 429. Done: TC-S12.
- **Never test** the 403 of the shared demo account.

### IF-07 List and filter products
- **Status:** 200 without filters; 200 and empty for Min above Max; 422 for a bad price or category. Done: TC-S13.
- **Filters:** name, price, sub category, two categories (OR), category + "for" (AND). Done: TC-S14.
- **UI:** a late reply must not replace a newer one. Planned: TC-S45. HTML text is shown as text. Planned: TC-S75.

### IF-08 Product details
- **Fields:** the same data as in the list; 404 for an unknown id. Done: TC-S15.
- **Error text:** no internal class name. Expected failure (D3): TC-S26.

### IF-09 to IF-11 Cart
- **Quantity and count:** both count endpoints agree and count units. Done: TC-S16.
- **Refused:** an unknown or missing product gives 422 and changes nothing. Done: TC-S16.
- **Remove:** the whole line is gone; a second removal gives 404. Done: TC-S17.
- **Private:** user B never sees or changes the cart of user A. Done: TC-S25.

### IF-12 Check a coupon
- **Percent:** 10, 25 and 5, also in lower case; 404 for expired and unknown codes. Done: TC-S18.

### IF-13 Create order
- **Status:** 201 with one id per item. Every invalid case, and one valid + one invalid item, gives 422 and no order. Done: TC-S19.
- **Price:** the server decides it; a false price is ignored. Done: TC-S21.
- **Twice:** the same request sent twice creates two sets. Done: TC-S20. So the UI must prevent it. Planned: TC-S58, TC-S59.

### IF-14 to IF-16 Orders
- **Own orders:** list, open and delete; 404 for unknown and deleted ids. Done: TC-S23.
- **Another user:** 403 for list, details and delete, and the order is still there. Done: TC-S22.
- **Newest first:** checked only in the UI. Planned: TC-S61.

### IF-17 Download CSV
- **Private:** each file has only the orders of its owner, sent as an attachment. Done: TC-S24.
- **Name and columns:** planned: TC-S64.

### IF-18 Country list
- **Choice:** at most 12 matches; mouse, arrow keys, Enter and Esc. Planned: TC-S55.
- **Exact name:** a name in lower case or an unknown one creates no order. Planned: TC-S56.

### IF-19 Browser storage
- **After Sign Out:** the 3 session values are gone. Planned: TC-S34. The order ids are gone too. Expected failure: TC-S65.
- **No password:** planned: TC-S41.

### IF-20 to IF-23
- **IF-20:** the cart after an order (TC-S57) and after Buy Now with 3 units (TC-S53). Planned.
- **IF-21:** can't be tested in one run. Every test creates its own data instead.
- **IF-22:** TC-S11 and TC-S12 check the limit for one email. No test checks the total of 30, because it would block the other tests.
- **IF-23:** TC-S72. The switch is designed in the test architecture, section 8, and not built yet.

## 3. Open questions found while listing interfaces

| # | Question | Interface | How to answer it |
|---|---|---|---|
| Q1 | Where does the country list come from, and does the API accept a name in lower case? | IF-18, IF-13 | Read `client.js`; one API request with `bangladesh` |
| Q2 | Does any page use `GET /auth/me`? | IF-04 | Watch the requests of the dashboard |
| Q3 | Is the order list sorted by the API or by the page? | IF-14 | Create two orders and compare the API reply with the page |
| Q4 | Which reply comes above 300 requests per minute? | IF-22 | Ask the site owner. Don't try it: this is a shared public site |
| Q5 | Is the total of 30 per minute counted per IP address? | IF-22 | Ask the site owner (D1) |
| Q6 | Does the cart stay unchanged when an order is refused? | IF-13, IF-20 | One more check in TC-S19; the SRS needs a rule first |
