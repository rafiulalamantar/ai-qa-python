"""Choose which manual test cases may be run, and save their results.

    python scripts/case_run.py list bank transfer
        Show the cases to run: approved, without errors, and not passed yet. Add --all to run passed cases again.
        "transfer" can also be a Jira number, such as QA-1023.
        Shows also which cases are left out, and why. Changes no files.

    python scripts/case_run.py result TC-QA1023-05-01 Fail --actual "4. No toast is shown" --by MCP
        Save one result in the test case and in docs/test-run-log.md. Refused if the case may not be run.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that "python scripts/case_run.py" works

from scripts.case_review import check_files
from scripts.excel_tables import to_markdown_text, write_rows
from scripts.settings import read_settings

PROJECT_ROOT = Path(__file__).resolve().parent.parent

LOG_HEADER = """# Test Run Log

> Every run of a manual test case, oldest first. Written by `python scripts/case_run.py result`. The test case itself shows only its last
> result.

| Date | Test case | Result | Actual result | Run by |
|---|---|---|---|---|
"""


def why_not(case: dict[str, str], errors: list[str]) -> str:
    """Return why this case may not be run, or "" if it may."""
    if case["Review"] != "Approved":
        return f"it is {case['Review']}, not Approved"
    if errors:
        return "; ".join(errors)
    if case["Automation"].startswith("Only:"):
        return f"it can only be automated ({case['Automation'].removeprefix('Only:').strip()})"
    return ""


def belongs_to(file: Path, area: str | None) -> bool:
    """True if this file is about the area or the Jira number. TC_QA-1023_001_transfer.md is about both."""
    if area is None:
        return True
    return area.lower() in file.stem.lower().split("_")


def show_list(root: Path, app: str, area: str | None, include_passed: bool) -> None:
    """Print the cases to run, the most important first, and the cases that are left out."""
    priorities = read_settings(root).priorities
    tables, errors = check_files(root)
    to_run = []
    left_out = []
    for file, table in tables.items():
        if file.parent.parent.name != app or not belongs_to(file, area):
            continue
        file_errors = errors[file.relative_to(root).as_posix()]
        for case in table.rows:
            reason = why_not(case, file_errors + errors[case["ID"]])
            if not reason and case["Status"] == "Pass" and not include_passed:
                reason = "it passed already (use --all to run it again)"
            if reason:
                left_out.append(f"{case['ID']}: {reason}")
            else:
                to_run.append(case)

    if not to_run and not left_out:
        raise ValueError(f"There are no test cases for {app} {area or ''}".strip() + ".")
    print(f"To run: {len(to_run)}")
    for case in sorted(to_run, key=lambda case: priorities.index(case["Priority"])):
        print(f"  {case['ID']} ({case['Priority']}, {case['Status']}): {case['Name']}")
    print(f"Left out: {len(left_out)}")
    for line in left_out:
        print(f"  {line}")


def save_result(root: Path, case_id: str, result: str, actual: str, run_by: str) -> None:
    """Write the result into the test case and add a line to the log."""
    results = [name for name in read_settings(root).results if name != "Not Run"]
    if result not in results:
        raise ValueError(f"The result should be one of: {', '.join(results)}")
    actual = to_markdown_text(actual)
    if actual == "":
        raise ValueError("Say what was really seen: --actual can't be empty.")

    tables, errors = check_files(root)
    for file, table in tables.items():
        for case in table.rows:
            if case["ID"] != case_id:
                continue
            reason = why_not(case, errors[file.relative_to(root).as_posix()] + errors[case_id])
            if reason:
                raise ValueError(f"{case_id}: no result saved, because {reason}.")
            case["Status"] = result
            case["Actual Result"] = actual
            write_rows(file, table)
            add_to_log(root, [date.today().isoformat(), case_id, result, actual, to_markdown_text(run_by)])
            return
    raise ValueError(f"There is no test case {case_id}.")


def add_to_log(root: Path, cells: list[str]) -> None:
    """Add one line at the end of the log."""
    log_file = root / "docs" / "test-run-log.md"
    if not log_file.exists():
        log_file.write_text(LOG_HEADER, encoding="utf-8")
    with log_file.open("a", encoding="utf-8") as log:
        log.write("| " + " | ".join(cells) + " |\n")


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Choose the manual test cases to run and save their results.")
    commands = parser.add_subparsers(dest="command", required=True)
    list_parser = commands.add_parser("list", help="show which cases may be run")
    list_parser.add_argument("app", help="for example bank")
    list_parser.add_argument("area", nargs="?", help="for example transfer or QA-1023; without it: all areas")
    list_parser.add_argument("--all", action="store_true", help="also cases that passed already")
    result_parser = commands.add_parser("result", help="save the result of one case")
    result_parser.add_argument("id", metavar="TEST_CASE_ID")
    result_parser.add_argument("result", help="one of the test results in docs/settings.md, for example Pass")
    result_parser.add_argument("--actual", required=True, help="what was really seen")
    result_parser.add_argument("--by", default="MCP", help="who ran it, for example MCP or a name")
    options = parser.parse_args(arguments)

    try:
        if options.command == "list":
            show_list(root, options.app, options.area, options.all)
        else:
            save_result(root, options.id, options.result, options.actual, options.by)
            print(f"Saved: {options.id} {options.result}")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
