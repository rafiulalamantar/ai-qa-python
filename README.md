# AI-Driven QA Framework

A framework for testing web apps with the help of AI, from the first requirement to automated UI and API tests.
**The AI writes and checks. A person decides.** Every test case, bug and automated test is linked to a numbered requirement.

- **Tools:** Python, pytest and Playwright with page objects ([ADR-0001](docs/adr/0001-playwright-python-pom.md)), Playwright MCP for test runs in
  the browser, and Claude Code for the AI skills and agents. [Another AI tool or LLM](#using-another-ai-tool-or-llm) works too.
- **For any app:** every app uses the same steps and the same folders.
- **There is no app in the repository now.** It is ready for a new SRS.
- **Tried once with a real SRS, up to the manual test cases** ([results](docs/workflow-trial.md)). Its data was deleted. The answers of a business analyst,
  the approval of test cases, the run in the browser, bug reports and automation are not tried yet.

### Where to start

| I want to... | Go to |
|---|---|
| Understand the idea | [The workflow in one picture](#the-workflow-in-one-picture) |
| Install it | [Getting started](#getting-started) |
| Test an app | [Test an app, step by step](#test-an-app-step-by-step) |
| Know which skill reviews what, and where files are saved | [docs/workflow.md](docs/workflow.md) |
| Handle a confidential or unfinished SRS, or delete one completely | [Special cases](docs/workflow.md#5-special-cases) |
| Adapt it to my company, without Python | [Adapt it to your company](#adapt-it-to-your-company) |
| Know why there are scripts | [Why the scripts folder is needed](#why-the-scripts-folder-is-needed) |
| Learn skills and agents | [Commands: skills and agents, step by step](#commands-skills-and-agents-step-by-step) |
| Use Codex, Gemini or Copilot | [Using another AI tool or LLM](#using-another-ai-tool-or-llm) |

---

## The workflow in one picture

```mermaid
flowchart TD
    srs["1. SRS file<br/><i>new app, new business or change request</i>"]
    review["2. AI review and impact on older requirements<br/>/review-srs, regression.py plan"]
    ba["3. Questions for the business analyst<br/><i>Excel file</i>"]
    gate1{"Gate 1<br/>You: lock the SRS"}
    design["4. System design, test architecture,<br/>QA strategy, test plan"]
    cases["5. Manual test cases with impacted areas<br/>/write-test-cases"]
    gate2{"Gate 2<br/>You: approve each case,<br/>retire old ones"}
    run["6. The AI runs the new cases and<br/>the linked old ones in the browser<br/>/run-test-cases"]
    bugs["7. Bug reports for confirmed failures<br/>/report-bug"]
    gate3{"Gate 3<br/>You: automate p1, all, chosen or none,<br/>change or delete old tests"}
    auto["8. Automated UI and API tests<br/>/playwright-python"]
    regression["9. Regression<br/>P1 before a merge, everything before a release"]

    srs --> review --> ba --> gate1
    ba -.->|answers| review
    gate1 --> design --> cases --> gate2
    gate2 -.->|change| cases
    gate2 --> run --> bugs --> gate3 --> auto --> regression
    regression -.->|next new business or change request| srs
    classDef gate fill:#fff3cd,stroke:#b8860b,color:#000
    class gate1,gate2,gate3 gate
```

**How to read this diagram:** follow the numbers. At a yellow diamond the AI stops and waits for you. A dotted arrow goes back to an earlier step.
The old cases and tests in the boxes only matter from the second SRS on.

- **The Jira number of the SRS** is in the file name and in every ID: `QA-1023` gives `SRS_QA-1023_001.md` and `FR-QA1023-PAY-01`. So you always see
  which SRS a test case or bug comes from.
- **A locked SRS never changes.** A change comes as a new file: `SRS_QA-1023_002.md`, or `SRS_QA-1100_001.md` if it has its own Jira number.
  It names the old requirements that it `replaces`, `removes` or `extends`. See [New business or a change request](#when-new-business-or-a-change-request-cr-comes).
- When the app and the SRS disagree, we don't silently pick one. We log a **possible defect or SRS gap**, and the owner decides.

### The steps

The complete table, with the reviewer of every step and all file names, is in **[docs/workflow.md](docs/workflow.md)**. The most important rule: files
of one SRS have the same key, such as `SRS_QA-1023_001.md` and `TC_QA-1023_001_transfer.md`.

| Step | Use | Result is saved in |
|---|---|---|
| 1. SRS | `srs_to_markdown.py` for a Word, PDF or Excel file, then [prompt 01](prompts/01-write-srs.md) | `docs/srs/SRS_<jira>_<number>.md` |
| 2. Review and impact | `/review-srs` | `docs/ai-review-log.md`, `docs/srs-review-status.md` |
| 3. Questions | `/review-srs`, then [prompt 04 C](prompts/04-apply-decisions.md) | `docs/srs/questions/QUESTIONS_<jira>_<number>.md` and `.xlsx` |
| **Gate 1** | You say "lock" | `docs/srs-review-status.md` |
| 4. Design and plan | [Prompt 02](prompts/02-system-design.md), `/architecture-designer`, `/risk-based-testing`, `/test-strategy`, `/review-qa-strategy`, `/test-planning` | `docs/<app>/`, `docs/adr/` |
| 5. Manual test cases | `/write-test-cases`, checked by the `test-case-reviewer` agent | `docs/<app>/test-cases/TC_<jira>_<number>_<area>.md` |
| **Gate 2** | You approve, change or reject, here or in the Excel file with all cases | `docs/test-case-review-status.md` |
| 6. Run | `/run-test-cases` | The test case, `docs/test-run-log.md`, screenshots in `reports/mcp/` |
| 7. Bugs | `/report-bug` | `docs/<app>/bugs/`, `docs/<app>/defects.md`, Jira if you want |
| **Gate 3** | You choose `p1`, `all`, test case IDs or none | — |
| 8. Automation | `/playwright-python` | `src/`, `tests/`, and the name of the test in the test case |
| 9. Regression | `regression.py plan` for one change, `pytest -m p1` before a merge, `pytest` before a release | `reports/report.html` |

### Project folders

```text
CLAUDE.md                 project rules; the AI reads them at the start of every chat
AGENTS.md, GEMINI.md      lead other AI tools to the same rules
.claude/skills/           skills: one folder per skill, with a SKILL.md file
.claude/agents/           agents: one .md file per agent
.mcp.json                 settings of Playwright MCP, the browser that the AI uses
prompts/                  prompts to copy for the steps that have no skill
docs/templates/           formats: SRS, app documents, questions, test cases, bug reports
docs/srs/                 requirements, one file per SRS; questions/ has the question sheets
docs/<app>/               documents of the app, test-plans/, test-cases/ and bugs/
docs/workflow.md          steps, reviewers and file names
docs/settings.md          values of your company: columns, priorities, results
docs/adr/                 technical decisions, one file per decision
docs/ai-review-log.md     review findings and your decisions
docs/*-review-status.md   what you approved and locked; written by the scripts
docs/workflow-trial.md    does every step work as designed?
scripts/                  converts the SRS, checks locks, approvals and results, and shows the impact of a change
src/api/                  one API client per app, and endpoints.py with all paths
src/pages/<app>/          page objects
src/data/, src/utils/     test data, small helpers, .env loader
tests/api/, tests/ui/     the automated tests, one folder per app
conftest.py               shared fixtures
```

### Why the scripts folder is needed

An AI can forget a rule, misread it, or say "done" when it is not. A script gives the same answer every time, with every LLM.
**The AI does the thinking; the scripts guard your decisions.** The AI runs them as part of each step, so you don't have to.

| Script | What goes wrong without it |
|---|---|
| `srs_to_markdown.py` | You copy the text out of Word or PDF by hand |
| `srs_review.py` | Nobody notices that a locked SRS was changed, or which requirements are new |
| `case_review.py` | A test case can be changed after you approved it |
| `case_run.py` | The AI can run cases that you did not approve, or lose old results |
| `regression.py` | After a change request, old test cases and tests stay in use although their rule is not valid any more |
| `settings.py` | The other scripts can't read `docs/settings.md` |
| `excel_tables.py` | No Excel files for the business analyst and for your review, and answers copied by hand or overwritten |

- Files that start with `test_` in this folder check **our scripts**. Tests of your app are in `tests/`.
- **Bug reports have no script:** `/report-bug` has a checklist. Read every draft before you approve it.
- **Gate 3 has no script:** the AI follows the rule in [CLAUDE.md](CLAUDE.md). Check that it automates only the cases that you chose.
- **Their limit:** a script can't stop an AI that edits a file by hand. Look at `git diff` before you commit.

---

## Getting started

**You need:** [Python 3.12](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads), and for test runs by the AI also
[Node.js](https://nodejs.org/) 20 or later and Google Chrome.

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
python -m pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
```

If PowerShell says that running scripts is disabled, run
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again. It only affects that window.

macOS / Linux:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium   # Linux: add --with-deps if system libraries are missing
cp .env.example .env
```

**3. Check it:** `python -m pytest scripts` should end with "passed". These are the checks of our own scripts; they need no internet.

**4. Allow the browser:** start `claude` in the project folder and approve the `playwright` server when it asks.

**After every update** (`git pull`), run `python -m pip install -r requirements.txt` again, because a new package may be needed.

---

## Test an app, step by step

Replace `<app>` with a short name, such as `bank`, `<jira>` with the Jira number of the SRS, such as `QA-1023`, and `<number>` with `001`.
**Read the result after every step, and only then continue.** For an SRS of your company, first check who can see this repository.

1. **Branch:** `git switch -c feature/<app>-qa`
2. **SRS:** convert the file with `python scripts/srs_to_markdown.py "<file>"` and read its warnings. Then use prompt A in
   [prompts/01-write-srs.md](prompts/01-write-srs.md). A Word file works better than a PDF.
3. **Review:** `/review-srs docs/srs/SRS_<jira>_<number>.md`. Decide on every finding, and ask for the question sheet.
4. **Business analyst:** send `docs/srs/questions/QUESTIONS_<jira>_<number>.xlsx`. When it is back, save it in the same place and use prompt C in [prompts/04-apply-decisions.md](prompts/04-apply-decisions.md).
5. **Gate 1:** `Mark <IDs> as reviewed in round <SRS-R number>, then lock docs/srs/SRS_<jira>_<number>.md`
6. **Design and plan:** one document at a time, in the order of the table above. Decide here which accounts the tests may use.
7. **Test cases:** `/write-test-cases <app> <area>`. Start with the area that has the highest risk. All cases for your review are in
   `docs/<app>/test-cases/TC_<jira>_<number>_ALL.xlsx`: use the two green columns.
8. **Gate 2:** `Approve <IDs>. Reject <IDs>: <reason>. Change <ID>: <what>`, or `My decisions are in the Excel file`
9. **Run:** `/run-test-cases <app> <area>`
10. **Bugs:** `/report-bug <IDs of the failures that you confirm>`
11. **Gate 3:** answer `p1`, `all`, chosen IDs or none.
12. **Automate:** `/playwright-python automate <the IDs that you chose>`

### When new business or a change request (CR) comes

Test cases never come first: every case needs a requirement ID from a locked SRS.

| Situation | New SRS file? | Test cases |
|---|---|---|
| A new feature | Yes | New file and new cases. The old cases stay, and the linked ones run again |
| An addition to an old feature | Yes, with `extends` | New cases only for the new part. The old cases stay |
| An old rule changes | Yes, with `replaces` | New cases, and you retire the old ones |
| A function is removed | Yes, with `removes` | A case that it is gone, and you retire the old ones |
| The rule exists, but a case was forgotten | No | Add it to the existing file with the next free ID. You approve it |

If the business sends only a Jira ticket or an email, use its text with prompt 01. Missing details become questions for the business analyst.


A CR is a new SRS file with the same steps and gates. The old SRS is never edited; the new one says what it `replaces`, `removes` or `extends`.

1. Steps 2 to 4 above. You confirm the links to the old requirements.
2. `python scripts/regression.py plan <jira>_<number>` shows the old test cases to retire, the old tests to change, and what to run again.
3. Lock it, then write, approve and run the new cases. You decide which old cases are retired and which old tests are deleted.
4. Before a merge: `python -m pytest -m p1`. Before a release: `python -m pytest`, and the manual cases that are not automated.

The complete rules are in [docs/workflow.md, section 6](docs/workflow.md#6-new-business-change-requests-and-regression).

**Special cases:** only a part of the SRS is clear, the app is not developed yet, the SRS is confidential, or everything should be deleted again: see
[docs/workflow.md, section 5](docs/workflow.md#5-special-cases).

**Limits you should know**
- `BASE_URL` in `.env` is one address for all apps. For an app on another site, add a setting in `src/utils/env.py` and a fixture.
- Only test an app that you are allowed to test.

---

## Adapt it to your company

You only change Markdown files, not Python. One exception: new names for the priorities also go into `pytest.ini` (explained in the settings file).

| I want to change... | File |
|---|---|
| Test case columns, priorities, results, forbidden words | [docs/settings.md](docs/settings.md) |
| How a document looks, or the fields of a bug report | [docs/templates/](docs/templates/) |
| How the AI does a step | The `SKILL.md` file of this step in [.claude/skills/](.claude/skills/) |
| How strict a reviewer is | The agent in [.claude/agents/](.claude/agents/) |
| General rules | [CLAUDE.md](CLAUDE.md) |

Then run `python -m pytest scripts`. It says in plain words if your changes don't fit together. The scripts only guard your decisions
([ADR-0007](docs/adr/0007-company-values-in-markdown.md)).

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

The agents of this project:

| Agent | What it does |
|---|---|
| `test-case-reviewer` | Reviews manual test cases before you see them |
| `qa-strategy-reviewer` | Reviews the strategy, the test plan and the architecture |
| `python-pro` | Helps with general Python questions |

The skills are in the table [The steps](#the-steps). Two more help with test code: `/python-testing-patterns` and `/webapp-testing`.

### In detail: a review

```mermaid
flowchart TD
    ask["1. /review-srs docs/srs/SRS_QA-1023_001.md"]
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

"Reviewed" does not mean "tested". The test results are in the test cases of each app.

### Finding gaps

A **gap** is a requirement in the SRS that the document does not cover, covers only partly, or contradicts.

Use the prompt in [prompts/03-find-gaps.md](prompts/03-find-gaps.md) for any document. For the QA strategy, just type
`/review-qa-strategy <app>`: the checks are already written in the skill.

| Status | Meaning | Example |
|---|---|---|
| Compliant | Fully covered | No action needed |
| Partial | Some of it is missing or not confirmed | The "no request sent" check was not designed |
| Missing | Nothing covers it | No accessibility scan is planned |
| Conflict | It disagrees with the SRS | The API allows 6-character passwords, the SRS needs 8 or more |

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
/review-srs docs/srs/SRS_QA-1023_001.md
/review-qa-strategy bank
/write-test-cases bank transfer
/run-test-cases bank transfer
/report-bug TC-QA1023-05-01
/playwright-python automate TC-QA1023-05-01
```

### 4. Use an agent

Ask for it by name:

```text
Use the qa-strategy-reviewer agent to review docs/bank/test-plans/PLAN_QA-1023_001.md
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
/review-test-plan docs/bank/test-plans/PLAN_QA-1023_001.md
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
Use the test-code-reviewer agent to review tests/api/bank/test_bank_transfer.py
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

### 8. Commands for the SRS review

Terminal:
```bash
python scripts/srs_review.py
python scripts/srs_review.py mark FR-QA1023-PAY-01 API-QA1023-02 --round SRS-R1
python scripts/srs_review.py mark FR-QA1023-PAY-02 --round SRS-R1 --open
python scripts/srs_review.py lock docs/srs/SRS_QA-1023_001.md
```

1. Shows what is new, changed or already reviewed. It changes nothing.
2. Saves that the owner approved these requirements in round SRS-R1.
3. The same, but a question about the requirement is still open.
4. Locks the SRS. Refused while something is open or not approved, a link in Related is wrong, or the file name, Jira number and IDs don't fit together.

Run `mark` only after a person has approved the review, and `lock` only after the owner said "lock".

---

## Using another AI tool or LLM

The rules, skills, documents and scripts are normal files, so you can use another AI tool. There is **one set of rules and skills** for all tools
([ADR-0005](docs/adr/0005-same-files-for-every-ai-tool.md)). Don't copy them; [AGENTS.md](AGENTS.md) and [GEMINI.md](GEMINI.md) lead each tool to them.
**We have used the skills only with Claude Code so far.**

| Tool | Finds the rules through | How to start a skill |
|---|---|---|
| Claude Code | `CLAUDE.md` | `/review-srs docs/srs/SRS_QA-1023_001.md` |
| [Cursor](https://cursor.com/docs/skills) | `AGENTS.md`, `CLAUDE.md` | The same; it reads `.claude/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | `AGENTS.md`, `CLAUDE.md` | `Follow the skill review-srs for docs/srs/SRS_QA-1023_001.md` |
| [Codex](https://developers.openai.com/codex/guides/agents-md) | `AGENTS.md` | `Follow the skill review-srs for ...` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md) | `GEMINI.md` | `Follow the skill review-srs for ...` |
| A chat page that can't read files | Paste `CLAUDE.md`, the `SKILL.md` file and the documents | Save the answer in the right file yourself |

Checked in the guides of the tools on 29 Dec 2026. The sentence "Follow the skill ..." should work in every tool that can read files.

**First question in a new tool:** `Which rules do you follow in this project, and at which three gates do you stop?` If the answer is wrong, the tool did not
read the rules. Then write: `Read AGENTS.md and follow it.`

**An independent review:** open a new chat and write `Act as described in .claude/agents/test-case-reviewer.md and review <file>. Do not edit any file.`

### Connect the browser for `/run-test-cases`

The settings of Playwright MCP are in [.mcp.json](.mcp.json). Other tools need them in their own place:

| Tool | What to do |
|---|---|
| Claude Code | Nothing. Approve the `playwright` server at the start |
| Cursor | Copy `.mcp.json` to `.cursor/mcp.json` |
| Gemini CLI | Copy the part `mcpServers` into `.gemini/settings.json` |
| VS Code with Copilot | Copy it to `.vscode/mcp.json` and rename `mcpServers` to `servers` |
| Codex | `codex mcp add playwright -- npx ` and then the `args` of `.mcp.json`, separated by spaces |

### What to look out for

- **Agents:** the files in `.claude/agents/` are made for Claude Code. In other tools, use the new-chat prompt above.
- **`allowed-tools` and `tools`** may be ignored, so an "only read" agent could still change files. Check `git diff` after a review.
- **The gates:** the scripts refuse a wrong lock, approval or result. They can't stop an AI that edits a file by hand, so check `git diff`.
- **Results differ** between models. Try one skill on the same file in both tools and compare. Check every finding yourself; the rule stays the same: the AI finds, a person decides.
- **A company SRS** is sent to the provider of the LLM. Ask if your company allows it.
- **Never paste** `.env`, passwords or tokens into any AI chat.

---

## Commands for the terminal

| Command | What it does |
|---|---|
| `python scripts/srs_to_markdown.py <file>` | Word, PDF, Excel or HTML as Markdown text, in `reports/srs/`. Nothing is sent anywhere |
| `python scripts/srs_review.py` | Which requirements are new, changed, impacted or reviewed, and which SRS files are locked |
| `python scripts/case_review.py` | Checks the test cases and shows P1 requirements without one |
| `python scripts/case_run.py list <app> <area>` | Which test cases may be run, and why others may not |
| `python scripts/regression.py plan <jira>_<number>` | What a CR or new SRS means for older test cases and tests, and what to run again. Changes nothing |
| `python scripts/regression.py current` | Which requirements are valid today, and which old cases and tests are left |
| `python scripts/excel_tables.py export <file.md>` | Writes a question sheet or a test case table to Excel |
| `python scripts/excel_tables.py export-cases <app> <jira>_<number>` | All test cases of one SRS in one Excel file, with columns for your decision |
| `python scripts/excel_tables.py read-decisions <app> <jira>_<number>` | Shows the decisions that you wrote into that file |
| `python -m pytest scripts` | Checks the scripts themselves |
| `python -m pytest tests/api/<app>` | Runs the automated tests of an app, 3 at a time |
| `python -m pytest -n 0 --headed tests/ui/<app>` | Watch the browser, one test at a time |
| `python -m pytest --count=3 <file>` | Stability check: 3 runs in a row must pass. Not for tests that send register, login or reset requests themselves: run their file 3 times, one minute apart |
| `python -m playwright show-trace test-results/<test>/trace.zip` | Debug a failed UI test |

`reports/report.html` is the report of the last run. Older reports are in `reports/history/`; delete them when you like.

- **xfailed** is an expected failure: a known difference between the app and the SRS.
- `<name> is missing` means that a setting is not filled in in `.env`.
- Never commit, print or paste passwords or tokens. `.env` and `playwright/.auth/` are git-ignored.

**GitHub Actions:** `.github/workflows/playwright.yml` is not set up for this framework yet **[verify]**. It fails while there are no tests.

## Words you'll meet

| Term | Meaning here |
|---|---|
| **SRS** | Software Requirements Specification: the numbered list of what the app must do. The **source of truth** |
| **Jira number** | The number of the Jira ticket of an SRS, such as `QA-1023` |
| **Key** | Jira number and running number, such as `QA-1023_001`. It is in the name of every file of one SRS |
| **Change request (CR)** | A change of something that was agreed before. Here: a new SRS file that names the old requirements |
| **Regression** | Running older tests again to see that a change broke nothing |
| **Requirement ID** | `FR-*` = functional, `API-*` = REST API, `NFR-*` = non-functional (speed, security, accessibility) |
| **P1 / P2 / P3** | Priority: P1 must work for release, P2 is important, P3 is nice to have |
| **Gate** | A point where the AI stops and waits for your decision |
| **Locked SRS** | It never changes again. All later steps use this version |
| **Impacted area** | Another part of the app that an action or a new requirement can change |
| **MCP** | The connection that lets the AI use a tool, here a real browser |
| **ADR** | Architecture Decision Record: one decision, the alternatives and the trade-offs |
| **Page object** | A class with the locators and actions of one screen |
| **Fixture** | Something that pytest prepares for a test, such as a browser page |
| **[verify]** | "Not confirmed yet": someone must check it |
| **SRS gap** | The SRS does not say what should happen, or the app and the SRS disagree |
