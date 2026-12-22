#!/usr/bin/env python3
"""Check that each post's date matches its filename and uses the right UTC offset."""

import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SITE_ZONE = ZoneInfo("America/New_York")
DATE_LINE = re.compile(r"^date: *(.+?) *$", re.MULTILINE)


def check(path):
    """Return a description of the problem, or None if the date is fine."""
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    match = DATE_LINE.search(parts[1]) if len(parts) == 3 else None
    if not match:
        return "no date in the front matter"
    try:
        date = datetime.strptime(match[1], "%Y-%m-%d %H:%M:%S %z")
    except ValueError:
        return f"date '{match[1]}' should look like 2026-11-05 17:30:00 -0500"
    if not path.name.startswith(f"{date:%Y-%m-%d}-"):
        return f"date {date:%Y-%m-%d} does not match the filename"
    expected = date.replace(tzinfo=SITE_ZONE)
    if date.utcoffset() != expected.utcoffset():
        return f"UTC offset is {date:%z} but should be {expected:%z} on {date:%Y-%m-%d}"
    return None


def main():
    paths = [Path(p) for p in sys.argv[1:]] or sorted(Path("_posts").rglob("*.md"))
    problems = [(path, problem) for path in paths for problem in [check(path)] if problem]
    for path, problem in problems:
        print(f"{path}: {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
