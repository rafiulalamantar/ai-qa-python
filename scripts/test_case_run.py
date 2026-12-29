"""Checks for case_run.py. Run: python -m pytest scripts/test_case_run.py"""

from pathlib import Path

import pytest

from scripts import case_review, case_run
from scripts.conftest import COLUMNS
from scripts.excel_tables import read_table, write_rows

HEADER = "| " + " | ".join(COLUMNS) + " |\n|" + "---|" * len(COLUMNS) + "\n"


def make_case(case_id: str, srs_id: str, priority: str, automation: str = "No") -> str:
    """One valid test case as a table row."""
    cells = [case_id, srs_id, priority, "Shop", "Name", "Logged in", "1. Click", "None", "1. It opens"]
    cells += ["Not Run", "", "None", "Draft", automation]
    return "| " + " | ".join(cells) + " |\n"


@pytest.fixture
def project(locked_project: Path) -> Path:
    """Four cases: a P2 and a P1 that are approved, one that can only be automated, and a draft."""
    rows = [
        make_case("TC-01-01", "FR-QA1-02", "P2"),
        make_case("TC-01-02", "FR-QA1-01", "P1"),
        make_case("TC-01-03", "FR-QA1-01", "P1", "Only: fast double click"),
        make_case("TC-01-04", "FR-QA1-03", "P1"),
    ]
    text = "# Cases\n\nSRS: docs/srs/SRS_QA-1_001.md, version v1.0\n\n" + HEADER + "".join(rows)
    case_file(locked_project).write_text(text, encoding="utf-8")
    assert case_review.main(["mark", "Approved", "TC-01-01", "TC-01-02", "TC-01-03"], locked_project) == 0
    return locked_project


def case_file(root: Path) -> Path:
    return root / "docs" / "shop" / "test-cases" / "TC_QA-1_001_checkout.md"


def save(root: Path, case_id: str, result: str, actual: str = "1. It opened") -> int:
    return case_run.main(["result", case_id, result, "--actual", actual], root)


def get_list(root: Path, capsys, *options: str) -> tuple[str, str]:
    """Return the two parts of the list: what to run, and what is left out."""
    capsys.readouterr()
    assert case_run.main(["list", "shop", "checkout", *options], root) == 0
    to_run, left_out = capsys.readouterr().out.split("Left out:")
    return to_run, left_out


def test_should_list_only_approved_cases_with_p1_first(project: Path, capsys):
    to_run, left_out = get_list(project, capsys)
    assert to_run.index("TC-01-02") < to_run.index("TC-01-01")
    assert "TC-01-03: it can only be automated (fast double click)" in left_out
    assert "TC-01-04: it is Draft, not Approved" in left_out


def test_should_leave_out_passed_case_unless_all_are_asked_for(project: Path, capsys):
    save(project, "TC-01-01", "Pass")
    assert "TC-01-01: it passed already" in get_list(project, capsys)[1]
    assert "TC-01-01" in get_list(project, capsys, "--all")[0]


def test_should_save_result_and_keep_old_one_in_log_when_case_is_run_twice(project: Path):
    assert save(project, "TC-01-01", "Fail", "1. Nothing | opens") == 0
    assert save(project, "TC-01-01", "Pass") == 0
    assert read_table(case_file(project)).rows[0]["Status"] == "Pass"
    assert case_review.main([], project) == 0, "a result does not need a new approval"

    log = read_table(project / "docs" / "test-run-log.md").rows
    assert [line["Result"] for line in log] == ["Fail", "Pass"]
    assert log[0]["Actual result"] == "1. Nothing / opens"


@pytest.mark.parametrize("case_id", ["TC-01-03", "TC-01-04", "TC-99-01"])
def test_should_refuse_result_when_case_may_not_be_run(project: Path, case_id: str):
    before = case_file(project).read_text(encoding="utf-8")
    assert save(project, case_id, "Pass") == 1
    assert case_file(project).read_text(encoding="utf-8") == before
    assert not (project / "docs" / "test-run-log.md").exists()


def test_should_refuse_result_when_case_changed_after_approval(project: Path, capsys):
    table = read_table(case_file(project))
    table.rows[0]["Test Data"] = "Something else"
    write_rows(case_file(project), table)
    assert save(project, "TC-01-01", "Pass") == 1
    assert "changed after the approval" in capsys.readouterr().err


def test_should_refuse_result_when_actual_result_is_empty(project: Path):
    assert save(project, "TC-01-01", "Pass", " ") == 1


def test_should_fail_when_app_has_no_cases(project: Path):
    assert case_run.main(["list", "bank"], project) == 1


@pytest.mark.parametrize("area, expected_result", [("QA-1", 0), ("Checkout", 0), ("QA-10", 1), ("check", 1)])
def test_should_find_cases_by_area_or_jira_number(project: Path, area: str, expected_result: int):
    assert case_run.main(["list", "shop", area], project) == expected_result
