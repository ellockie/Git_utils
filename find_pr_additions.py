#!/usr/bin/env python3

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass


@dataclass
class AddedLine:
    filename: str
    line_number: int
    text: str


def run_git_diff(base: str, head: str) -> str:
    command = [
        "git",
        "diff",
        "--unified=0",
        "--no-color",
        f"{base}...{head}",
        "--",
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        print(result.stderr.strip(), file=sys.stderr)
        raise SystemExit(result.returncode)

    return result.stdout


def parse_added_lines(diff: str) -> list[AddedLine]:
    added_lines: list[AddedLine] = []

    current_file: str | None = None
    new_line_number: int | None = None

    hunk_pattern = re.compile(
        r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@"
    )

    for line in diff.splitlines():
        if line.startswith("+++ "):
            filename = line[4:]

            if filename == "/dev/null":
                current_file = None
            elif filename.startswith("b/"):
                current_file = filename[2:]
            else:
                current_file = filename

            continue

        hunk_match = hunk_pattern.match(line)
        if hunk_match:
            new_line_number = int(hunk_match.group(1))
            continue

        if current_file is None or new_line_number is None:
            continue

        if line.startswith("+"):
            added_lines.append(
                AddedLine(
                    filename=current_file,
                    line_number=new_line_number,
                    text=line[1:],
                )
            )
            new_line_number += 1

        elif line.startswith("-"):
            # Removed lines do not advance the new-file line number.
            continue

        elif line.startswith("\\ No newline at end of file"):
            continue

        else:
            # Context line, although --unified=0 normally produces none.
            new_line_number += 1

    return added_lines


def confirm_parameters(args: argparse.Namespace) -> bool:
    print("About to search added lines with these parameters:", file=sys.stderr)
    print(f"  pattern      : {args.pattern}", file=sys.stderr)
    print(f"  base         : {args.base}", file=sys.stderr)
    print(f"  head         : {args.head}", file=sys.stderr)
    print(f"  ignore-case  : {args.ignore_case}", file=sys.stderr)

    if args.yes:
        return True

    try:
        answer = input("Proceed? [Y/n] ").strip().lower()
    except EOFError:
        return False

    return answer in {"", "y", "yes"}


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Find regex occurrences only in lines added by a Git PR."
        )
    )

    parser.add_argument(
        "pattern",
        help="Python regular expression to search for",
    )

    parser.add_argument(
        "--base",
        default="origin/main",
        help="PR base branch or commit; default: origin/main",
    )

    parser.add_argument(
        "--head",
        default="HEAD",
        help="PR head branch or commit; default: HEAD",
    )

    parser.add_argument(
        "-i",
        "--ignore-case",
        action="store_true",
        help="Perform a case-insensitive search",
    )

    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip the confirmation prompt and run immediately",
    )

    args = parser.parse_args()

    flags = re.IGNORECASE if args.ignore_case else 0

    try:
        pattern = re.compile(args.pattern, flags)
    except re.error as error:
        print(f"Invalid regex: {error}", file=sys.stderr)
        return 2

    if not confirm_parameters(args):
        print("Aborted.", file=sys.stderr)
        return 130

    diff = run_git_diff(args.base, args.head)
    added_lines = parse_added_lines(diff)

    use_color = sys.stdout.isatty()
    red = "\033[31m"
    green = "\033[32m"
    yellow = "\033[33m"
    cyan = "\033[36m"
    reset = "\033[0m"

    rows: list[tuple[str, str, str, str, int]] = []

    for added_line in added_lines:
        for match in pattern.finditer(added_line.text):
            text = added_line.text
            visible_len = len(added_line.text)
            if use_color and match.end() > match.start():
                text = (
                    text[: match.start()]
                    + yellow
                    + text[match.start() : match.end()]
                    + reset
                    + text[match.end() :]
                )

            rows.append(
                (
                    added_line.filename,
                    str(added_line.line_number),
                    str(match.start() + 1),
                    text,
                    visible_len,
                )
            )

    if not rows:
        return 1

    file_width = max(len(row[0]) for row in rows)
    line_width = max(len(row[1]) for row in rows)
    col_width = max(len(row[2]) for row in rows)
    text_width = max(row[4] for row in rows)

    loc_width = line_width + 1 + col_width

    border_plain = (
        "+"
        + "-" * (file_width + 2)
        + "+"
        + "-" * (loc_width + 2)
        + "+"
        + "-" * (text_width + 2)
        + "+"
    )
    border = f"{cyan}{border_plain}{reset}" if use_color else border_plain

    print(border)
    for filename, line_number, column, text, visible_len in rows:
        name_pad = " " * (file_width - len(filename))
        text_pad = " " * (text_width - visible_len)
        name = f"{red}{filename}{reset}" if use_color else filename
        bar = f"{cyan}|{reset}" if use_color else "|"
        loc = f"{line_number:>{line_width}}:{column:>{col_width}}"
        if use_color:
            loc = f"{green}{loc}{reset}"
        print(
            f"{bar} {name}{name_pad} {bar} "
            f"{loc} {bar} "
            f"{text}{text_pad} {bar}"
        )
    print(border)

    count = len(rows)
    print(f"{count} match{'es' if count != 1 else ''} found.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())