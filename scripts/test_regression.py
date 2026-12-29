"""Checks for regression.py. Run: python -m pytest scripts/test_regression.py

The example: SRS QA-1 has three rules. The change request QA-2 replaces the first one and extends the second one.
"""

from pathlib import Path

import pytest

from scripts import case_review, case_run, regression, srs_review
from scripts.conftest import COLUMNS

CHANGE_REQUEST = """# Shop, change request (v1.0)

Jira: QA-2

| ID | Requirement | P | Acceptance criteria | Source | Related |
|---|---|---|---|---|---|
| FR-QA2-01 | Buy with a limit | P1 | At most 5 | Given: 1 | replaces FR-QA1-01; extends FR-QA1-02 |
"""


def make_case(case_id: str, srs_id: str, priority: str, impacted: str) -> dict[str, str]:
    case = dict.fromkeys(COLUMNS, "None")
    case.update({"ID": case_id, "SRS ID": srs_id, "Priority": priority, "Name": f"Check {srs_id}", "Steps": "1. Click Buy"})
    case.update({"Expected Result": "1. The page opens", "Status": "Not Run", "Actual Result": "", "Impacted Areas": impacted})
    case.update({"Review": "Draft", "Automation": "No"})
    return case


@pytest.fixture
def project(locked_project: Path) -> Path:
    """The locked SRS QA-1 with one approved case per rule, two automated tests, and the change request QA-2, not locked yet."""
    cases = [
        make_case("TC-QA1-01-01", "FR-QA1-01", "P1", "None"),
        make_case("TC-QA1-02-01", "FR-QA1-02", "P2", "None"),
        make_case("TC-QA1-03-01", "FR-QA1-03", "P1", "None"),
    ]
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    lines += ["| " + " | ".join(case.values()) + " |" for case in cases]
    header = "SRS: docs/srs/SRS_QA-1_001.md, version v1.0\n\n"
    case_file = locked_project / "docs" / "shop" / "test-cases" / "TC_QA-1_001_buy.md"
    case_file.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    assert case_review.main(["mark", "Approved"] + [case["ID"] for case in cases], locked_project) == 0

    tests = locked_project / "tests" / "ui" / "shop"
    tests.mkdir(parents=True)
    (tests / "test_buy.py").write_text('@pytest.mark.srs("FR-QA1-01")', encoding="utf-8")
    (tests / "test_list.py").write_text('@pytest.mark.srs("FR-QA1-02")', encoding="utf-8")
    write_change_request(locked_project, CHANGE_REQUEST)
    return locked_project


def write_change_request(root: Path, text: str) -> None:
    (root / "docs" / "srs" / "SRS_QA-2_001.md").write_text(text, encoding="utf-8")


def lock_change_request(root: Path) -> int:
    srs_review.main(["mark", "FR-QA2-01", "--round", "R2"], root)
    return srs_review.main(["lock", "docs/srs/SRS_QA-2_001.md"], root)


def get_group(output: str, title: str) -> str:
    """Return the lines under one title of the report."""
    lines = output.splitlines()
    start = next(number for number, line in enumerate(lines) if line.startswith(title))
    group = []
    for line in lines[start + 1 :]:
        if not line.startswith("  "):
            break
        group.append(line)
    return "\n".join(group)


def test_should_show_what_to_retire_and_what_to_run_again(project: Path, capsys):
    assert regression.main(["plan", "QA-2_001"], project) == 0
    output = capsys.readouterr().out
    assert "PREVIEW" in output
    assert "TC-QA1-01-01" in get_group(output, "TEST CASES to retire")
    assert "test_buy.py" in get_group(output, "AUTOMATED TESTS to delete")
    repeat = get_group(output, "TEST CASES to run again")
    assert "TC-QA1-02-01" in repeat
    assert "TC-QA1-03-01" not in repeat, "this rule has no link"
    assert "python -m pytest tests/ui/shop/test_list.py" in output


def test_should_keep_old_rule_valid_until_change_request_is_locked(project: Path):
    assert case_review.main([], project) == 0
    assert regression.main(["current"], project) == 0


def test_should_refuse_old_case_when_change_request_is_locked(project: Path, capsys):
    assert lock_change_request(project) == 0
    assert case_run.main(["result", "TC-QA1-01-01", "Pass", "--actual", "ok"], project) == 1
    assert "FR-QA1-01 was replaced by FR-QA2-01" in capsys.readouterr().err
    assert case_run.main(["result", "TC-QA1-02-01", "Pass", "--actual", "ok"], project) == 0, "extended, so still valid"


def test_should_not_miss_a_case_for_replaced_requirement_when_it_is_retired(project: Path, capsys):
    lock_change_request(project)
    assert case_review.main(["mark", "Retired", "TC-QA1-01-01"], project) == 0
    capsys.readouterr()
    assert case_review.main([], project) == 0
    assert "requirements without a test case: 0" in capsys.readouterr().out


def test_should_show_valid_requirements_and_fail_while_old_test_exists(project: Path, capsys):
    lock_change_request(project)
    case_review.main(["mark", "Retired", "TC-QA1-01-01"], project)
    capsys.readouterr()

    assert regression.main(["current"], project) == 1, "test_buy.py still tests the old rule"
    output = capsys.readouterr().out
    assert "FR-QA1-01 -> FR-QA2-01" in output
    assert "FR-QA2-01: Buy with a limit" in get_group(output, "VALID")
    assert "FR-QA1-01:" not in get_group(output, "VALID")

    (project / "tests" / "ui" / "shop" / "test_buy.py").unlink()
    assert regression.main(["current"], project) == 0


@pytest.mark.parametrize(
    ("link", "message"),
    [("replaces FR-QA1-99", "does not exist"), ("conflicts with FR-QA1-02", "business analyst"), ("extends FR-QA2-01", "itself")],
)
def test_should_refuse_lock_when_link_is_wrong(project: Path, capsys, link: str, message: str):
    write_change_request(project, CHANGE_REQUEST.replace("replaces FR-QA1-01; extends FR-QA1-02", link))
    assert lock_change_request(project) == 1
    assert message in capsys.readouterr().err


def test_should_report_error_when_srs_does_not_exist(project: Path, capsys):
    assert regression.main(["plan", "QA-9_001"], project) == 1
    assert "SRS_QA-9_001.md" in capsys.readouterr().err
