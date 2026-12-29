# Prompts used in this project

**This is a history, not a guide.** To test an app, copy the prompts in [prompts/](prompts/) instead.
The prompts are quoted as they were typed. Entries 1 to 22 were about the two example apps, which were removed on 29 Dec 2026. They are in
Git, in commit `1a1571e`.

---

## 23. Generic framework (28 Dec 2026)

```
need to make generic readme and all md files. i want to change repo to name its ai-qa-python. is it possible?
```
Result: one folder per app in `docs/`, a README about the framework only, a guide for each example app, and reusable prompts in `prompts/`.

## 24. Review of the whole framework (28 Dec 2026)

```
Act as Principle AI QA Engineer. Please go through this repo and share your findings which need to improve. if i accept this improvement then we will work intonew branch
```
```
okay thats fine. but the framework procedure and updated md files needs any update as Principle AI QA Engineer
```
Result: findings only. They are logged as round FRAMEWORK-R1 in [docs/ai-review-log.md](docs/ai-review-log.md).

## 25. Starting from a given SRS (28 Dec 2026)

The owner copied the rows about prompt 01, prompt 04 and the three skills from the findings and added:

```
p1: Usually new SRS given to the framwork
we are not think about pipeline.
do now
```
Result: prompt 01 for a given SRS, prompt 04 for SRS reviews, and three skills that read the files of this project.

## 26. Records and test reliability (28 Dec 2026)

```
this is another part we will do next . apart from this anyhting need to do for improvement
```
The owner then copied five of the suggested improvements and added `do this`.

Result: this log, round FRAMEWORK-R1, one stability rule, two better ShopSphere tests, and a history of the test reports.

## 27. Manual test cases before automation (28 and 29 Dec 2026)

```
but think like and Priciple QA Architect. we dont write manual test cases. right? we need to write manually. after finish the manual test case.
I review the test case. need to write impacted areas also. after that my review that test cases are fine that MCP execute these test cases and
share results with me. then you asked me that i am needed to do automation. need a parameter that if i decide that i need to convert P1 test
cases or need to convert all test acses.
```
```
nope locked means SRS after revire no change.
```
Result: ADR-0004 with the three gates. Parts 1 to 5 were built one by one, each after the owner's "yes".

## 28. Start fresh (29 Dec 2026)

```
yes, commit part 4 and start part 5. after that Now . make this repo fresh delete previous shopshere and tickettrai. I give you a new SRS files.
so start form fresh. so that the worklow work as expected or not you can define.
```
Result: part 5 (`/report-bug`), both example apps removed, and [docs/workflow-trial.md](docs/workflow-trial.md) to check the workflow with a new SRS.

## 29. The Jira number of an SRS (29 Dec 2026)

```
every SRS have one unique number is it any help for you? as well as readme file updated??
```
```
yes in SRS you find JIRA number so that its uniques for all SRS
```
Result: the Jira number is in the file name, in the SRS and in every requirement ID. `scripts/srs_review.py` checks it.

## 30. Other LLMs and SRS files (29 Dec 2026)

```
if not needed please delete and think that this framework can use different LLM. how to do
```
```
yes, start on feature/multi-llm branch as well as i need to convert SRS text MarkDown
https://github.com/microsoft/markitdown this is the rep where we can convert to markdown file
```
Result: `AGENTS.md`, `GEMINI.md` and ADR-0005 for other AI tools; `scripts/srs_to_markdown.py` and ADR-0006 for SRS files.

## 31. Settings in Markdown and file names (29 Dec 2026)

```
if no need for .py files please show me. its very usefull to do this agents and skills files. bechuse i can changes in md file if needed.
```
```
yes, start on feature/settings-in-markdown branch. so now please go through the workflow update based on the like SRS_JIRA-ID_001
after that which skills files need to review then where files are saved saving pattern. needed to denote clearly
```
Result: `docs/settings.md` (ADR-0007), `docs/workflow.md` and the new file names (ADR-0008). `bug_review.py` was removed; its rules are in `/report-bug`.

## 32. Improvements after the first trial (29 Dec 2026)

```
please take necessary input which area we need to improve. make improve to new branch and delete all these fiels and branch. no data need to stay like hard delete
```
Result: one Excel file for the review of all test cases, protected answers and decisions, special cases in `docs/workflow.md`, better prompts and skills. All data of the
trial SRS was deleted.

## 33. Change requests and regression (29 Dec 2026)

```
You act as a Principle QA Engineer. start the regression improvement on a new branch. what would be the best solution for this becasue day by day new new srs coming
updated md added system do code. for change request update CR.
```
Result: `scripts/regression.py`, `docs/workflow.md` section 6 and ADR-0009. The lock also checks the links in the column Related.
