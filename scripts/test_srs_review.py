"""Checks for srs_review.py. Run: python -m pytest scripts/test_srs_review.py

They test our own script, not an app. So they have no SRS ID and are not in tests/.
"""

from pathlib import Path

import pytest

from scripts.srs_review import compare, find_related, find_srs_files, main, read_requirements, read_status

SRS = """# Example SRS (v1.0)

Jira: QA-1

| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-QA1-01 | Sign in | P1 | Works |
| FR-QA1-02 | Sign out | P1 | Works, see API-QA1-01 |
| API-QA1-01 | Login | P1 | 200 |

| # | Observation | Affects |
|---|---|---|
| 1 | Not a requirement row | FR-QA1-01 |
"""


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A small project in a temporary folder where all three requirements are reviewed."""
    (tmp_path / "docs" / "srs").mkdir(parents=True)
    write_srs(tmp_path, SRS)
    assert main(["mark", "FR-QA1-01", "FR-QA1-02", "API-QA1-01", "--round", "SRS-R1"], tmp_path) == 0
    return tmp_path


def test_should_say_that_there_is_no_srs_when_repository_is_new(tmp_path: Path, capsys):
    assert main([], tmp_path) == 1
    assert "There is no SRS yet" in capsys.readouterr().err


def write_srs(root: Path, text: str) -> None:
    (root / "docs" / "srs" / "SRS_QA-1_001.md").write_text(text, encoding="utf-8")


def get_groups(root: Path) -> dict[str, list[str]]:
    requirements = read_requirements(find_srs_files(root))
    status = read_status(root / "docs" / "srs-review-status.md")
    return compare(requirements, status)


def test_should_skip_everything_when_srs_is_unchanged(project: Path):
    assert get_groups(project)["UNCHANGED"] == ["FR-QA1-01", "FR-QA1-02", "API-QA1-01"]


def test_should_stay_unchanged_when_only_spaces_or_version_differ(project: Path):
    write_srs(project, SRS.replace("| Sign in |", "|  Sign   in  |").replace("v1.0", "v1.1"))
    assert len(get_groups(project)["UNCHANGED"]) == 3


@pytest.mark.parametrize("old, new", [("Sign in | P1", "Sign in | P2"), ("Sign in |", "Sign in fast |")])
def test_should_report_changed_when_requirement_is_edited(project: Path, old: str, new: str):
    write_srs(project, SRS.replace(old, new))
    assert get_groups(project)["CHANGED"] == ["FR-QA1-01"]


def test_should_report_removed_when_row_is_deleted(project: Path):
    write_srs(project, SRS.replace("| FR-QA1-01 | Sign in | P1 | Works |\n", ""))
    assert get_groups(project)["REMOVED"] == ["FR-QA1-01"]


def test_should_report_only_new_ids_when_second_srs_file_is_added(project: Path):
    (project / "docs" / "srs" / "payment.md").write_text("# Pay (v1.0)\n| FR-PAY-01 | Pay | P1 | Paid |\n", "utf-8")
    groups = get_groups(project)
    assert groups["NEW"] == ["FR-PAY-01"]
    assert len(groups["UNCHANGED"]) == 3


def test_should_report_related_when_linked_requirement_changes(project: Path):
    write_srs(project, SRS.replace("| 200 |", "| 201 |"))
    requirements = read_requirements(find_srs_files(project))
    assert find_related(requirements, get_groups(project)) == ["FR-QA1-02"]


def test_should_report_open_when_question_is_not_answered(project: Path):
    main(["mark", "API-QA1-01", "--round", "SRS-R2", "--open"], project)
    assert get_groups(project)["OPEN"] == ["API-QA1-01"]


def test_should_list_tests_when_their_requirement_changes(project: Path, capsys):
    (project / "tests").mkdir()
    (project / "tests" / "test_login.py").write_text('@pytest.mark.srs("API-QA1-01")\n', encoding="utf-8")
    write_srs(project, SRS.replace("| 200 |", "| 201 |"))
    assert main([], project) == 0
    assert "API-QA1-01: tests/test_login.py" in capsys.readouterr().out


def test_should_fail_when_id_is_defined_twice(project: Path, capsys):
    (project / "docs" / "srs" / "copy.md").write_text(SRS, encoding="utf-8")
    assert main([], project) == 1
    assert "defined twice" in capsys.readouterr().err


def test_should_fail_when_no_requirements_are_found(project: Path):
    write_srs(project, "# Empty (v1.0)\n")
    assert main([], project) == 1


def test_should_write_nothing_when_marked_id_is_unknown(project: Path):
    status_file = project / "docs" / "srs-review-status.md"
    before = status_file.read_text(encoding="utf-8")
    assert main(["mark", "API-QA1-01", "API-QA1-99", "--round", "SRS-R2"], project) == 1
    assert status_file.read_text(encoding="utf-8") == before


# ---------- Lock ----------

QUESTIONS = """| No. | SRS ID | Question | Status |
|---|---|---|---|
| Q-01 | FR-QA1-01 | How many? | STATUS |
"""


def lock(root: Path) -> int:
    return main(["lock", "docs/srs/SRS_QA-1_001.md"], root)


def test_should_lock_when_everything_is_approved(project: Path, capsys):
    assert lock(project) == 0
    assert main([], project) == 0
    assert "docs/srs/SRS_QA-1_001.md v1.0" in capsys.readouterr().out


def test_should_report_error_when_locked_srs_changes(project: Path, capsys):
    lock(project)
    write_srs(project, SRS.replace("Example SRS", "Another title"))
    assert main([], project) == 1
    assert "changed after it was locked" in capsys.readouterr().err


def test_should_report_error_when_locked_srs_is_deleted(project: Path, capsys):
    (project / "docs" / "srs" / "other.md").write_text("# B (v1.0)\n| FR-B-01 | B | P1 | B |\n", encoding="utf-8")
    lock(project)
    (project / "docs" / "srs" / "SRS_QA-1_001.md").unlink()
    assert main([], project) == 1
    assert "missing" in capsys.readouterr().err


@pytest.mark.parametrize("line_ending", ["\n", "\r\n"])
def test_should_stay_locked_when_only_line_endings_differ(project: Path, line_ending: str):
    lock(project)
    (project / "docs" / "srs" / "SRS_QA-1_001.md").write_text(SRS, encoding="utf-8", newline=line_ending)
    assert main([], project) == 0


def test_should_keep_lock_when_new_srs_is_marked(project: Path):
    lock(project)
    new_srs = "# Pay (v1.0)\n| FR-PAY-01 | Pay | P1 | Replaces FR-QA1-01 |\n"
    (project / "docs" / "srs" / "payment.md").write_text(new_srs, encoding="utf-8")
    assert main(["mark", "FR-PAY-01", "--round", "SRS-R2"], project) == 0
    assert lock(project) == 1, "it is already locked"


def test_should_not_lock_when_requirement_is_not_approved(project: Path, capsys):
    write_srs(project, SRS.replace("| 200 |", "| 201 |"))
    assert lock(project) == 1
    assert "Not approved by the owner: API-QA1-01" in capsys.readouterr().err


def test_should_not_lock_when_requirement_contains_verify(project: Path, capsys):
    write_srs(project, SRS.replace("| 200 |", "| 200 **[verify code]** |"))
    main(["mark", "API-QA1-01", "--round", "SRS-R2"], project)
    assert lock(project) == 1
    assert "Still contain [verify]: API-QA1-01" in capsys.readouterr().err


@pytest.mark.parametrize("status, expected_result", [("Open", 1), ("Answered", 1), ("", 1), ("Closed", 0), ("Removed", 0)])
def test_should_lock_only_when_questions_are_finished(project: Path, status: str, expected_result: int):
    folder = project / "docs" / "srs" / "questions"
    folder.mkdir()
    (folder / "QUESTIONS_QA-1_001.md").write_text(QUESTIONS.replace("STATUS", status), encoding="utf-8")
    assert lock(project) == expected_result


def test_should_list_tests_of_related_requirement_when_new_srs_names_it(project: Path, capsys):
    (project / "tests").mkdir()
    (project / "tests" / "test_login.py").write_text('@pytest.mark.srs("FR-QA1-01")\n', encoding="utf-8")
    new_srs = "# Pay (v1.0)\n| FR-PAY-01 | Pay | P1 | Paid | Given: 1 | replaces FR-QA1-01 |\n"
    (project / "docs" / "srs" / "payment.md").write_text(new_srs, encoding="utf-8")
    main([], project)
    assert "FR-QA1-01: tests/test_login.py" in capsys.readouterr().out


# ---------- File name, Jira number and IDs ----------


@pytest.mark.parametrize(
    "old, new, message",
    [
        ("Jira: QA-1\n", "", 'the line "Jira: QA-1" is missing'),
        ("Jira: QA-1\n", "Jira: QA-2\n", 'the line "Jira: QA-1" is missing'),
        ("API-QA1-01", "API-QA2-01", "QA1 is missing in API-QA2-01"),
    ],
)
def test_should_not_lock_when_name_and_content_do_not_fit(project: Path, capsys, old: str, new: str, message: str):
    write_srs(project, SRS.replace(old, new))
    assert lock(project) == 1
    assert message in capsys.readouterr().err


def test_should_not_lock_when_file_name_has_another_pattern(project: Path, capsys):
    (project / "docs" / "srs" / "SRS_QA-1_001.md").rename(project / "docs" / "srs" / "bank.md")
    assert main(["lock", "docs/srs/bank.md"], project) == 1
    assert "the name should look like SRS_QA-1023_001.md" in capsys.readouterr().err


def test_should_accept_second_srs_with_the_same_jira_number(project: Path, capsys):
    second = "# Change (v1.0)\n\nJira: QA-1\n\n| FR-QA1-50 | Pay | P1 | Paid |\n"
    (project / "docs" / "srs" / "SRS_QA-1_002.md").write_text(second, encoding="utf-8")
    assert main(["mark", "FR-QA1-50", "--round", "SRS-R2"], project) == 0
    assert main(["lock", "docs/srs/SRS_QA-1_002.md"], project) == 0
