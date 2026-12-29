"""Show what a new SRS or change request (CR) means for the older requirements, test cases and automated tests.

    python scripts/regression.py plan QA-1100_001
        What to retire, what to run again and which command runs the automated tests. Works before the lock too, as a preview.

    python scripts/regression.py current
        Which requirements are valid today, and which were replaced. Fails if a test still belongs to a replaced requirement.

Changes no files. It knows only the links in the column Related of the SRS: replaces, removes, extends, depends on.
"""

import argparse
import re
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that "python scripts/regression.py" works

from scripts.case_review import check_files, load_requirements
from scripts.settings import read_settings
from scripts.srs_review import ID_PATTERN, find_link_problems, find_tests, print_group, read_links, read_locks

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def read_cases(root: Path) -> list[dict[str, str]]:
    """Return the test cases of all apps, the most important first."""
    tables, _ = check_files(root)
    priorities = read_settings(root).priorities
    cases = [case for table in tables.values() for case in table.rows if case["Priority"] in priorities]
    return sorted(cases, key=lambda case: priorities.index(case["Priority"]))


def names_one_of(cell: str, srs_ids: set[str]) -> bool:
    """True if the cell of a test case contains one of these requirement IDs."""
    return bool(set(re.findall(ID_PATTERN, cell)) & srs_ids)


def describe(case: dict[str, str]) -> str:
    return f"{case['ID']} ({case['Priority']}): {case['Name']}"


def show_plan(root: Path, key: str) -> None:
    """Print the impact of one SRS file on everything that is older."""
    requirements = load_requirements(root)
    srs_file = root / "docs" / "srs" / f"SRS_{key}.md"
    if not srs_file.exists():
        raise ValueError(f"There is no docs/srs/SRS_{key}.md.")

    # Links from this file to other files. Links inside the file are not a regression.
    links = []
    for new_id, word, old_id in read_links(requirements):
        if requirements[new_id]["file"] == srs_file and old_id in requirements and requirements[old_id]["file"] != srs_file:
            links.append((new_id, word, old_id))
    replaced = {old_id for _, word, old_id in links if word in ("replaces", "removes")}
    affected = {old_id for _, _, old_id in links} - replaced

    cases = read_cases(root)
    to_decide = [case for case in cases if case["Review"] in ("Draft", "Approved") and names_one_of(case["SRS ID"], replaced)]
    to_repeat = []
    for case in cases:
        is_impacted = names_one_of(case["SRS ID"], affected) or names_one_of(case["Impacted Areas"], affected | replaced)
        if case["Review"] == "Approved" and is_impacted and case not in to_decide:
            to_repeat.append(case)

    # The automated tests of the cases to repeat belong to the regression too.
    ids_to_repeat = set(affected)
    for case in to_repeat:
        ids_to_repeat.update(re.findall(ID_PATTERN, case["SRS ID"]))
    tests_to_repeat = find_tests(root, sorted(ids_to_repeat - replaced))

    is_locked = srs_file.relative_to(root).as_posix() in read_locks(root / "docs" / "srs-review-status.md")
    print(f"SRS_{key}: {'locked' if is_locked else 'PREVIEW, it is not locked yet'}")
    print_group("LINKS to older requirements", [" ".join(link) for link in links])
    print_group("LINK problems (correct them before the lock)", find_link_problems(requirements, srs_file))
    print_group("TEST CASES to retire or change (the owner decides)", [describe(case) for case in to_decide])
    print_group("AUTOMATED TESTS to delete or change (the owner decides)", find_tests(root, sorted(replaced)))
    print_group("TEST CASES to run again", [describe(case) for case in to_repeat])
    print_group("AUTOMATED TESTS to run again", tests_to_repeat)
    if tests_to_repeat:
        files = sorted({line.split(": ")[1] for line in tests_to_repeat})
        print(f"  python -m pytest {' '.join(files)}")
    if not links:
        print("No links. Is the column Related filled in? /review-srs suggests the links, and the owner confirms them.")


def show_current(root: Path) -> int:
    """Print the valid and the replaced requirements. Return 1 if something still tests a replaced one."""
    requirements = load_requirements(root)
    locks = read_locks(root / "docs" / "srs-review-status.md")

    valid = []
    outdated = {}
    for srs_id, requirement in requirements.items():
        if requirement["replaced_by"]:
            outdated[srs_id] = requirement["replaced_by"]
        elif requirement["name"] in locks:
            title = requirement["text"].split("|")[0].strip()
            valid.append(f"{srs_id}: {title}")

    old_ids = set(outdated)
    old_cases = []
    for case in read_cases(root):
        if case["Review"] in ("Draft", "Approved") and names_one_of(case["SRS ID"], old_ids):
            old_cases.append(describe(case))
    old_tests = find_tests(root, sorted(old_ids))

    print_group("VALID requirements (from locked SRS files)", valid)
    print_group("REPLACED requirements", [f"{old_id} -> {new_id}" for old_id, new_id in outdated.items()])
    print_group("TEST CASES of replaced requirements (retire or change them)", old_cases)
    print_group("AUTOMATED TESTS of replaced requirements (delete or change them)", old_tests)
    return 1 if old_cases or old_tests else 0


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Show the impact of a new SRS or change request.")
    commands = parser.add_subparsers(dest="command", required=True)
    plan_parser = commands.add_parser("plan", help="what to retire and what to run again")
    plan_parser.add_argument("key", help="Jira number and number of the SRS, such as QA-1100_001")
    commands.add_parser("current", help="which requirements are valid today")
    options = parser.parse_args(arguments)

    try:
        if options.command == "plan":
            show_plan(root, options.key)
            return 0
        return show_current(root)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
