# AI-driven QA framework

## Project
A framework for AI-driven QA of web apps. Every app uses the same steps, folders and rules. Example apps:
- **TicketTrail:** https://www.qapracticelabs.com/tickets (API spec: https://www.qapracticelabs.com/api/tickets/openapi.json)
- **ShopSphere:** https://www.qapracticelabs.com/client/auth/login (API reference: https://www.qapracticelabs.com/docs/api)

Flow: SRS -> BA questions -> **SRS lock** -> system design -> architecture + ADR -> QA strategy (AI-reviewed) -> test plan -> manual test cases
-> **my review** -> MCP run -> results + bug reports -> **my automation decision** -> UI + API tests -> GitHub.

## Source of truth
- `docs/srs/<app>.md`, the first SRS of an app (IDs `FR-*`, `API-*`, `NFR-*`). A later SRS for the same app gets its own file:
  `docs/srs/<app>-<topic>.md`, e.g. `shopsphere-payment.md`. Never edit them unless I explicitly ask in that prompt.
- Every app has its own code in its IDs (ShopSphere: `SHOP`). Only TicketTrail, the first app, has none.
- Report any app vs SRS difference as "possible defect or SRS gap" — do not silently pick a side.
- **A locked SRS never changes**, also not when asked: say that it is locked. A change comes as a new SRS with new IDs that names the
  requirements it replaces. Neither SRS is locked today.

## The three gates (`docs/adr/0004-manual-test-cases-before-automation.md`)
Stop at each gate and wait for my decision. Never pass a gate on your own.
1. **SRS:** ask, don't guess. Give me the gaps as questions for the business analyst. Lock only when I say "lock" and no question is open.
2. **Test cases:** new cases are `Draft`. Set `Approved`, `Rejected` or `Retired` only for IDs I name. Run only `Approved` cases.
3. **Automation:** after I have seen the results, ask me which cases to automate: `p1`, `all`, chosen IDs or none.
- Every test case and bug names its SRS ID and its impacted areas.
- Create a Jira ticket only after I approve the bug draft.
- These gates apply to new work. The tests that existed on 29 Dec 2026 stay as they are.
- Being built in parts. Ready: SRS impact, question sheet, SRS lock, writing, reviewing and running test cases, bug reports.
  Not ready: the skill to automate test cases. Until then, follow the rules by hand.

## Credentials
- Only from `.env` (`BASE_URL`, `TT_EMAIL`, `TT_PASSWORD`); template in `.env.example`.
- TicketTrail: use my own account only, never the shared demo account.
- ShopSphere: tests create throwaway accounts with made-up details (`docs/adr/0002-shopsphere-account-per-worker.md`). Never use the shared demo account.
- Never print, log, or commit secrets. `.env` and `playwright/.auth/` are git-ignored.

## Tech stack
- Python 3.12, pytest and pytest-playwright (sync API). Versions pinned in `requirements.txt`, settings in `pytest.ini`.
- Page objects in `src/pages/`; one API client per app: `src/api/api_client.py` (TicketTrail), `src/api/shop_api_client.py` (ShopSphere); shared fixtures in `conftest.py`.
- Endpoint paths live only in `src/api/endpoints.py` (no hard-coded paths elsewhere).
- Tests in `tests/ui/` and `tests/api/`, with a subfolder per app (ShopSphere: `shop/`). The TicketTrail tests are `tests/api/test_auth.py` and `tests/ui/auth/`.

## Coding rules
- Write code a junior QA can understand: one step per line, plain names, small functions, simple type hints, short comments that say why. Label test steps `# Arrange`, `# Act`, `# Assert`.
- Locators: `get_by_role` > `get_by_label` > `get_by_placeholder` > `get_by_test_id`.
- No `wait_for_timeout` or `time.sleep`; use web-first assertions (`expect(locator).to_be_visible()` etc.).
- One behaviour per test. Name: `test_<srs_id>_should_<result>_when_<condition>`; docstring: `"<SRS-ID> should <result> when <condition>"`.
- Markers on every test: `srs("<SRS-ID>")`, priority (`p1`..`p3`) and `api` or `ui`.
- Remove data created by a test (bookings, orders, cart) in fixture teardown (after `yield`) via the API.
- Mark anything unconfirmed (selectors, endpoints, behaviour) with `[verify]`.

## Docs rules
- Each app has a folder `docs/<app>/` with the same 6 files: `README.md`, `system-design.md`, `test-architecture.md`, `qa-strategy.md`,
  `test-plan.md` and `defects.md`. Manual test cases go into `docs/<app>/test-cases/<area>.md` and bug reports into `docs/<app>/bugs/`.
  Anything else goes into `docs/<app>/extra/`.
- Formats: `docs/templates/test-case.md` and `docs/templates/bug-report.md`. Don't change their columns or fields without asking me.
- The main `README.md` describes only the framework. App details go into `docs/<app>/README.md`.
- Shared by all apps: `docs/adr/` (one ADR per decision), `docs/ai-review-log.md`, `docs/srs-review-status.md`.
- AI reviews return findings only; I decide what to apply and log it in `docs/ai-review-log.md`.
- `docs/srs-review-status.md` records which SRS requirements I approved as reviewed, and which SRS files are locked. Run
  `python scripts/srs_review.py mark` only for IDs I name, and `lock` only when I say "lock".
- `docs/test-case-review-status.md` records my decisions about test cases. Run `python scripts/case_review.py mark` only for IDs I name.
- `docs/test-run-log.md` is the history of all manual runs, written by `python scripts/case_run.py result`. Never write results by hand.
- Questions for the business analyst: `docs/srs/questions/<name of the SRS file>.md`, format in `docs/templates/srs-questions.md`.
- Never reuse an ID: give each new app or area its own code (e.g. `FR-PAY-01`).
- `prompts/` has the prompts for steps without a skill. `prompt.md` is the log of prompts that were really used.

## Skills and agents
- `/architecture-designer` — architecture + ADRs
- `/test-strategy` — QA strategy draft
- `/risk-based-testing` — risk ranking / P1 selection
- `/test-planning` — test plan for a feature, sprint or release
- `/review-srs` — review new and changed SRS requirements, impact on all other SRS files, questions for the business analyst
- `/write-test-cases` — manual test cases with impacted areas, from a locked SRS, e.g. `/write-test-cases shopsphere checkout`
- `/run-test-cases` — runs approved test cases in the browser through Playwright MCP, e.g. `/run-test-cases shopsphere checkout`
- `/report-bug` — bug draft in the Jira layout for a failure that I confirmed, e.g. `/report-bug TC-05-01`
- `test-case-reviewer` subagent — read-only review of manual test cases before I see them
- `/review-qa-strategy` — senior QA lead review of a QA strategy (findings table only); add the app name, e.g. `/review-qa-strategy shopsphere`
- `qa-strategy-reviewer` subagent — read-only document reviewer, same table format
- `/playwright-python` — how to write, fix and review UI + API tests in this repo (project skill)
- `/python-testing-patterns` — pytest fixtures, parametrizing, markers (from `wshobson/agents` @ 6bd8827, MIT)
- `/webapp-testing` — Python Playwright scripts for exploring a page (from `anthropics/skills` @ 719bc4d)
- `python-pro` subagent — general Python help (from `wshobson/agents` @ 6bd8827, MIT)
- Downloaded skills are general advice. The coding rules above win where they differ: no `wait_for_timeout`, our locator order, our test names.

## How to work with me
- Use Plan Mode for any change touching more than 2 files.
- Say when you are unsure; don't guess silently.
- Run `python -m pytest` after changing tests and report the real result.

## Commands
- `python -m venv .venv`, activate it, then `pip install -r requirements.txt` / `python -m playwright install` — setup
- `python -m pytest --ignore=tests/api/shop` — all TicketTrail tests
- ShopSphere, one minute between the groups (the site allows 30 register, login and reset requests per minute):
  1. `python -m pytest tests/api/shop/test_shop_register.py`
  2. `python -m pytest tests/api/shop/test_shop_login.py tests/api/shop/test_shop_password_reset.py`
  3. `python -m pytest tests/api/shop/test_shop_limits.py`
  4. `python -m pytest tests/api/shop/test_shop_products.py tests/api/shop/test_shop_cart.py tests/api/shop/test_shop_orders.py tests/api/shop/test_shop_security.py`
- Don't run plain `python -m pytest` or `tests/api`: both apps together go over that limit and fail with 429.
- `python -m pytest --count=3 <file>` — stability check. Not for tests that send register, login or reset requests themselves: run their file 3 times, one minute apart.
- `python scripts/srs_review.py` — which SRS requirements are new, changed, impacted or already reviewed; fails if a locked SRS was changed
- `python scripts/case_review.py` — checks the manual test cases and shows P1 requirements without one
- `python scripts/case_run.py list <app> <area>` — which test cases may be run, and why others may not
- `python scripts/bug_review.py` — checks the bug reports. Run `mark` only for IDs I name, `jira` only for a ticket that exists
- `python scripts/excel_tables.py export <file.md>` — a question sheet or test case table as Excel, in `reports/excel/`
- `python -m pytest scripts` — checks of our own scripts
- Playwright MCP: settings in `.mcp.json`, needs Node.js 20 or later and Chrome. Screenshots go to `reports/mcp/`
- `reports/report.html` — HTML report of the last run; older reports are in `reports/history/`

## Definition of done (per test)
- Cites an SRS ID in its name and docstring.
- Passes 3 runs in a row (see the stability check above).
- No hard waits.
- Cleans up its own data.
