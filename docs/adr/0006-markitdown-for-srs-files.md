# ADR-0006: Convert SRS files to Markdown with MarkItDown

## Status
Accepted by the project owner (29 Dec 2026).

## Context
An SRS usually arrives as a Word, PDF or Excel file. An LLM reads Markdown text better, and not every AI tool can open these files.

## Decision
`scripts/srs_to_markdown.py` converts the file with [MarkItDown](https://github.com/microsoft/markitdown) (Microsoft, MIT licence).

- It works on this computer. Plugins and cloud services stay off, so nothing is sent anywhere.
- The text goes to `reports/srs/`, which is not in Git. A confidential SRS is not published by mistake.
- The script also shows what can get lost: page headers, comments, tracked changes, pictures, scanned pages, hidden sheets.
- The text is only the raw material. Prompt 01 makes the SRS of the framework from it.

## Consequences
- **Good:** the same text for every LLM, and the user can check it before the AI works with it.
- **Bad:** tables in a PDF get mixed up, and letters of some languages, such as Bangla, can change places. A Word file is better.
- **Bad:** pictures and diagrams are not converted. Somebody has to describe them.
- **Bad:** about 25 more Python packages are installed.
