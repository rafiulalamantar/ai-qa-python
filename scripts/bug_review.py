"""Check the bug reports, and record what the project owner decided about them.

    python scripts/bug_review.py
        Check every file in docs/<app>/bugs/. Changes no files.

    python scripts/bug_review.py mark Approved BUG-01 BUG-02
        Record the owner's decision: Approved, Rejected, Fixed or Closed. Refused if a report has an error.

    python scripts/bug_review.py jira BUG-01 QA-123
        Save the ID of the Jira ticket. Refused if the owner has not approved the report.

The format is explained in docs/templates/bug-report.md. This script does not connect to Jira.
"""

import argparse
import re
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that "python scripts/bug_review.py" works

from scripts.case_review import check_files
from scripts.excel_tables import read_table, write_rows
from scripts.srs_review import ID_PATTERN

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FIELDS = [
    "Type", "Priority", "Bug Severity", "Bug Category", "Affects Version/s", "Environment", "Test Type", "Labels",
    "Test Case", "SRS ID", "Impacted Areas", "Report Status", "Jira",
]  # fmt: skip
ALLOWED_VALUES = {
    "Type": ["QA-Bug"],
    "Priority": ["High", "Medium", "Low"],
    "Bug Severity": ["Critical", "High", "Medium", "Low"],
    "Bug Category": ["Functional", "UI", "Security", "Performance", "Accessibility"],
    "Test Type": ["Feature", "Regression"],
    "Report Status": ["Draft", "Approved", "Rejected", "Fixed", "Closed"],
}
# Which status a report must have before it can get the new one.
STATUS_BEFORE = {
    "Approved": ["Draft"],
    "Rejected": ["Draft"],
    "Fixed": ["Approved"],
    "Closed": ["Approved", "Fixed"],
}
SECTIONS = ["Steps to Reproduce", "Actual Result", "Expected Result", "Evidence"]

NO_TICKET = "—"
TITLE = re.compile(r"# (BUG-\d{2,}): \[[^\]]+\]\[[^\]]+\] \S.*")
TICKET_ID = re.compile(r"[A-Z][A-Z0-9_]+-\d+")
PLACEHOLDER = re.compile(r"<(?!br\b)[a-zA-Z][^>]*>")  # text such as <step> that was not filled in


def find_bug_files(root: Path) -> dict[str, Path]:
    """Return every bug report of every app as {bug ID: file}. An ID may be used only once."""
    files = {}
    for file in sorted((root / "docs").glob("*/bugs/*.md")):
        if file.stem in files:
            raise ValueError(f"{file.stem} is used twice. Give one of the reports a new number.")
        files[file.stem] = file
    return files


def read_fields(file: Path) -> dict[str, str]:
    """Return the table "Details" as {field: value}."""
    table = read_table(file)
    if table.columns != ["Field", "Value"]:
        raise ValueError(f'{file.name}: the first table should have the columns "Field" and "Value".')
    return {row["Field"]: row["Value"] for row in table.rows}


def write_field(file: Path, field: str, value: str) -> None:
    """Change one value in the table "Details"."""
    table = read_table(file)
    for row in table.rows:
        if row["Field"] == field:
            row["Value"] = value
    write_rows(file, table)


def read_section(text: str, name: str) -> str:
    """Return the text after a bold name such as **Actual Result:**, up to the next bold name."""
    parts = text.split(f"**{name}:**", maxsplit=1)
    if len(parts) == 1:
        return ""
    return re.split(r"^\*\*", parts[1], maxsplit=1, flags=re.MULTILINE)[0].strip()


def check_test_case(fields: dict[str, str], cases: dict[str, dict]) -> list[str]:
    """The test case exists, names the same requirement, and has failed."""
    case = cases.get(fields["Test Case"])
    if case is None:
        return [f"there is no test case {fields['Test Case']}"]

    errors = []
    bug_ids = re.findall(ID_PATTERN, fields["SRS ID"])
    case_ids = re.findall(ID_PATTERN, case["SRS ID"])
    if not bug_ids:
        errors.append("no SRS ID")
    for srs_id in bug_ids:
        if srs_id not in case_ids:
            errors.append(f"{srs_id} is not an SRS ID of {case['ID']}")
    # Later the bug is fixed and the case passes, so this counts only for a draft.
    if fields["Report Status"] == "Draft" and case["Status"] != "Fail":
        errors.append(f"{case['ID']} did not fail, its status is {case['Status']}")
    return errors


def check_bug(file: Path, cases: dict[str, dict]) -> list[str]:
    """Return everything that is wrong with one bug report."""
    text = file.read_text(encoding="utf-8")
    fields = read_fields(file)
    if list(fields) != FIELDS:
        return [f"the fields should be: {', '.join(FIELDS)}"]

    errors = []
    title = TITLE.fullmatch(text.partition("\n")[0].strip())
    if title is None:
        errors.append('the title should look like "# BUG-01: [Module][Page] What is wrong"')
    elif title.group(1) != file.stem:
        errors.append(f"the title says {title.group(1)}, but the file name says {file.stem}")

    for field, value in fields.items():
        if value == "":
            errors.append(f'"{field}" is empty')
        elif field in ALLOWED_VALUES and value not in ALLOWED_VALUES[field]:
            errors.append(f'"{field}" should be one of: {", ".join(ALLOWED_VALUES[field])}')

    for section in SECTIONS:
        if read_section(text, section) == "":
            errors.append(f'"{section}" is missing or empty')
    if not read_section(text, "Steps to Reproduce").startswith("1. "):
        errors.append('the steps should start with "1. "')

    # Text in `code` or "quotes" may really contain < and >, for example a piece of HTML.
    unquoted_text = re.sub(r'`[^`]*`|"[^"\n]*"', "", text)
    placeholder = PLACEHOLDER.search(unquoted_text)
    if placeholder:
        errors.append(f"{placeholder.group()} was not filled in")

    if fields["Jira"] != NO_TICKET and fields["Report Status"] in ("Draft", "Rejected"):
        errors.append("it has a Jira ticket, but it is not approved")
    return errors + check_test_case(fields, cases)


def check_all(root: Path) -> tuple[dict[str, Path], dict[str, list[str]]]:
    """Check every bug report. Return the files and the errors, both by bug ID."""
    files = find_bug_files(root)
    if not files:
        return {}, {}

    cases = {}
    for table in check_files(root)[0].values():
        for case in table.rows:
            cases[case["ID"]] = case

    errors = {}
    for bug_id, file in files.items():
        errors[bug_id] = check_bug(file, cases)
    return files, errors


def show_check(root: Path) -> int:
    """Print every report and its errors. Return 1 if there is an error."""
    files, errors = check_all(root)
    error_count = 0
    print(f"Bug reports: {len(files)}")
    for bug_id, file in files.items():
        fields = read_fields(file)
        print(f"  {bug_id} ({fields.get('Report Status', '?')}, Jira: {fields.get('Jira', '?')})")
        for error in errors[bug_id]:
            print(f"    Error: {error}")
            error_count = error_count + 1
    print(f"{error_count} errors")
    return 1 if error_count else 0


def find_problems(files: dict[str, Path], errors: dict[str, list[str]], bug_id: str, allowed: list[str]) -> list[str]:
    """Return why this report can't be changed now: it is unknown, it has errors, or it has the wrong status."""
    if bug_id not in files:
        return [f"{bug_id}: there is no such report"]
    if errors[bug_id]:
        return [f"{bug_id}: {error}" for error in errors[bug_id]]
    status = read_fields(files[bug_id])["Report Status"]
    if status not in allowed:
        return [f"{bug_id}: it is {status}, but it should be {' or '.join(allowed)}"]
    return []


def mark(root: Path, decision: str, bug_ids: list[str]) -> None:
    """Write the owner's decision into the reports. Nothing is changed if one of them has a problem."""
    files, errors = check_all(root)
    problems = []
    for bug_id in bug_ids:
        problems.extend(find_problems(files, errors, bug_id, STATUS_BEFORE[decision]))
    if problems:
        raise ValueError("Nothing was changed.\n  " + "\n  ".join(problems))
    for bug_id in bug_ids:
        write_field(files[bug_id], "Report Status", decision)


def save_ticket(root: Path, bug_id: str, ticket_id: str) -> None:
    """Write the ID of the Jira ticket into an approved report."""
    if not TICKET_ID.fullmatch(ticket_id):
        raise ValueError(f"{ticket_id} is not a Jira ID such as QA-123.")
    files, errors = check_all(root)
    problems = find_problems(files, errors, bug_id, ["Approved"])
    if problems:
        raise ValueError("Nothing was changed.\n  " + "\n  ".join(problems))
    old_ticket = read_fields(files[bug_id])["Jira"]
    if old_ticket != NO_TICKET:
        raise ValueError(f"{bug_id} already has the ticket {old_ticket}.")
    write_field(files[bug_id], "Jira", ticket_id)


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Check bug reports and record the owner's decisions.")
    commands = parser.add_subparsers(dest="command")
    mark_parser = commands.add_parser("mark", help="record what the project owner decided")
    mark_parser.add_argument("decision", choices=list(STATUS_BEFORE))
    mark_parser.add_argument("ids", nargs="+", metavar="BUG_ID")
    jira_parser = commands.add_parser("jira", help="save the ID of the Jira ticket")
    jira_parser.add_argument("id", metavar="BUG_ID")
    jira_parser.add_argument("ticket", metavar="JIRA_ID")
    options = parser.parse_args(arguments)

    try:
        if options.command == "mark":
            mark(root, options.decision, options.ids)
            print(f"Marked as {options.decision}: {', '.join(options.ids)}")
        elif options.command == "jira":
            save_ticket(root, options.id, options.ticket)
            print(f"Saved: {options.id} is {options.ticket}")
        else:
            return show_check(root)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
