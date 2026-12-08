#!/usr/bin/env python3
"""Validate repository and module documentation structure."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REPOSITORY_HEADINGS = [
    "Overview",
    "Technology",
    "Architecture",
    "Entry Points",
    "Configuration",
    "Dependencies",
    "Workflows",
    "Testing",
    "Known Gaps",
    "Sources",
]

MODULE_HEADINGS = [
    "Purpose",
    "Location",
    "Public API",
    "Dependencies",
    "Behavior",
    "Configuration",
    "Testing",
    "Sources",
]


def validate(text: str, kind: str) -> list[str]:
    errors: list[str] = []
    required = REPOSITORY_HEADINGS if kind == "repository" else MODULE_HEADINGS
    for heading in required:
        if not re.search(rf"(?m)^## {re.escape(heading)}\s*$", text):
            errors.append(f"Missing required heading: ## {heading}")
    if not re.search(r"(?m)^# .+\s*$", text):
        errors.append("Missing document title")
    if kind == "module" and "Sources" in required:
        sources_match = re.search(r"(?ms)^## Sources\s*$\n(.*?)(?:^## |\Z)", text)
        if sources_match and not re.search(r"(?m)^- `[^`]+`", sources_match.group(1)):
            errors.append("Sources section should contain repository-relative source records")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Markdown file to validate")
    parser.add_argument(
        "--kind",
        choices=["repository", "module"],
        default="repository",
    )
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2

    errors = validate(path.read_text(encoding="utf-8"), args.kind)
    if errors:
        for error in errors:
            print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Valid {args.kind} documentation: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
