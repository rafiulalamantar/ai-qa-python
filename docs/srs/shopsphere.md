# ShopSphere — Software Requirements Specification (v1.2, 28 Dec 2026)

> Approved by the project owner on 28 Dec 2026 (review rounds SRS-R1 to SRS-R4). Built from the live pages, the app's own JavaScript, the published API
> reference, and a trial with one throwaway account on 28 Dec 2026. Anything these sources do not confirm is marked **[verify]**.
> Log app vs SRS differences as "possible defect or SRS gap".

## 1. Introduction

**Purpose:** numbered, testable requirements that every ShopSphere test and QA document traces back to.
All IDs contain `SHOP`, so they never clash with the TicketTrail IDs in `docs/srs.md`.

**Sources**
- App: https://www.qapracticelabs.com/client/auth/login (logic in `assets/js/client.js`)
- API reference: https://www.qapracticelabs.com/docs/api (17 endpoints, base URL `https://www.qapracticelabs.com/api/ecom`)
- There is no OpenAPI file for this app.

**In scope:** registration, login, session, logout, password reset, product list and filters, product details, cart,
checkout with coupon, order confirmation, order history and details, CSV download, REST API, data isolation.

**Out of scope:** real payment, delivery, email, product administration, load testing, the other apps on the same site.

| Term | Meaning |
|---|---|
| Product | Shared catalogue item with name, price, category, sub category, "for" group, description and image |
| Cart line | One product in the cart with a quantity |
| Order | One **unit** of one product. A cart line with quantity 3 creates 3 orders |
| Token | Login credential, sent as `Authorization: Bearer <token>` or `Authorization: <token>` |
| Toast | Short message shown for about 3.5 s, `role=alert` |
| Challenge mode | Practice mode with random delays: `?chaos=1` (UI) or `X-Chaos-Mode: 1` (API) |

## 2. Overall description

| User class | Access |
|---|---|
| Guest | Login, register and password reset pages; API reference |
| Registered user | Catalogue, own cart and own orders |
| Shared demo user | Same as registered, but the data is shared. **Not used for testing in this project** |

**Constraints**
- Public practice site with no DB access. All checks go through the UI or the public API.
- Accounts are deleted 30 days after registration, and orders after 7 days.
- Limits: 300 requests/min per user, 10 login attempts/min per email.
- The UI keeps the login in `localStorage` under `token`, `userId` and `userEmail`.
- Page protection is client-side: dashboard pages return HTTP 200 and the script redirects to login.

**Assumptions:** the catalogue has 12 products (stated on the login page) that tests don't change; tests create
their own throwaway accounts (ADR-0002) and never use the shared demo account; tests remove their cart items and orders.
Emails are not case-sensitive: `User@x.com` and `user@x.com` are the same account in registration, login and password reset (confirmed for login; **[verify]** the others).

**Test accounts** (owner decision, SRS-R1): the API cannot delete an account, so tests of successful registration and password
reset may create a few throwaway accounts with made-up details. These accounts expire after 30 days. A password reset test uses
an account of its own, because a reset ends every login of that account.

## 3. Functional requirements

P1 = must work for release · P2 = important · P3 = nice to have

### 3.1 Registration (FR-SHOP-REG)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-REG-01 | Register a new account | P1 | Valid First Name, Last Name, unique Email, 10-digit Phone Number, matching compliant passwords and the 18+ box checked → toast "Registered Successfully", heading "Account Created Successfully" and a Login link; the new account can log in |
| FR-SHOP-REG-02 | Names, email, phone and age box are checked before sending | P1 | Each invalid field shows its message: "*First Name is required", "*Last Name is required", "*Enter a valid email", "*Phone Number must be 10 digit", "*Please check above checkbox"; no `POST /auth/register` request is sent |
| FR-SHOP-REG-03 | Email must be unique | P1 | Registering an existing email, also in different upper/lower case, → toast "User already exists with this Email Id!"; the existing account's password still works |
| FR-SHOP-REG-04 | Password: 8+ characters with upper case, lower case, number and symbol | P1 | `Abcdef1!` accepted. `Abc1!xy` (7), `abcdef1!` (no upper), `ABCDEF1!` (no lower), `Abcdefg!` (no number), `Abcdefg1` (no symbol) are each rejected with an error toast that names the missing rule. Empty password and confirmation → toast "The user password field is required." |
| FR-SHOP-REG-05 | Passwords must match | P1 | Mismatch → toast "Password and Confirm Password must match with each other."; no request is sent |
| FR-SHOP-REG-06 | Occupation and Gender are optional | P3 | Registration succeeds with both left empty |

### 3.2 Login and session (FR-SHOP-AUTH)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-AUTH-01 | Log in with email and password | P1 | Valid credentials → `/client/dashboard/dash` with toast "Login Successfully"; `token`, `userId` and `userEmail` are stored |
| FR-SHOP-AUTH-02 | Wrong credentials rejected with one generic message | P1 | Wrong password and unknown email both show the toast "Incorrect email or password."; the user stays on login and no token is stored. After too many attempts (API-SHOP-20) the toast "Too Many Attempts." is shown and login works again once the limit has passed |
| FR-SHOP-AUTH-03 | Login fields are validated | P1 | Empty email → "*Email is required"; empty password → "*Password is required"; both empty → both messages; no `POST /auth/login` request is sent in these cases. Badly formed email → toast "The user email field must be a valid email address." (a request may be sent) |
| FR-SHOP-AUTH-04 | Dashboard pages need a session | P1 | With no token, opening any `/client/dashboard/*` page (`dash`, `product-details/{id}`, `cart`, `order`, `thanks`, `myorders`, `order-details/{id}`) → login page with "Please login to continue" |
| FR-SHOP-AUTH-05 | Rejected token ends the session | P1 | With an invalid or expired token, loading a dashboard page that calls the API → login page with "Session expired, please login again"; all three stored values are removed |
| FR-SHOP-AUTH-06 | Sign out | P1 | Sign Out → login page with "Logout Successfully"; all three stored values are removed; the old token gets 401 from `GET /auth/me`; other logins of the same account keep working |
| FR-SHOP-AUTH-07 | Logged-in user skips the login page | P3 | With a stored token, opening the login page → `/client/dashboard/dash` |

### 3.3 Password reset (FR-SHOP-PWD)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-PWD-01 | Set a new password | P1 | Registered email + its phone number + compliant matching passwords → login page with toast "Password Changed Successfully"; the new password works, the old one fails, and every earlier login of the account is ended |
| FR-SHOP-PWD-02 | Email and phone must belong to one account | P1 | No match → toast "No account matches this email and mobile number."; no password is changed |
| FR-SHOP-PWD-03 | Reset form is validated | P2 | Empty email → toast "Please Enter Email"; empty password → "Please Enter New password"; neither sends a request. The API rejects the rest, shown as a toast: empty phone → "The user mobile field is required."; 9 digits → "The user mobile field must be 10 digits."; mismatch → "Password and Confirm Password must match with each other."; weak password → as FR-SHOP-REG-04. No password is changed |
| FR-SHOP-PWD-04 | Reset attempts are limited | P2 | More than 10 wrong email + phone attempts in one minute for one email are refused with 429 and an error toast **[verify; proposed limit, same as login; none is documented]** |

### 3.4 Products (FR-SHOP-PRD)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-PRD-01 | List products | P1 | The dashboard shows one card per product with image, name, price, View and Add To Cart; "Showing N results" equals the number of cards and the API `count`. Prices have thousands separators, and 2 decimals when there are cents (`$ 10.50`, `$ 1,200`) |
| FR-SHOP-PRD-02 | Search by name | P2 | Typing sends one request after a 400 ms pause; only products whose name contains the text are shown; upper/lower case makes no difference. The results always match the current filters, also when an older reply arrives late |
| FR-SHOP-PRD-03 | Filter by price range | P2 | Only products with Min ≤ price ≤ Max are shown; Min above Max → no products |
| FR-SHOP-PRD-04 | Filter by category, sub category and "Search For" | P2 | Several values in one group widen the result (OR); different groups narrow it (AND) |
| FR-SHOP-PRD-05 | No results | P2 | No match → "No Products Found" and "Showing 0 results" |
| FR-SHOP-PRD-06 | Clear filters | P2 | Clear filters empties every filter and shows all products again |
| FR-SHOP-PRD-07 | Product details | P1 | View opens `/client/dashboard/product-details/{id}` with name, price, category line, description, image and Add to Cart, equal to the API data |
| FR-SHOP-PRD-08 | Unknown product | P3 | An unknown product id shows an error toast, a "not found" message that stays on the page, and no product data |

### 3.5 Cart (FR-SHOP-CART)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-CART-01 | Add to cart | P1 | Add To Cart on the list or the details page → toast "Product Added To Cart"; the cart count in the menu changes to the API `count`, which is the total number of units in the cart |
| FR-SHOP-CART-02 | Adding the same product again raises its quantity | P1 | The cart has one line for the product with "Quantity: 2"; there is no maximum quantity **[verify]** |
| FR-SHOP-CART-03 | Cart shows correct amounts | P1 | Each line shows name, price, quantity and price × quantity; Subtotal and Total equal the sum of the lines; price format as in FR-SHOP-PRD-01 |
| FR-SHOP-CART-04 | Remove from cart | P1 | Delete → toast; the whole line is gone, also when its quantity is above 1; the count and total are updated |
| FR-SHOP-CART-05 | Empty cart | P2 | "No Products in Your Cart !" with a Continue Shopping link; Checkout is hidden |
| FR-SHOP-CART-06 | Cart is kept between sessions | P2 | After Sign Out and a new login, the cart has the same lines, for up to 7 days **[verify]** |

### 3.6 Checkout (FR-SHOP-CHK)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-CHK-01 | Check out the whole cart | P1 | Checkout opens the order page with one summary row per unit; Subtotal equals the cart Total; the account email is shown |
| FR-SHOP-CHK-02 | Buy one product | P2 | Buy Now on a cart line opens the order page with one unit of that product only. After the order, only the ordered unit leaves the cart: with 3 units in the cart, 2 stay. Other lines stay unchanged **[verify]** |
| FR-SHOP-CHK-03 | Valid coupon | P1 | `PRACTICE10`, `QA25` and `FREESHIP` → "* Coupon Applied"; Discount is 10%, 25% and 5% of Subtotal; Total = Subtotal − Discount. Each order price is rounded to 2 decimals, and the Total is the sum of the order prices. Codes are not case-sensitive, and can be used again for a later order **[verify reuse]** |
| FR-SHOP-CHK-04 | Invalid coupon | P2 | Unknown code or `EXPIRED50` → "* Invalid Coupon", discount 0; empty code → toast "Please Enter Coupon" and no request |
| FR-SHOP-CHK-05 | Country selection | P2 | Typing shows up to 12 matching countries after about 300 ms; click, or arrow keys + Enter, selects one; Esc closes the list |
| FR-SHOP-CHK-06 | A country from the list is required | P1 | Empty or unknown country, or a name that is not written exactly as in the list (`bangladesh`), → toast "Please Enter Full Shipping Information"; no order is created |
| FR-SHOP-CHK-07 | Place an order | P1 | Valid country → `/client/dashboard/thanks` with toast "Order Placed Successfully" and one order id per unit; the same ids appear in Your Orders; the ordered items leave the cart |
| FR-SHOP-CHK-08 | Double click places the order once | P1 | Two rapid clicks on Place Order send one request and create one order per unit, not two (see 6.2 #3) |
| FR-SHOP-CHK-09 | Empty checkout | P2 | Opening the order page with an empty cart → cart page with "No Product in Your Cart" |
| FR-SHOP-CHK-10 | Payment fields are for practice only | P2 | An order succeeds with CVV and Name on Card empty; no payment data is sent in any request |
| FR-SHOP-CHK-11 | Retry after a lost reply does not order twice | P1 | The order reaches the server but the reply is lost → "Network error, please retry". Pressing Place Order again creates no second set: in total there is one new order per unit (see 6.2 #21) |

### 3.7 Orders (FR-SHOP-ORD)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-SHOP-ORD-01 | Order history | P1 | Your Orders lists only the user's own orders with id, image, name, price, date, View and Delete, newest first |
| FR-SHOP-ORD-02 | Order details | P1 | View shows order id, email, country, date, product and price, equal to the API data |
| FR-SHOP-ORD-03 | No access to another user's order | P1 | Opening another account's order id shows "You are not authorize to view this order" and none of its data |
| FR-SHOP-ORD-04 | Delete an order | P2 | Delete → toast "Orders Deleted Successfully"; the row is gone, also after a reload |
| FR-SHOP-ORD-05 | No orders | P3 | "You have No Orders to show at this time. Please Visit Back Us" with a link to the shop |
| FR-SHOP-ORD-06 | Download orders as CSV | P2 | The button on the thank-you page downloads `order-invoice_<email>.csv` containing all current orders of the user, with Order Id, Product Name, Price, Discount %, Country, Ordered By and Ordered Date |
| FR-SHOP-ORD-07 | Order ids are not kept after Sign Out | P2 | Place an order, Sign Out and log in as another user in the same tab → the thank-you page shows none of the first user's order ids (see 6.2 #12) |

## 4. API requirements
Base URL `https://www.qapracticelabs.com/api/ecom`. Bodies are JSON unless stated.

| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| API-SHOP-01 | Register: `POST /auth/register` | P1 | Valid → 201 "Registered Successfully"; duplicate email → 400; invalid body → 422 with `errors.<field>[]` (422 confirmed) |
| API-SHOP-02 | Login: `POST /auth/login` | P1 | Valid → 200 with `token`, `userId`, `message`; wrong password or unknown email → 401 "Incorrect email or password." (unknown email confirmed); empty body or bad email format → 422 (confirmed); no token on any failure |
| API-SHOP-03 | Token required | P1 | Every endpoint except register, login and password reset returns 401 `{"message":"Unauthenticated."}` without a token (confirmed for all 14) or with an invalid or expired one (invalid confirmed on `/user/get-cart-products`; expired is a manual check, see NFR-SHOP-SEC-04) |
| API-SHOP-04 | Both token formats work | P3 | `Authorization: Bearer <token>` and `Authorization: <token>` give the same result |
| API-SHOP-05 | Current user: `GET /auth/me` | P2 | 200 with `userId`, `firstName`, `lastName`, `userEmail`; no password data |
| API-SHOP-06 | Logout: `POST /auth/logout` | P1 | 200 "Logout Successfully"; the same token then gets 401; other tokens of the account keep working |
| API-SHOP-07 | Password reset: `POST /auth/password-new` | P1 | Match → 200; no match → 404 "No account matches this email and mobile number." (confirmed); invalid body → 422 (confirmed); demo account → 403 (from the reference, **do not test**: it targets the shared account) |
| API-SHOP-08 | List products: `POST /product/get-all-products` | P1 | Empty body → 200 with all products in `data[]`, and `count` equal to its length; each filter returns only matching products; `minPrice` above `maxPrice` → 200 with empty `data`; negative or non-numeric price, or an unknown category → 422 |
| API-SHOP-09 | Product details: `GET /product/get-product-detail/{id}` | P1 | 200 with `data`; unknown id → 404 |
| API-SHOP-10 | Add to cart: `POST /user/add-to-cart` | P1 | 200 "Product Added To Cart" with the new `count`; unknown or missing `productId` → 422 and the cart is unchanged |
| API-SHOP-11 | Read cart: `GET /user/get-cart-products`, `GET /user/get-cart-count` | P1 | 200; both return the same `count`; `count` is the total number of units; each product has a `quantity` |
| API-SHOP-12 | Remove from cart: `DELETE /user/remove-from-cart/{productId}` | P1 | 200 and the whole line is gone, also when its quantity is above 1; not in the cart → 404 |
| API-SHOP-13 | Coupon: `POST /order/apply-coupon` | P1 | `PRACTICE10` → 10, `QA25` → 25, `FREESHIP` → 5 in `discountPercent`; `EXPIRED50` or unknown → 404 "Invalid Coupon" |
| API-SHOP-14 | Create order: `POST /order/create-order` | P1 | 201 with one id in `orders[]` per requested item; missing or unknown country, unknown product, empty `orders` or invalid `couponCode` → 422 and no order is created. All or nothing: one invalid item in the request means no order at all. The same request sent twice creates two sets of orders, so the UI must prevent it (FR-SHOP-CHK-08) **[verify]** |
| API-SHOP-15 | Order price is set by the server | P1 | `orderPrice` equals the catalogue price less the coupon discount, rounded to 2 decimals; the order prices add up to the Total shown at checkout; a price sent by the client is ignored |
| API-SHOP-16 | List orders: `GET /order/get-orders-for-customer/{userId}` | P1 | Own id → 200 with `data[]` and `count`; another user's id → 403 |
| API-SHOP-17 | Order details: `GET /order/get-orders-details?id={orderId}` | P1 | Own → 200; another user's → 403 "You are not authorize to view this order"; unknown → 404 |
| API-SHOP-18 | Delete order: `DELETE /order/delete-order/{orderId}` | P1 | Own → 200 "Orders Deleted Successfully" and it is gone from the list; another user's → 403 and it still exists for its owner; unknown or already deleted → 404 |
| API-SHOP-19 | CSV: `GET /order/download-csv` | P2 | 200 `text/csv` as an attachment, with only the user's own orders |
| API-SHOP-20 | Login rate limit | P2 | The 11th login attempt in one minute for one email → 429 "Too Many Attempts." with a `Retry-After` header. Test only with a made-up email, never with the main account |
| API-SHOP-21 | Errors show no internal details | P2 | Every 4xx/5xx body has a `message` and no stack trace, SQL or file path; response headers show no server version (see 6.2 #17) |
| API-SHOP-22 | Carts are private | P1 | User B adding, reading or removing products never shows or changes user A's cart: A's products, quantities and `count` stay the same |

## 5. Non-functional requirements
| ID | Requirement | P | Measure |
|---|---|---|---|
| NFR-SHOP-SEC-01 | User data isolated | P1 | FR-SHOP-ORD-03 and API-SHOP-16 to API-SHOP-19 and API-SHOP-22 pass with two own accounts |
| NFR-SHOP-SEC-02 | Passwords never exposed | P1 | The password is in no API response, URL or browser storage |
| NFR-SHOP-SEC-03 | HTTPS only | P1 | `http://` requests redirect to `https://` (308 confirmed on the login page) |
| NFR-SHOP-SEC-04 | Token lifetime | P2 | The token stops working (401) 24 hours after login **[verify]**. Manual check: save a token and try it the next day |
| NFR-SHOP-SEC-05 | Harmful input is plain text | P2 | HTML or SQL text in search, name, coupon and country fields is never executed and never causes a 5xx response |
| NFR-SHOP-PERF-01 | Pages are responsive | P2 | Login form and first product card visible within 3 s of navigation, challenge mode off: middle value of 5 loads |
| NFR-SHOP-PERF-02 | Waiting is visible | P2 | The loader is shown while an API call is running and hidden afterwards |
| NFR-SHOP-REL-01 | Network errors are handled | P2 | When a request fails, "Network error, please retry" is shown and the loader disappears |
| NFR-SHOP-REL-02 | Works in challenge mode | P2 | P1 tests pass 3 runs in a row with `?chaos=1`, without fixed waits. Runs reuse one login and stay under the limits in section 2 |
| NFR-SHOP-A11Y-01 | WCAG 2.1 AA basics | P2 | axe-core reports 0 critical and 0 serious violations on every page: login, register, password reset, products, product details, cart, order, thank-you, Your Orders and order details |
| NFR-SHOP-A11Y-02 | Keyboard-only purchase | P2 | Login → add to cart → check out → place order, using only the keyboard |
| NFR-SHOP-A11Y-03 | Labels and lasting errors | P2 | Every form field has a visible label; validation errors stay visible next to their field until corrected (see 6.2 #18) |
| NFR-SHOP-COMP-01 | Cross-browser | P3 | P1 UI tests pass on Chromium, Firefox and WebKit at 1280×720. Browsers run one after another, reusing one login, to stay under the limits in section 2 |
| NFR-SHOP-COMP-02 | Small screens | P3 | At 375×667 a user can log in and place an order through the mobile menu |

## 6. Open questions and observed differences

### 6.1 Open questions
- [x] Is the cart emptied after an order is placed? **Yes**, the API removes the ordered products (FR-SHOP-CHK-07). Still open: does Buy Now remove one unit or the whole line? Required since v1.2: one unit (FR-SHOP-CHK-02)
- [x] Which orders does the CSV contain, and with which columns? **All current orders**; columns are in FR-SHOP-ORD-06 (FR-SHOP-ORD-06, API-SHOP-19)
- [x] Is the cart count really the number of units, as required since v0.4? **Yes** (API-SHOP-11)
- [x] Does a password reset end existing sessions? **Yes**, all of them (FR-SHOP-PWD-01)
- [x] What happens when Min Price is higher than Max Price? **No products**, status 200 (FR-SHOP-PRD-03, API-SHOP-08)
- [ ] Is there a maximum quantity, or stock limit? None is documented (FR-SHOP-CART-02)

### 6.2 Possible defects or SRS gaps
| # | Observation | Source | Affects |
|---|---|---|---|
| 1 | A password can be reset with only an email and phone number: no emailed link or code. Anyone who knows both can take over the account. **Owner decision (SRS-R1):** accepted for this practice app, stays logged as a possible defect | page + API reference | FR-SHOP-PWD-01 |
| 2 | The 18+ box is checked only in the browser. It is not sent to the API, and the API's required-field errors do not mention it | app JS + probe | FR-SHOP-REG-02, API-SHOP-01 |
| 3 | Place Order is not disabled while the request runs. In the trial a double click still sent only one request, probably because the loader covers the button. A very fast second click or a key press could behave differently **[verify]** | app JS + trial | FR-SHOP-CHK-08 |
| 4 | Card number, CVV and name are never checked or sent. An order can be placed with them empty (the page says it is a practice form) | page + app JS | FR-SHOP-CHK-07 |
| 5 | Deleting an order or a cart line has no confirmation step | app JS | FR-SHOP-ORD-04, FR-SHOP-CART-04 |
| 6 | Buy Now orders one unit, even when the cart line has a higher quantity | app JS | FR-SHOP-CHK-02 |
| 7 | The login page says carts and orders are cleaned up after a week; the API reference mentions only orders | page vs reference | FR-SHOP-CART-06 |
| 8 | Trying a second, invalid coupon removes a valid one already applied | app JS | FR-SHOP-CHK-04 |
| 9 | Registration tells whether an email is already registered, although login does not | API reference | API-SHOP-01 |
| 10 | The password reset page does not compare the two passwords or check the phone number before sending, unlike the registration page | app JS | FR-SHOP-PWD-03 |
| 11 | No limit on password reset attempts is documented, so phone numbers could be guessed | API reference | FR-SHOP-PWD-04 |
| 12 | The last order ids stay in the tab's `sessionStorage` after Sign Out, so the next user of that tab can see them on the thank-you page | app JS | FR-SHOP-ORD-07 |
| 13 | Product searches are not cancelled and late replies are not ignored, so an older result can replace a newer one | app JS | FR-SHOP-PRD-02 |
| 14 | The cart page has no way to change a quantity; the user can only delete the line | app JS | FR-SHOP-CART-02 |
| 15 | Prices with cents lose the last zero: 10.50 is shown as `$ 10.5` | app JS | FR-SHOP-PRD-01, FR-SHOP-CART-03 |
| 16 | For an unknown product the page stays blank after the toast disappears | app JS | FR-SHOP-PRD-08 |
| 17 | Responses reveal the PHP version in the `X-Powered-By` header | probe | API-SHOP-21 |
| 18 | The price filters have only placeholder text as a label, and many errors appear only in a toast that disappears after about 3.5 s | page + app JS | NFR-SHOP-A11Y-03 |
| 19 | An unknown product or a deleted order returns "No query results for model [App\\Models\\Product] 999999". This shows internal class names, and the user sees it as a toast | trial | API-SHOP-21, FR-SHOP-PRD-08, API-SHOP-18 |
| 20 | Some error messages use internal field names, e.g. "The selected orders.1.productOrderedId is invalid." | trial | API-SHOP-14 |
| 21 | The API reference describes no protection against sending the same order twice, so a retry after a lost reply may create duplicate orders **[verify]** | API reference + app JS | FR-SHOP-CHK-11 |
| 22 | With the current whole-number prices no coupon needs rounding, so the rounding rule cannot be tested today | trial | FR-SHOP-CHK-03, API-SHOP-15 |

## 7. Change history

| Version | Date | Author | Change |
|---|---|---|---|
| v0.1 | 28 Dec 2026 | Claude Code (requested by the project owner) | First draft, waiting for the owner's review |
| v0.2 | 28 Dec 2026 | Claude Code (changes approved by the project owner) | Applied round SRS-R1 (accounts and login): test account rules, missing validation cases, email case rule; new FR-SHOP-PWD-04 |
| v0.3 | 28 Dec 2026 | Claude Code (changes approved by the project owner) | Applied round SRS-R2 (checkout and orders): cart after order, rounding, all-or-nothing orders, coupon rules; new FR-SHOP-CHK-10 and FR-SHOP-ORD-07 |
| v0.4 | 28 Dec 2026 | Claude Code (changes approved by the project owner) | Applied round SRS-R3 (products and cart): count in units, price format, filter edge cases; new API-SHOP-22 (private carts) |
| v1.0 | 28 Dec 2026 | Claude Code (approved by the project owner) | Applied round SRS-R4 (security, limits, quality): priorities for all NFRs; new NFR-SHOP-SEC-05, NFR-SHOP-A11Y-03 and NFR-SHOP-COMP-02 |
| v1.1 | 28 Dec 2026 | Claude Code (approved by the project owner) | Results of a trial with one throwaway account: confirmed points lost their `[verify]`; §2 says that tests create their accounts; §6.2 #3 updated, #19 and #20 added |
| v1.2 | 28 Dec 2026 | Claude Code (approved by the project owner) | Round SHOP-STRATEGY-R1: Buy Now removes only the ordered unit, one rounding rule, new FR-SHOP-CHK-11 (lost reply) |
