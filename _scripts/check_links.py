#!/usr/bin/env python3
"""List Markdown links that are missing "https://".

Without it, a browser treats "qrz.com/db/W3APL" as a page on this site.
"""

import re
import sys
from pathlib import Path

FOLDERS = ("_posts", "_pages")
SUFFIXES = (".md", ".markdown")

INLINE = re.compile(r"\]\(\s*<?([^)\s>]+)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)")
# Full addresses, email, pages on this site, and Liquid tags are all fine.
GOOD = re.compile(r"(?:[a-z][a-z0-9+.-]*:|/|#|\{\{|\{%)", re.IGNORECASE)


def main():
    paths = [Path(p) for p in sys.argv[1:]] or sorted(
        p for folder in FOLDERS for p in Path(folder).rglob("*") if p.suffix in SUFFIXES
    )
    count = 0
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), start=1):
            for link in INLINE.findall(line) + REFERENCE.findall(line):
                if not GOOD.match(link):
                    count += 1
                    print(f"{path}:{number}: {link} should start with https://")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main())
