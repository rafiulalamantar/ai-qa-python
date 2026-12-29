"""Turn a table in a Markdown file into an Excel file, and bring the answers of the business analyst back.

    python scripts/excel_tables.py export docs/srs/questions/QUESTIONS_QA-1023_001.md
        Write the table to an Excel file. The file of a question sheet is saved next to it, in docs/srs/questions/.
        Every other table goes to reports/excel/. Git ignores the Excel files in both folders.
        Refused if the old Excel file has answers that are not in the question sheet yet.

    python scripts/excel_tables.py import-answers docs/srs/questions/QUESTIONS_QA-1023_001.md
        Copy only the answer columns from the Excel file with the same name into the question sheet.
        If the answers are in another file, add its path at the end.

    python scripts/excel_tables.py export-cases bank QA-1023_001
        Write all test cases of one SRS to one Excel file, with two empty columns for the owner: decision and comment.
        Refused if the old Excel file has decisions. Add --replace when they were applied and the owner agrees.

    python scripts/excel_tables.py read-decisions bank QA-1023_001
        Show the decisions of the owner from that Excel file. Changes no files.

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
from openpyxl.worksheet.datavalidation import DataValidation

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXCEL_FOLDER = PROJECT_ROOT / "reports" / "excel"

ANSWER_COLUMNS = ["Answer", "Answered By", "Answer Date"]

# The owner fills in these columns in the Excel file with all test cases.
DECISION_COLUMNS = ["Your Decision", "Your Comment"]
DECISIONS = ["Approve", "Reject", "Change"]
GREEN_COLUMNS = ANSWER_COLUMNS + DECISION_COLUMNS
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
    workbook = make_workbook(read_table(markdown_file), markdown_file.stem)
    excel_file.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(excel_file)


def make_workbook(table: Table, title: str) -> Workbook:
    """Return an Excel workbook with one sheet that shows the table."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title[:31]  # Excel allows 31 characters

    for column_number, column in enumerate(table.columns, start=1):
        header = sheet.cell(row=1, column=column_number, value=column)
        header.font = Font(bold=True)
        header.fill = PatternFill("solid", fgColor="D9EAD3" if column in GREEN_COLUMNS else "D9E2F3")

        longest = 0
        for row_number, row in enumerate(table.rows, start=2):
            text = to_excel_text(row[column])
            longest = max(longest, len(text))
            cell = sheet.cell(row=row_number, column=column_number, value=text)
            cell.data_type = "s"  # always text, so a value that starts with "=" is not a formula
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        is_wide = longest > NARROW_COLUMN or column in ("Answer", "Your Comment")
        sheet.column_dimensions[header.column_letter].width = WIDE_COLUMN if is_wide else NARROW_COLUMN

    sheet.freeze_panes = "A2"
    return workbook


def get_cases_file(root: Path, app: str, key: str) -> Path:
    """Return the Excel file with all test cases of one SRS. The key is the Jira number and the number, QA-1023_001."""
    return root / "docs" / app / "test-cases" / f"TC_{key}_ALL.xlsx"


def read_all_cases(root: Path, app: str, key: str) -> Table:
    """Return the test cases of all areas of one SRS as one table, with the empty columns for the owner."""
    folder = root / "docs" / app / "test-cases"
    files = sorted(folder.glob(f"TC_{key}_*.md"))
    if not files:
        raise ValueError(f"There are no test cases for {key} in docs/{app}/test-cases/.")

    columns = read_table(files[0]).columns
    rows = []
    for file in files:
        table = read_table(file)
        if table.columns != columns:
            raise ValueError(f"{file.name} has other columns than {files[0].name}.")
        rows.extend(table.rows)
    for row in rows:
        for column in DECISION_COLUMNS:
            row[column] = ""
    return Table(columns + DECISION_COLUMNS, rows)


def read_decisions(excel_file: Path) -> list[dict[str, str]]:
    """Return the rows in which the owner wrote a decision or a comment."""
    decisions = []
    for row in read_excel_rows(excel_file):
        texts = {column: to_markdown_text(row.get(column)) for column in ["ID"] + DECISION_COLUMNS}
        if texts["Your Decision"] or texts["Your Comment"]:
            decisions.append(texts)
    return decisions


def export_cases(root: Path, app: str, key: str, replace: bool = False) -> Path:
    """Write all test cases of one SRS to one Excel file. The decisions of the owner are never overwritten by accident."""
    excel_file = get_cases_file(root, app, key)
    if excel_file.exists() and not replace and read_decisions(excel_file):
        raise ValueError(f"{excel_file.name} has decisions of the owner. Nothing was changed. Use read-decisions first.")

    table = read_all_cases(root, app, key)
    workbook = make_workbook(table, "Test cases")
    sheet = workbook.active
    sheet.auto_filter.ref = sheet.dimensions

    # A list with the three allowed words in every cell of the decision column.
    choices = DataValidation(type="list", formula1=f'"{",".join(DECISIONS)}"', allow_blank=True)
    sheet.add_data_validation(choices)
    letter = sheet.cell(row=1, column=table.columns.index("Your Decision") + 1).column_letter
    choices.add(f"{letter}2:{letter}{len(table.rows) + 1}")

    workbook.save(excel_file)
    return excel_file


def show_decisions(excel_file: Path) -> None:
    """Print the test cases of each decision, and everything that is not clear."""
    decisions = read_decisions(excel_file)
    for word in DECISIONS:
        rows = [row for row in decisions if row["Your Decision"] == word]
        print(f"{word}: {len(rows)}")
        for row in rows:
            print(f"  {row['ID']} {row['Your Comment']}".rstrip())

    unclear = [row for row in decisions if row["Your Decision"] not in DECISIONS]
    print(f"Not clear, ask the owner: {len(unclear)}")
    for row in unclear:
        print(f"  {row['ID']} {row['Your Decision']} {row['Your Comment']}".rstrip())
    print(f"No decision: {len(read_excel_rows(excel_file)) - len(decisions)}")


def read_excel_rows(excel_file: Path) -> list[dict]:
    """Return the rows of the first sheet as {column: value}."""
    sheet = load_workbook(excel_file, read_only=True, data_only=True).worksheets[0]
    all_rows = list(sheet.iter_rows(values_only=True))
    if not all_rows:
        raise ValueError(f"{excel_file.name} is empty.")
    columns = [to_markdown_text(value) for value in all_rows[0]]
    return [dict(zip(columns, values)) for values in all_rows[1:] if any(value is not None for value in values)]


def choose_excel_file(markdown_file: Path) -> Path:
    """Return where the Excel file belongs: next to a question sheet, otherwise in reports/excel/."""
    name = f"{markdown_file.stem}.xlsx"
    if markdown_file.name.startswith("QUESTIONS_"):
        return markdown_file.parent / name
    return EXCEL_FOLDER / name


def find_new_answers(markdown_file: Path, excel_file: Path) -> list[str]:
    """Return the questions whose answer in the Excel file is not in the question sheet. A new export would delete them."""
    table = read_table(markdown_file)
    if not excel_file.exists() or "Answer" not in table.columns:
        return []

    known_answers = {row["No."]: to_markdown_text(to_excel_text(row["Answer"])) for row in table.rows}
    new_answers = []
    for row in read_excel_rows(excel_file):
        number = to_markdown_text(row.get("No."))
        answer = to_markdown_text(row.get("Answer"))
        if answer and answer != known_answers.get(number):
            new_answers.append(number)
    return new_answers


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
    export_parser.add_argument("--to", type=Path, help="Excel file; default: see the top of this file")
    import_parser = commands.add_parser("import-answers", help="copy the answers of the business analyst back")
    import_parser.add_argument("markdown_file", type=Path)
    import_parser.add_argument("excel_file", type=Path, nargs="?", help="default: the Excel file next to the question sheet")
    for name, text in [("export-cases", "all test cases of one SRS as one Excel file"), ("read-decisions", "show the owner's decisions")]:
        cases_parser = commands.add_parser(name, help=text)
        cases_parser.add_argument("app", help="folder of the app in docs/")
        cases_parser.add_argument("key", help="Jira number and number of the SRS, such as QA-1023_001")
        if name == "export-cases":
            cases_parser.add_argument("--replace", action="store_true", help="overwrite decisions that were already applied")
    options = parser.parse_args(arguments)

    try:
        if options.command == "export-cases":
            print(f"Saved: {export_cases(PROJECT_ROOT, options.app, options.key, options.replace)}")
            return 0
        if options.command == "read-decisions":
            show_decisions(get_cases_file(PROJECT_ROOT, options.app, options.key))
            return 0
        if options.command == "export":
            excel_file = options.to or choose_excel_file(options.markdown_file)
            new_answers = find_new_answers(options.markdown_file, excel_file)
            if new_answers:
                raise ValueError(f"{excel_file.name} has answers that are not imported yet: {', '.join(new_answers)}. Nothing was changed.")
            export_table(options.markdown_file, excel_file)
            print(f"Saved: {excel_file}")
        else:
            excel_file = options.excel_file or choose_excel_file(options.markdown_file)
            messages = import_answers(options.markdown_file, excel_file)
            for message in messages:
                print(message)
            answered = [message for message in messages if message.endswith(": answered")]
            print(f"Imported: {len(answered)} of {len(messages)} questions")
            if not answered:
                raise ValueError(f"{excel_file.name} has no new answers. Is it the file that came back?")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
