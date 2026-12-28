# AI-Driven QA Framework

A framework for testing a web app with the help of AI, from the first requirement to automated UI and API tests.
**The AI writes and checks. A person decides.** Every test is linked to a numbered requirement.

It contains two complete examples, and you can add [your own app](#use-the-framework-for-your-own-app):

| Example app | What it is | Requirements | Tests today |
|---|---|---|---|
| **TicketTrail** ([app](https://www.qapracticelabs.com/tickets), [OpenAPI spec](https://www.qapracticelabs.com/api/tickets/openapi.json)) | Event booking | [docs/srs.md](docs/srs.md) | 19 (API and UI) |
| **ShopSphere** ([app](https://www.qapracticelabs.com/client/auth/login), [API reference](https://www.qapracticelabs.com/docs/api)) | Online shop | [docs/srs/shopsphere.md](docs/srs/shopsphere.md) | 125 (API) |

**Tools:** Python, pytest and Playwright with page objects ([ADR-0001](docs/adr/0001-playwright-python-pom.md)), and Claude Code for the AI skills and agents.

**Flow:** SRS → SRS review → system design → architecture + ADR → QA strategy (AI-reviewed) → test plan → UI + API tests → defects.

### Where to start

| I want to... | Go to |
|---|---|
| Understand the idea | [The framework in one picture](#the-framework-in-one-picture) |
| Run the tests (no AI needed) | [Getting started](#getting-started) |
| See a full example | [Example 1: TicketTrail](#example-1-tickettrail-from-srs-to-analysis) or [Example 2: ShopSphere](#example-2-shopsphere-the-same-flow-again) |
| Understand skills and agents | [How the AI skills and agents work](#how-the-ai-skills-and-agents-work) |
| Copy the commands | [Commands: skills and agents, step by step](#commands-skills-and-agents-step-by-step) |
| Test my own app | [Use the framework for your own app](#use-the-framework-for-your-own-app) |

---

## The framework in one picture

The framework is a chain. Each step reads the files of the step before it, and everything traces back to a
**requirement ID** in the SRS.

```mermaid
flowchart TD
    srs["1. SRS<br/><i>what the app must do</i>"]
    r1{"2. SRS review<br/>/review-srs"}
    design["3. System design<br/><i>how the app is built</i>"]
    arch["4. Test architecture + ADR<br/>/architecture-designer<br/><i>how we test it</i>"]
    strategy["5. QA strategy<br/>/test-strategy<br/><i>what to test first, when to stop</i>"]
    r2{"6. Strategy review<br/>/review-qa-strategy"}
    plan["7. Test plan<br/>/test-planning<br/><i>which tests, in which order</i>"]
    tests["8. Tests<br/>/playwright-python<br/><i>automated checks</i>"]
    result["9. Results and defects<br/><i>what we learned</i>"]
    owner["You decide"]
    log[("docs/ai-review-log.md")]

    srs --> r1 --> design --> arch --> strategy --> r2 --> plan --> tests --> result
    r1 -.->|findings| owner
    r2 -.->|findings| owner
    result -.->|possible defect or SRS gap| owner
    owner -.->|every decision| log
```

**How to read this diagram**
- Follow the numbers 1 to 9. Each box is one step. A name that starts with `/` is the AI skill for that step.
- **Solid arrow:** the next step uses the result of the step before.
- **Diamond:** a review. It finds problems but changes no files.
- **Dotted arrow:** something goes to you, and your decision is logged.

When the app and the SRS disagree, we don't silently pick one. We log a **possible defect or SRS gap** and the project
owner decides.

### Where each file is saved

| Step | TicketTrail | ShopSphere | Your own app |
|---|---|---|---|
| 1. SRS | `docs/srs.md` | `docs/srs/shopsphere.md` | `docs/srs/<app>.md` |
| 2. SRS review | `docs/srs-review-status.md` (all apps) | the same file | the same file |
| 3. System design | `docs/architecture.md`, `docs/design/` | `docs/shopsphere/system-design.md` | `docs/<app>/system-design.md` |
| 4. Test architecture | `docs/adr/0001-...` | `docs/shopsphere/test-architecture.md`, `docs/adr/0002-...`, `0003-...` | `docs/<app>/test-architecture.md`, `docs/adr/` |
| 5. QA strategy | `docs/qa-strategy.md` | `docs/shopsphere/qa-strategy.md` | `docs/<app>/qa-strategy.md` |
| 6. Strategy review | `docs/ai-review-log.md` (all apps) | the same file | the same file |
| 7. Test plan | `docs/test-plan.md` | `docs/shopsphere/test-plan.md` | `docs/<app>/test-plan.md` |
| 8. Tests | `tests/api/test_auth.py`, `tests/ui/auth/` | `tests/api/shop/` | `tests/api/<app>/`, `tests/ui/<app>/` |
| 9. Defects | Step 8 of [Example 1](#step-8-analysis-what-we-learned) | `docs/shopsphere/defects.md` | `docs/<app>/defects.md` |

TicketTrail was the first app, so its files are directly in `docs/`. Every later app has its own folder.

### Project folders

```text
CLAUDE.md               project rules; the AI reads them at the start of every chat
.claude/skills/         skills: one folder per skill, with a SKILL.md file
.claude/agents/         agents: one .md file per agent
docs/                   requirements, design, strategy, plans, decisions
scripts/srs_review.py   shows which requirements are new, changed or already reviewed
src/api/                API clients, and endpoints.py with all paths
src/pages/              page objects
src/data/               test data
src/utils/              small helpers and the .env loader
tests/api/, tests/ui/   the tests
conftest.py             shared fixtures
prompt.md, prompts/     prompts that were really used
```

### Words you'll meet

| Term | Meaning here |
|---|---|
| **SRS** | Software Requirements Specification: the numbered list of what the app must do. The **source of truth**. |
| **Requirement ID** | `FR-*` = functional (e.g. `FR-AUTH-01` login), `API-*` = REST API, `NFR-*` = non-functional (speed, security, accessibility). |
| **P1 / P2 / P3** | Priority: P1 must work for release, P2 is important, P3 is nice to have. |
| **System under test** | The app that we test: its web pages (UI) and its REST API. We can't see its database. |
| **ADR** | Architecture Decision Record: a short file recording one decision, the alternatives and the trade-offs. |
| **Page object** | A class holding the locators and actions for one screen, so tests read like user steps. |
| **Fixture** | Something pytest prepares for each test (e.g. a ready-to-use API client). |
| **Bearer token** | The key the API returns at login; every protected request sends it as `Authorization: Bearer <token>`. |
| **storage_state** | A saved browser session (here: the token in `localStorage`) so UI tests start already signed in. |
| **Sandbox** | TicketTrail only: each account's private data (own events and bookings), with limits: 9 bookings, 6 own events. |
| **[verify]** | "Not confirmed yet": a guess that someone must check in the real app. |
| **Throwaway account** | An account that a test creates with made-up details and never uses again. |
| **SRS gap** | The app and the SRS disagree. The test keeps asserting the SRS and is marked `xfail` (expected failure). |

---

## Example 1: TicketTrail, from SRS to analysis

TicketTrail was tested first. This part explains its steps one by one: **what each document is, why it exists, and how
one step feeds the next.** The step numbers here belong to this example. The SRS review tool came later, so the
TicketTrail requirements have not been through it yet.

### Step 1: The SRS: what the app must do

**File:** [docs/srs.md](docs/srs.md) (v1.2)

The SRS was rebuilt from the live app, its JavaScript and the OpenAPI spec. It lists:
- **Functional requirements** (§3): registration, login and session, events, seats, booking, My Tickets and cancellation.
- **API requirements** (§4): `API-01` register to `API-16` clear or bulk-cancel bookings.
- **Non-functional requirements** (§5): performance, security, accessibility, usability, browser support and reliability.
- **Open questions and known differences** (§6).

Every requirement has an ID, a priority and acceptance criteria, for example:

> `FR-AUTH-01` (P1): valid credentials → lands on `/tickets`, shows "Welcome back!", nav shows the account email.

**Rule:** nobody edits the SRS unless the project owner explicitly asks. Everything else adapts to it.

### Step 2: The system under test: how TicketTrail works

**File:** [docs/architecture.md](docs/architecture.md)

Before we can test the app, we have to understand it. This step reads the OpenAPI spec and maps it to SRS IDs.

```mermaid
flowchart LR
    user([User]) --> ui["Web UI<br/>/tickets<br/>(JavaScript in the browser)"]
    ui -->|"JSON + Bearer token"| api["REST API<br/>/api/tickets<br/>17 operations"]
    api --> db[("Database<br/>no test access")]
    tests["Our tests"] --> ui
    tests --> api
    style db stroke-dasharray: 5 5
```

**How to read this diagram**
- Each box is a part of the app, or something that uses it. **An arrow means "sends requests to".**
- "Our tests" has two arrows because we test both the web pages (UI) and the API.
- The database has a dashed border because we can't open it. We only see its data through the UI or the API.

What we learned, and why it shapes everything later:
- **Auth:** `POST /auth/login` returns a token. Every endpoint except register, login, `/health` and `/config` needs it.
- **The browser keeps the session** in `localStorage` (`tt_token`, `tt_user`, `tt_token_expires`), and protected pages redirect in JavaScript.
- **Seats are counted, not picked:** an event has `totalSeats` and `availableSeats`; you book a *quantity* (1–10). There is no seat map.
- **No database access:** every check goes through the UI or the API (e.g. read `availableSeats` after booking).
- **Sandbox limits:** 9 bookings (the oldest is silently replaced) and 6 own events (a 7th deletes the oldest *and its bookings*).
- **Gap analysis** (§8): requirements the API can't support, API features the SRS doesn't mention, and early SRS-vs-app differences.

### Step 3: Design: data and interfaces

**Files:** [docs/design/data-model.md](docs/design/data-model.md), [docs/design/interfaces.md](docs/design/interfaces.md)

- **Data model:** data-flow diagrams (who sends what to whom) and an entity diagram (User, Event, Booking). Entities that the API doesn't expose are marked *speculative (not tested)*.
- **Interfaces:** 24 numbered integration points (`IF-01` Register … `IF-24` OpenAPI document). Each lists its request, response, auth, error cases and SRS IDs, followed by the contract tests that check it.

This is where "what to check" becomes concrete. For example, `IF-08 Create booking` lists the reference format
`TKT-XXXXXX`, `totalPrice = price × quantity`, and "no seats changed after a failed booking".

### Step 4: Test architecture: how we test it

**File:** [docs/adr/0001-playwright-python-pom.md](docs/adr/0001-playwright-python-pom.md)

ADR-0001 compares Playwright (Python, or JavaScript/TypeScript), Cypress and Selenium, and chooses **Playwright +
Python (pytest) + Page Object Model**. The main reason: one tool covers both UI and API tests, network stubbing, three
browsers and parallel browser contexts.

**How the code is layered:**

```mermaid
flowchart TB
    subgraph tests["tests/ (one behaviour per test, SRS ID in every name)"]
        apiSpecs["api/test_*.py"]
        uiSpecs["ui/**/test_*.py"]
    end

    fixtures["conftest.py (fixtures)<br/>api, anon_api, signed_in_page<br/>auth_session: one API login per run"]

    subgraph src["src/ (framework)"]
        pages["pages/*<br/>page objects"]
        client["api/api_client.py"]
        endpoints["api/endpoints.py<br/>the only place for paths"]
        env["utils/env.py<br/>.env loader + demo-account guard"]
        data["data/factories.py"]
    end

    auth[("playwright/.auth/<br/>api-token.json, user.json<br/>(git-ignored)")]
    app["TicketTrail UI<br/>/tickets"]
    api["TicketTrail REST API<br/>/api/tickets"]

    apiSpecs --> fixtures --> client
    uiSpecs --> pages
    uiSpecs --> fixtures
    fixtures -. token + storage_state .-> auth
    apiSpecs -.-> data
    uiSpecs -.-> data
    client --> endpoints
    pages --> endpoints
    fixtures --> env
    pages --> app
    client --> api
    app --> api
```

**How to read this diagram**
- Start at the top with the tests and follow the arrows down to the app. **Solid arrow:** "uses" or "calls".
- **Dotted arrow:** supporting data, such as the saved login or generated test data.
- Example: an API test uses a fixture, the fixture gives it the API client, and the client calls the TicketTrail API.

| Layer | Responsibility | Rule |
|---|---|---|
| Tests (`tests/`) | Assertions only; one behaviour per test | Name: `test_<srs_id>_should_<result>_when_<condition>`, full title in the docstring, plus markers such as `srs("FR-AUTH-01")`, `p1`, `ui` |
| Fixtures (`conftest.py`) | Provide an authenticated `api` client, an anonymous `anon_api` client and a `signed_in_page` | Tests ask for them by argument name; no import needed |
| Page objects (`src/pages/`) | Locators and actions per screen | `get_by_role` > `get_by_label` > `get_by_placeholder` > `get_by_test_id`; no assertions |
| API client (`src/api/api_client.py`) | HTTP calls; returns the raw response | Paths only from `endpoints.py` |
| Endpoints (`src/api/endpoints.py`) | API paths and UI routes | No hard-coded paths anywhere else |
| Env (`src/utils/env.py`) | Loads `.env` and fails fast | Never prints values; **refuses the shared demo account** |

**What happens when you run `python -m pytest`:**

```mermaid
sequenceDiagram
    participant R as pytest (3 workers)
    participant S as auth_session fixture
    participant API as TicketTrail API
    participant F as playwright/.auth/
    participant T as Tests
    R->>T: start the tests in parallel
    T->>S: first test that needs a session
    S->>API: POST /auth/login (once per run, guarded by a file lock)
    API-->>S: token + user
    S->>F: save api-token.json + user.json (session in localStorage)
    T->>F: other workers reuse the saved login
    T->>T: UI: open /tickets with that session, check we are signed in
    T->>API: test requests (UI tests through the browser)
```

**How to read this diagram**
- Read it from top to bottom, in order of time. Each column is one part of the system.
- **Solid arrow:** one part does something or asks another part for something. **Dotted arrow:** the answer that comes back.
- An arrow that returns to its own column is a step that part does by itself.

| Fixture | Used by | Session |
|---|---|---|
| `anon_api` | API tests of public endpoints and 401 checks | None |
| `api` | API tests that need a login | Bearer token of this run (API calls are not traced, so the token isn't recorded there) |
| `page` | UI tests about logging in | Fresh browser; real UI login only where the test is about it |
| `signed_in_page` | All other UI tests | Starts signed in (`storage_state`: `user.json`) |

**Why it's built this way:**
- **One login per run:** the login API allows only **10 requests per window per email**. Repeated logins get 429 "Too many requests".
- **Clean data:** tests create bookings through the API and cancel them afterwards. Seat counts are only checked on events we own, because featured events are shared with every user. Tests that would push out other tests' data run alone (`account_exclusive`).
- **No hard waits:** slow flows (refund check ≈ 4 s, chaos mode 2–7 s) use waits that watch the page (`expect(locator).to_be_visible()`), never `wait_for_timeout`.

### Step 5: Design review: does the design cover the SRS?

**Files:** [docs/design/compliance-review.md](docs/design/compliance-review.md), [docs/ai-review-log.md](docs/ai-review-log.md) (round **DESIGN-R1**)

An AI reviewer checked steps 2–4 against every P1 functional requirement, every API requirement and every NFR,
giving each one a status:
- **Compliant:** fully covered.
- **Partial:** partly covered.
- **Missing:** not covered.
- **Conflict:** the design or spec contradicts the SRS.

Result: 38 rows needed attention. The owner accepted fixes for 18 of them; for example, accessibility, performance and
HTTPS checks were missing and were added to the design. The other 20 were accepted as known issues: conflicts to
triage, or items blocked on unconfirmed behaviour or on a second test account.

**AI reviews only return findings. The owner decides what to apply, and every decision is logged.** See
[How the AI skills and agents work](#how-the-ai-skills-and-agents-work).

### Step 6: QA strategy: what to test first and when to stop

**Files:** [docs/qa-strategy.md](docs/qa-strategy.md), review round **STRATEGY-R2** in the [review log](docs/ai-review-log.md)

The strategy turns the design into a 2-week plan for 1–2 testers. It covers:
- scope by SRS section;
- test types with their share of effort (API 35%, UI 30%, security 10%, …);
- a **risk table**: impact × likelihood → P1/P2/P3. For example, double submit is P1 because the API has no protection against duplicate requests;
- test environment and data rules;
- **measurable entry and exit criteria**, e.g. "every P1 test passes 3 consecutive runs", "flaky rate < 2%".

A senior-QA-lead review (`/review-qa-strategy`) produced 10 findings, and the owner's decisions are in the log.

### Step 7: Tests: the automated checks

**Folders:** [src/](src/) and [tests/](tests/)

Each test name says which requirement it proves and what it expects:

```python
@pytest.mark.srs("FR-AUTH-01")
def test_fr_auth_01_should_land_on_tickets_and_show_account_email_when_credentials_are_valid(page):
    """FR-AUTH-01 should land on /tickets with "Welcome back!" and show the account email when credentials are valid"""
```

How to read that: **`fr_auth_01`** is the SRS ID; **should land on tickets…** is the expected result; **when
credentials are valid** is the condition. The markers let you run, for example, every P1 test (`-m p1`).

What exists today:

| Test file | Tests | Covers |
|---|---|---|
| `tests/api/test_auth.py` | 12 | API-01 register, API-02 login, API-03 token required (missing or malformed token → 401) |
| `tests/ui/auth/test_login.py` | 7 | FR-AUTH-01 login, 02 generic error message, 03 validation before sending, 04 logout and Back |

### Step 8: Analysis: what we learned

**Results (27 Dec 2026, live site, own account):** 19 tests, **17 passed, 1 skipped, 1 expected failure**. The suite gave the
same result in **3 consecutive runs**, spaced to respect the login rate limit.

**Differences found between the SRS and the live app.** Each is logged as a possible defect or SRS gap; neither side is
picked automatically.

| # | What we found | SRS IDs | How the tests handle it |
|---|---|---|---|
| 1 | Wrong password shows "Invalid credentials", but an unknown email shows "No account found for this email…". This reveals which accounts exist. | FR-AUTH-02, NFR-SEC-04 | Test asserts the SRS and is marked `xfail` (expected failure) |
| 2 | The API accepts 6-character passwords; the UI requires 8+ with an uppercase letter, a number and a symbol | FR-REG-04, API-01 | Logged; UI and API tested separately |
| 3 | The app saves `tt_token_expires` but its JavaScript never reads it, so the 24-hour client expiry may never apply [verify] | FR-AUTH-06 | Logged; test planned |
| 4 | Validation errors **do** include `details[]` (the OpenAPI spec leaves it out, so the spec is incomplete, not the API) | API-01, API-08 | Tests assert `details[]` |
| 5 | Login is limited to 10 requests per window | API-15, NFR-SEC-05 | One login per run; logout tests reuse the saved session |
| 6 | The same user id is `user.id` at login but `user.userId` from `/auth/me` | API-02, API-03 | Logged |
| 7 | A manual check reported "incorrect email" for a wrong password; the app's code and live API show "Invalid credentials" instead | FR-AUTH-02 | A test checks that the message names no field (it passes) |

**Coverage so far:** **7 of 32** P1 functional and API IDs have automated tests (FR-AUTH-01..04, API-01..03), about 22%. Two of the 7 (API-01, API-03) are only partly covered.

**Blocked, waiting for an owner decision:**
- A second account for data-isolation tests (FR-TKT-05, API-11, NFR-SEC-02).
- Permission to create throwaway accounts (API-01 "201 for a new email", FR-REG-01).
- The `axe-playwright-python` dependency for accessibility scans (NFR-A11Y-01).

**Next:** events and seats (FR-EVT, FR-SEAT), booking and double submit (FR-BKG), My Tickets and cancellation
(FR-TKT), then the NFR checks in the strategy, and finally the CI workflow (see [CI](#ci-github-actions)).
The test cases and schedule are in [docs/test-plan.md](docs/test-plan.md).

### How it all connects: one requirement, end to end

Follow `FR-AUTH-02` through the whole chain:

1. **SRS** (`docs/srs.md` §3.2): wrong password and unknown email must show the **same** message.
2. **System under test** (`architecture.md` §8.3, D1–D3): the API returns 400 for a wrong password but 404 "User not found" for an unknown email.
3. **Design** (`interfaces.md` IF-02): "Enumeration: same status and message … expected to fail. Possible defect or SRS gap."
4. **Design review** (`compliance-review.md`): status **Conflict**, decision "accept as is: triage item".
5. **Strategy** (`qa-strategy.md` §4): Login rated High impact × High likelihood → **P1**.
6. **Test** (`test_login.py`): asserts the SRS, marked `xfail` with an `srs-gap` annotation.
7. **Analysis** (above, finding #1): reported to the owner, who decides: fix the app, or change the SRS.

---

## Example 2: ShopSphere, the same flow again

ShopSphere is a different app with different rules. It shows that the framework works for more than one app: the tools,
rules and reviews are shared, and only the app's own files are new.

```mermaid
flowchart TD
    srs["1. SRS written from the live app<br/>docs/srs/shopsphere.md, 85 requirements"]
    r1["2. /review-srs, one area at a time<br/>rounds SRS-R1 to SRS-R5"]
    design["3. System design<br/>endpoints, data, flows, risks"]
    arch["4. /architecture-designer<br/>ADR-0002: one account per worker<br/>ADR-0003: same repository"]
    trial["Trial with one throwaway account<br/>checks the facts marked [verify]"]
    strategy["5. /test-strategy<br/>docs/shopsphere/qa-strategy.md"]
    r2["6. qa-strategy-reviewer agent<br/>10 findings, all applied"]
    plan["7. /test-planning<br/>74 test cases in batches 1 to 6"]
    tests["8. /playwright-python<br/>batches 0 to 2: 125 tests"]
    defects["9. docs/shopsphere/defects.md<br/>D1 to D4"]

    srs --> r1 --> design --> arch --> trial --> strategy --> r2 --> plan --> tests --> defects
```

**How to read this diagram:** follow the numbers. After every step the AI stopped, the owner checked the result, and only
then the next step started.

### What was different from TicketTrail

| Topic | TicketTrail | ShopSphere | What we did |
|---|---|---|---|
| API description | OpenAPI file | A web page only | Wrote the SRS from that page, the site and a trial |
| Requirement IDs | `FR-AUTH-01` | `FR-SHOP-AUTH-01` | Every new app gets its own code, so IDs never clash |
| Accounts | One, from `.env` | Created by the tests | [ADR-0002](docs/adr/0002-shopsphere-account-per-worker.md): each worker has its own account, because an account has only one cart |
| Invalid input | 400 | 422 | A separate `ShopApiClient` ([ADR-0003](docs/adr/0003-shopsphere-in-same-framework.md)) |
| Another user's data | 404 | 403 | The tests check the status from the SRS of that app |
| Login limit | 10 for one email | 10 for one email **and** 30 in total, per minute | Run the tests in [four groups](#shopsphere-tests) |

### How the review knows what is already reviewed

When there are many requirements, nobody wants to review the old ones again. `scripts/srs_review.py` solves this:

1. When you approve a requirement, the script saves a short **fingerprint** of its text in [srs-review-status.md](docs/srs-review-status.md).
2. Next time, it compares the text with the saved fingerprint:

| Result | Meaning | What to do |
|---|---|---|
| NEW | Never approved | Review it |
| CHANGED | The text is different now | Review it again |
| OPEN | Reviewed, but a question is not answered | Answer the question |
| RELATED | Not changed, but linked to a requirement that is | Check for conflicts |
| UNCHANGED | Already reviewed | Skip it |
| REMOVED | No longer in the SRS | Remove its tests |

"Reviewed" does not mean "tested". Today all 85 ShopSphere requirements are reviewed; the 82 TicketTrail ones are still NEW.

### ShopSphere results (28 Dec 2026)

| Batch | What it checks | Tests | Result, the same in 3 runs |
|---|---|---|---|
| 0 | Setup: fixtures, API client, test data | — | Done |
| 1 | Register, login, logout, password reset, limits | 62 | 62 passed |
| 2 | Products, cart, coupons, orders, CSV, security | 63 | 61 passed, 2 expected failures |
| 3 to 6 | UI, accessibility, other browsers, manual checks | — | Not started |

43 of the 85 requirements have at least one test, including all 22 API requirements. Many of them still need UI tests.

| # | Severity | What we found |
|---|---|---|
| D1 | Low | Register, login and password reset share one limit of 30 requests per minute, for all emails together |
| D2 | Low | The limit of 10 per minute for one email is also shared by these three |
| D3 | Low | The error for an unknown product shows an internal class name (expected failure) |
| D4 | Low | A response header shows the PHP version (expected failure) |

Details: [defects.md](docs/shopsphere/defects.md) and [test-plan.md](docs/shopsphere/test-plan.md).

---

## How the AI skills and agents work

For learners: **which skill or agent is used at each step, what it reads, how it finds gaps, and where the result is saved.**

### From SRS to tests

Everything starts from the SRS. Each step reads the files before it and saves a new file. The file names below are from
TicketTrail; for other apps see [Where each file is saved](#where-each-file-is-saved).

```mermaid
flowchart TD
    srs["docs/srs.md<br/>source of truth"]
    prompt1["Saved prompt<br/>prompts/02-system-design.md"]
    arch["System design<br/>docs/architecture.md, docs/design/"]
    adr["Test architecture<br/>docs/adr/"]
    gap1{"Design review<br/>any gaps?"}
    strategy["QA strategy<br/>docs/qa-strategy.md"]
    gap2{"Strategy review<br/>any gaps?"}
    plan["Test plan<br/>docs/test-plan.md"]
    tests["Tests<br/>src/ and tests/"]
    owner["You decide:<br/>accept or reject"]
    log[("docs/ai-review-log.md")]

    srs -->|"a person reads it and writes a prompt"| prompt1
    prompt1 -->|"paste it into the AI chat"| arch
    arch -->|"/architecture-designer"| adr
    adr -->|"gap prompt"| gap1
    gap1 -->|"/test-strategy"| strategy
    strategy -->|"/review-qa-strategy"| gap2
    gap2 -->|"/test-planning"| plan
    plan -->|"/playwright-python"| tests
    gap1 -.->|findings| owner
    gap2 -.->|findings| owner
    owner -.->|every decision| log
    owner -.->|accepted fixes only| arch
    owner -.->|accepted fixes only| strategy
```

**How to read this diagram**
- **A box is a file or folder**, except "You decide", which is a person. A diamond is a review that looks for gaps.
- **The text on a solid arrow is what is done** to get to the next box:
  - A name that starts with `/`, such as `/architecture-designer`, is a **skill**. Its instructions are already saved, so you only type the name.
  - "gap prompt" is the prompt in [Finding gaps](#finding-gaps-the-prompt). Copy and paste it in the same way.
- **Dotted arrow:** what happens after a review. The findings go to you, you decide, and the decision is logged.

**The main rule:** the AI finds gaps, a person decides. A review never edits the document it reviews.

The next diagrams show what happened inside each step for TicketTrail. **Green boxes are saved files.** Most of the prompts used are in
[prompt.md](prompt.md).

### In detail: SRS review

```mermaid
flowchart TD
    ask["1. /review-srs docs/srs/shopsphere.md"]
    script["2. The skill runs scripts/srs_review.py<br/>and finds what is new or changed"]
    find["3. Result in the chat: a findings table<br/>no file changed"]
    owner["4. You decide:<br/>apply all and mark SRS-R1 as reviewed"]
    log["5. Saved: docs/ai-review-log.md<br/>findings and decisions"]
    fix["5. Saved: the SRS<br/>only the accepted changes"]
    mark["6. Saved: docs/srs-review-status.md<br/>approved requirements"]

    ask --> script --> find --> owner
    owner --> log --> mark
    owner --> fix --> mark
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class log,fix,mark saved
```

- **Why:** a mistake in the SRS is copied into every later document and test.
- This step was added with ShopSphere. If there are many new requirements, the skill reviews one area at a time.

### In detail: system design

```mermaid
flowchart TD
    srs["1. docs/srs.md<br/>what the app must do"]
    write["2. A person writes instructions for the AI<br/>what to read, what to create, what not to guess"]
    prompt["3. Saved as<br/>prompts/02-system-design.md"]
    spec["OpenAPI spec<br/>the app's official API list"]
    ai["4. The prompt is pasted into the AI chat<br/>The AI reads the SRS and the spec and compares them"]
    arch["5. Saved: docs/architecture.md<br/>diagram, endpoints, login, user flows, risks"]
    code["5. Saved: src/api/endpoints.py<br/>the API paths"]
    gaps["5. Saved: gap list<br/>docs/architecture.md, section 8"]
    owner["6. The owner checks the gaps"]
    log["7. Differences logged in<br/>docs/srs.md, section 6.3"]

    srs --> write --> prompt --> ai
    srs --> ai
    spec --> ai
    ai --> arch
    ai --> code
    ai --> gaps
    gaps --> owner --> log
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class prompt,arch,code,gaps,log saved
```

**What happened, step by step**
1. The SRS was ready. It lists what the app must do.
2. The AI needed clear instructions for the next document, so they were written as a prompt.
3. The prompt was saved as a file, so anyone can read it or use it again. **It is an instruction, not a result.**
4. The prompt was pasted into the AI chat. The AI read the SRS and the API spec and compared them.
5. The AI created the results: the architecture document, the API paths and a list of gaps.
6. The owner checked the gaps. This is the **review**, and it comes **after** the prompt, not before it.
7. The differences were added to section 6.3 of the SRS, with the owner's permission. No requirement was changed.

**Example of a gap found here:** the SRS says a wrong password and an unknown email must show the same message
(`FR-AUTH-02`), but the API spec has a separate "User not found" error.

### In detail: test architecture

```mermaid
flowchart TD
    inp["2. The AI reads<br/>project rules, docs/srs.md, docs/architecture.md"]
    ask["1. /architecture-designer + 8 questions<br/>folders, login, test data, waits, tools, CI, risks"]
    plan["3. The AI proposes a plan<br/>and compares the framework options"]
    owner["4. The owner approves the plan"]
    adr["5. Saved: docs/adr/<br/>0001-playwright-python-pom.md"]

    ask --> inp --> plan --> owner --> adr
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class adr saved
```

- **Why:** to decide how we test before writing any code.
- **ADR** means Architecture Decision Record: one file for one decision, with the options and the reasons.

### In detail: design review

```mermaid
flowchart TD
    ask["1. Gap prompt: act as a design reviewer<br/>do NOT edit any file"]
    inp["2. The AI compares docs/architecture.md,<br/>docs/design/ and docs/adr/ with docs/srs.md"]
    find["3. Result in the chat: 38 rows are<br/>Partial, Missing or Conflict"]
    owner["4. The AI suggests a decision for each row<br/>The owner answers: defaults OK"]
    matrix["5. Saved: docs/design/<br/>compliance-review.md"]
    log["5. Saved: docs/ai-review-log.md<br/>round DESIGN-R1"]
    fix["5. Saved: 18 accepted fixes in<br/>the design files"]

    ask --> inp --> find --> owner
    owner --> matrix
    owner --> log
    owner --> fix
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class matrix,log,fix saved
```

- **Why:** a gap is cheaper to fix in a document than in finished tests.
- **Example:** the design had no accessibility scan (`NFR-A11Y-01`), so one was added to the design.

### In detail: QA strategy

```mermaid
flowchart TD
    ask["1. A written prompt with limits<br/>2 weeks, 1-2 testers, no database access"]
    inp["2. The AI reads project rules, docs/srs.md,<br/>docs/architecture.md and docs/adr/"]
    old{"3. An approved v2 already exists<br/>What should happen to it?"}
    backup["4. Saved: docs/<br/>qa-strategy-v2-approved.md (backup)"]
    strategy["5. Saved: docs/qa-strategy.md v1<br/>scope, risk table, start and finish rules"]

    ask --> inp --> old
    old -->|"the owner chooses: back it up first"| backup --> strategy
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class backup,strategy saved
```

- **Why:** there is never time to test everything. The risk table shows what to test first.
- A plain prompt was used here. Today you can use `/risk-based-testing` and then `/test-strategy`.

### In detail: strategy review

```mermaid
flowchart TD
    ask["1. /review-qa-strategy"]
    inp["2. The AI compares docs/qa-strategy.md with<br/>docs/srs.md and docs/architecture.md"]
    find["3. Result in the chat: 10 findings<br/>most serious first, no file changed"]
    owner["4. The owner decides:<br/>apply 1, 4, 5 and 6"]
    log["5. Saved: docs/ai-review-log.md<br/>round STRATEGY-R2, all 10 findings"]
    fix["6. Saved: docs/qa-strategy.md v1.1<br/>only the 4 accepted fixes"]

    ask --> inp --> find --> owner --> log --> fix
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class log,fix saved
```

- **Why:** a second look finds what the writer missed.
- The findings that were not applied are logged too, so nobody has to find them again.

### In detail: test plan

```mermaid
flowchart TD
    ask["1. /test-planning"]
    inp["2. The AI reads docs/srs.md, docs/qa-strategy.md,<br/>docs/traceability.md and the existing tests"]
    check["3. The AI checks that the documents agree<br/>It finds 4 logged fixes missing from the strategy"]
    plan["4. Saved: docs/test-plan.md<br/>42 test cases, hours, schedule"]
    owner["5. Waiting for the owner:<br/>decisions D1 to D5"]

    ask --> inp --> check --> plan --> owner
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class plan saved
```

- **Why:** the strategy says what matters most. The plan says exactly which tests, in which order, and how long they take.
- The plan is still a draft until the owner answers the five questions in it.

### In detail: tests

```mermaid
flowchart TD
    ask["1. A written prompt:<br/>implement the approved test architecture"]
    code["2. Saved: src/, tests/ and conftest.py"]
    stop["3. Stopped: .env had the shared demo account<br/>which this project does not allow"]
    owner["4. The owner registers their own account<br/>and updates .env"]
    run["5. python -m pytest<br/>17 passed, 1 skipped, 1 expected failure"]
    diff["6. App and SRS disagree?<br/>Keep the test, mark it xfail, tell the owner"]

    ask --> code --> stop --> owner --> run --> diff
    classDef saved fill:#d9f2d9,stroke:#2e7d32,color:#000
    class code saved
```

- **Why:** the tests prove, again and again, that the app does what the SRS says.
- **Never change a test just to make it pass.** A difference may be a real defect.
- **The real order was different:** these first 19 tests were written before the QA strategy and the test plan. The next tests
  follow the plan. For them, use `/playwright-python`.

### Skill or agent: what is the difference?

| | Skill | Agent |
|---|---|---|
| What it is | Instructions for one kind of task | A separate helper with its own role |
| Where the file is | `<name>/SKILL.md` in the [skills folder](.claude/skills/) | `<name>.md` in the [agents folder](.claude/agents/) |
| Where it works | In your current chat, so it knows what you discussed | In its own separate chat; only its answer comes back |
| How to start it | Type `/<name>`, or ask for a task that matches its `description` | Ask for it by name: "Use the qa-strategy-reviewer agent to..." |
| Best for | Creating or checking a document step by step | A fresh, independent opinion |

The [project rules file](CLAUDE.md) is different from both: it is read at the start of every chat, and its rules win over any skill.

### Which one to use, and when

The file names are from TicketTrail. "Used for" shows where it was really used; `—` means that no use is recorded.

| Step | Use | It reads | Result is saved in | Used for |
|---|---|---|---|---|
| 1. SRS review | `/review-srs` | SRS, review status, review log | `docs/ai-review-log.md`, `docs/srs-review-status.md` | ShopSphere |
| 2. System design | Prompt in [02-system-design.md](prompts/02-system-design.md) | SRS, OpenAPI spec | `docs/architecture.md` | TicketTrail (ShopSphere: a chat request) |
| 3. Test architecture | `/architecture-designer` | SRS, architecture | `docs/adr/` | Both |
| 4. Design gaps | Gap prompt (see "Finding gaps") | SRS, architecture, design, ADR | `docs/design/compliance-review.md` | TicketTrail |
| 5. Risk ranking | `/risk-based-testing` | SRS, architecture | Risk table in `docs/qa-strategy.md` | — |
| 6. QA strategy | `/test-strategy` | SRS, architecture, ADR | `docs/qa-strategy.md` | ShopSphere (TicketTrail: a plain prompt) |
| 7. Strategy review | `/review-qa-strategy` | Strategy, SRS, architecture | `docs/ai-review-log.md` | TicketTrail |
| 7b. Independent review | `qa-strategy-reviewer` agent | Any file in `docs/`, SRS, architecture | `docs/ai-review-log.md` | ShopSphere |
| 8. Test plan | `/test-planning` | Strategy, SRS | `docs/test-plan.md` | Both |
| 9. Write tests | `/playwright-python` | SRS, page objects, API client | `src/`, `tests/` | ShopSphere |

Extra help when writing tests: `/python-testing-patterns` (pytest fixtures and markers), `/webapp-testing` (explore a page
in the browser) and the `python-pro` agent (general Python questions).

The prompts that were really used are in [prompt.md](prompt.md).

### Finding gaps: the prompt

A **gap** is a requirement in the SRS that the document does not cover, covers only partly, or contradicts.

Copy this prompt and change the first line to the file you want to check:

```
Review docs/architecture.md against docs/srs.md. Act as a senior QA reviewer.
Return only this table:
SRS ID | Covered by | Status (Compliant / Partial / Missing / Conflict) | Evidence | Suggested fix
Cover every P1 functional requirement, every API requirement and every NFR.
Then list anything in the document that no requirement asks for.
Mark anything you cannot confirm with [verify].
Do NOT edit any file.
```

For the QA strategy, just type `/review-qa-strategy`. The checks are already written in the skill.

| Status | Meaning | Real example (round DESIGN-R1) |
|---|---|---|
| Compliant | Fully covered | No action needed |
| Partial | Some of it is missing or not confirmed | `FR-AUTH-03`: the "no request sent" check was not designed |
| Missing | Nothing covers it | `NFR-A11Y-01`: no accessibility scan |
| Conflict | It disagrees with the SRS | `FR-REG-04`: the API allows 6-character passwords, the SRS needs 8 or more |

### After the review: decide, log, save

1. **Read** the findings and check them yourself. The AI can be wrong.
2. **Decide** on each one: accept or reject, with a reason.
3. **Send your decisions** with this prompt:

   ```
   My decisions: #1 accept, #2 reject: <reason>, #3 accept with change: <change>
   1. Log every finding and decision in docs/ai-review-log.md as round <NAME>
   2. Apply only the accepted changes to the reviewed document
   3. Show me the diff. Do not edit docs/srs.md
   ```

4. **Check the diff**, then commit.

| What | Where it is saved |
|---|---|
| New or updated document | `docs/` |
| Data model, interfaces, design review | `docs/design/` |
| One technical decision | `docs/adr/` (one file per decision) |
| Findings and your decisions | `docs/ai-review-log.md` (one section per round) |

If the gap is a difference between the **app** and the **SRS**, don't pick a side. Log it as "possible defect or SRS gap".

### One real example

1. `/review-qa-strategy` read the strategy, the SRS and the architecture, and returned 10 findings.
2. Finding 1 (Critical): testing could finish without checking that users can't see each other's bookings (`FR-TKT-05`).
3. The owner chose to apply findings 1, 4, 5 and 6.
4. All 10 findings were logged as round **STRATEGY-R2** in [ai-review-log.md](docs/ai-review-log.md).
5. [qa-strategy.md](docs/qa-strategy.md) v1.1 contains only those four changes. They were logged as "applied" on 22 Dec but
   were missing from the file until 27 Dec. **Lesson:** always check the diff (section "After the review").

### Try it yourself

1. Open the project in your AI coding tool and read `docs/srs.md`.
2. Type `/review-qa-strategy` and read the table.
3. Choose one finding and look up its SRS ID. Do you agree with it?
4. Compare your answer with round STRATEGY-R2 in the review log.

---

## Commands: skills and agents, step by step

Everything you need to type, in order. **PowerShell** and **macOS/Linux** are shown separately only where they differ.

### 1. Install Claude Code

You need a Claude account that includes Claude Code. See the [setup guide](https://code.claude.com/docs/en/setup).

Windows (PowerShell):
```powershell
irm https://claude.ai/install.ps1 | iex
```

macOS / Linux:
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Check it, then start it **inside the project folder**. The skills and agents of this project are found automatically.

```bash
claude --version
claude
```

There are two places to type. Commands such as `python` and `git` go into the **terminal**. Commands that start with `/`
go into the **Claude chat**, after you have started `claude`.

### 2. See what is available

| Type in the Claude chat | What you get |
|---|---|
| `/skills` | The list of skills |
| `/reload-skills` | Loads a new skill that is not in the list yet |
| `Which agents does this project have, and when should I use each one?` | The agents, explained |

Or look at the files in the terminal: `ls .claude/skills` and `ls .claude/agents`.

### 3. Use a skill

Type `/`, the name and, if needed, some details:

```text
/review-srs docs/srs/shopsphere.md
/review-qa-strategy shopsphere
/test-planning ShopSphere test plan in docs/shopsphere/test-plan.md, same layout as docs/test-plan.md
/playwright-python write TC-S29 from docs/shopsphere/test-plan.md
```

`/review-qa-strategy` without an app name reviews TicketTrail.

### 4. Use an agent

Ask for it by name:

```text
Use the qa-strategy-reviewer agent to review docs/shopsphere/test-plan.md
Use the python-pro agent to explain the fixtures in conftest.py
```

### 5. Create your own skill

Example: a skill that reviews a test plan.

**a. Create the folder** (terminal, the same on every system):
```bash
mkdir .claude/skills/review-test-plan
```

**b. Create the file** `.claude/skills/review-test-plan/SKILL.md` with this text:

```markdown
---
name: review-test-plan
description: Review a test plan against the SRS of the same app. Returns findings only. Use when asked to review or check a test plan.
argument-hint: "[path of the test plan]"
allowed-tools: Read, Grep, Glob
---

# Review a test plan

You are a senior QA lead. Review this test plan: `$ARGUMENTS`
If no file is named, ask which one to review.

## Check
1. Every P1 requirement of the SRS has at least one test case.
2. Every test case names an SRS ID that exists.
3. Every expected result can be checked through the UI or the API.

## Output
Return only this table, most severe first:

| # | Test case | Finding | Severity | Suggested fix | SRS ID |
|---|---|---|---|---|---|

## Rules
- Never edit files. The project owner decides what to apply.
- Mark anything you cannot confirm with `[verify]`.
```

**c. Use it** (Claude chat):
```text
/review-test-plan docs/shopsphere/test-plan.md
```

| Part of the file | What it does |
|---|---|
| `name` | The name that you type after `/`. Use the same name as the folder |
| `description` | Tells the AI **when** to use the skill, so write clearly what it is for |
| `argument-hint` | A hint about what to type after the name |
| `allowed-tools` | Tools that the skill may use **without asking you**. It does not block other tools |
| `$ARGUMENTS` | Replaced by the text that you type after the name |
| The text below | The instructions: role, checks, output, rules |

### 6. Create your own agent

Example: an agent that checks test code. Create the file `.claude/agents/test-code-reviewer.md`:

```markdown
---
name: test-code-reviewer
description: Read-only reviewer of the test code in tests/. Use after writing or changing tests.
tools: Read, Grep, Glob
---

You are a senior test automation engineer. You never edit files.

1. Read CLAUDE.md for the coding rules.
2. Read the test files that you were asked to review.
3. Check: SRS ID in the name and docstring, one behaviour per test, no fixed waits, data is cleaned up.

Return only this table: # | File and line | Finding | Severity | Suggested fix
```

**Use it** (Claude chat):
```text
Use the test-code-reviewer agent to review tests/api/shop/test_shop_cart.py
```

For an agent, `tools` **is** a limit: this one can only read and search. If you leave the line out, the agent can use
every tool. If a new agent is not found, close Claude Code and start it again.

You can also ask Claude to write the file: `Create a project skill named ... that ...`. Read the result before you use it.

### 7. Add a ready-made skill or agent from GitHub

This is how `python-pro` and `python-testing-patterns` got here. Run it **outside** the project folder, then copy only
what you need:

```bash
git clone https://github.com/wshobson/agents.git downloaded-agents
git -C downloaded-agents checkout 6bd8827
```

```bash
cp -r downloaded-agents/plugins/python-development/skills/python-testing-patterns <project>/.claude/skills/
cp downloaded-agents/plugins/python-development/agents/python-pro.md <project>/.claude/agents/
```

Replace `<project>` with the path of this project. The second command, `checkout`, picks one exact version, so everybody gets the same files.

- **Read a downloaded skill before you use it.** The AI follows its instructions, and it can contain scripts.
- Check the licence, and keep the licence file with the skill.
- These skills are already in this project. `webapp-testing` (from `anthropics/skills` @ 719bc4d) was changed a little here, so don't copy the original over it.
- Add one line about the new skill to [CLAUDE.md](CLAUDE.md). The rules in that file win over any skill.

Three more downloaded skills are in `.agents/skills/`: `qa-report-humanizer`, `quality-postmortem` and
`test-case-management`. The Claude Code guide names only `.claude/skills/`, so copy a skill there if you want to use it:

```bash
cp -r .agents/skills/quality-postmortem .claude/skills/
```

### 8. Commands for the SRS review

Terminal:
```bash
python scripts/srs_review.py
python scripts/srs_review.py mark FR-AUTH-01 API-02 --round SRS-R6
python scripts/srs_review.py mark FR-AUTH-02 --round SRS-R6 --open
python -m pytest scripts/test_srs_review.py
```

1. Shows what is new, changed or already reviewed. It changes nothing.
2. Saves that the owner approved these requirements in round SRS-R6.
3. The same, but a question about the requirement is still open.
4. Checks the script itself.

Run `mark` only after a person has approved the review.

---

## Use the framework for your own app

Replace `<app>` with a short name for your app, such as `bank`, and `<CODE>` with a short code for its requirement
IDs, such as `BANK`. **Stop after every step, read the result, and only then continue.**

**1. Start a branch** (terminal), so that you can throw the work away if you don't like it:
```bash
git switch -c feature/<app>-qa
```

**2. Write the SRS** (Claude chat):
```text
Write docs/srs/<app>.md for the app at <address>. API description: <address or "none">.
Use the same layout as docs/srs/shopsphere.md. IDs: FR-<CODE>-<AREA>-01, API-<CODE>-01, NFR-<CODE>-<AREA>-01.
Every requirement needs a priority (P1 to P3) and a result that can be tested through the UI or the API.
Mark everything you cannot confirm with [verify]. Do not create accounts without asking me.
```
Every requirement must be one table row that starts with its ID. Otherwise the review script can't find it.

**3. Review the SRS:**
```text
/review-srs docs/srs/<app>.md
apply 1, 2 and 4, reject 3 because <reason>, and mark SRS-R6 as reviewed
```
The second line is your answer to the findings. Use the next free round number from [ai-review-log.md](docs/ai-review-log.md).

**4. System design:**
```text
Write docs/<app>/system-design.md from docs/srs/<app>.md and the API description. Same layout as
docs/shopsphere/system-design.md. Add the API paths to src/api/endpoints.py. List every gap between the SRS and the API.
```

**5. Test architecture:**
```text
/architecture-designer test architecture for <app> in docs/<app>/test-architecture.md, plus one ADR for each decision.
Base it on docs/srs/<app>.md and docs/<app>/system-design.md. Reuse this framework.
```

**6. QA strategy and its review:**
```text
/test-strategy docs/<app>/qa-strategy.md, same layout as docs/shopsphere/qa-strategy.md
Use the qa-strategy-reviewer agent to review docs/<app>/qa-strategy.md
```
Send your decisions with the prompt in [After the review](#after-the-review-decide-log-save).

**7. Test plan:**
```text
/test-planning docs/<app>/test-plan.md, same layout as docs/shopsphere/test-plan.md, in small batches
```

**8. Tests, one batch at a time:**
```text
/playwright-python write batch 1 of docs/<app>/test-plan.md, run it 3 times and show me the results
```

**9. Commit** (terminal). Check first that no secret is in the list of files:
```bash
git status
git add docs src tests conftest.py
git commit -m "test: add <app> tests, batch 1"
```

### What you keep and what you add

| Keep as it is | Add for your app |
|---|---|
| `.claude/skills/`, `.claude/agents/` | — |
| `scripts/srs_review.py` | `docs/srs/<app>.md` |
| `pytest.ini`, `requirements.txt` | — |
| `docs/ai-review-log.md`, `docs/srs-review-status.md` (shared; new rounds are added) | `docs/<app>/` |
| `src/utils/srs_gap.py` | `src/api/<app>_api_client.py`, `src/data/<app>_factories.py`, `src/pages/<app>/` |
| `src/api/endpoints.py`, `conftest.py` (shared; add a section for your app) | `tests/api/<app>/`, `tests/ui/<app>/` |
| `CLAUDE.md` (shared) | The name, address, account rules and test commands of your app |

**Limits you should know**
- `BASE_URL` in `.env` is one address for all apps. Both examples are on the same site. If your app is on another site, add
  its own setting in `src/utils/env.py` and its own fixture.
- The two examples are still part of the project. They are useful as patterns, so keep them until your own tests run.
- Only test an app that you are allowed to test.

---

## Getting started

**You don't need any AI tool to run this project.** It is a normal Python + pytest project.

**You need:**
- [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads) (or use *Code → Download ZIP* on GitHub)
- Internet access: the tests run against the live site
- For the TicketTrail tests, an account **of your own**: register at https://www.qapracticelabs.com/tickets/register. ShopSphere needs no account, because its tests create their own

**1. Download the project**

```bash
git clone https://github.com/rafiulalamantar/tickettrail-ai-qa-python.git
cd tickettrail-ai-qa-python
```

**2. Install**

Windows (PowerShell):
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
```

If PowerShell says that running scripts is disabled, run
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again. It only affects that window.

macOS / Linux:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium   # Linux: add --with-deps if system libraries are missing
cp .env.example .env
```

**3. Add your account:** open `.env` and fill in your email and password.

```
BASE_URL=https://www.qapracticelabs.com
TT_EMAIL=<your own account email>
TT_PASSWORD=<your own account password>
```

**4. Run the TicketTrail tests**

```bash
python -m pytest --ignore=tests/api/shop
```

Expected result: **17 passed, 1 skipped, 1 xfailed**. For ShopSphere, see [ShopSphere tests](#shopsphere-tests). Then open `reports/report.html` for the details. In a new
terminal, activate `.venv` again before running the tests.

- Never use the shared demo account (`demo@practice.test`); `src/utils/env.py` stops the run if it is set.
- `.env` and `playwright/.auth/` are git-ignored. Never commit, print or paste credentials or tokens.
- Accounts are deleted **30 days** after registration. If setup fails with "User not found", register again and update `.env`.

## Running the tests

| Command | What it does |
|---|---|
| `python -m pytest --ignore=tests/api/shop` | All TicketTrail tests, 3 parallel workers |
| `python -m pytest tests/api/test_auth.py` | TicketTrail API tests |
| `python -m pytest tests/ui` | UI tests (TicketTrail only, so far) |
| `python -m pytest tests/ui/auth/test_login.py` | One file |
| `python -m pytest -k fr_auth_01` | Tests for one SRS ID |
| `python -m pytest -m p1 --ignore=tests/api/shop` | All P1 tests of TicketTrail |
| `python -m pytest -k api_shop_14` | Tests for one ShopSphere requirement |
| `python -m pytest -n 0 --headed tests/ui/auth` | Watch the browser, one test at a time |
| `python -m pytest --browser firefox tests/ui` | Another browser (install it first) |
| Open `reports/report.html` | HTML report of the last run |
| `python -m playwright show-trace test-results/<test>/trace.zip` | Debug a failed UI test |

**Don't run plain `python -m pytest` or `python -m pytest tests/api` yet.** They include the ShopSphere account tests, which
send more requests than the site allows in one minute, so tests fail with 429 "Too Many Attempts.".

### ShopSphere tests

The site allows 30 register, login and password reset requests per minute. So run these four groups, and **wait one minute
between them**:

```bash
python -m pytest tests/api/shop/test_shop_register.py
```
```bash
python -m pytest tests/api/shop/test_shop_login.py tests/api/shop/test_shop_password_reset.py
```
```bash
python -m pytest tests/api/shop/test_shop_limits.py
```
```bash
python -m pytest tests/api/shop/test_shop_products.py tests/api/shop/test_shop_cart.py tests/api/shop/test_shop_orders.py tests/api/shop/test_shop_security.py
```

Expected result: 17 passed, 43 passed, 2 passed, and 61 passed with 2 xfailed. Every run creates a few throwaway accounts with
made-up details. They can't be deleted, so don't run the tests more often than you need.

### Stability check and results

**Stability check (definition of done: 3 passing runs in a row).** Run the TicketTrail suite 3 times, spaced past the login rate-limit window (about 70 s worked on 22 Dec 2026). Avoid `--count=3` on tests that log in: it sends many logins in under a minute and hits 429. Tests that don't log in can use `--count=3`.

**Reading results:**
- **xfailed** is an expected failure: a known SRS gap, see its `srs-gap` annotation. If the app starts to match the SRS, the test fails so that someone removes the mark.
- **skipped** is blocked on an owner decision, see its `blocked` annotation.
- `TT_EMAIL is missing` means `.env` isn't filled in yet.

### Current status

**ShopSphere (28 Dec 2026):** 125 tests, 123 passed and 2 expected failures, the same in 3 runs. See
[ShopSphere results](#shopsphere-results-28-dec-2026).

**TicketTrail (28 Dec 2026):** 19 tests: **17 passed, 1 skipped, 1 expected failure**, the same as in the 3 spaced runs of 27 Dec.

| Test file | Tests | Notes |
|---|---|---|
| `tests/api/test_auth.py` | API-01 ×3, API-02 ×4, API-03 ×5 | API-01 "201 for a new email" is skipped: it would create a new account each run (needs approval) |
| `tests/ui/auth/test_login.py` | FR-AUTH-01, 02 ×2, 03 ×2, 04 ×2 | FR-AUTH-02 "same message" is an expected failure: wrong password shows "Invalid credentials", unknown email shows "No account found…" |

## CI (GitHub Actions)

`.github/workflows/playwright.yml` runs `python -m pytest -n 2 --reruns 1` on pushes and pull requests to `main`.

**[verify] Not yet updated for this suite.** Before it can pass, it needs:
1. Repository secrets `TT_EMAIL` and `TT_PASSWORD`, and a repository variable `BASE_URL` (*Settings → Secrets and variables → Actions*).
2. An `env:` block in the job that maps those values.
3. A Chromium-only browser install.
4. A `concurrency` group so only one run uses the shared account at a time.
5. The ShopSphere tests in separate groups, one minute apart. One run of everything goes over the limit of 30 requests per minute.

See the CI decision in [ADR-0001](docs/adr/0001-playwright-python-pom.md).

## How to read the code

New to the project? Open the files in this order:

1. [tests/api/test_auth.py](tests/api/test_auth.py): the simplest tests. Send a request, check the response.
2. [src/api/api_client.py](src/api/api_client.py): what `anon_api.login(...)` does behind the scenes.
3. [tests/ui/auth/test_login.py](tests/ui/auth/test_login.py): the same idea in a browser.
4. [src/pages/login_page.py](src/pages/login_page.py): how a test finds the fields and buttons on a page.
5. [conftest.py](conftest.py): where `anon_api`, `api`, `page` and `signed_in_page` come from.
6. [tests/api/shop/test_shop_cart.py](tests/api/shop/test_shop_cart.py) and [src/api/shop_api_client.py](src/api/shop_api_client.py): the same pattern for the second app.

Every test has the same steps, marked with comments (a step is left out if there is nothing to do):

```python
@pytest.mark.srs("API-02")
def test_api_02_should_return_400_invalid_credentials_when_password_is_wrong(anon_api: ApiClient):
    """API-02 should return 400 "Invalid credentials" and no token when the password is wrong"""
    # Arrange: a real account with a wrong password
    email = get_credentials().email

    # Act
    response = anon_api.login({"email": email, "password": WRONG_PASSWORD})

    # Assert
    assert response.status == 400
    assert response.json() == {"success": False, "error": "Invalid credentials"}
```

| Step | Question it answers |
|---|---|
| **Arrange** | What do I need before I start? |
| **Act** | What does the user or the request do? |
| **Assert** | What must be true afterwards? |

## Writing a new test

1. Find the SRS ID in the SRS of the app ([TicketTrail](docs/srs.md), [ShopSphere](docs/srs/shopsphere.md)); the test name and docstring must start with it.
2. Write the steps as `# Arrange`, `# Act` and `# Assert`, in code that a junior QA can follow.
3. Use page objects and the API client of the app (`ApiClient` or `ShopApiClient`); add new paths to `src/api/endpoints.py` only.
4. Use web-first assertions only (`expect(locator).to_be_visible()`, `page.wait_for_function`). **Never** use `wait_for_timeout`.
5. Create data through the API and remove it after the test: bookings, orders, cart (fixture teardown, after `yield`).
6. Mark anything unconfirmed (selectors, endpoints, behaviour) with `[verify]`.
7. Run it 3 times (see the stability check above) before calling it done.

## Documentation

| File | Content |
|---|---|
| [docs/srs.md](docs/srs.md) | TicketTrail requirements (`FR-*`, `API-*`, `NFR-*`): source of truth |
| [docs/srs/shopsphere.md](docs/srs/shopsphere.md) | Requirements of the second app, ShopSphere (IDs with `SHOP`) |
| [docs/shopsphere/system-design.md](docs/shopsphere/system-design.md) | ShopSphere system design: endpoints, data model, flows, risks |
| [docs/shopsphere/test-architecture.md](docs/shopsphere/test-architecture.md) | ShopSphere test architecture: folders, fixtures, runs (decisions in ADR-0002 and ADR-0003) |
| [docs/shopsphere/qa-strategy.md](docs/shopsphere/qa-strategy.md) | ShopSphere QA strategy: scope, risks, entry and exit criteria |
| [docs/shopsphere/test-plan.md](docs/shopsphere/test-plan.md) | ShopSphere test plan: test cases, order of work, open decisions |
| [docs/shopsphere/defects.md](docs/shopsphere/defects.md) | ShopSphere defects and SRS gaps found by tests |
| [docs/architecture.md](docs/architecture.md) | System under test: endpoints, auth, flows, test seams, risks, gap analysis |
| [docs/design/](docs/design/) | Data model, interfaces, design compliance review |
| [docs/adr/](docs/adr/) | Architecture decision records |
| [docs/qa-strategy.md](docs/qa-strategy.md) | QA strategy (scope, risk priorities, entry/exit criteria) |
| [docs/ai-review-log.md](docs/ai-review-log.md) | AI review findings and the owner's decisions |
| [docs/srs-review-status.md](docs/srs-review-status.md) | Which SRS requirements are reviewed. Run `python scripts/srs_review.py` to see what is new or changed |
| [docs/traceability.md](docs/traceability.md) | Requirement ↔ test mapping for TicketTrail (ShopSphere: section 2 of its test plan) |
| [CLAUDE.md](CLAUDE.md) | Project rules for the AI |
| [prompt.md](prompt.md), [prompts/](prompts/) | Prompts that were really used |
| [docs/test-plan.md](docs/test-plan.md) | Test plan: test cases, effort, schedule, start and finish rules, open decisions |
