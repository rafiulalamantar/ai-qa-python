# AI-Driven QA Framework

A framework for testing web apps with the help of AI, from the first requirement to automated UI and API tests.
**The AI writes and checks. A person decides.** Every test is linked to a numbered requirement.

- **Tools:** Python, pytest and Playwright with page objects ([ADR-0001](docs/adr/0001-playwright-python-pom.md)), and Claude Code for the AI skills and agents. [Another AI tool or LLM](#using-another-ai-tool-or-llm) works too.
- **For any app:** add your own app next to the examples. Every app uses the same steps and the same folders.
- **You can run the tests without any AI tool.** It is a normal pytest project.

### Where to start

| I want to... | Go to |
|---|---|
| Understand the idea | [The framework in one picture](#the-framework-in-one-picture) |
| Run the tests | [Getting started](#getting-started) |
| Learn skills and agents, with commands | [Commands: skills and agents, step by step](#commands-skills-and-agents-step-by-step) |
| Use another AI tool, such as Codex, Gemini or Copilot | [Using another AI tool or LLM](#using-another-ai-tool-or-llm) |
| Test my own app | [Use the framework for your own app](#use-the-framework-for-your-own-app) |
| See a complete example | [Example apps](#example-apps) |

### Example apps

| App | What it is | Full story | Tests today |
|---|---|---|---|
| TicketTrail | Event booking | [docs/tickettrail/README.md](docs/tickettrail/README.md) | 19 (API and UI) |
| ShopSphere | Online shop | [docs/shopsphere/README.md](docs/shopsphere/README.md) | 127 (API) |

Each guide shows what was done at every step, why, and what was found.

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

### The steps

| Step | Question it answers | Use | Result is saved in |
|---|---|---|---|
| 1. SRS | What must the app do? | Bring in the SRS you received, or write one: [Prompt 01](prompts/01-write-srs.md) | `docs/srs/<app>.md` |
| 2. SRS review | Are the requirements clear and testable? | `/review-srs` | `docs/ai-review-log.md`, `docs/srs-review-status.md` |
| 3. System design | How is the app built? | [Prompt 02](prompts/02-system-design.md) | `docs/<app>/system-design.md` |
| 4. Test architecture | How do we test it? | `/architecture-designer` | `docs/<app>/test-architecture.md`, `docs/adr/` |
| 5. QA strategy | What do we test first, and when do we stop? | `/risk-based-testing`, `/test-strategy` | `docs/<app>/qa-strategy.md` |
| 6. Strategy review | What did we miss? | `/review-qa-strategy` or the `qa-strategy-reviewer` agent | `docs/ai-review-log.md` |
| 7. Test plan | Which tests, in which order? | `/test-planning` | `docs/<app>/test-plan.md` |
| 8. Tests | Does the app do what the SRS says? | `/playwright-python` | `src/`, `tests/` |
| 9. Defects | What did we find? | Log every difference | `docs/<app>/defects.md` |

Extra help when writing tests: `/python-testing-patterns` (pytest fixtures and markers), `/webapp-testing` (explore a page
in the browser) and the `python-pro` agent (general Python questions).

### Project folders

```text
CLAUDE.md                 project rules; the AI reads them at the start of every chat
.claude/skills/           skills: one folder per skill, with a SKILL.md file
.claude/agents/           agents: one .md file per agent
prompts/                  prompts to copy for the steps that have no skill
docs/srs/<app>.md         requirements, one file per app
docs/<app>/               the same 6 files for every app: README, system-design, test-architecture,
                          qa-strategy, test-plan, defects (anything else is in extra/)
docs/adr/                 technical decisions, one file per decision
docs/ai-review-log.md     review findings and your decisions, for all apps
docs/srs-review-status.md which requirements are already reviewed, for all apps
scripts/srs_review.py     compares the requirements with that status
src/api/                  one API client per app, and endpoints.py with all paths
src/pages/                page objects
src/data/, src/utils/     test data, small helpers, .env loader
tests/api/, tests/ui/     the tests
conftest.py               shared fixtures
prompt.md                 log of the prompts that were really used
```

### How the tests are built

```mermaid
flowchart TD
    tests["Tests<br/>tests/api and tests/ui"]
    fixtures["Fixtures<br/>conftest.py"]
    pages["Page objects<br/>src/pages"]
    client["API client<br/>src/api"]
    paths["Paths<br/>src/api/endpoints.py"]
    data["Test data<br/>src/data"]
    app["The app<br/>web pages and API"]

    tests --> fixtures
    tests --> pages
    tests --> data
    fixtures --> client
    pages --> paths
    client --> paths
    pages --> app
    client --> app
```

**How to read this diagram:** start at the top. An arrow means "uses".

| Layer | What it does | Rule |
|---|---|---|
| Tests | Check one behaviour each | The SRS ID is in the name, the docstring and the marker |
| Fixtures | Prepare a login, an API client or a page, and clean up | Tests ask for them by name; no import needed |
| Page objects | Know the fields and buttons of one screen | `get_by_role` > `get_by_label` > `get_by_placeholder` > `get_by_test_id`; no checks |
| API client | Sends requests and returns the raw response | Paths only from `endpoints.py` |

## Words you'll meet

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
| **storage_state** | A saved browser session (for example the token in `localStorage`) so UI tests start already signed in. |
| **[verify]** | "Not confirmed yet": a guess that someone must check in the real app. |
| **Throwaway account** | An account that a test creates with made-up details and never uses again. |
| **SRS gap** | The app and the SRS disagree. The test keeps asserting the SRS and is marked `xfail` (expected failure). |

---

## How the AI skills and agents work

**The main rule:** the AI finds gaps, a person decides. A review never edits the document it reviews.

### Skill or agent: what is the difference?

| | Skill | Agent |
|---|---|---|
| What it is | Instructions for one kind of task | A separate helper with its own role |
| Where the file is | `<name>/SKILL.md` in the [skills folder](.claude/skills/) | `<name>.md` in the [agents folder](.claude/agents/) |
| Where it works | In your current chat, so it knows what you discussed | In its own separate chat; only its answer comes back |
| How to start it | Type `/<name>`, or ask for a task that matches its `description` | Ask for it by name: "Use the qa-strategy-reviewer agent to..." |
| Best for | Creating or checking a document step by step | A fresh, independent opinion |

The [project rules file](CLAUDE.md) is different from both: it is read at the start of every chat, and its rules win over any skill.

### In detail: a review

```mermaid
flowchart TD
    ask["1. /review-srs docs/srs/&lt;app&gt;.md"]
    script["2. The skill runs scripts/srs_review.py<br/>and finds what is new or changed"]
    find["3. Result in the chat: a findings table<br/>no file changed"]
    owner["4. You decide:<br/>accept or reject, then approve by ID"]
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
- If there are many new requirements, the skill reviews one area at a time.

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

"Reviewed" does not mean "tested". Test status is in the test plan of each app.

### Finding gaps

A **gap** is a requirement in the SRS that the document does not cover, covers only partly, or contradicts.

Use the prompt in [prompts/03-find-gaps.md](prompts/03-find-gaps.md) for any document. For the QA strategy, just type
`/review-qa-strategy <app>`: the checks are already written in the skill.

| Status | Meaning | Example |
|---|---|---|
| Compliant | Fully covered | No action needed |
| Partial | Some of it is missing or not confirmed | `FR-AUTH-03`: the "no request sent" check was not designed |
| Missing | Nothing covers it | `NFR-A11Y-01`: no accessibility scan |
| Conflict | It disagrees with the SRS | `FR-REG-04`: the API allows 6-character passwords, the SRS needs 8 or more |

### After the review: decide, log, save

1. **Read** the findings and check them yourself. The AI can be wrong.
2. **Decide** on each one: accept or reject, with a reason.
3. **Send your decisions** with the prompt in [prompts/04-apply-decisions.md](prompts/04-apply-decisions.md). It has one version for the SRS and one for other documents.
4. **Check the diff**, then commit.

| What | Where it is saved |
|---|---|
| New or updated document | `docs/<app>/` |
| One technical decision | `docs/adr/` (one file per decision) |
| Findings and your decisions | `docs/ai-review-log.md` (one section per round) |

If the gap is a difference between the **app** and the **SRS**, don't pick a side. Log it as "possible defect or SRS gap".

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
/test-planning ShopSphere test plan in docs/shopsphere/test-plan.md, in small batches
/playwright-python write TC-S29 from docs/shopsphere/test-plan.md
```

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

## Using another AI tool or LLM

This project was built with Claude Code, but **you can use another AI tool**, such as Codex, Gemini CLI, GitHub Copilot, Cursor or
ChatGPT. The tests, the scripts and the documents are normal files and don't depend on any AI. The skills, agents and rules are plain
Markdown text, so any LLM can read them. **We have tested the skills and agents only with Claude Code.**

### The way that works with every tool

If your tool can read the project files, name the file instead of typing `/<skill>`:

```text
Read CLAUDE.md and follow its rules.
Then follow the instructions in .claude/skills/review-qa-strategy/SKILL.md for the app shopsphere.
Do not edit any file.
```

For an agent, start a **new chat**, so that the review is independent:

```text
Act as described in .claude/agents/qa-strategy-reviewer.md and review docs/shopsphere/test-plan.md.
Do not edit any file.
```

If your tool is only a chat page and can't read your files, paste the text of `CLAUDE.md`, the `SKILL.md` file and the documents
that it needs. Save the answer in the right file yourself. The prompts in [prompts/](prompts/) work in the same way.

### Let your tool find the rules and skills by itself

| Tool | Rules file it reads | Skills folder it reads | How to start a skill |
|---|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/skills/` | `/<name>` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `AGENTS.md` | `.agents/skills/` | `$<name>`, or choose it with `/skills` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `GEMINI.md` | `.gemini/skills/` or `.agents/skills/` | Describe the task; it chooses the skill |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | `AGENTS.md` or `.github/copilot-instructions.md` | `.github/skills/`; some modes also read `.claude/skills/` and `.agents/skills/` | `/<name>` |
| Cursor and others | See the guide of your tool | See the guide of your tool | Or name the file, as shown above |

Checked in the official guides on 28 Dec 2026. These tools change often, so look at the guide if something does not work.

**Example for Codex:** copy the rules and the skills to the places that it reads.

```bash
cp CLAUDE.md AGENTS.md
cp -r .claude/skills/* .agents/skills/
```

For Gemini CLI, copy the rules to `GEMINI.md` instead of `AGENTS.md`. When you change a rule or a skill, copy it again.

### What to look out for

- **Agents:** the files in `.claude/agents/` are made for Claude Code. In other tools, use the new-chat prompt above.
- **`$ARGUMENTS`** in a skill may not be replaced by your text. Write the app or file name in your message.
- **`allowed-tools` and `tools`** may be ignored, so an "only read" agent could still change files. Check `git diff` after a review.
- **Results differ** between models. Check every finding yourself; the rule stays the same: the AI finds, a person decides.
- **Never paste** `.env`, passwords or tokens into any AI chat.

---

## Use the framework for your own app

Replace `<app>` with a short name for your app, such as `bank`, and `<CODE>` with a short code for its requirement
IDs, such as `BANK`. **Stop after every step, read the result, and only then continue.**

**1. Start a branch** (terminal), so that you can throw the work away if you don't like it:
```bash
git switch -c feature/<app>-qa
```

**2. Add the SRS:** open [prompts/01-write-srs.md](prompts/01-write-srs.md). Use prompt A if you received an SRS (the usual case), or
prompt B if there is none. Fill in the `<...>` parts and paste it into the AI chat. Every requirement must be one table row that starts with its ID. Otherwise the review script can't find it.

**3. Review the SRS:**
```text
/review-srs docs/srs/<app>.md
```
Answer the findings with prompt A in [prompts/04-apply-decisions.md](prompts/04-apply-decisions.md), check the diff, then approve the requirements by name. Use the next free round number from [ai-review-log.md](docs/ai-review-log.md).

**4. System design:** use the prompt in [prompts/02-system-design.md](prompts/02-system-design.md) in the same way.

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
- The two example apps are still part of the project. Use them as patterns, and keep them until your own tests run.
- Only test an app that you are allowed to test.

---

## Getting started

**You don't need any AI tool to run this project.** It is a normal Python + pytest project.

**You need:**
- [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads) (or use *Code → Download ZIP* on GitHub)
- Internet access: the example tests run against a live practice site
- For the TicketTrail example, an account **of your own**: register at https://www.qapracticelabs.com/tickets/register. ShopSphere needs no account, because its tests create their own

**1. Download the project**

```bash
git clone https://github.com/rafiulalamantar/ai-qa-python.git
cd ai-qa-python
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

**4. Run the tests of the first example, TicketTrail**

```bash
python -m pytest --ignore=tests/api/shop
```

Expected result: **17 passed, 1 skipped, 1 xfailed**. For ShopSphere, see [its guide](docs/shopsphere/README.md#run-the-tests). Then open `reports/report.html` for the details. In a new
terminal, activate `.venv` again before running the tests.

- Never use the shared demo account (`demo@practice.test`); `src/utils/env.py` stops the run if it is set.
- `.env` and `playwright/.auth/` are git-ignored. Never commit, print or paste credentials or tokens.
- Accounts are deleted **30 days** after registration. If setup fails with "User not found", register again and update `.env`.

## Running the tests

| Command | What it does |
|---|---|
| `python -m pytest <file or folder>` | Runs one file or folder, 3 parallel workers |
| `python -m pytest -k fr_auth_01` | Tests for one SRS ID |
| `python -m pytest -m p1 <folder>` | P1 tests of one folder |
| `python -m pytest -n 0 --headed tests/ui/auth` | Watch the browser, one test at a time |
| `python -m pytest --browser firefox tests/ui` | Another browser (install it first) |
| `python -m pytest --count=3 <file>` | Stability check: 3 runs in a row must pass. Not for tests that send register, login or reset requests themselves: run their file 3 times, one minute apart |
| Open `reports/report.html` | HTML report of the last run. Older reports are kept in `reports/history/`; delete them when you like |
| `python -m playwright show-trace test-results/<test>/trace.zip` | Debug a failed UI test |

**Commands and results of each example:** [TicketTrail](docs/tickettrail/README.md#run-the-tests),
[ShopSphere](docs/shopsphere/README.md#run-the-tests).

**Don't run plain `python -m pytest` or `python -m pytest tests/api` yet.** Together, the examples send more login requests than
the practice site allows in one minute, so tests fail with 429 "Too Many Attempts.".

**Reading results:**
- **xfailed** is an expected failure: a known difference between the app and the SRS, see its `srs-gap` annotation. If the app starts to match the SRS, the test fails so that someone removes the mark.
- **skipped** is blocked on an owner decision, see its `blocked` annotation.
- `TT_EMAIL is missing` means `.env` isn't filled in yet.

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

New to the project? Open these example files in this order:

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

1. Find the SRS ID in the SRS of the app ([TicketTrail](docs/srs/tickettrail.md), [ShopSphere](docs/srs/shopsphere.md)); the test name and docstring must start with it.
2. Write the steps as `# Arrange`, `# Act` and `# Assert`, in code that a junior QA can follow.
3. Use page objects and the API client of the app (`ApiClient` or `ShopApiClient`); add new paths to `src/api/endpoints.py` only.
4. Use web-first assertions only (`expect(locator).to_be_visible()`, `page.wait_for_function`). **Never** use `wait_for_timeout`.
5. Create data through the API and remove it after the test: bookings, orders, cart (fixture teardown, after `yield`).
6. Mark anything unconfirmed (selectors, endpoints, behaviour) with `[verify]`.
7. Run it 3 times (see the stability check above) before calling it done.

## Documentation

| File | Content |
|---|---|
| [docs/srs/](docs/srs/) | Requirements, one file per app: source of truth |
| [docs/tickettrail/](docs/tickettrail/README.md), [docs/shopsphere/](docs/shopsphere/README.md) | Everything about the two example apps |
| [docs/adr/](docs/adr/) | Architecture decision records |
| [docs/ai-review-log.md](docs/ai-review-log.md) | AI review findings and the owner's decisions |
| [docs/srs-review-status.md](docs/srs-review-status.md) | Which requirements are reviewed. Run `python scripts/srs_review.py` to see what is new or changed |
| [CLAUDE.md](CLAUDE.md) | Project rules for the AI |
| [prompts/](prompts/) | Prompts to copy |
| [prompt.md](prompt.md) | Log of the prompts that were really used |
