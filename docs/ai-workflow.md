# How the AI skills and agents work in this project

A short guide for learners: **which skill or agent is used at each step, what it reads, how it finds gaps, and where the
result is saved.** For what each document contains, see the [README](../README.md).

## 1. The big picture

Everything starts from [srs.md](srs.md). Each step reads the files before it and saves a new file.

```mermaid
flowchart TD
    srs["docs/srs.md<br/>source of truth"]
    arch["System design<br/>docs/architecture.md, docs/design/"]
    adr["Test architecture<br/>docs/adr/"]
    gap1{"Design review<br/>any gaps?"}
    strategy["QA strategy<br/>docs/qa-strategy.md"]
    gap2{"Strategy review<br/>any gaps?"}
    plan["Test plan (next step)<br/>docs/test-plan.md"]
    tests["Tests<br/>src/ and tests/"]
    owner["You decide:<br/>accept or reject"]
    log[("docs/ai-review-log.md")]

    srs -->|"prompts/02-system-design.md"| arch
    arch -->|"/architecture-designer"| adr
    adr -->|"gap prompt, section 4"| gap1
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

**The main rule:** the AI finds gaps, a person decides. A review never edits the document it reviews.

## 2. Skill or agent: what is the difference?

| | Skill | Agent |
|---|---|---|
| What it is | Instructions for one kind of task | A separate helper with its own role |
| Where the file is | `.claude/skills/<name>/SKILL.md` | `.claude/agents/<name>.md` |
| Where it works | In your current chat, so it knows what you discussed | In its own separate chat; only its answer comes back |
| How to start it | Type `/<name>`, or ask for a task that matches its `description` | Ask for it by name: "Use the qa-strategy-reviewer agent to..." |
| Best for | Creating or checking a document step by step | A fresh, independent opinion |

`CLAUDE.md` is different from both: its rules are read at the start of every chat, and they win over any skill.

## 3. Which one to use, and when

| Step | Use | It reads | Result is saved in | Used so far? |
|---|---|---|---|---|
| 1. System design | Prompt in [02-system-design.md](../prompts/02-system-design.md) | SRS, OpenAPI spec | `docs/architecture.md` | Yes |
| 2. Test architecture | `/architecture-designer` | SRS, architecture | `docs/adr/` | Yes |
| 3. Design gaps | Gap prompt (section 4) | SRS, architecture, design, ADR | `docs/design/compliance-review.md` | Yes |
| 4. Risk ranking | `/risk-based-testing` | SRS, architecture | Risk table in `docs/qa-strategy.md` | Not in the prompt log |
| 5. QA strategy | `/test-strategy` | SRS, architecture, ADR | `docs/qa-strategy.md` | Not in the prompt log; v1 used a plain prompt |
| 6. Strategy gaps | `/review-qa-strategy` | Strategy, SRS, architecture | `docs/ai-review-log.md` | Yes |
| 6b. Second opinion | `qa-strategy-reviewer` agent | Any file in `docs/`, SRS, architecture | `docs/ai-review-log.md` | Not in the prompt log |
| 7. Test plan | `/test-planning` | Strategy, SRS | `docs/test-plan.md` (suggested name) | Not yet |
| 8. Write tests | `/playwright-python` | SRS, page objects, API client | `src/`, `tests/` | Not in the prompt log |

Extra help when writing tests: `/python-testing-patterns` (pytest fixtures and markers), `/webapp-testing` (explore a page
in the browser) and the `python-pro` agent (general Python questions).

The prompts that were really used are in [prompt.md](../prompt.md).

## 4. Finding gaps: the prompt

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

## 5. After the review: decide, log, save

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

## 6. One real example

1. `/review-qa-strategy` read the strategy, the SRS and the architecture, and returned 10 findings.
2. Finding 1 (Critical): testing could finish without checking that users can't see each other's bookings (`FR-TKT-05`).
3. The owner chose to apply findings 1, 4, 5 and 6.
4. All 10 findings were logged as round **STRATEGY-R2** in [ai-review-log.md](ai-review-log.md).
5. [qa-strategy.md](qa-strategy.md) was updated with only those four changes.

## 7. Try it yourself

1. Open the project in your AI coding tool and read `docs/srs.md`.
2. Type `/review-qa-strategy` and read the table.
3. Choose one finding and look up its SRS ID. Do you agree with it?
4. Compare your answer with round STRATEGY-R2 in the review log.
