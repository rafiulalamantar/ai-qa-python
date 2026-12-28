# ADR-0002: ShopSphere tests create one throwaway account per parallel worker

## Status
Accepted by the project owner (28 Dec 2026).

## Context
- An account has exactly one cart. Tests that share an account and run at the same time change each other's cart and cart
  count (`docs/shopsphere/system-design.md` R1). TicketTrail avoids a similar problem with separate events, but a cart cannot be split.
- pytest runs 3 workers on a laptop and 2 on GitHub.
- Login is limited to 10 attempts per minute per email, and requests to 300 per minute per user.
- Accounts cannot be deleted through the API. They expire 30 days after registration.
- Isolation tests (API-SHOP-16..18, API-SHOP-22, FR-SHOP-ORD-03) need a second user.
- The SRS (§2, round SRS-R1) allows a few throwaway accounts with made-up details.

## Decision
Each worker registers a new account through the API when its first ShopSphere test starts, logs in once, and uses that account
for all its tests in this run.

- The account data is made up and unique, with an `@example.com` address **[verify that the app accepts it]**.
- A second account is created only in a worker that runs an isolation test.
- Tests of registration and password reset create their own accounts.
- The shared demo account is never used.

**Accounts per run:** 3 for the workers, up to 3 for isolation tests, and about 4 for registration and password reset tests.
That is 3 to 10 per full run.

## Consequences

### Positive
- Tests can run in parallel without touching each other's cart or orders.
- Each worker has its own login and request limits.
- Isolation tests are possible, without extra credentials.
- No ShopSphere password has to be kept in `.env` or on GitHub, and no account expires unnoticed.

### Negative
- If registration is broken, no ShopSphere test can run.
- Unused accounts stay on the public site for up to 30 days. Ten full runs a day would leave up to 3,000 of them.
- Every worker starts with two extra requests.
- The credentials rule in `CLAUDE.md` ("own account only") needs an exception for ShopSphere.

## Alternatives considered

| Option | Why not |
|---|---|
| One account from `.env`, cart tests one at a time | Simpler and creates no accounts, but slower, and isolation tests would still need a second account |
| Fixed accounts, one per worker, in `.env` | Six or more secrets to manage, and all of them expire every 30 days |
| Create accounts once and reuse them for up to 30 days | Far fewer accounts, but passwords must be stored, and leftovers from a crashed run can affect the next one. **This is the fallback if too many accounts become a problem** |
| Shared demo account | Not allowed in this project; other people change its data |
