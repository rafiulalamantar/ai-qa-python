"""Read the values of the company from docs/settings.md, so that nobody has to change Python for them."""

from pathlib import Path
from typing import NamedTuple

from scripts.excel_tables import read_table

# The gates need these names, so a company can't remove them.
NEEDED_COLUMNS = [
    "ID", "SRS ID", "Priority", "Name", "Steps", "Expected Result", "Status", "Actual Result", "Impacted Areas",
    "Review", "Automation",
]  # fmt: skip
NEEDED_RESULTS = ["Not Run", "Pass", "Fail"]


class Settings(NamedTuple):
    """The values from docs/settings.md."""

    columns: list[str]
    priorities: list[str]  # the most important one first
    results: list[str]
    vague_words: list[str]


def read_settings(root: Path) -> Settings:
    """Return the settings, or stop with a message that says what to correct in docs/settings.md."""
    file = root / "docs" / "settings.md"
    if not file.exists():
        raise ValueError("docs/settings.md is missing. Restore it with Git.")
    values = {}
    for row in read_table(file).rows:
        values[row["Setting"]] = [value.strip() for value in row["Value"].split(",") if value.strip()]

    for name in ["Test case columns", "Priorities", "Test results", "Words not allowed in expected results"]:
        if name not in values:
            raise ValueError(f'docs/settings.md: the setting "{name}" is missing.')
    settings = Settings(
        columns=values["Test case columns"],
        priorities=values["Priorities"],
        results=values["Test results"],
        vague_words=[word.lower() for word in values["Words not allowed in expected results"]],
    )

    for column in NEEDED_COLUMNS:
        if column not in settings.columns:
            raise ValueError(f'docs/settings.md: "Test case columns" needs the column "{column}".')
    for result in NEEDED_RESULTS:
        if result not in settings.results:
            raise ValueError(f'docs/settings.md: "Test results" needs "{result}".')
    if not settings.priorities:
        raise ValueError('docs/settings.md: "Priorities" is empty.')
    return settings
