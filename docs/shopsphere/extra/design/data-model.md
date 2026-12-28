# ShopSphere — Data Model (QA view)

> Written on 28 Dec 2026, after the QA strategy and the API tests, so that both example apps have the same design files.
> Sources: `docs/srs/shopsphere.md` v1.2, `docs/shopsphere/system-design.md`, `docs/shopsphere/defects.md` and the API tests in `tests/api/shop/`.
> There is no OpenAPI file and no database access. Anything inferred is marked **[verify]**.

**Key finding before the diagrams:** the model is **unit-based**. A cart line has a quantity, but an order has none:
3 units in the cart become 3 separate orders. There is no "purchase" that holds them together, no order status and no stock.
So a test must check a purchase as a **list of order ids**, and compare the Total with the **sum** of the order prices.

## 1. Context DFD (level 0)

```mermaid
flowchart LR
    guest["Guest"]
    user["Registered user"]
    client["API client<br/>(tests, scripts)"]
    shop(("0<br/>ShopSphere<br/>system"))

    guest -->|"registration: names, email, phone, password"| shop
    guest -->|"login: email, password"| shop
    guest -->|"password reset: email, phone, new password"| shop
    shop -->|"token and user id, or an error"| guest

    user -->|"token; search and filters; product ids"| shop
    user -->|"coupon code; country; items to order"| shop
    user -->|"order id to view or delete"| shop
    shop -->|"products; cart with quantities and count"| user
    shop -->|"discount percent; one order id per unit"| user
    shop -->|"own orders; CSV file"| user

    client -->|"JSON + Authorization header"| shop
    shop -->|"JSON; 400, 401, 403, 404, 422, 429"| client
```

Notes:
- The login is the trust boundary. Only register, login and password reset work without a token (API-SHOP-03).
- The UI is just one API client. A rule that only the UI checks can be bypassed through the API. The 18+ box is such a rule (SRS §6.2 #2).
- Card number, CVV and card name never leave the browser (FR-SHOP-CHK-10), so no arrow shows them.

**Test ideas this diagram reveals**
1. **API-SHOP-03:** call every protected endpoint without a token and with an invalid one. Done: TC-S06.
2. **NFR-SHOP-SEC-02:** no arrow that leaves the system may contain the password. Planned: TC-S41.
3. **FR-SHOP-CHK-10:** read the create-order request and check that it has no payment data. Planned: TC-S60.

## 2. Level-1 DFD

```mermaid
flowchart LR
    guest["Guest"]
    user["Registered user"]

    p1(("1.0<br/>Accounts and<br/>login"))
    p2(("2.0<br/>Find<br/>products"))
    p3(("3.0<br/>Fill the<br/>cart"))
    p4(("4.0<br/>Check<br/>out"))
    p5(("5.0<br/>Manage<br/>orders"))

    d1[("D1 Users")]
    d2[("D2 Tokens [verify]")]
    d3[("D3 Products")]
    d4[("D4 Cart lines")]
    d5[("D5 Coupons [verify]")]
    d6[("D6 Orders")]

    guest -->|"account data, login, reset"| p1
    p1 -->|"token, user id"| guest
    user -->|"sign out"| p1
    p1 <-->|"create, check, new password"| d1
    p1 <-->|"create one; end one or all"| d2

    user -->|"search, filters, product id"| p2
    d3 -->|"name, price, category"| p2
    p2 -->|"products and count"| user

    user -->|"product id to add or remove"| p3
    d3 -->|"does the product exist?"| p3
    p3 <-->|"quantity + 1, or remove the line"| d4
    p3 -->|"cart and count"| user

    user -->|"items, country, coupon"| p4
    d3 -->|"catalogue price"| p4
    d5 -->|"discount percent"| p4
    p4 -->|"one order per unit"| d6
    p4 -->|"remove the ordered units"| d4
    p4 -->|"order ids"| user

    user -->|"order id"| p5
    d6 -->|"own orders only"| p5
    p5 -->|"delete"| d6
    p5 -->|"list, details, CSV"| user
```

Every process from 2.0 to 5.0 also checks the token in D2. These arrows are left out to keep the diagram readable.

**Test ideas this diagram reveals**
1. **API-SHOP-15:** process 4.0 takes the price from D3, not from the user. Send a false price and check that it is ignored. Done: TC-S21.
2. **API-SHOP-14:** process 4.0 writes to two stores, D6 and D4. After a refused order, check **both**: no new order, and the cart is
   unchanged. TC-S19 checks the orders only. The SRS says nothing about the cart in this case (**SRS gap**, see the compliance review, C8).
3. **FR-SHOP-CHK-02:** Buy Now must remove one unit from D4, not the whole line. Planned: TC-S53.
4. **FR-SHOP-PWD-01, FR-SHOP-AUTH-06:** a reset ends **all** tokens in D2, Sign Out ends **one**. Done: TC-S08, TC-S09.
5. **API-SHOP-22, API-SHOP-16 to API-SHOP-18:** D4 and D6 hold data of all users. User B must never reach the rows of user A. Done: TC-S22, TC-S25.

## 3. ER model

```mermaid
erDiagram
    USER ||--o{ TOKEN : "logs in with"
    USER ||--o{ CART_LINE : has
    USER ||--o{ ORDER : places
    PRODUCT ||--o{ CART_LINE : "is in"
    PRODUCT ||--o{ ORDER : "is ordered as"
    COUPON |o--o{ ORDER : "lowers the price of"
    USER {
        string userId PK
        string firstName
        string lastName
        string userEmail UK
        string userMobile "10 digits"
        string occupation "optional"
        string gender "optional"
    }
    TOKEN {
        string token PK
        string userId FK
        datetime expiresAt "24 hours, verify"
    }
    PRODUCT {
        string _id PK
        string productName
        number productPrice
        string productCategory
        string productSubCategory
        string productFor
        string productDescription
        string productImage
    }
    CART_LINE {
        string userId FK
        string productId FK
        int quantity
    }
    COUPON {
        string couponCode PK
        number discountPercent
        boolean expired "verify"
    }
    ORDER {
        string _id PK
        string orderBy "email of the buyer"
        string productOrderedId FK
        string productName
        number orderPrice "after the discount"
        string country
        datetime createdAt
    }
```

### Where each part comes from

| Element | Source | Status |
|---|---|---|
| USER fields | API-SHOP-01, API-SHOP-05 | Confirmed as request and reply fields |
| TOKEN | API-SHOP-02, API-SHOP-06 | The token is confirmed. How it is stored, and the 24 hours, are **[verify]** |
| PRODUCT fields | API-SHOP-08, API-SHOP-09 | Confirmed. `_id` is text in replies, but the UI sends it as a number |
| CART_LINE | API-SHOP-10 to API-SHOP-12 | `quantity` confirmed. One line per product and account |
| COUPON | API-SHOP-13 | Codes and percent confirmed. A coupon table is **[verify]** |
| ORDER `_id`, `productOrderedId`, `country`, `orderBy`, `orderPrice` | API-SHOP-15, API-SHOP-17 | Confirmed by the API tests. `orderBy` is the email, not the user id |
| ORDER `productName`, `createdAt` | System design §4 | From the fields the UI and the API reference use |
| Link from ORDER to COUPON | CSV column "Discount %" (FR-SHOP-ORD-06) | The discount must be stored somewhere, but the field name is **[verify]** |
| All relations | — | **[verify]**: the database is not visible |

No test may depend on a row marked **[verify]**.

**Rules**

| Rule | SRS ID |
|---|---|
| One email = one account, upper and lower case are the same | FR-SHOP-REG-03, SRS §2 |
| Cart `count` = sum of all quantities, not the number of lines | API-SHOP-11 |
| Number of orders = number of units ordered | FR-SHOP-CHK-07, API-SHOP-14 |
| `orderPrice` = catalogue price less the discount, rounded to 2 decimals | API-SHOP-15 |
| Total = sum of the order prices | FR-SHOP-CHK-03 |
| An order exists or is deleted. It has no status | System design §4 |
| Accounts are deleted after 30 days, orders after 7 days | SRS §2 |

**Test ideas this diagram reveals**
1. **FR-SHOP-CHK-03:** the order prices must add up to the Total, with every coupon. The API part is done (TC-S21), the UI part is planned (TC-S54).
2. **FR-SHOP-ORD-06:** "Discount %" is in the CSV. Order with a coupon and check this column. TC-S64 checks the columns, but its text
   does not mention an order with a coupon.
3. **ORDER holds its own price:** if the catalogue price changes, an old order must keep its price. Tests can't change a price, so
   this can't be tested. The SRS does not mention it (**SRS gap**).
4. **No link between the orders of one purchase:** two quick purchases of the same product look the same. The double-order tests
   (TC-S58, TC-S59) must therefore count the new orders, not look for a purchase id.
