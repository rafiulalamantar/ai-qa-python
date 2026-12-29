"""Turn a table in a Markdown file into an Excel file, and bring the answers of the business analyst back.

    python scripts/excel_tables.py export docs/srs/questions/QUESTIONS_QA-1023_001.md
        Write the table to reports/excel/QUESTIONS_QA-1023_001.xlsx. That folder is not in Git.

    python scripts/excel_tables.py import-answers docs/srs/questions/QUESTIONS_QA-1023_001.md C:/Downloads/answers.xlsx
        Copy only the answer columns from the Excel file into the question sheet.

The first table of the Markdown file is used. The Markdown file is the main file; Excel is only for sharing.
"""

import argparse
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import NamedTuple

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXCEL_FOLDER = PROJECT_ROOT / "reports" / "excel"

ANSWER_COLUMNS = ["Answer", "Answered By", "Answer Date"]
WIDE_COLUMN = 40
NARROW_COLUMN = 16


class Table(NamedTuple):
    """A table: the column names, and one {column: text} for each row."""

    columns: list[str]
    rows: list[dict[str, str]]


def split_row(line: str) -> list[str]:
    """Return the cells of one Markdown table row."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_separator(line: str) -> bool:
    """True for the line under the column names: |---|---|"""
    return re.fullmatch(r"\|[\s:|-]+\|", line.strip()) is not None


def find_table_lines(lines: list[str]) -> list[int]:
    """Return the line numbers of the first table. A table is a header row with a separator line under it."""
    for number in range(len(lines) - 1):
        if lines[number].startswith("|") and is_separator(lines[number + 1]):
            end = number
            while end < len(lines) and lines[end].startswith("|"):
                end = end + 1
            return list(range(number, end))
    raise ValueError("No table found.")


def read_table(file: Path) -> Table:
    """Return the first table of a Markdown file."""
    lines = file.read_text(encoding="utf-8").splitlines()
    table_lines = find_table_lines(lines)
    columns = split_row(lines[table_lines[0]])

    rows = []
    for number in table_lines[2:]:
        cells = split_row(lines[number])
        if len(cells) != len(columns):
            raise ValueError(f"{file.name}, line {number + 1}: {len(cells)} cells, but the table has {len(columns)} columns.")
        rows.append(dict(zip(columns, cells)))
    return Table(columns, rows)


def write_rows(file: Path, table: Table) -> None:
    """Write the rows back into the first table of a Markdown file. The other text stays the same."""
    lines = file.read_text(encoding="utf-8").splitlines()
    table_lines = find_table_lines(lines)
    new_rows = []
    for row in table.rows:
        cells = [row[column] for column in table.columns]
        new_rows.append("| " + " | ".join(cells) + " |")

    first_row = table_lines[0] + 2
    last_row = table_lines[-1] + 1
    lines[first_row:last_row] = new_rows
    file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def to_excel_text(text: str) -> str:
    """Markdown to plain text: <br> becomes a new line, and ` and ** disappear."""
    return re.sub(r"<br\s*/?>", "\n", text).replace("`", "").replace("**", "")


def to_markdown_text(value) -> str:
    """The value of an Excel cell as text that fits into one Markdown table cell."""
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip().replace("|", "/")
    return re.sub(r"\s*\n\s*", "<br>", text)


def export_table(markdown_file: Path, excel_file: Path) -> None:
    """Write the table of a Markdown file to an Excel file."""
    table = read_table(markdown_file)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = markdown_file.stem[:31]  # Excel allows 31 characters

    for column_number, column in enumerate(table.columns, start=1):
        header = sheet.cell(row=1, column=column_number, value=column)
        header.font = Font(bold=True)
        header.fill = PatternFill("solid", fgColor="D9EAD3" if column in ANSWER_COLUMNS else "D9E2F3")

        longest = 0
        for row_number, row in enumerate(table.rows, start=2):
            text = to_excel_text(row[column])
            longest = max(longest, len(text))
            cell = sheet.cell(row=row_number, column=column_number, value=text)
            cell.data_type = "s"  # always text, so a value that starts with "=" is not a formula
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        is_wide = longest > NARROW_COLUMN or column == "Answer"
        sheet.column_dimensions[header.column_letter].width = WIDE_COLUMN if is_wide else NARROW_COLUMN

    sheet.freeze_panes = "A2"
    excel_file.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(excel_file)


def read_excel_rows(excel_file: Path) -> list[dict]:
    """Return the rows of the first sheet as {column: value}."""
    sheet = load_workbook(excel_file, read_only=True, data_only=True).worksheets[0]
    all_rows = list(sheet.iter_rows(values_only=True))
    if not all_rows:
        raise ValueError(f"{excel_file.name} is empty.")
    columns = [to_markdown_text(value) for value in all_rows[0]]
    return [dict(zip(columns, values)) for values in all_rows[1:] if any(value is not None for value in values)]


def import_answers(markdown_file: Path, excel_file: Path) -> list[str]:
    """Copy the answers into the question sheet. Return what the owner should know.

    An answered question gets the status "Answered". It is "Closed" only after the answer was checked.
    """
    table = read_table(markdown_file)
    questions = {row["No."]: row for row in table.rows}
    messages = []

    for answer in read_excel_rows(excel_file):
        number = to_markdown_text(answer.get("No."))
        if number not in questions:
            raise ValueError(f"Question {number or '(without number)'} is not in {markdown_file.name}. Nothing was changed.")
        question = questions[number]

        new_values = {column: to_markdown_text(answer.get(column)) for column in ANSWER_COLUMNS}
        if new_values["Answer"] == "":
            messages.append(f"{number}: no answer yet")
            continue
        if question["Status"] in ("Closed", "Removed"):
            messages.append(f"{number}: skipped, it is already {question['Status']}")
            continue
        if to_markdown_text(answer.get("Question")) != to_markdown_text(to_excel_text(question["Question"])):
            messages.append(f"{number}: the question was changed in the Excel file, so check the answer")

        question.update(new_values)
        question["Status"] = "Answered"
        messages.append(f"{number}: answered")

    write_rows(markdown_file, table)
    return messages


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Markdown tables to Excel, and answers back.")
    commands = parser.add_subparsers(dest="command", required=True)
    export_parser = commands.add_parser("export", help="write the first table of a Markdown file to Excel")
    export_parser.add_argument("markdown_file", type=Path)
    export_parser.add_argument("--to", type=Path, help="Excel file; default: reports/excel/<name>.xlsx")
    import_parser = commands.add_parser("import-answers", help="copy the answers of the business analyst back")
    import_parser.add_argument("markdown_file", type=Path)
    import_parser.add_argument("excel_file", type=Path)
    options = parser.parse_args(arguments)

    try:
        if options.command == "export":
            excel_file = options.to or EXCEL_FOLDER / f"{options.markdown_file.stem}.xlsx"
            export_table(options.markdown_file, excel_file)
            print(f"Saved: {excel_file}")
        else:
            for message in import_answers(options.markdown_file, options.excel_file):
                print(message)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
