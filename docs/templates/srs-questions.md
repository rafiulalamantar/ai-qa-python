# Template: questions for the business analyst

One file per SRS, with the same key: `docs/srs/questions/QUESTIONS_QA-1023_001.md` for `SRS_QA-1023_001.md`.
The AI writes the questions, the owner checks them, and the business analyst (BA) answers them in Excel.

## Copy this

```markdown
# Questions: <App or topic>

SRS: docs/srs/SRS_<jira>_<number>.md, version <version>

| No. | SRS ID | What Is Unclear | Question | Options | Why It Matters | Impacted Areas | Blocks Testing | Answer | Answered By | Answer Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
```

## The columns

| Column | What to write |
|---|---|
| **No.** | `Q-01`, `Q-02`, ... Never reuse a number |
| **SRS ID** | The requirement, or "New" if a rule is missing completely |
| **What Is Unclear** | The gap, in business language |
| **Question** | One question that has a clear answer |
| **Options** | Possible answers, if there are typical ones. Never mark one as right |
| **Why It Matters** | What we can't test or decide without the answer |
| **Impacted Areas** | Other areas and requirements that depend on the answer |
| **Blocks Testing** | `Yes` or `No`, and what is blocked |
| **Answer, Answered By, Answer Date** | **Filled in by the BA only** |
| **Status** | `Open` → `Answered` → `Closed`, or `Removed` |

`Closed` means: the answer was checked, and the SRS contains it. `Removed` means: the owner decided not to ask.
**The SRS can be locked only when every question is `Closed` or `Removed`.**

## Rules
- One question per row, without technical words. The BA should not need to know the API or the code.
- Never guess an answer. Never write into the BA's columns, except when you copy the BA's own answer.

## Example

This shows the format only. The shop is made up.

| No. | SRS ID | What Is Unclear | Question | Options | Why It Matters | Impacted Areas | Blocks Testing | Answer | Answered By | Answer Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q-01 | FR-QA1023-CART-02 | The SRS gives no confirmed maximum quantity | How many units of one product may a customer have in the cart? | A) No limit<br>B) A fixed limit: ___<br>C) The available stock | We can't test the limit or its error message | Cart, checkout, order total | Yes: only the quantity limit |  |  |  | Open |
