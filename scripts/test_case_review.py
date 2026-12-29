"""Checks for case_review.py. Run: python -m pytest scripts/test_case_review.py"""

import re
from pathlib import Path

import pytest

from scripts import case_review
from scripts.excel_tables import read_table, write_rows
from scripts.srs_review import ID_PATTERN

HEADER = "# Test cases: Shop, checkout\n\nSRS: docs/srs/shop.md, version v1.0\n\n"

GOOD_CASE = {
    "ID": "TC-01-01",
    "SRS ID": "FR-QA1-01",
    "Priority": "P1",
    "Feature": "Checkout",
    "Name": "Place an order",
    "Precondition": "Logged in",
    "Steps": "1. Open the cart<br>2. Click Buy",
    "Test Data": "None",
    "Expected Result": '2. The toast "Works correctly" is shown',
    "Status": "Not Run",
    "Actual Result": "",
    "Impacted Areas": "List (FR-QA1-02)",
    "Review": "Draft",
    "Automation": "No",
}


@pytest.fixture
def project(locked_project: Path) -> Path:
    """A small project with a locked SRS and one good test case."""
    write_cases(locked_project, [GOOD_CASE])
    return locked_project


def case_file(root: Path) -> Path:
    return root / "docs" / "shop" / "test-cases" / "checkout.md"


def write_cases(root: Path, cases: list[dict], header: str = HEADER) -> None:
    lines = ["| " + " | ".join(case_review.COLUMNS) + " |", "|" + "---|" * len(case_review.COLUMNS)]
    for case in cases:
        lines.append("| " + " | ".join(case[column] for column in case_review.COLUMNS) + " |")
    case_file(root).write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def change_case(root: Path, **values: str) -> None:
    """Change cells of the first test case, as a person does in an editor. "_" in a name means a space."""
    table = read_table(case_file(root))
    for column, value in values.items():
        table.rows[0][column.replace("_", " ")] = value
    write_rows(case_file(root), table)


def approve(root: Path) -> int:
    return case_review.main(["mark", "Approved", "TC-01-01"], root)


def test_should_pass_and_name_uncovered_p1_when_case_is_good(project: Path, capsys):
    assert case_review.main([], project) == 0
    output = capsys.readouterr().out
    assert "1 test cases (1 Draft)" in output
    assert "FR-QA1-03" in output
    assert "FR-QA1-02" not in output, "P2 is not listed"


@pytest.mark.parametrize(
    "column, value, message",
    [
        ("ID", "TC-1", "should look like"),
        ("SRS ID", "FR-QA1-99", "FR-QA1-99 is not in the SRS"),
        ("SRS ID", "none", "no SRS ID"),
        ("Priority", "P2", "the SRS says P1"),
        ("Precondition", "", '"Precondition" is empty'),
        ("Steps", "Open the cart", "step 1 should start"),
        ("Expected Result", "The order is there", "should start with the number"),
        ("Expected Result", "5. The order is there", "names step 5"),
        ("Expected Result", "2. The appropriate status is shown", "not exact"),
        ("Impacted Areas", "Cart (FR-QA1-77)", "impacted area FR-QA1-77"),
        ("Status", "Passed", "the status should be"),
        ("Status", "Pass", "not approved"),
        ("Review", "Approved", "not recorded"),
        ("Automation", "Maybe", "the automation should be"),
    ],
)
def test_should_report_error_when_case_is_wrong(project: Path, capsys, column: str, value: str, message: str):
    write_cases(project, [{**GOOD_CASE, column: value}])
    assert case_review.main([], project) == 1
    assert message in capsys.readouterr().out


def test_should_report_error_when_id_is_used_twice(project: Path, capsys):
    write_cases(project, [GOOD_CASE, GOOD_CASE])
    assert case_review.main([], project) == 1
    assert "used twice" in capsys.readouterr().out


def test_should_refuse_approval_when_srs_is_not_locked(project: Path, capsys):
    status_file = project / "docs" / "srs-review-status.md"
    status_file.write_text(status_file.read_text(encoding="utf-8").split("## Locked")[0], encoding="utf-8")
    assert approve(project) == 1
    assert "docs/srs/shop.md is not locked" in capsys.readouterr().err
    assert read_table(case_file(project)).rows[0]["Review"] == "Draft"


def test_should_refuse_approval_when_file_names_another_version(project: Path, capsys):
    write_cases(project, [GOOD_CASE], HEADER.replace("v1.0", "v2.0"))
    assert approve(project) == 1
    assert "locked as v1.0, not v2.0" in capsys.readouterr().err


def test_should_change_nothing_when_one_id_is_unknown(project: Path):
    before = case_file(project).read_text(encoding="utf-8")
    assert case_review.main(["mark", "Approved", "TC-01-01", "TC-99-01"], project) == 1
    assert case_file(project).read_text(encoding="utf-8") == before


def test_should_stay_approved_when_only_the_result_is_added(project: Path):
    assert approve(project) == 0
    change_case(project, Status="Fail", Actual_Result="No toast", Automation="Yes: test_fr_a_01")
    assert case_review.main([], project) == 0


def test_should_report_error_when_failed_case_has_no_actual_result(project: Path, capsys):
    approve(project)
    change_case(project, Status="Fail")
    assert case_review.main([], project) == 1
    assert "needs an actual result" in capsys.readouterr().out


def test_should_need_new_review_when_approved_case_changes(project: Path, capsys):
    approve(project)
    change_case(project, Status="Pass", Test_Data="2 units")
    assert case_review.main([], project) == 1
    assert "changed after the approval" in capsys.readouterr().out

    assert case_review.main(["mark", "Draft", "TC-01-01"], project) == 0
    assert read_table(case_file(project)).rows[0]["Status"] == "Not Run"
    assert approve(project) == 0


def test_should_not_approve_when_case_was_rejected(project: Path, capsys):
    assert case_review.main(["mark", "Rejected", "TC-01-01"], project) == 0
    assert approve(project) == 1
    assert "Only a Draft can be approved" in capsys.readouterr().err


def test_should_find_no_errors_in_the_template_example(capsys):
    """The example in the template follows its own rules. Only the lock is missing, so the cases are checked directly."""
    template = (case_review.PROJECT_ROOT / "docs" / "templates" / "test-case.md").read_text(encoding="utf-8")
    example_lines = template.split("## Example")[1].splitlines()
    rows = [line for line in example_lines if line.startswith("| TC-")]
    requirements = {}
    for srs_id in re.findall(ID_PATTERN, "".join(rows)):
        requirements[srs_id] = {"name": "docs/srs/shop.md", "text": "Rule | P1 | Result"}
    assert len(rows) == 2
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        case = dict(zip(case_review.COLUMNS, cells, strict=True))
        assert case_review.check_case(case, "docs/srs/shop.md", requirements, {}) == []
