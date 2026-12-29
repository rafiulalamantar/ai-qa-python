"""Show which SRS requirements still need a review.

    python scripts/srs_review.py
        Compare the SRS with docs/srs-review-status.md. Changes no files.

    python scripts/srs_review.py mark FR-QA1023-PAY-01 API-QA1023-02 --round SRS-R1
        Record that the project owner approved the review of these requirements.
        Add --open if a question about them is still open.

    python scripts/srs_review.py lock docs/srs/SRS_QA-1023_001.md
        Lock an SRS after the owner said "lock". From then on, every change to the file is reported as an error.
        Refused while a requirement is not approved, contains [verify], or a question to the business analyst is open.
        Refused also if the file name, the Jira number and the IDs do not fit together, or if a link in the column Related is wrong.

SRS files: every file in docs/srs/, named SRS_<Jira number>_<001, 002, ...>.md. An ID may exist only once across all of them.
"""

import argparse
import hashlib
import re
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that "python scripts/srs_review.py" works

from scripts.excel_tables import read_table

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ID_PATTERN = r"(?:FR|API|NFR)(?:-[A-Z0-9]+)*-\d+"
# A requirement is a table row that starts with its ID: | FR-AUTH-01 | text | P1 | criteria |
REQUIREMENT_ROW = re.compile(rf"^\|\s*({ID_PATTERN})\s*\|(.*)\|\s*$")

# A locked file is a row in docs/srs-review-status.md: | docs/srs/SRS_QA-1023_001.md | v1.0 | 2026-12-29 | hash |
LOCK_ROW = re.compile(r"^\|\s*(docs/\S+\.md)\s*\|\s*(\S+)\s*\|\s*(\S+)\s*\|\s*(\S+)\s*\|\s*$")

# The name of an SRS file, and the line in the file with the same Jira number: Jira: QA-1023
SRS_NAME = re.compile(r"SRS_([A-Z][A-Z0-9]*-\d+)_\d{3}\.md")
JIRA_LINE = re.compile(r"^Jira: ([A-Z][A-Z0-9]*-\d+)\s*$", re.MULTILINE)

# A link to an older requirement, in the last column of a row: replaces FR-QA1023-PAY-10; extends FR-QA1023-PAY-11, FR-QA1023-PAY-12
LINK = re.compile(rf"(replaces|removes|extends|depends on|conflicts with|duplicates)\s+({ID_PATTERN}(?:\s*,\s*{ID_PATTERN})*)")

REVIEWED = "Reviewed"
OPEN_QUESTION = "Open question"

STATUS_HEADER = """# SRS Review Status

> One row per requirement whose review the project owner approved. An ID that is not listed here is **not reviewed**.
> Written by `python scripts/srs_review.py mark`. Do not edit fingerprints by hand.
> To retire a requirement that was removed from the SRS, delete its row.
> "Reviewed" does not mean "tested": the results are in the test cases, `docs/<app>/test-cases/`.

| SRS ID | SRS version | Fingerprint | Review round | Result |
|---|---|---|---|---|
"""

LOCK_HEADER = """
## Locked SRS files

> A locked SRS never changes. A change comes as a new SRS with new IDs. Written by `python scripts/srs_review.py lock`.

| SRS file | SRS version | Locked on | Fingerprint of the file |
|---|---|---|---|
"""

# A question to the business analyst is finished when it has one of these statuses.
FINISHED_QUESTION = ["Closed", "Removed"]


def find_srs_files(root: Path) -> list[Path]:
    """Return every SRS file in docs/srs/."""
    return sorted((root / "docs" / "srs").glob("*.md"))


def make_fingerprint(text: str) -> str:
    """Return a short hash of the text. Extra spaces are ignored, so re-aligning a table changes nothing."""
    clean_text = " ".join(text.split())
    return hashlib.sha256(clean_text.encode("utf-8")).hexdigest()[:12]


def read_requirements(files: list[Path]) -> dict[str, dict]:
    """Return every requirement as {id: {text, fingerprint, version}}."""
    if not files:
        raise ValueError("There is no SRS yet. Add one to docs/srs/ with prompts/01-write-srs.md.")

    requirements = {}
    for file in files:
        content = file.read_text(encoding="utf-8")
        first_line = content.partition("\n")[0]
        version = re.search(r"v\d+(?:\.\d+)*", first_line)

        for line in content.splitlines():
            row = REQUIREMENT_ROW.match(line)
            if row is None:
                continue
            srs_id = row.group(1)
            text = row.group(2)
            if srs_id in requirements:
                raise ValueError(f"{srs_id} is defined twice (second time in {file.name}). Give one of them a new ID.")
            requirements[srs_id] = {
                "text": text,
                "fingerprint": make_fingerprint(text),
                "version": version.group() if version else "unknown",
                "file": file,
            }

    if not requirements:
        # Without this check, a changed table format would look like "everything was removed".
        raise ValueError("No requirements found in the SRS. Was the table format changed?")
    return requirements


def read_jira_number(file: Path) -> str:
    """Return the Jira number of an SRS file, or "" if it has none."""
    line = JIRA_LINE.search(file.read_text(encoding="utf-8"))
    return line.group(1) if line else ""


def find_name_problems(file: Path, srs_ids: list[str]) -> list[str]:
    """Return what does not fit together: file name, Jira line and IDs.

    Example: SRS_QA-1023_001.md has the line "Jira: QA-1023" and IDs such as FR-QA1023-PAY-01.
    """
    name = SRS_NAME.fullmatch(file.name)
    if name is None:
        return [f"{file.name}: the name should look like SRS_QA-1023_001.md"]
    number = name.group(1)

    problems = []
    if read_jira_number(file) != number:
        problems.append(f'{file.name}: the line "Jira: {number}" is missing')
    code = number.replace("-", "")
    wrong_ids = [srs_id for srs_id in srs_ids if srs_id.split("-")[1] != code]
    if wrong_ids:
        problems.append(f"{file.name}: {code} is missing in {', '.join(wrong_ids)}")
    return problems


def read_links(requirements: dict[str, dict]) -> list[tuple[str, str, str]]:
    """Return every link of the column Related as (new ID, word, old ID), such as ("FR-QA1100-PAY-01", "replaces", "FR-QA1023-PAY-10")."""
    links = []
    for new_id, requirement in requirements.items():
        related_cell = requirement["text"].split("|")[-1]
        for word, old_ids in LINK.findall(related_cell):
            for old_id in re.findall(ID_PATTERN, old_ids):
                links.append((new_id, word, old_id))
    return links


def find_link_problems(requirements: dict[str, dict], file: Path) -> list[str]:
    """Return the links of one SRS file that can't be right."""
    problems = []
    for new_id, word, old_id in read_links(requirements):
        if requirements[new_id]["file"].resolve() != file.resolve():
            continue
        if old_id not in requirements:
            problems.append(f"{new_id} {word} {old_id}, which does not exist")
        elif old_id == new_id:
            problems.append(f"{new_id} {word} itself")
        elif word == "conflicts with":
            problems.append(f"{new_id} conflicts with {old_id}. The business analyst has to decide which one is right")
        elif word in ("replaces", "removes") and requirements[old_id]["file"] == requirements[new_id]["file"]:
            problems.append(f"{new_id} {word} {old_id} of the same file. Correct the old one, because the file is not locked yet")
    return problems


def find_outdated(root: Path, requirements: dict[str, dict], locks: dict[str, dict]) -> dict[str, str]:
    """Return the requirements that are not valid any more, as {old ID: new ID}. Only a locked SRS can replace or remove one."""
    outdated = {}
    for new_id, word, old_id in read_links(requirements):
        file = requirements[new_id]["file"].relative_to(root).as_posix()
        if word in ("replaces", "removes") and file in locks:
            outdated[old_id] = new_id
    return outdated


def read_status(status_file: Path) -> dict[str, dict]:
    """Return the approved reviews as {id: {version, fingerprint, round, result}}."""
    if not status_file.exists():
        return {}

    status = {}
    for line in status_file.read_text(encoding="utf-8").splitlines():
        row = REQUIREMENT_ROW.match(line)
        if row is None:
            continue
        cells = [cell.strip() for cell in row.group(2).split("|")]
        if len(cells) != 4:
            raise ValueError(f"Row {row.group(1)} in {status_file.name} should have 5 columns.")
        version, fingerprint, review_round, result = cells
        status[row.group(1)] = {
            "version": version,
            "fingerprint": fingerprint,
            "round": review_round,
            "result": result,
        }
    return status


def read_locks(status_file: Path) -> dict[str, dict]:
    """Return the locked SRS files as {file: {version, date, fingerprint}}."""
    if not status_file.exists():
        return {}

    locks = {}
    for line in status_file.read_text(encoding="utf-8").splitlines():
        row = LOCK_ROW.match(line)
        if row:
            file, version, locked_on, fingerprint = row.groups()
            locks[file] = {"version": version, "date": locked_on, "fingerprint": fingerprint}
    return locks


def file_fingerprint(file: Path) -> str:
    """Return a short hash of the whole file. Here every change counts, except Windows or Linux line endings."""
    content = file.read_text(encoding="utf-8")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:12]


def find_broken_locks(root: Path, locks: dict[str, dict]) -> list[str]:
    """Return the locked SRS files that were changed, moved or deleted."""
    broken = []
    for file, lock in locks.items():
        path = root / file
        if not path.exists():
            broken.append(f"{file}: the file is missing")
        elif file_fingerprint(path) != lock["fingerprint"]:
            broken.append(f"{file}: changed after it was locked on {lock['date']}")
    return broken


def write_status(status_file: Path, status: dict[str, dict], locks: dict[str, dict]) -> None:
    """Write the status file again, sorted by ID. The locks come after the reviews."""
    rows = []
    for srs_id in sorted(status):
        entry = status[srs_id]
        rows.append(
            f"| {srs_id} | {entry['version']} | {entry['fingerprint']} | {entry['round']} | {entry['result']} |\n"
        )
    if locks:
        rows.append(LOCK_HEADER)
    for file in sorted(locks):
        lock = locks[file]
        rows.append(f"| {file} | {lock['version']} | {lock['date']} | {lock['fingerprint']} |\n")
    status_file.write_text(STATUS_HEADER + "".join(rows), encoding="utf-8")


def compare(requirements: dict[str, dict], status: dict[str, dict]) -> dict[str, list[str]]:
    """Sort every ID into NEW, CHANGED, OPEN, UNCHANGED or REMOVED."""
    groups = {"NEW": [], "CHANGED": [], "OPEN": [], "UNCHANGED": [], "REMOVED": []}
    for srs_id, requirement in requirements.items():
        entry = status.get(srs_id)
        if entry is None:
            groups["NEW"].append(srs_id)
        elif entry["fingerprint"] != requirement["fingerprint"]:
            groups["CHANGED"].append(srs_id)
        elif entry["result"] != REVIEWED:
            groups["OPEN"].append(srs_id)
        else:
            groups["UNCHANGED"].append(srs_id)

    for srs_id in status:
        if srs_id not in requirements:
            groups["REMOVED"].append(srs_id)
    return groups


def find_related(requirements: dict[str, dict], groups: dict[str, list[str]]) -> list[str]:
    """Return unchanged IDs that mention, or are mentioned by, a new, changed or removed requirement."""
    touched = set(groups["NEW"] + groups["CHANGED"] + groups["REMOVED"])
    related = []
    for srs_id in groups["UNCHANGED"]:
        mentioned_ids = set(re.findall(ID_PATTERN, requirements[srs_id]["text"]))
        mentions_touched = bool(mentioned_ids & touched)
        is_mentioned = any(
            srs_id in re.findall(ID_PATTERN, requirements[other]["text"]) for other in touched if other in requirements
        )
        if mentions_touched or is_mentioned:
            related.append(srs_id)
    return related


def find_tests(root: Path, srs_ids: list[str]) -> list[str]:
    """Return the test files that have a srs("<ID>") marker for one of these IDs."""
    found = []
    for test_file in sorted((root / "tests").rglob("test_*.py")):
        marked_ids = re.findall(r'srs\("([^"]+)"\)', test_file.read_text(encoding="utf-8"))
        for srs_id in srs_ids:
            if srs_id in marked_ids:
                found.append(f"{srs_id}: {test_file.relative_to(root).as_posix()}")
    return found


def print_group(title: str, items: list[str]) -> None:
    print(f"{title}: {len(items)}")
    for item in items:
        print(f"  {item}")


def find_all_name_problems(root: Path, requirements: dict[str, dict]) -> list[str]:
    """Return the problems with the names of all SRS files."""
    problems = []
    for file in find_srs_files(root):
        srs_ids = [srs_id for srs_id in requirements if requirements[srs_id]["file"] == file]
        problems.extend(find_name_problems(file, srs_ids))
    return problems


def show_report(root: Path, requirements: dict[str, dict], status: dict[str, dict], locks: dict[str, dict]) -> None:
    """Print what to review, what to recheck and what can be skipped."""
    groups = compare(requirements, status)
    related = find_related(requirements, groups)
    print_group("NEW (review)", groups["NEW"])
    print_group("CHANGED (review again)", groups["CHANGED"])
    print_group("OPEN (question not answered yet)", groups["OPEN"])
    print_group("REMOVED (retire tests, then delete the status row)", groups["REMOVED"])
    print_group("RELATED (unchanged, but linked to an ID above)", related)
    print_group("TESTS to recheck", find_tests(root, groups["CHANGED"] + groups["REMOVED"]))
    print_group("TESTS of RELATED requirements (impacted, recheck too)", find_tests(root, related))
    print_group("NAME problems (correct them before the lock)", find_all_name_problems(root, requirements))
    print_group("LOCKED SRS files", [f"{file} {lock['version']}, {lock['date']}" for file, lock in locks.items()])
    print(f"UNCHANGED (skip, except RELATED): {len(groups['UNCHANGED'])}")


def mark(requirements: dict, status: dict, srs_ids: list[str], review_round: str, result: str) -> None:
    """Add the approved reviews to `status`. Nothing is added if one of the IDs is wrong."""
    unknown_ids = [srs_id for srs_id in srs_ids if srs_id not in requirements]
    if unknown_ids:
        raise ValueError(f"Not in the SRS: {', '.join(unknown_ids)}")
    if not re.fullmatch(r"[\w.-]+", review_round):
        raise ValueError("The round may contain only letters, digits, '.', '_' and '-', for example SRS-R1.")

    for srs_id in srs_ids:
        status[srs_id] = {
            "version": requirements[srs_id]["version"],
            "fingerprint": requirements[srs_id]["fingerprint"],
            "round": review_round,
            "result": result,
        }


def find_open_questions(root: Path, srs_file: Path) -> list[str]:
    """Return the questions to the business analyst about this SRS that are not finished."""
    question_file = root / "docs" / "srs" / "questions" / srs_file.name.replace("SRS_", "QUESTIONS_", 1)
    if not question_file.exists():
        return []

    open_questions = []
    for question in read_table(question_file).rows:
        if question["Status"] not in FINISHED_QUESTION:
            open_questions.append(f"{question['No.']} ({question['Status'] or 'no status'})")
    return open_questions


def lock_srs(root: Path, srs_file: Path, requirements: dict, status: dict, locks: dict) -> str:
    """Add the SRS file to `locks` and return its name. Stops with every reason why it can't be locked yet."""
    if srs_file.resolve() not in [file.resolve() for file in find_srs_files(root)]:
        raise ValueError(f"{srs_file} is not an SRS file in docs/srs/.")
    name = srs_file.resolve().relative_to(root.resolve()).as_posix()
    if name in locks:
        raise ValueError(f"{name} is already locked since {locks[name]['date']}.")

    own_requirements = {}
    for srs_id, requirement in requirements.items():
        if requirement["file"].resolve() == srs_file.resolve():
            own_requirements[srs_id] = requirement
    if not own_requirements:
        raise ValueError(f"{name} has no requirements.")

    approved = compare(own_requirements, status)["UNCHANGED"]
    not_approved = [srs_id for srs_id in own_requirements if srs_id not in approved]
    not_verified = [srs_id for srs_id in own_requirements if "[verify" in own_requirements[srs_id]["text"].lower()]
    open_questions = find_open_questions(root, srs_file)

    reasons = []
    if not_approved:
        reasons.append(f"  Not approved by the owner: {', '.join(not_approved)}")
    if not_verified:
        reasons.append(f"  Still contain [verify]: {', '.join(not_verified)}")
    if open_questions:
        reasons.append(f"  Open questions: {', '.join(open_questions)}")
    for problem in find_name_problems(srs_file, list(own_requirements)):
        reasons.append(f"  Name: {problem}")
    for problem in find_link_problems(requirements, srs_file):
        reasons.append(f"  Related: {problem}")
    if reasons:
        raise ValueError(f"{name} can't be locked yet.\n" + "\n".join(reasons))

    first_requirement = next(iter(own_requirements.values()))
    locks[name] = {
        "version": first_requirement["version"],
        "date": date.today().isoformat(),
        "fingerprint": file_fingerprint(srs_file),
    }
    return name


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Show which SRS requirements still need a review.")
    commands = parser.add_subparsers(dest="command")
    mark_parser = commands.add_parser("mark", help="record reviews that the project owner approved")
    mark_parser.add_argument("ids", nargs="+", metavar="SRS_ID")
    mark_parser.add_argument("--round", required=True, help="review round in docs/ai-review-log.md, e.g. SRS-R1")
    mark_parser.add_argument("--open", action="store_true", help="a question about these IDs is still open")
    lock_parser = commands.add_parser("lock", help='lock an SRS after the project owner said "lock"')
    lock_parser.add_argument("file", help="for example docs/srs/SRS_QA-1023_001.md")
    options = parser.parse_args(arguments)

    status_file = root / "docs" / "srs-review-status.md"
    try:
        locks = read_locks(status_file)
        broken_locks = find_broken_locks(root, locks)
        if broken_locks:
            raise ValueError("A locked SRS must not change. Restore it with Git:\n  " + "\n  ".join(broken_locks))

        requirements = read_requirements(find_srs_files(root))
        status = read_status(status_file)
        if options.command == "mark":
            result = OPEN_QUESTION if options.open else REVIEWED
            mark(requirements, status, options.ids, options.round, result)
            write_status(status_file, status, locks)
            print(f"Marked as '{result}' in round {options.round}: {', '.join(options.ids)}")
        elif options.command == "lock":
            name = lock_srs(root, root / options.file, requirements, status, locks)
            write_status(status_file, status, locks)
            print(f"Locked: {name} {locks[name]['version']}. It never changes from now on.")
        else:
            show_report(root, requirements, status, locks)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Without this, Windows stops at characters such as Bangla letters or arrows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
