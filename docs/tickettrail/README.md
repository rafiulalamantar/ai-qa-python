# TicketTrail: the complete example

TicketTrail is an event-booking practice app. It is the first example app of this framework. For the framework itself, see the
[main README](../../README.md).

- App: https://www.qapracticelabs.com/tickets
- API: `https://www.qapracticelabs.com/api/tickets` ([OpenAPI spec](https://www.qapracticelabs.com/api/tickets/openapi.json))

| File | Content |
|---|---|
| [SRS](../srs/tickettrail.md) | Requirements (`FR-*`, `API-*`, `NFR-*`): source of truth |
| [system-design.md](system-design.md) | Endpoints, login, flows, risks, gap analysis |
| [design/](design/) | Data model, interfaces, design compliance review |
| [ADR-0001](../adr/0001-playwright-python-pom.md) | Test architecture: tools and structure |
| [qa-strategy.md](qa-strategy.md) | Scope, risk priorities, entry and exit criteria. The older approved v2 is [here](qa-strategy-v2-approved.md) |
| [test-plan.md](test-plan.md) | Test cases, effort, schedule, open decisions |
| [traceability.md](traceability.md) | Requirement ↔ test mapping |
| [system-design-prompt.md](system-design-prompt.md) | The prompt that was used for the system design |

**The files have moved.** Until 28 Dec 2026 they were directly in `docs/`: `docs/srs.md` is now `docs/srs/tickettrail.md`, and
`docs/architecture.md` is now `docs/tickettrail/system-design.md`. The SRS itself and the [prompt log](../../prompt.md) still name the old paths.

## Run the tests

You need your own account in `.env`; see [Getting started](../../README.md#getting-started).

```bash
python -m pytest --ignore=tests/api/shop
```

**Result on 28 Dec 2026:** 19 tests, 17 passed, 1 skipped, 1 expected failure.

| Test file | Tests | Notes |
|---|---|---|
| `tests/api/test_auth.py` | API-01 ×3, API-02 ×4, API-03 ×5 | API-01 "201 for a new email" is skipped: it would create a new account each run (needs approval) |
| `tests/ui/auth/test_login.py` | FR-AUTH-01, 02 ×2, 03 ×2, 04 ×2 | FR-AUTH-02 "same message" is an expected failure: wrong password shows "Invalid credentials", unknown email shows "No account found…" |

**Stability check:** run the suite 3 times, about 70 seconds apart. Avoid `--count=3` on tests that log in: it sends many logins in
under a minute and gets 429.

## From SRS to analysis

TicketTrail was tested first. This part explains its steps one by one: **what each document is, why it exists, and how
one step feeds the next.** The step numbers here belong to TicketTrail. The SRS review tool came later, so the
TicketTrail requirements have not been through it yet.

### Step 1: The SRS: what the app must do

**File:** [docs/srs/tickettrail.md](../srs/tickettrail.md) (v1.2)

The SRS was rebuilt from the live app, its JavaScript and the OpenAPI spec. It lists:
- **Functional requirements** (§3): registration, login and session, events, seats, booking, My Tickets and cancellation.
- **API requirements** (§4): `API-01` register to `API-16` clear or bulk-cancel bookings.
- **Non-functional requirements** (§5): performance, security, accessibility, usability, browser support and reliability.
- **Open questions and known differences** (§6).

Every requirement has an ID, a priority and acceptance criteria, for example:

> `FR-AUTH-01` (P1): valid credentials → lands on `/tickets`, shows "Welcome back!", nav shows the account email.

**Rule:** nobody edits the SRS unless the project owner explicitly asks. Everything else adapts to it.

### Step 2: The system under test: how TicketTrail works

**File:** [docs/tickettrail/system-design.md](system-design.md)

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

**Files:** [docs/tickettrail/design/data-model.md](design/data-model.md), [docs/tickettrail/design/interfaces.md](design/interfaces.md)

- **Data model:** data-flow diagrams (who sends what to whom) and an entity diagram (User, Event, Booking). Entities that the API doesn't expose are marked *speculative (not tested)*.
- **Interfaces:** 24 numbered integration points (`IF-01` Register … `IF-24` OpenAPI document). Each lists its request, response, auth, error cases and SRS IDs, followed by the contract tests that check it.

This is where "what to check" becomes concrete. For example, `IF-08 Create booking` lists the reference format
`TKT-XXXXXX`, `totalPrice = price × quantity`, and "no seats changed after a failed booking".

### Step 4: Test architecture: how we test it

**File:** [docs/adr/0001-playwright-python-pom.md](../adr/0001-playwright-python-pom.md)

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

**Files:** [docs/tickettrail/design/compliance-review.md](design/compliance-review.md), [docs/ai-review-log.md](../ai-review-log.md) (round **DESIGN-R1**)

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
[How the AI skills and agents work](../../README.md#how-the-ai-skills-and-agents-work).

### Step 6: QA strategy: what to test first and when to stop

**Files:** [docs/tickettrail/qa-strategy.md](qa-strategy.md), review round **STRATEGY-R2** in the [review log](../ai-review-log.md)

The strategy turns the design into a 2-week plan for 1–2 testers. It covers:
- scope by SRS section;
- test types with their share of effort (API 35%, UI 30%, security 10%, …);
- a **risk table**: impact × likelihood → P1/P2/P3. For example, double submit is P1 because the API has no protection against duplicate requests;
- test environment and data rules;
- **measurable entry and exit criteria**, e.g. "every P1 test passes 3 consecutive runs", "flaky rate < 2%".

A senior-QA-lead review (`/review-qa-strategy`) produced 10 findings, and the owner's decisions are in the log.

### Step 7: Tests: the automated checks

**Folders:** [src/](../../src/) and [tests/](../../tests/)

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
(FR-TKT), then the NFR checks in the strategy, and finally the CI workflow (see [CI](../../README.md#ci-github-actions)).
The test cases and schedule are in [docs/tickettrail/test-plan.md](test-plan.md).

### How it all connects: one requirement, end to end

Follow `FR-AUTH-02` through the whole chain:

1. **SRS** (`docs/srs/tickettrail.md` §3.2): wrong password and unknown email must show the **same** message.
2. **System under test** (`system-design.md` §8.3, D1–D3): the API returns 400 for a wrong password but 404 "User not found" for an unknown email.
3. **Design** (`interfaces.md` IF-02): "Enumeration: same status and message … expected to fail. Possible defect or SRS gap."
4. **Design review** (`compliance-review.md`): status **Conflict**, decision "accept as is: triage item".
5. **Strategy** (`qa-strategy.md` §4): Login rated High impact × High likelihood → **P1**.
6. **Test** (`test_login.py`): asserts the SRS, marked `xfail` with an `srs-gap` annotation.
7. **Analysis** (above, finding #1): reported to the owner, who decides: fix the app, or change the SRS.

---

## How the AI was used: from SRS to tests

Everything starts from the SRS. Each step reads the files before it and saves a new file. The file names below are from
TicketTrail.

```mermaid
flowchart TD
    srs["docs/srs/tickettrail.md<br/>source of truth"]
    prompt1["Saved prompt<br/>docs/tickettrail/system-design-prompt.md"]
    arch["System design<br/>docs/tickettrail/system-design.md, docs/tickettrail/design/"]
    adr["Test architecture<br/>docs/adr/"]
    gap1{"Design review<br/>any gaps?"}
    strategy["QA strategy<br/>docs/tickettrail/qa-strategy.md"]
    gap2{"Strategy review<br/>any gaps?"}
    plan["Test plan<br/>docs/tickettrail/test-plan.md"]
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
  - "gap prompt" is the prompt in [Finding gaps](../../README.md#finding-gaps). Copy and paste it in the same way.
- **Dotted arrow:** what happens after a review. The findings go to you, you decide, and the decision is logged.

**The main rule:** the AI finds gaps, a person decides. A review never edits the document it reviews.

The next diagrams show what happened inside each step for TicketTrail. **Green boxes are saved files.** Most of the prompts used are in
[prompt.md](../../prompt.md).

### In detail: system design

```mermaid
flowchart TD
    srs["1. docs/srs/tickettrail.md<br/>what the app must do"]
    write["2. A person writes instructions for the AI<br/>what to read, what to create, what not to guess"]
    prompt["3. Saved as<br/>docs/tickettrail/system-design-prompt.md"]
    spec["OpenAPI spec<br/>the app's official API list"]
    ai["4. The prompt is pasted into the AI chat<br/>The AI reads the SRS and the spec and compares them"]
    arch["5. Saved: docs/tickettrail/system-design.md<br/>diagram, endpoints, login, user flows, risks"]
    code["5. Saved: src/api/endpoints.py<br/>the API paths"]
    gaps["5. Saved: gap list<br/>docs/tickettrail/system-design.md, section 8"]
    owner["6. The owner checks the gaps"]
    log["7. Differences logged in<br/>docs/srs/tickettrail.md, section 6.3"]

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
    inp["2. The AI reads<br/>project rules, docs/srs/tickettrail.md, docs/tickettrail/system-design.md"]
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
    inp["2. The AI compares docs/tickettrail/system-design.md,<br/>docs/tickettrail/design/ and docs/adr/ with docs/srs/tickettrail.md"]
    find["3. Result in the chat: 38 rows are<br/>Partial, Missing or Conflict"]
    owner["4. The AI suggests a decision for each row<br/>The owner answers: defaults OK"]
    matrix["5. Saved: docs/tickettrail/design/<br/>compliance-review.md"]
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
    inp["2. The AI reads project rules, docs/srs/tickettrail.md,<br/>docs/tickettrail/system-design.md and docs/adr/"]
    old{"3. An approved v2 already exists<br/>What should happen to it?"}
    backup["4. Saved: docs/<br/>qa-strategy-v2-approved.md (backup)"]
    strategy["5. Saved: docs/tickettrail/qa-strategy.md v1<br/>scope, risk table, start and finish rules"]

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
    inp["2. The AI compares docs/tickettrail/qa-strategy.md with<br/>docs/srs/tickettrail.md and docs/tickettrail/system-design.md"]
    find["3. Result in the chat: 10 findings<br/>most serious first, no file changed"]
    owner["4. The owner decides:<br/>apply 1, 4, 5 and 6"]
    log["5. Saved: docs/ai-review-log.md<br/>round STRATEGY-R2, all 10 findings"]
    fix["6. Saved: docs/tickettrail/qa-strategy.md v1.1<br/>only the 4 accepted fixes"]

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
    inp["2. The AI reads docs/srs/tickettrail.md, docs/tickettrail/qa-strategy.md,<br/>docs/tickettrail/traceability.md and the existing tests"]
    check["3. The AI checks that the documents agree<br/>It finds 4 logged fixes missing from the strategy"]
    plan["4. Saved: docs/tickettrail/test-plan.md<br/>42 test cases, hours, schedule"]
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

### One real example

1. `/review-qa-strategy` read the strategy, the SRS and the architecture, and returned 10 findings.
2. Finding 1 (Critical): testing could finish without checking that users can't see each other's bookings (`FR-TKT-05`).
3. The owner chose to apply findings 1, 4, 5 and 6.
4. All 10 findings were logged as round **STRATEGY-R2** in [ai-review-log.md](../ai-review-log.md).
5. [qa-strategy.md](qa-strategy.md) v1.1 contains only those four changes. They were logged as "applied" on 22 Dec but
   were missing from the file until 27 Dec. **Lesson:** always check the diff (see [After the review](../../README.md#after-the-review-decide-log-save)).

### Try it yourself

1. Open the project in your AI coding tool and read `docs/srs/tickettrail.md`.
2. Type `/review-qa-strategy` and read the table.
3. Choose one finding and look up its SRS ID. Do you agree with it?
4. Compare your answer with round STRATEGY-R2 in the review log.
