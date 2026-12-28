"""Show which SRS requirements still need a review.

    python scripts/srs_review.py
        Compare the SRS with docs/srs-review-status.md. Changes no files.

    python scripts/srs_review.py mark FR-AUTH-01 API-02 --round SRS-R1
        Record that the project owner approved the review of these requirements.
        Add --open if a question about them is still open.

SRS files: every file in docs/srs/, one per app (and docs/srs.md, if a project has only one). An ID may exist only once across all of them.
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ID_PATTERN = r"(?:FR|API|NFR)(?:-[A-Z0-9]+)*-\d+"
# A requirement is a table row that starts with its ID: | FR-AUTH-01 | text | P1 | criteria |
REQUIREMENT_ROW = re.compile(rf"^\|\s*({ID_PATTERN})\s*\|(.*)\|\s*$")

REVIEWED = "Reviewed"
OPEN_QUESTION = "Open question"

STATUS_HEADER = """# SRS Review Status

> One row per requirement whose review the project owner approved. An ID that is not listed here is **not reviewed**.
> Written by `python scripts/srs_review.py mark`. Do not edit fingerprints by hand.
> To retire a requirement that was removed from the SRS, delete its row.
> "Reviewed" does not mean "tested": test status is in the test plan of each app, `docs/<app>/test-plan.md`.

| SRS ID | SRS version | Fingerprint | Review round | Result |
|---|---|---|---|---|
"""


def find_srs_files(root: Path) -> list[Path]:
    """Return docs/srs.md, if it exists, and every SRS file in docs/srs/."""
    main_file = root / "docs" / "srs.md"
    extra_files = sorted((root / "docs" / "srs").glob("*.md"))
    if not main_file.exists():
        return extra_files  # the usual case: one file per app in docs/srs/
    return [main_file] + extra_files


def make_fingerprint(text: str) -> str:
    """Return a short hash of the text. Extra spaces are ignored, so re-aligning a table changes nothing."""
    clean_text = " ".join(text.split())
    return hashlib.sha256(clean_text.encode("utf-8")).hexdigest()[:12]


def read_requirements(files: list[Path]) -> dict[str, dict]:
    """Return every requirement as {id: {text, fingerprint, version}}."""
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
            }

    if not requirements:
        # Without this check, a changed table format would look like "everything was removed".
        raise ValueError("No requirements found in the SRS. Was the table format changed?")
    return requirements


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


def write_status(status_file: Path, status: dict[str, dict]) -> None:
    """Write the status file again, sorted by ID."""
    rows = []
    for srs_id in sorted(status):
        entry = status[srs_id]
        rows.append(
            f"| {srs_id} | {entry['version']} | {entry['fingerprint']} | {entry['round']} | {entry['result']} |\n"
        )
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


def show_report(root: Path, requirements: dict[str, dict], status: dict[str, dict]) -> None:
    """Print what to review, what to recheck and what can be skipped."""
    groups = compare(requirements, status)
    print_group("NEW (review)", groups["NEW"])
    print_group("CHANGED (review again)", groups["CHANGED"])
    print_group("OPEN (question not answered yet)", groups["OPEN"])
    print_group("REMOVED (retire tests, then delete the status row)", groups["REMOVED"])
    print_group("RELATED (unchanged, but linked to an ID above)", find_related(requirements, groups))
    print_group("TESTS to recheck", find_tests(root, groups["CHANGED"] + groups["REMOVED"]))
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


def main(arguments: list[str] | None = None, root: Path = PROJECT_ROOT) -> int:
    parser = argparse.ArgumentParser(description="Show which SRS requirements still need a review.")
    commands = parser.add_subparsers(dest="command")
    mark_parser = commands.add_parser("mark", help="record reviews that the project owner approved")
    mark_parser.add_argument("ids", nargs="+", metavar="SRS_ID")
    mark_parser.add_argument("--round", required=True, help="review round in docs/ai-review-log.md, e.g. SRS-R1")
    mark_parser.add_argument("--open", action="store_true", help="a question about these IDs is still open")
    options = parser.parse_args(arguments)

    status_file = root / "docs" / "srs-review-status.md"
    try:
        requirements = read_requirements(find_srs_files(root))
        status = read_status(status_file)
        if options.command == "mark":
            result = OPEN_QUESTION if options.open else REVIEWED
            mark(requirements, status, options.ids, options.round, result)
            write_status(status_file, status)
            print(f"Marked as '{result}' in round {options.round}: {', '.join(options.ids)}")
        else:
            show_report(root, requirements, status)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
