"""Checks for srs_to_markdown.py. Run: python -m pytest scripts/test_srs_to_markdown.py"""

import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from openpyxl import Workbook

from scripts import srs_to_markdown

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NAMESPACE = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml"
 ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
RELATIONS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
 Target="word/document.xml"/>
</Relationships>"""


def paragraph(text: str, style: str = "") -> str:
    """One paragraph in the format of a Word file."""
    style_tag = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{style_tag}<w:r><w:t>{text}</w:t></w:r></w:p>"


def table(rows: list[list[str]]) -> str:
    """One table in the format of a Word file."""
    row_tags = []
    for row in rows:
        cells = "".join(f"<w:tc>{paragraph(cell)}</w:tc>" for cell in row)
        row_tags.append(f"<w:tr>{cells}</w:tr>")
    return f"<w:tbl>{''.join(row_tags)}</w:tbl>"


def write_word_file(file: Path, body: str, other_parts: dict[str, str] | None = None) -> Path:
    """Write a small Word file."""
    with zipfile.ZipFile(file, "w") as word_file:
        word_file.writestr("[Content_Types].xml", CONTENT_TYPES)
        word_file.writestr("_rels/.rels", RELATIONS)
        word_file.writestr("word/document.xml", f"<w:document {NAMESPACE}><w:body>{body}</w:body></w:document>")
        for name, content in (other_parts or {}).items():
            word_file.writestr(name, content)
    return file


def run(file: Path, output_folder: Path) -> int:
    return srs_to_markdown.main([str(file)], output_folder)


def test_should_keep_headings_and_tables_of_word_file(tmp_path: Path, capsys):
    body = paragraph("Transfer", "Heading1") + table([["No.", "Rule"], ["1", "Amount from 1 to 50,000"]])
    file = write_word_file(tmp_path / "Bank SRS.docx", body)
    assert run(file, tmp_path / "out") == 0

    text = (tmp_path / "out" / "Bank SRS.md").read_text(encoding="utf-8")
    assert "# Transfer" in text
    assert "| 1 | Amount from 1 to 50,000 |" in text
    assert "Table rows: 2" in capsys.readouterr().out


def test_should_find_jira_number_in_page_header(tmp_path: Path, capsys):
    header = f"<w:hdr {NAMESPACE}>{paragraph('Bank QA-1023')}</w:hdr>"
    file = write_word_file(tmp_path / "srs.docx", paragraph("See FR-01"), {"word/header1.xml": header})
    assert run(file, tmp_path / "out") == 0
    output = capsys.readouterr().out
    assert "header or footer is left out: Bank QA-1023" in output
    assert "Looks like a Jira number: QA-1023\n" in output


@pytest.mark.parametrize(
    "body, part, message",
    [
        ("", "word/comments.xml", "has comments"),
        ("", "word/media/image1.png", "has 1 pictures"),
        ('<w:p><w:ins w:id="1"><w:r><w:t>new</w:t></w:r></w:ins></w:p>', "word/other.xml", "has tracked changes"),
    ],
)
def test_should_warn_when_word_file_has_content_that_can_get_lost(tmp_path: Path, capsys, body: str, part: str, message: str):
    file = write_word_file(tmp_path / "srs.docx", paragraph("Text") + body, {part: f"<w:x {NAMESPACE}/>"})
    assert run(file, tmp_path / "out") == 0
    assert message in capsys.readouterr().out


def test_should_warn_when_excel_file_has_hidden_sheet(tmp_path: Path, capsys):
    workbook = Workbook()
    workbook.active.append(["No.", "Rule"])
    workbook.create_sheet("Old rules").sheet_state = "hidden"
    workbook.save(tmp_path / "srs.xlsx")
    assert run(tmp_path / "srs.xlsx", tmp_path / "out") == 0
    assert "Hidden sheets are in the text too: Old rules" in capsys.readouterr().out


@pytest.mark.parametrize(
    "name, message",
    [("srs.doc", "save it as .docx"), ("srs.png", "is not supported"), ("missing.docx", "There is no file")],
)
def test_should_fail_when_file_can_not_be_used(tmp_path: Path, capsys, name: str, message: str):
    if name != "missing.docx":
        (tmp_path / name).write_text("x", encoding="utf-8")
    assert run(tmp_path / name, tmp_path / "out") == 1
    assert message in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_should_fail_when_word_file_is_broken(tmp_path: Path):
    (tmp_path / "srs.docx").write_text("not a Word file", encoding="utf-8")
    assert run(tmp_path / "srs.docx", tmp_path / "out") == 1


def test_should_print_bangla_when_script_is_started_in_a_terminal(tmp_path: Path):
    """Windows terminals often can't print these letters, so this one starts the script like a user does."""
    file = tmp_path / "টাকা.doc"
    result = subprocess.run([sys.executable, "scripts/srs_to_markdown.py", str(file)], cwd=PROJECT_ROOT, capture_output=True)
    assert result.returncode == 1
    assert b"UnicodeEncodeError" not in result.stderr
