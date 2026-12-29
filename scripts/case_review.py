"""Check the manual test cases, and record what the project owner decided about them.

    python scripts/case_review.py
        Check every file in docs/<app>/test-cases/. Changes no files.

    python scripts/case_review.py mark Approved TC-QA1023-05-01 TC-QA1023-05-02
        Record the owner's decision: Approved, Rejected or Retired. Refused if a case has an error.
        "mark Draft" is for a case that was changed. It also clears the old result.

The text of an approved case is remembered as a fingerprint in docs/test-case-review-status.md. If somebody changes the case later,
the check reports it. The columns are explained in docs/templates/test-case.md.
The values of your company, such as columns, priorities and results, are in docs/settings.md.
"""

import argparse
import re
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that "python scripts/case_review.py" works

from scripts.excel_tables import Table, read_table, write_rows
from scripts.settings import Settings, read_settings
from scripts.srs_review import (
    ID_PATTERN,
    find_broken_locks,
    find_outdated,
    find_srs_files,
    make_fingerprint,
    read_locks,
    read_requirements,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# These columns change after the approval, so they are not part of the fingerprint.
RESULT_COLUMNS = ["Status", "Actual Result", "Review", "Automation"]

CASE_ID = re.compile(r"TC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{2,}")
SRS_LINE = re.compile(r"^SRS: (docs/srs/\S+\.md), version (v[\d.]+)\s*$", re.MULTILINE)
REVIEWS = ["Draft", "Approved", "Rejected", "Retired"]
AUTOMATION = re.compile(r"No|(Yes|Only): \S.*")

STATUS_HEADER = """# Test Case Review Status

> One row per test case that the project owner decided about. Written by `python scripts/case_review.py mark`. Do not edit it by hand.

| Test case | Decision | Decided on | Fingerprint |
|---|---|---|---|
"""


def find_case_files(root: Path) -> list[Path]:
    """Return every test case file of every app."""
    return sorted((root / "docs").glob("*/test-cases/*.md"))


def case_fingerprint(case: dict[str, str]) -> str:
    """Return a short hash of the text that the owner approves."""
    texts = [case[column] for column in case if column not in RESULT_COLUMNS]
    return make_fingerprint(" | ".join(texts))


def read_decisions(root: Path) -> dict[str, dict]:
    """Return the owner's decisions as {test case ID: {decision, date, fingerprint}}."""
    status_file = root / "docs" / "test-case-review-status.md"
    if not status_file.exists():
        return {}

    decisions = {}
    for row in read_table(status_file).rows:
        decisions[row["Test case"]] = {
            "decision": row["Decision"],
            "date": row["Decided on"],
            "fingerprint": row["Fingerprint"],
        }
    return decisions


def write_decisions(root: Path, decisions: dict[str, dict]) -> None:
    """Write the status file again, sorted by test case ID."""
    rows = []
    for case_id in sorted(decisions):
        entry = decisions[case_id]
        rows.append(f"| {case_id} | {entry['decision']} | {entry['date']} | {entry['fingerprint']} |\n")
    status_file = root / "docs" / "test-case-review-status.md"
    status_file.write_text(STATUS_HEADER + "".join(rows), encoding="utf-8")


# ---------- Checks of one test case ----------


def split_lines(cell: str) -> list[str]:
    """Return the lines of a cell. A new line is written as <br>."""
    return [line.strip() for line in re.split(r"<br\s*/?>", cell) if line.strip()]


def check_steps(case: dict[str, str], vague_words: list[str]) -> list[str]:
    """Steps are numbered 1, 2, 3, and every expected result belongs to one of them."""
    errors = []
    steps = split_lines(case["Steps"])
    for number, step in enumerate(steps, start=1):
        if not step.startswith(f"{number}. "):
            errors.append(f'step {number} should start with "{number}. "')

    results = split_lines(case["Expected Result"])
    if results and not re.match(r"\d+\. ", results[0]):
        errors.append("the expected result should start with the number of its step")
    for result in results:
        number = re.match(r"(\d+)\. ", result)
        if number and int(number.group(1)) not in range(1, len(steps) + 1):
            errors.append(f"the expected result names step {number.group(1)}, which does not exist")

    text = re.sub(r'"[^"]*"|`[^`]*`', "", case["Expected Result"]).lower()
    for word in vague_words:
        if word in text:
            errors.append(f'the expected result is not exact: "{word}"')
    return errors


def get_priority(requirement: dict, priorities: list[str]) -> str:
    """Return the priority of a requirement, such as P1, or "" if the SRS gives none."""
    for cell in requirement["text"].split("|"):
        if cell.strip() in priorities:
            return cell.strip()
    return ""


def check_requirements(
    case: dict[str, str], srs_file: str, requirements: dict[str, dict], priorities: list[str]
) -> list[str]:
    """The SRS IDs exist, belong to the SRS of this file, and have the same priority."""
    errors = []
    srs_ids = re.findall(ID_PATTERN, case["SRS ID"])
    if not srs_ids:
        errors.append("no SRS ID")

    srs_priorities = []
    for srs_id in srs_ids:
        if srs_id not in requirements:
            errors.append(f"{srs_id} is not in the SRS")
        elif requirements[srs_id]["name"] != srs_file:
            errors.append(f"{srs_id} is not in {srs_file}")
        elif get_priority(requirements[srs_id], priorities):
            srs_priorities.append(get_priority(requirements[srs_id], priorities))
    # With several requirements, the most important one counts. It comes first in the settings.
    if srs_priorities:
        highest = min(srs_priorities, key=priorities.index)
        if case["Priority"] != highest:
            errors.append(f"priority {case['Priority']}, but the SRS says {highest}")

    # A change request replaced the requirement, so the case would test a rule that is not valid any more.
    if case["Review"] in ("Draft", "Approved"):
        for srs_id in srs_ids:
            if srs_id in requirements and requirements[srs_id].get("replaced_by"):
                errors.append(f"{srs_id} was replaced by {requirements[srs_id]['replaced_by']}: retire or change the case")

    for srs_id in re.findall(ID_PATTERN, case["Impacted Areas"]):
        if srs_id not in requirements:
            errors.append(f"impacted area {srs_id} is not in the SRS")
    return errors


def check_case(
    case: dict[str, str], srs_file: str, requirements: dict[str, dict], decisions: dict, settings: Settings
) -> list[str]:
    """Return everything that is wrong with one test case."""
    errors = []
    if not CASE_ID.fullmatch(case["ID"]):
        errors.append("the ID should look like TC-QA1023-05-01")
    for column in settings.columns:
        if case[column] == "" and column != "Actual Result":
            errors.append(f'"{column}" is empty')
    if case["Priority"] not in settings.priorities:
        errors.append(f"the priority should be one of: {', '.join(settings.priorities)}")
    if case["Status"] not in settings.results:
        errors.append(f"the status should be one of: {', '.join(settings.results)}")
    if case["Review"] not in REVIEWS:
        errors.append(f"the review should be one of: {', '.join(REVIEWS)}")
    if not AUTOMATION.fullmatch(case["Automation"]):
        errors.append('the automation should be "No", "Yes: <test name>" or "Only: <reason>"')

    if case["Status"] not in ("Not Run", "Pass") and case["Actual Result"] == "":
        errors.append(f"{case['Status']} needs an actual result")
    if case["Status"] != "Not Run" and case["Review"] in ("Draft", "Rejected"):
        errors.append("it has a result, but it is not approved")

    decision = decisions.get(case["ID"])
    if case["Review"] != "Draft" and (decision is None or decision["decision"] != case["Review"]):
        errors.append(f'"{case["Review"]}" was not recorded as a decision of the owner')
    elif case["Review"] == "Approved" and decision["fingerprint"] != case_fingerprint(case):
        errors.append("changed after the approval, so it has to be reviewed again (mark Draft)")

    errors.extend(check_steps(case, settings.vague_words))
    errors.extend(check_requirements(case, srs_file, requirements, settings.priorities))
    return errors


# ---------- Checks of a file ----------


def check_srs_line(file: Path, locks: dict[str, dict]) -> tuple[str, list[str]]:
    """Return the SRS that the file names, and what is wrong with it. The SRS has to be locked."""
    line = SRS_LINE.search(file.read_text(encoding="utf-8"))
    if line is None:
        return "", ['the line "SRS: docs/srs/SRS_<key>.md, version v1.0" is missing']

    srs_file, version = line.groups()
    # SRS_QA-1023_001.md belongs to TC_QA-1023_001_transfer.md
    name_start = Path(srs_file).stem.replace("SRS_", "TC_", 1) + "_"
    if not file.name.startswith(name_start):
        return srs_file, [f"the file name should start with {name_start}"]
    if srs_file not in locks:
        return srs_file, [f"{srs_file} is not locked"]
    if locks[srs_file]["version"] != version:
        return srs_file, [f"{srs_file} was locked as {locks[srs_file]['version']}, not {version}"]
    return srs_file, []


def load_requirements(root: Path) -> dict[str, dict]:
    """Return all requirements, each with the name of its SRS file and the ID that replaced it, or ""."""
    requirements = read_requirements(find_srs_files(root))
    outdated = find_outdated(root, requirements, read_locks(root / "docs" / "srs-review-status.md"))
    for srs_id, requirement in requirements.items():
        requirement["name"] = requirement["file"].relative_to(root).as_posix()
        requirement["replaced_by"] = outdated.get(srs_id, "")
    return requirements


def check_files(root: Path) -> tuple[dict[Path, Table], dict[str, list[str]]]:
    """Check every file. Return the tables, and the errors as {file name or test case ID: errors}."""
    locks = read_locks(root / "docs" / "srs-review-status.md")
    broken_locks = find_broken_locks(root, locks)
    if broken_locks:
        raise ValueError("A locked SRS was changed. Restore it with Git:\n  " + "\n  ".join(broken_locks))
    settings = read_settings(root)
    requirements = load_requirements(root)
    decisions = read_decisions(root)

    tables = {}
    errors = {}
    for file in find_case_files(root):
        name = file.relative_to(root).as_posix()
        table = read_table(file)
        if table.columns != settings.columns:
            raise ValueError(f"{name}: docs/settings.md says that the columns are: {', '.join(settings.columns)}")
        tables[file] = table

        srs_file, errors[name] = check_srs_line(file, locks)
        for case in table.rows:
            if case["ID"] in errors:
                errors[case["ID"]].append("the ID is used twice")
            else:
                errors[case["ID"]] = check_case(case, srs_file, requirements, decisions, settings)
    return tables, errors


def find_uncovered(root: Path, tables: dict[Path, Table]) -> list[str]:
    """Return the most important requirements without a test case, for every SRS that already has test cases."""
    priorities = read_settings(root).priorities
    covered = set()
    srs_files = set()
    for file, table in tables.items():
        line = SRS_LINE.search(file.read_text(encoding="utf-8"))
        if line:
            srs_files.add(line.group(1))
        for case in table.rows:
            if case["Review"] not in ("Rejected", "Retired"):
                covered.update(re.findall(ID_PATTERN, case["SRS ID"]))

    uncovered = []
    for srs_id, requirement in load_requirements(root).items():
        if requirement["replaced_by"]:
            continue
        if requirement["name"] in srs_files and get_priority(requirement, priorities) == priorities[0] and srs_id not in covered:
            uncovered.append(srs_id)
    return uncovered


# ---------- Commands ----------


def print_errors(errors: dict[str, list[str]]) -> int:
    """Print all errors and return how many there are."""
    count = 0
    for name, texts in errors.items():
        for text in texts:
            print(f"  {name}: {text}")
            count = count + 1
    return count


def show_check(root: Path) -> int:
    """Check all files and print the result. Return 1 if there is an error."""
    tables, errors = check_files(root)
    for file, table in tables.items():
        reviews = [case["Review"] for case in table.rows]
        counts = [f"{reviews.count(review)} {review}" for review in REVIEWS if review in reviews]
        print(f"{file.relative_to(root).as_posix()}: {len(table.rows)} test cases ({', '.join(counts) or 'empty'})")

    uncovered = find_uncovered(root, tables)
    print(f"{read_settings(root).priorities[0]} requirements without a test case: {len(uncovered)}")
    for srs_id in uncovered:
        print(f"  {srs_id}")
    print("Errors:")
    error_count = print_errors(errors)
    print(f"{error_count} errors")
    return 1 if error_count else 0


def mark(root: Path, decision: str, case_ids: list[str]) -> None:
    """Write the owner's decision into the test cases. Nothing is changed if one of the cases has a problem."""
    tables, errors = check_files(root)
    cases = {}
    for file, table in tables.items():
        for case in table.rows:
            cases[case["ID"]] = (file, case)

    unknown_ids = [case_id for case_id in case_ids if case_id not in cases]
    if unknown_ids:
        raise ValueError(f"There is no test case {', '.join(unknown_ids)}. Nothing was changed.")

    if decision == "Approved":
        problems = {}
        for case_id in case_ids:
            file, case = cases[case_id]
            if case["Review"] != "Draft":
                problems[case_id] = [f"it is {case['Review']}. Only a Draft can be approved"]
                continue
            name = file.relative_to(root).as_posix()
            problems[name] = errors[name]
            problems[case_id] = errors[case_id]
        lines = [f"  {name}: {text}" for name, texts in problems.items() for text in texts]
        if lines:
            raise ValueError("Not approved, because of these errors. Nothing was changed.\n" + "\n".join(lines))

    decisions = read_decisions(root)
    for case_id in case_ids:
        case = cases[case_id][1]
        case["Review"] = decision
        if decision == "Draft":
            case["Status"] = "Not Run"
            case["Actual Result"] = ""
            decisions.pop(case_id, None)
        else:
            decisions[case_id] = {
                "decision": decision,
                "date": date.today().isoformat(),
                "fingerprint": case_fingerprint(case),
            }

    for file in {cases[case_id][0] for case_id in case_ids}:
        write_rows(file, tables[file])
    write_decisions(root, decisions)


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Check manual test cases and record the owner's decisions.")
    commands = parser.add_subparsers(dest="command")
    mark_parser = commands.add_parser("mark", help="record what the project owner decided")
    mark_parser.add_argument("decision", choices=REVIEWS)
    mark_parser.add_argument("ids", nargs="+", metavar="TEST_CASE_ID")
    options = parser.parse_args(arguments)

    try:
        if options.command == "mark":
            mark(root, options.decision, options.ids)
            print(f"Marked as {options.decision}: {', '.join(options.ids)}")
            return 0
        return show_check(root)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
