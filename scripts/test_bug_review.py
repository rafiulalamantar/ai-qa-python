"""Checks for bug_review.py. Run: python -m pytest scripts/test_bug_review.py"""

from pathlib import Path

import pytest

from scripts import bug_review, case_review, case_run

BUG = """# BUG-01: [Shop][Order page] No message after the order

## Details

| Field | Value |
|---|---|
| Type | QA-Bug |
| Priority | High |
| Bug Severity | High |
| Bug Category | Functional |
| Affects Version/s | None |
| Environment | Test site |
| Test Type | Feature |
| Labels | SQA |
| Test Case | TC-01-01 |
| SRS ID | FR-QA1-01 |
| Impacted Areas | None |
| Report Status | Draft |
| Jira | — |

## Description

**Steps to Reproduce:**
1. Click Buy

**Actual Result:**
Nothing is shown.

**Expected Result:**
The toast "Order is created" is shown.

**Evidence:** reports/mcp/TC-01-01-step1.png
"""

CASE = ["TC-01-01", "FR-QA1-01", "P1", "Shop", "Buy", "Logged in", "1. Click Buy", "None", '1. "Order is created"']
CASE += ["Not Run", "", "None", "Draft", "No"]


@pytest.fixture
def project(locked_project: Path) -> Path:
    """A small project with one failed test case and one bug report about it."""
    header = "| " + " | ".join(case_review.COLUMNS) + " |\n|" + "---|" * len(case_review.COLUMNS) + "\n"
    text = "# Cases\n\nSRS: docs/srs/shop.md, version v1.0\n\n" + header + "| " + " | ".join(CASE) + " |\n"
    (locked_project / "docs" / "shop" / "test-cases" / "checkout.md").write_text(text, encoding="utf-8")
    assert case_review.main(["mark", "Approved", "TC-01-01"], locked_project) == 0
    assert case_run.main(["result", "TC-01-01", "Fail", "--actual", "1. Nothing"], locked_project) == 0
    (locked_project / "docs" / "shop" / "bugs").mkdir()
    write_bug(locked_project, BUG)
    return locked_project


def bug_file(root: Path) -> Path:
    return root / "docs" / "shop" / "bugs" / "BUG-01.md"


def write_bug(root: Path, text: str) -> None:
    bug_file(root).write_text(text, encoding="utf-8")


def test_should_accept_good_report(project: Path, capsys):
    assert bug_review.main([], project) == 0
    assert "BUG-01 (Draft, Jira: —)" in capsys.readouterr().out


@pytest.mark.parametrize(
    "old, new, message",
    [
        ("[Shop][Order page] ", "", "the title should look like"),
        ("# BUG-01", "# BUG-02", "the file name says BUG-01"),
        ("| Bug Severity | High |", "| Bug Severity | Bad |", '"Bug Severity" should be one of'),
        ("| Labels | SQA |\n", "", "the fields should be"),
        ("| SRS ID | FR-QA1-01 |", "| SRS ID | FR-QA1-02 |", "FR-QA1-02 is not an SRS ID of TC-01-01"),
        ("| Test Case | TC-01-01 |", "| Test Case | TC-09-01 |", "there is no test case TC-09-01"),
        ("Nothing is shown.", "", '"Actual Result" is missing or empty'),
        ("Nothing is shown.", "<what happened>", "<what happened> was not filled in"),
        ("| Jira | — |", "| Jira | QA-1 |", "it has a Jira ticket, but it is not approved"),
    ],
)
def test_should_report_error_when_report_is_wrong(project: Path, capsys, old: str, new: str, message: str):
    write_bug(project, BUG.replace(old, new))
    assert bug_review.main([], project) == 1
    assert message in capsys.readouterr().out


def test_should_report_error_when_test_case_did_not_fail(project: Path, capsys):
    case_run.main(["result", "TC-01-01", "Pass", "--actual", "1. Shown"], project)
    assert bug_review.main([], project) == 1
    assert "TC-01-01 did not fail" in capsys.readouterr().out


def test_should_not_approve_when_report_has_error(project: Path):
    text = BUG.replace("Nothing is shown.", "")
    write_bug(project, text)
    assert bug_review.main(["mark", "Approved", "BUG-01"], project) == 1
    assert bug_file(project).read_text(encoding="utf-8") == text


def test_should_save_ticket_only_once_and_only_after_approval(project: Path, capsys):
    assert bug_review.main(["jira", "BUG-01", "QA-7"], project) == 1
    assert "it is Draft, but it should be Approved" in capsys.readouterr().err

    assert bug_review.main(["mark", "Approved", "BUG-01"], project) == 0
    assert bug_review.main(["jira", "BUG-01", "QA-7"], project) == 0
    assert bug_review.main(["jira", "BUG-01", "QA-8"], project) == 1
    assert "| Jira | QA-7 |" in bug_file(project).read_text(encoding="utf-8")


def test_should_stay_valid_when_bug_is_fixed_and_case_passes(project: Path):
    bug_review.main(["mark", "Approved", "BUG-01"], project)
    case_run.main(["result", "TC-01-01", "Pass", "--actual", "1. Shown"], project)
    assert bug_review.main(["mark", "Fixed", "BUG-01"], project) == 0
    assert bug_review.main(["mark", "Closed", "BUG-01"], project) == 0
    assert bug_review.main([], project) == 0


def test_should_fail_when_two_apps_use_the_same_bug_number(project: Path, capsys):
    (project / "docs" / "bank" / "bugs").mkdir(parents=True)
    (project / "docs" / "bank" / "bugs" / "BUG-01.md").write_text(BUG, encoding="utf-8")
    assert bug_review.main([], project) == 1
    assert "BUG-01 is used twice" in capsys.readouterr().err


def test_should_find_no_reports_when_there_are_none(tmp_path: Path):
    assert bug_review.main([], tmp_path) == 0
