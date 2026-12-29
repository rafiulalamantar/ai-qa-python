"""Checks for settings.py. Run: python -m pytest scripts/test_settings.py"""

from pathlib import Path

import pytest

from scripts import case_review, case_run, srs_review
from scripts.conftest import COLUMNS, SETTINGS
from scripts.settings import read_settings


def write_settings(root: Path, text: str) -> None:
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "settings.md").write_text(text, encoding="utf-8")


def test_should_accept_the_real_settings():
    assert read_settings(case_review.PROJECT_ROOT).priorities


@pytest.mark.parametrize(
    "old, new, message",
    [
        ("Impacted Areas, ", "", 'needs the column "Impacted Areas"'),
        ("Pass, ", "", 'needs "Pass"'),
        ("P1, P2, P3", "", '"Priorities" is empty'),
        ("| Priorities |", "| Priority |", 'the setting "Priorities" is missing'),
    ],
)
def test_should_say_what_to_correct_when_settings_are_wrong(tmp_path: Path, old: str, new: str, message: str):
    write_settings(tmp_path, SETTINGS.replace(old, new))
    with pytest.raises(ValueError, match=message):
        read_settings(tmp_path)


def test_should_use_company_values_without_a_change_in_python(locked_project: Path, capsys):
    """Another company: its own column, priorities, result and forbidden word."""
    srs = locked_project / "docs" / "srs" / "SRS_QA-1_001.md"
    status_file = locked_project / "docs" / "srs-review-status.md"
    status_file.unlink()
    srs.write_text(srs.read_text(encoding="utf-8").replace("P1", "Must").replace("P2", "Could"), encoding="utf-8")
    srs_review.main(["mark", "FR-QA1-01", "FR-QA1-02", "FR-QA1-03", "--round", "R1"], locked_project)
    assert srs_review.main(["lock", "docs/srs/SRS_QA-1_001.md"], locked_project) == 0

    text = SETTINGS.replace("Precondition", "Browser").replace("P1, P2, P3", "Must, Could").replace("Blocked", "Skipped")
    write_settings(locked_project, text.replace("appropriate, works", "ঠিকমতো"))
    columns = [column.replace("Precondition", "Browser") for column in COLUMNS]
    cells = ["TC-01-01", "FR-QA1-01", "Must", "Shop", "Buy", "Chrome", "1. Click", "None", "1. It works"]
    cells += ["Not Run", "", "None", "Draft", "No"]
    table = "| " + " | ".join(columns) + " |\n|" + "---|" * len(columns) + "\n| " + " | ".join(cells) + " |\n"
    case_file = locked_project / "docs" / "shop" / "test-cases" / "TC_QA-1_001_checkout.md"
    case_file.write_text("SRS: docs/srs/SRS_QA-1_001.md, version v1.0\n\n" + table, encoding="utf-8")

    assert case_review.main(["mark", "Approved", "TC-01-01"], locked_project) == 0
    assert case_run.main(["result", "TC-01-01", "Blocked", "--actual", "x"], locked_project) == 1
    assert "should be one of: Pass, Fail, Skipped" in capsys.readouterr().err
    assert case_run.main(["result", "TC-01-01", "Skipped", "--actual", "No test data"], locked_project) == 0
    assert case_review.main([], locked_project) == 0
    assert "Must requirements without a test case: 1" in capsys.readouterr().out
