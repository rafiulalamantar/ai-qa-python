"""Convert an SRS file (Word, PDF, Excel or HTML) to Markdown text, with Microsoft MarkItDown.

    python scripts/srs_to_markdown.py "C:/Downloads/Bank SRS.docx"
        Write the text to reports/srs/Bank SRS.md, and show what should be compared with the original.

The result is only the raw text. It is not the SRS of the framework yet: prompts/01-write-srs.md makes that from it.
The file is converted on this computer and is not sent anywhere. The folder reports/ is not in Git, so a confidential SRS stays private.
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

import pdfplumber
from markitdown import MarkItDown, MarkItDownException
from openpyxl import load_workbook

OUTPUT_FOLDER = Path(__file__).resolve().parent.parent / "reports" / "srs"
FILE_TYPES = [".docx", ".pdf", ".xlsx", ".html"]

# With less text than this, a PDF page is probably a scan: a picture of text.
MIN_CHARACTERS_PER_PAGE = 50
JIRA_NUMBER = re.compile(r"\b[A-Z][A-Z0-9_]+-\d+\b")
# These look like a Jira number, but they are requirement IDs or standards.
NOT_JIRA = ("FR-", "NFR-", "API-", "UTF-", "ISO-", "SHA-", "AES-", "RFC-")


def get_word_text(xml: str) -> str:
    """Return the text of a part of a Word file, without the XML tags."""
    return " ".join(re.findall(r"<w:t(?: [^>]*)?>([^<]+)</w:t>", xml)).strip()


def check_word(file: Path) -> list[str]:
    """Return what MarkItDown leaves out or can't show. A Word file is a ZIP file with XML files in it."""
    warnings = []
    with zipfile.ZipFile(file) as word_file:
        names = word_file.namelist()
        body = word_file.read("word/document.xml").decode("utf-8")
        for name in names:
            if re.fullmatch(r"word/(header|footer)\d*\.xml", name):
                text = get_word_text(word_file.read(name).decode("utf-8"))
                if text:
                    warnings.append(f"Text in a page header or footer is left out: {text}")

    if "word/comments.xml" in names:
        warnings.append("The file has comments. They may be missing in the text.")
    if re.search(r"<w:(ins|del) ", body):
        warnings.append("The file has tracked changes. Ask for a version where they are accepted or rejected.")
    if "<w:txbxContent" in body:
        warnings.append("The file has text boxes. Their text may be missing.")
    pictures = [name for name in names if name.startswith("word/media/")]
    if pictures:
        warnings.append(f"The file has {len(pictures)} pictures. Text and diagrams in pictures are not converted.")
    return warnings


def check_pdf(file: Path) -> list[str]:
    """Return what is hard to read from a PDF."""
    warnings = ["A PDF has no real tables, so their cells get mixed up, and letters such as Bangla can change places. Better: the Word file."]
    scanned_pages = []
    picture_count = 0
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            picture_count = picture_count + len(page.images)
            if len(page.extract_text() or "") < MIN_CHARACTERS_PER_PAGE:
                scanned_pages.append(str(page.page_number))
    if scanned_pages:
        warnings.append(f"Almost no text on page {', '.join(scanned_pages)}. These pages are probably scans or pictures.")
    if picture_count:
        warnings.append(f"The file has {picture_count} pictures. Text and diagrams in pictures are not converted.")
    return warnings


def check_excel(file: Path) -> list[str]:
    """Return the sheets that a reader does not see in Excel, but that are in the text."""
    workbook = load_workbook(file)
    hidden = [sheet.title for sheet in workbook.worksheets if sheet.sheet_state != "visible"]
    workbook.close()
    return [f"Hidden sheets are in the text too: {', '.join(hidden)}"] if hidden else []


def count_table_rows(lines: list[str]) -> int:
    """Count the table rows that contain text. Empty rows and the line under the column names don't count."""
    rows = [line for line in lines if line.startswith("|")]
    return len([row for row in rows if row.strip("|-: ") != ""])


def find_jira_numbers(text: str) -> list[str]:
    """Return everything that looks like a Jira number, each one once."""
    found = []
    for number in JIRA_NUMBER.findall(text):
        if number not in found and not number.startswith(NOT_JIRA):
            found.append(number)
    return found


def convert(file: Path, output_folder: Path) -> tuple[Path, str, list[str]]:
    """Write the Markdown file. Return its path, the text, and what to compare with the original."""
    file_type = file.suffix.lower()
    if file_type == ".doc":
        raise ValueError("Old Word files (.doc) are not supported. Open it in Word and save it as .docx.")
    if file_type not in FILE_TYPES:
        raise ValueError(f"{file_type or 'This file type'} is not supported. Use one of: {', '.join(FILE_TYPES)}")
    if not file.is_file():
        raise ValueError(f"There is no file {file}")

    # convert_local reads only files on this computer. Plugins stay off, because they could send the text to a service.
    text = MarkItDown(enable_plugins=False).convert_local(file).markdown.strip()

    warnings = []
    if file_type == ".docx":
        warnings = check_word(file)
    elif file_type == ".pdf":
        warnings = check_pdf(file)
    elif file_type == ".xlsx":
        warnings = check_excel(file)
    if text == "":
        raise ValueError("No text was found in the file. It is probably a scan. Nothing was written.\n  " + "\n  ".join(warnings))

    output_folder.mkdir(parents=True, exist_ok=True)
    markdown_file = output_folder / f"{file.stem}.md"
    markdown_file.write_text(text + "\n", encoding="utf-8")
    return markdown_file, text, warnings


def main(arguments: list[str] | None = None, output_folder: Path = OUTPUT_FOLDER) -> int:
    parser = argparse.ArgumentParser(description="Convert an SRS file to Markdown text.")
    parser.add_argument("file", type=Path, help=f"one of: {', '.join(FILE_TYPES)}")
    options = parser.parse_args(arguments)

    try:
        markdown_file, text, warnings = convert(options.file, output_folder)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, MarkItDownException) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    lines = text.splitlines()
    print(f"Saved: {markdown_file}")
    print(f"Words: {len(text.split())}")
    print(f"Headings: {len([line for line in lines if line.startswith('#')])}")
    print(f"Table rows: {count_table_rows(lines)}")
    # The Jira number is often only in the page header, so the warnings are searched too.
    jira_numbers = find_jira_numbers(text + "\n" + "\n".join(warnings))
    print(f"Looks like a Jira number: {', '.join(jira_numbers) or 'nothing found'}")
    print("Compare with the original:")
    for warning in warnings or ["Nothing special was found. Still compare the tables and numbers."]:
        print(f"  - {warning}")
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
