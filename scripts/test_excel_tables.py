"""Checks for excel_tables.py. Run: python -m pytest scripts/test_excel_tables.py"""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from scripts.excel_tables import (
    EXCEL_FOLDER,
    choose_excel_file,
    export_cases,
    export_table,
    import_answers,
    main,
    read_decisions,
    read_table,
    show_decisions,
)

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


def test_should_save_next_to_question_sheet_when_it_is_exported(tmp_path: Path):
    sheet = tmp_path / "QUESTIONS_QA-1_001.md"
    sheet.write_text(SHEET, encoding="utf-8")
    assert main(["export", str(sheet)]) == 0
    assert (tmp_path / "QUESTIONS_QA-1_001.xlsx").exists()
    assert choose_excel_file(tmp_path / "TC_QA-1_001_cart.md") == EXCEL_FOLDER / "TC_QA-1_001_cart.xlsx"


def test_should_not_overwrite_answers_when_they_are_not_imported(tmp_path: Path, capsys):
    sheet = tmp_path / "QUESTIONS_QA-1_001.md"
    excel_file = tmp_path / "QUESTIONS_QA-1_001.xlsx"
    sheet.write_text(SHEET, encoding="utf-8")
    main(["export", str(sheet)])
    fill_in(excel_file, 2, {"Answer": "Ten"})

    assert main(["export", str(sheet)]) == 1
    assert "Q-01" in capsys.readouterr().err
    assert load_workbook(excel_file).active["I2"].value == "Ten"

    assert main(["import-answers", str(sheet)]) == 0
    assert read_table(sheet).rows[0]["Answer"] == "Ten"
    assert main(["export", str(sheet)]) == 0, "allowed after the import"


def test_should_report_error_when_excel_has_no_answers(tmp_path: Path, capsys):
    sheet = tmp_path / "QUESTIONS_QA-1_001.md"
    sheet.write_text(SHEET, encoding="utf-8")
    main(["export", str(sheet)])
    assert main(["import-answers", str(sheet)]) == 1
    assert "no new answers" in capsys.readouterr().err


@pytest.fixture
def cases_project(tmp_path: Path) -> Path:
    """A project with two test case files of one SRS, and one file of another SRS."""
    folder = tmp_path / "docs" / "shop" / "test-cases"
    folder.mkdir(parents=True)
    for name, case_id in [("QA-1_001_cart", "TC-QA1-01-01"), ("QA-1_001_pay", "TC-QA1-02-01"), ("QA-2_001_cart", "TC-QA2-01-01")]:
        (folder / f"TC_{name}.md").write_text(f"| ID | Name |\n|---|---|\n| {case_id} | Buy |\n", encoding="utf-8")
    return tmp_path


def test_should_put_all_cases_of_one_srs_into_one_excel_file(cases_project: Path):
    sheet = load_workbook(export_cases(cases_project, "shop", "QA-1_001")).active
    rows = list(sheet.iter_rows(values_only=True))
    assert rows[0] == ("ID", "Name", "Your Decision", "Your Comment")
    assert [row[0] for row in rows[1:]] == ["TC-QA1-01-01", "TC-QA1-02-01"]


def test_should_not_overwrite_decisions_when_cases_are_exported_again(cases_project: Path):
    excel_file = export_cases(cases_project, "shop", "QA-1_001")
    fill_in(excel_file, 2, {"Your Decision": "Reject", "Your Comment": "Not needed"})

    with pytest.raises(ValueError, match="decisions of the owner"):
        export_cases(cases_project, "shop", "QA-1_001")
    assert read_decisions(excel_file)[0]["Your Comment"] == "Not needed"

    export_cases(cases_project, "shop", "QA-1_001", replace=True)
    assert read_decisions(excel_file) == []


def test_should_show_unclear_decision_separately(cases_project: Path, capsys):
    excel_file = export_cases(cases_project, "shop", "QA-1_001")
    fill_in(excel_file, 2, {"Your Decision": "Approve"})
    fill_in(excel_file, 3, {"Your Comment": "Is this right?"})
    show_decisions(excel_file)
    output = capsys.readouterr().out
    assert "Approve: 1\n  TC-QA1-01-01" in output
    assert "Not clear, ask the owner: 1\n  TC-QA1-02-01  Is this right?" in output


def test_should_fail_when_row_has_wrong_number_of_cells(tmp_path: Path):
    file = tmp_path / "broken.md"
    file.write_text("| A | B |\n|---|---|\n| 1 |\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        read_table(file)
