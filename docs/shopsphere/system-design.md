# ShopSphere — System Design (QA view)

> Approved by the project owner on 28 Dec 2026. Read against `docs/srs/shopsphere.md` v1.2; updated after round SHOP-DESIGN-R1.
> Sources: the API reference (https://www.qapracticelabs.com/docs/api), the page HTML, `assets/js/client.js` API calls
> without a login, and a trial with one throwaway account. There is no OpenAPI file. Anything not confirmed is marked **[verify]**.
> How the tests are built (tools, folders, fixtures): `docs/shopsphere/test-architecture.md`.

## 1. Overview

| Item | Value |
|---|---|
| UI base | `https://www.qapracticelabs.com/client` |
| API base | `https://www.qapracticelabs.com/api/ecom` |
| Format | JSON; the CSV download is `text/csv` |
| Login | Token in the `Authorization` header |
| Error format | `{"message": "..."}`, and for validation (422) also `errors.<field>[]` |
| Path constants | `src/api/endpoints.py` (classes starting with `Shop`) |

## 2. System context

```mermaid
flowchart LR
    user([Guest or registered user])
    tester([QA tester or CI])
    ui["Web UI<br/>/client"]
    store[("Browser storage<br/>token, userId, userEmail")]
    api["REST API<br/>/api/ecom"]
    db[("Database<br/>no test access")]

    user --> ui
    ui <--> store
    ui -->|"JSON + Authorization: token"| api
    api --> db
    tester -->|UI tests| ui
    tester -->|"API tests, setup and cleanup"| api
```

Every page is a thin shell. All data comes from the API, so tests can prepare data through the API and check it in the UI.

## 3. Endpoints (all 17)

**Token** = 401 `{"message":"Unauthenticated."}` without a valid one (confirmed without a token for all 14).

| Method | Path | Token | Request → response | SRS ID |
|---|---|---|---|---|
| POST | `/auth/register` | no | `firstName`, `lastName`, `userEmail`, `userMobile` (10 digits), `userPassword`, `confirmPassword`, optional `occupation`, `gender` → 201; 400 duplicate email; 422 | API-SHOP-01 |
| POST | `/auth/login` | no | `userEmail`, `userPassword` → 200 `token`, `userId`, `message`; 401; 422; 429 | API-SHOP-02, API-SHOP-20 |
| POST | `/auth/password-new` | no | `userEmail`, `userMobile`, `userPassword`, `confirmPassword` → 200; 404 no match; 403 demo account; 422 | API-SHOP-07 |
| GET | `/auth/me` | yes | → 200 `userId`, `firstName`, `lastName`, `userEmail` | API-SHOP-05 |
| POST | `/auth/logout` | yes | → 200 `message` | API-SHOP-06 |
| POST | `/product/get-all-products` | yes | optional `productName`, `minPrice`, `maxPrice`, `productCategory[]`, `productSubCategory[]`, `productFor[]` → 200 `data[]`, `count`; 422 | API-SHOP-08 |
| GET | `/product/get-product-detail/{id}` | yes | → 200 `data`; 404 | API-SHOP-09 |
| POST | `/user/add-to-cart` | yes | `productId` → 200 `message`, `count`; 422 | API-SHOP-10 |
| GET | `/user/get-cart-products` | yes | → 200 `products[]` with `quantity`, `count` | API-SHOP-11 |
| GET | `/user/get-cart-count` | yes | → 200 `count` | API-SHOP-11 |
| DELETE | `/user/remove-from-cart/{productId}` | yes | → 200; 404 not in cart | API-SHOP-12 |
| POST | `/order/apply-coupon` | yes | `couponCode` → 200 `discountPercent`; 404 | API-SHOP-13 |
| POST | `/order/create-order` | yes | `orders[{country, productOrderedId}]`, optional `couponCode` → 201 `orders[]`, `productOrderId[]`, `message`; 422 | API-SHOP-14, API-SHOP-15 |
| GET | `/order/get-orders-for-customer/{userId}` | yes | → 200 `data[]`, `count`; 403 another user | API-SHOP-16 |
| GET | `/order/get-orders-details?id={orderId}` | yes | → 200 `data`; 403 another user; 404 | API-SHOP-17 |
| DELETE | `/order/delete-order/{orderId}` | yes | → 200 `message`; 403 another user; 404 unknown or already deleted | API-SHOP-18 |
| GET | `/order/download-csv` | yes | → 200 CSV attachment | API-SHOP-19 |

## 4. Data model

Taken from the fields the UI and the API reference use. The real database is not visible, so the relations are **[verify]**.

```mermaid
erDiagram
    USER ||--o{ CART_LINE : has
    USER ||--o{ ORDER : places
    PRODUCT ||--o{ CART_LINE : "is in"
    PRODUCT ||--o{ ORDER : "is copied to"
    USER {
        string userId
        string firstName
        string lastName
        string userEmail
        string userMobile
    }
    PRODUCT {
        string _id
        string productName
        number productPrice
        string productCategory
        string productSubCategory
        string productFor
        string productDescription
        string productImage
    }
    CART_LINE {
        string productId
        int quantity
    }
    ORDER {
        string _id
        string orderBy
        string country
        string productOrderedId
        string productName
        number orderPrice
        datetime createdAt
    }
```

The CSV has a "Discount %" column, so an order also stores its discount. The field name is **[verify]**.

**Rules tests rely on**
- An order is one unit of one product. There is no order header, so "one purchase" is only a list of order ids.
- An order has no status. It exists or it is deleted.
- A product id is text in replies (`_id`), but the UI sends it as a number (`productId`, `productOrderedId`).
- An account has **one cart**. Two tests using the same account share it (risk R1).

## 5. Login and session

```mermaid
stateDiagram-v2
    [*] --> LoggedOut
    LoggedOut --> LoggedIn: login 200, token stored
    LoggedIn --> LoggedOut: Sign Out
    LoggedIn --> LoggedOut: any API call returns 401
    LoggedIn --> LoggedIn: login page redirects to the dashboard
```

1. The UI sends the bare token. The API reference also allows `Bearer <token>`.
2. Setting `token`, `userId` and `userEmail` in `localStorage` skips the login page (stated in the API reference).
3. A token lasts 24 hours (API reference). Sign Out ends that token only; a password reset ends every token of the account (trial, 28 Dec 2026).
4. Messages after a redirect are kept in `sessionStorage` (`shop.flash`) and shown as a toast on the next page.

## 6. Main user flows

| # | Flow | Steps | SRS ID |
|---|---|---|---|
| F1 | Register | Form → `/auth/register` → success panel | FR-SHOP-REG-01..06 |
| F2 | Log in, stay logged in, sign out | Form → `/auth/login` → dashboard; Sign Out → `/auth/logout` | FR-SHOP-AUTH-01..07 |
| F3 | Reset password | Form → `/auth/password-new` → login | FR-SHOP-PWD-01..04 |
| F4 | Find a product | Filters → `/product/get-all-products` → View → details | FR-SHOP-PRD-01..08 |
| F5 | Fill the cart | Add To Cart, Delete → `/user/*` | FR-SHOP-CART-01..06, API-SHOP-22 |
| F6 | Buy | Order page → coupon → country → `/order/create-order` → thank-you page. After a lost reply, Place Order again must not order twice | FR-SHOP-CHK-01..11 |
| F7 | Look after orders | Your Orders → View, Delete; CSV from the thank-you page | FR-SHOP-ORD-01..07 |

```mermaid
sequenceDiagram
    actor U as User
    participant UI as Web UI
    participant API as API
    U->>UI: Add To Cart
    UI->>API: POST /user/add-to-cart
    API-->>UI: 200 with new count
    U->>UI: Checkout
    UI->>API: GET /user/get-cart-products
    API-->>UI: 200 products with quantity
    Note over UI: one order line per unit
    U->>UI: Apply Coupon
    UI->>API: POST /order/apply-coupon
    API-->>UI: 200 discountPercent, or 404
    U->>UI: Choose a country, Place Order
    UI->>API: POST /order/create-order
    API-->>UI: 201 with one order id per unit
    UI-->>U: Thank-you page with the order ids
```

The UI only displays the discount. The API must calculate the real price itself (API-SHOP-15).

## 7. Where tests can check the system

| Place | Use it for | SRS ID |
|---|---|---|
| API | Rules, prices, errors, isolation; setup and cleanup for UI tests | API-SHOP-01..22, NFR-SHOP-SEC-01 |
| UI | What the user sees and does | FR-SHOP-*, NFR-SHOP-A11Y-01..03, NFR-SHOP-COMP-01..02, NFR-SHOP-PERF-01 |
| Network (`page.route`) | Slow, late, lost or failed replies; counting requests | FR-SHOP-PRD-02, FR-SHOP-CHK-08, FR-SHOP-CHK-10, FR-SHOP-CHK-11, NFR-SHOP-PERF-02, NFR-SHOP-REL-01 |
| Browser storage | Session values and leftovers after Sign Out. Check only that a token exists, never print it | FR-SHOP-AUTH-06, FR-SHOP-ORD-07, NFR-SHOP-SEC-02 |
| API replies and page addresses | They never contain the password. Report only yes or no | NFR-SHOP-SEC-02 |
| Browser dialogs and page content | Harmful text is shown as text and never runs | NFR-SHOP-SEC-05 |
| Challenge mode | Random delays | NFR-SHOP-REL-02 |
| HTTP | Redirect to HTTPS, response headers, harmful input | NFR-SHOP-SEC-03, NFR-SHOP-SEC-05, API-SHOP-21 |
| Manual | Token after 24 hours | NFR-SHOP-SEC-04 |
| Database | **Not available** | — |

**Locator notes from the page HTML**

| Element | What to know |
|---|---|
| Login and Register buttons | Role button, names "Login" and "Register" |
| Cart in the menu | The name includes the count, e.g. "Cart 0" |
| Add to cart | "Add To Cart" on the list, "Add to Cart" on the details page |
| Delete in the cart | Its accessible name is "Remove <product name>", not "Delete" |
| Delete and View in Your Orders | The same name in every row, so find the row first |
| Price filters | No label, only the placeholders "Min Price" and "Max Price" |
| Toast | Role `alert`, gone after about 3.5 s, so check it straight after the action |

## 8. Risks for testing

| # | Risk | What can go wrong | How to handle it |
|---|---|---|---|
| R1 | One cart per account | Parallel tests change each other's cart and count | One account per worker (ADR-0002) |
| R2 | Sign Out ends the token it uses | A logout test breaks all tests that share the token | Logout tests log in for themselves |
| R3 | 300 requests per minute for one user. Register, login and reset **share** two more limits: 10 for one email and 30 in total (test architecture, section 6) | Tests fail with 429 | Log in once per run and reuse the token; use a made-up email for the limit test |
| R4 | Accounts cannot be deleted | Throwaway accounts pile up | Create few; they expire after 30 days |
| R5 | The test account itself expires after 30 days | Every test fails at login | Give a clear message at login, and register again |
| R6 | Isolation needs a second user | API-SHOP-16..18 and API-SHOP-22 cannot run | A second throwaway account, created only when needed (ADR-0002) |
| R7 | Orders are deleted after 7 days | Tests that rely on old orders fail | Each test creates its own order and deletes it |
| R8 | Prices or products may change | Fixed expected values fail | Read the price from the API in the test, then compare |
| R9 | No official API contract | An API change is noticed only when a test fails | Check the fields in section 3 in the API tests |

## 9. Gaps between the SRS and the app

Each row is a "possible defect or SRS gap". More of them are in the SRS, section 6.2; they are not repeated here.

### 9.1 SRS requirements that nothing in the API reference supports
| SRS ID | Gap |
|---|---|
| FR-SHOP-PWD-04 | No limit on reset attempts is documented. Test TC-S12 showed that there is one: the 11th attempt gets 429 (D2 in [defects.md](defects.md)) |
| FR-SHOP-CHK-02, FR-SHOP-CHK-07 | Not documented that ordered items leave the cart (the trial confirmed it). Buy Now with a quantity above 1 is still open |
| API-SHOP-14 | All-or-nothing orders and the 422 codes are not documented (the trial confirmed both) |
| FR-SHOP-CART-06 | How long a cart is kept is not in the reference |

### 9.2 App features the SRS does not mention
| Feature | Note |
|---|---|
| 300 requests per minute per user | Listed as a limit in the SRS, but no requirement describes the reply when it is exceeded |
| `productOrderId[]` in the create-order reply | The ordered product ids (trial) |
| Thank-you page opened without an order | Shows "No recent order. Visit the Orders History Page." |

## 10. Answers from the trial (28 Dec 2026)

1. Sign Out ends that token on the server. Other logins of the account keep working.
2. The cart is emptied after an order. The API does this.
3. The cart count shows units.
4. Create-order returns 422 for an unknown product, country or coupon and for an empty list, and creates nothing.
5. `orderPrice` includes the discount: 4799 with `QA25` became 3599.25. A price sent by the client was ignored.
6. The 11th login attempt in a minute returns 429 with `Retry-After`.
