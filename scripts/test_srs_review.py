"""Checks for srs_review.py. Run: python -m pytest scripts/test_srs_review.py

They test our own script, not TicketTrail. So they have no SRS ID and are not in tests/.
"""

from pathlib import Path

import pytest

from scripts.srs_review import compare, find_related, find_srs_files, main, read_requirements, read_status

SRS = """# Example SRS (v1.0)
| ID | Requirement | P | Acceptance criteria |
|---|---|---|---|
| FR-A-01 | Sign in | P1 | Works |
| FR-A-02 | Sign out | P1 | Works, see API-01 |
| API-01 | Login | P1 | 200 |

| # | Observation | Affects |
|---|---|---|
| 1 | Not a requirement row | FR-A-01 |
"""


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A small project in a temporary folder where all three requirements are reviewed."""
    (tmp_path / "docs" / "srs").mkdir(parents=True)
    write_srs(tmp_path, SRS)
    assert main(["mark", "FR-A-01", "FR-A-02", "API-01", "--round", "SRS-R1"], tmp_path) == 0
    return tmp_path


def write_srs(root: Path, text: str) -> None:
    (root / "docs" / "srs.md").write_text(text, encoding="utf-8")


def get_groups(root: Path) -> dict[str, list[str]]:
    requirements = read_requirements(find_srs_files(root))
    status = read_status(root / "docs" / "srs-review-status.md")
    return compare(requirements, status)


def test_should_skip_everything_when_srs_is_unchanged(project: Path):
    assert get_groups(project)["UNCHANGED"] == ["FR-A-01", "FR-A-02", "API-01"]


def test_should_stay_unchanged_when_only_spaces_or_version_differ(project: Path):
    write_srs(project, SRS.replace("| Sign in |", "|  Sign   in  |").replace("v1.0", "v1.1"))
    assert len(get_groups(project)["UNCHANGED"]) == 3


@pytest.mark.parametrize("old, new", [("Sign in | P1", "Sign in | P2"), ("Sign in |", "Sign in fast |")])
def test_should_report_changed_when_requirement_is_edited(project: Path, old: str, new: str):
    write_srs(project, SRS.replace(old, new))
    assert get_groups(project)["CHANGED"] == ["FR-A-01"]


def test_should_report_removed_when_row_is_deleted(project: Path):
    write_srs(project, SRS.replace("| FR-A-01 | Sign in | P1 | Works |\n", ""))
    assert get_groups(project)["REMOVED"] == ["FR-A-01"]


def test_should_report_only_new_ids_when_second_srs_file_is_added(project: Path):
    (project / "docs" / "srs" / "payment.md").write_text("# Pay (v1.0)\n| FR-PAY-01 | Pay | P1 | Paid |\n", "utf-8")
    groups = get_groups(project)
    assert groups["NEW"] == ["FR-PAY-01"]
    assert len(groups["UNCHANGED"]) == 3


def test_should_report_related_when_linked_requirement_changes(project: Path):
    write_srs(project, SRS.replace("| 200 |", "| 201 |"))
    requirements = read_requirements(find_srs_files(project))
    assert find_related(requirements, get_groups(project)) == ["FR-A-02"]


def test_should_report_open_when_question_is_not_answered(project: Path):
    main(["mark", "API-01", "--round", "SRS-R2", "--open"], project)
    assert get_groups(project)["OPEN"] == ["API-01"]


def test_should_list_tests_when_their_requirement_changes(project: Path, capsys):
    (project / "tests").mkdir()
    (project / "tests" / "test_login.py").write_text('@pytest.mark.srs("API-01")\n', encoding="utf-8")
    write_srs(project, SRS.replace("| 200 |", "| 201 |"))
    assert main([], project) == 0
    assert "API-01: tests/test_login.py" in capsys.readouterr().out


def test_should_fail_when_id_is_defined_twice(project: Path, capsys):
    (project / "docs" / "srs" / "copy.md").write_text(SRS, encoding="utf-8")
    assert main([], project) == 1
    assert "defined twice" in capsys.readouterr().err


def test_should_fail_when_no_requirements_are_found(project: Path):
    write_srs(project, "# Empty (v1.0)\n")
    assert main([], project) == 1


def test_should_read_extra_files_when_main_srs_does_not_exist(project: Path):
    (project / "docs" / "srs.md").rename(project / "docs" / "srs" / "my-app.md")
    assert get_groups(project)["UNCHANGED"] == ["FR-A-01", "FR-A-02", "API-01"]


def test_should_write_nothing_when_marked_id_is_unknown(project: Path):
    status_file = project / "docs" / "srs-review-status.md"
    before = status_file.read_text(encoding="utf-8")
    assert main(["mark", "API-01", "API-99", "--round", "SRS-R2"], project) == 1
    assert status_file.read_text(encoding="utf-8") == before
