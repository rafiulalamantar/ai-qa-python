"""Fixtures for the checks of our own scripts."""

from pathlib import Path

import pytest

from scripts import srs_review

SRS = """# Shop (v1.0)
| FR-A-01 | Buy | P1 | Order is created |
| FR-A-02 | Look | P2 | List is shown |
| FR-A-03 | Pay | P1 | Paid |
"""


@pytest.fixture
def locked_project(tmp_path: Path) -> Path:
    """A small project with one locked SRS, docs/srs/shop.md, and an empty folder for test cases."""
    (tmp_path / "docs" / "srs").mkdir(parents=True)
    (tmp_path / "docs" / "shop" / "test-cases").mkdir(parents=True)
    (tmp_path / "docs" / "srs" / "shop.md").write_text(SRS, encoding="utf-8")
    srs_review.main(["mark", "FR-A-01", "FR-A-02", "FR-A-03", "--round", "R1"], tmp_path)
    assert srs_review.main(["lock", "docs/srs/shop.md"], tmp_path) == 0
    return tmp_path
