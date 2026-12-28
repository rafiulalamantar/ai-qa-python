# TicketTrail AI-driven QA

## Project
AI-driven QA for TicketTrail (app: https://www.qapracticelabs.com/tickets,
API spec: https://www.qapracticelabs.com/api/tickets/openapi.json).
Flow: SRS -> system design -> architecture + ADR -> QA strategy (AI-reviewed) -> test plan -> UI + API tests -> GitHub.

## Source of truth
- `docs/srs.md` for TicketTrail (IDs `FR-*`, `API-*`, `NFR-*`) and `docs/srs/shopsphere.md` for ShopSphere (IDs with `SHOP`). Never edit them unless I explicitly ask in that prompt.
- Report any app vs SRS difference as "possible defect or SRS gap" — do not silently pick a side.

## Credentials
- Only from `.env` (`BASE_URL`, `TT_EMAIL`, `TT_PASSWORD`); template in `.env.example`.
- TicketTrail: use my own account only, never the shared demo account.
- ShopSphere: tests create throwaway accounts with made-up details (`docs/adr/0002-shopsphere-account-per-worker.md`). Never use the shared demo account.
- Never print, log, or commit secrets. `.env` and `playwright/.auth/` are git-ignored.

## Tech stack
- Python 3.12, pytest and pytest-playwright (sync API). Versions pinned in `requirements.txt`, settings in `pytest.ini`.
- Page objects in `src/pages/`; API client `src/api/api_client.py`; shared fixtures in `conftest.py`.
- Endpoint paths live only in `src/api/endpoints.py` (no hard-coded paths elsewhere).
- Tests in `tests/ui/` and `tests/api/`.

## Coding rules
- Write code a junior QA can understand: one step per line, plain names, small functions, simple type hints, short comments that say why. Label test steps `# Arrange`, `# Act`, `# Assert`.
- Locators: `get_by_role` > `get_by_label` > `get_by_placeholder` > `get_by_test_id`.
- No `wait_for_timeout` or `time.sleep`; use web-first assertions (`expect(locator).to_be_visible()` etc.).
- One behaviour per test. Name: `test_<srs_id>_should_<result>_when_<condition>`; docstring: `"<SRS-ID> should <result> when <condition>"`.
- Markers on every test: `srs("<SRS-ID>")`, priority (`p1`..`p3`) and `api` or `ui`.
- Cancel bookings created by a test in fixture teardown (after `yield`) via the API.
- Mark anything unconfirmed (selectors, endpoints, behaviour) with `[verify]`.

## Docs rules
- `docs/architecture.md`, `docs/qa-strategy.md`, `docs/adr/` (one ADR per decision), `docs/ai-review-log.md`.
- AI reviews return findings only; I decide what to apply and log it in `docs/ai-review-log.md`.
- `docs/srs-review-status.md` records which SRS requirements I approved as reviewed. Run `python scripts/srs_review.py mark` only for IDs I name.
- Extra SRS files go in `docs/srs/`. Never reuse an ID: give each new area its own code (e.g. `FR-PAY-01`).

## Skills and agents
- `/architecture-designer` — architecture + ADRs
- `/test-strategy` — QA strategy draft
- `/risk-based-testing` — risk ranking / P1 selection
- `/test-planning` — test plan for a feature, sprint or release
- `/review-srs` — review only new and changed SRS requirements (findings only)
- `/review-qa-strategy` — senior QA lead review of `docs/qa-strategy.md` (findings table only)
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
- `python -m pytest` — all tests
- `python -m pytest tests/api` / `tests/ui` — one suite
- `python -m pytest --count=3 <file>` — stability check
- `python scripts/srs_review.py` — which SRS requirements are new, changed or already reviewed
- `reports/report.html` — HTML report of the last run

## Definition of done (per test)
- Cites an SRS ID in its name and docstring.
- Passes 3 runs in a row (`--count=3`).
- No hard waits.
- Cleans up its own data.
