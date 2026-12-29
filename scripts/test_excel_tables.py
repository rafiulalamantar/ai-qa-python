"""Checks for excel_tables.py. Run: python -m pytest scripts/test_excel_tables.py"""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from scripts.excel_tables import export_table, import_answers, read_table

SHEET = """# Questions: Example

Text before the table.

| No. | SRS ID | What Is Unclear | Question | Options | Why It Matters | Impacted Areas | Blocks Testing | Answer | Answered By | Answer Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q-01 | FR-A-01 | No limit | How **many**?<br>Per day? | A) 1<br>B) 2 | Limit | Cart | Yes |  |  |  | Open |
| Q-02 | FR-A-02 | No text | Which `text`? | =1+1 | Message | None | No |  |  |  | Closed |

Text after the table.
"""


@pytest.fixture
def files(tmp_path: Path) -> tuple[Path, Path]:
    """A question sheet, and the Excel file made from it."""
    markdown_file = tmp_path / "example.md"
    excel_file = tmp_path / "example.xlsx"
    markdown_file.write_text(SHEET, encoding="utf-8")
    export_table(markdown_file, excel_file)
    return markdown_file, excel_file


def fill_in(excel_file: Path, row: int, values: dict) -> None:
    """Write values into one row of the Excel file, as the business analyst does."""
    workbook = load_workbook(excel_file)
    sheet = workbook.active
    for cell in sheet[1]:
        if cell.value in values:
            sheet.cell(row=row, column=cell.column, value=values[cell.value])
    workbook.save(excel_file)


def test_should_write_plain_text_when_table_is_exported(files):
    sheet = load_workbook(files[1]).active
    assert sheet["D2"].value == "How many?\nPer day?"
    assert sheet["E3"].value == "=1+1"
    assert sheet["E3"].data_type != "f", "not a formula"


def test_should_copy_only_answers_when_excel_comes_back(files):
    markdown_file, excel_file = files
    fill_in(excel_file, 2, {"Answer": "Ten | per\nday", "Answered By": "BA", "Why It Matters": "changed"})
    import_answers(markdown_file, excel_file)

    question = read_table(markdown_file).rows[0]
    assert question["Answer"] == "Ten / per<br>day"
    assert question["Status"] == "Answered"
    assert question["Why It Matters"] == "Limit"
    text = markdown_file.read_text(encoding="utf-8")
    assert "Text before the table." in text
    assert "Text after the table." in text


def test_should_keep_question_open_when_answer_is_empty(files):
    messages = import_answers(*files)
    assert "Q-01: no answer yet" in messages
    assert read_table(files[0]).rows[0]["Status"] == "Open"


def test_should_not_change_closed_question_when_answer_comes_back(files):
    fill_in(files[1], 3, {"Answer": "Something else"})
    import_answers(*files)
    assert read_table(files[0]).rows[1]["Answer"] == ""


def test_should_warn_when_question_was_changed(files):
    fill_in(files[1], 2, {"Answer": "Ten", "Question": "Another question?"})
    messages = import_answers(*files)
    assert any("the question was changed" in message for message in messages)


def test_should_change_nothing_when_number_is_unknown(files):
    fill_in(files[1], 2, {"Answer": "Ten"})
    fill_in(files[1], 3, {"No.": "Q-99"})
    with pytest.raises(ValueError, match="Q-99"):
        import_answers(*files)
    assert files[0].read_text(encoding="utf-8") == SHEET


def test_should_fail_when_row_has_wrong_number_of_cells(tmp_path: Path):
    file = tmp_path / "broken.md"
    file.write_text("| A | B |\n|---|---|\n| 1 |\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        read_table(file)
