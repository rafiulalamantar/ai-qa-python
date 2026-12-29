"""Fixtures for the checks of our own scripts."""

from pathlib import Path

import pytest

from scripts import srs_review

SRS = """# Shop (v1.0)

Jira: QA-1

| FR-QA1-01 | Buy | P1 | Order is created |
| FR-QA1-02 | Look | P2 | List is shown |
| FR-QA1-03 | Pay | P1 | Paid |
"""

# The checks use their own settings, so they still pass when a company changes docs/settings.md.
COLUMNS = [
    "ID", "SRS ID", "Priority", "Feature", "Name", "Precondition", "Steps", "Test Data", "Expected Result",
    "Status", "Actual Result", "Impacted Areas", "Review", "Automation",
]  # fmt: skip
SETTINGS = f"""| Setting | Value |
|---|---|
| Test case columns | {", ".join(COLUMNS)} |
| Priorities | P1, P2, P3 |
| Test results | Not Run, Pass, Fail, Blocked |
| Words not allowed in expected results | appropriate, works |
"""


@pytest.fixture
def locked_project(tmp_path: Path) -> Path:
    """A small project with one locked SRS, docs/srs/SRS_QA-1_001.md, and an empty folder for test cases."""
    (tmp_path / "docs" / "srs").mkdir(parents=True)
    (tmp_path / "docs" / "shop" / "test-cases").mkdir(parents=True)
    (tmp_path / "docs" / "srs" / "SRS_QA-1_001.md").write_text(SRS, encoding="utf-8")
    (tmp_path / "docs" / "settings.md").write_text(SETTINGS, encoding="utf-8")
    srs_review.main(["mark", "FR-QA1-01", "FR-QA1-02", "FR-QA1-03", "--round", "R1"], tmp_path)
    assert srs_review.main(["lock", "docs/srs/SRS_QA-1_001.md"], tmp_path) == 0
    return tmp_path
