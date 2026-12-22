#!/usr/bin/env python3
"""List stray invisible spaces in posts and pages, or remove them with --fix.

A non-breaking space between a number and its unit ("147.135 MHz") is kept,
since it stops the two from being split across lines.
"""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_FOLDERS = ("_posts", "_pages")
SUFFIXES = (".md", ".markdown")

NBSP = "\u00a0"
# Look like a space: NBSP, figure space, narrow NBSP.
WIDE = NBSP + "\u2007\u202f"
# Take up no room at all: zero-width space, byte order mark.
ZERO_WIDTH = "\u200b\ufeff"

UNITS = r"[kMGT]?Hz|dB[a-z]*|[mkc]?m|meters?|miles?|mi|feet|foot|ft|inch(?:es)?|[mk]?W|watts?|[mk]?V|volts?|mA|amps?"
NUMBER_AND_UNIT = re.compile(rf"(?<=\d){NBSP}(?=(?:{UNITS})\b)", re.IGNORECASE)
STRAY = re.compile(f"[{WIDE}{ZERO_WIDTH}]")
PLACEHOLDER = "\ue000"


def hide_kept(line):
    """Swap the NBSPs worth keeping for a placeholder of the same length."""
    return NUMBER_AND_UNIT.sub(PLACEHOLDER, line)


def fix_line(line):
    """Return the line with stray invisible spaces removed."""
    line = re.sub(f"[{ZERO_WIDTH}]", "", hide_kept(line))
    if line.startswith("|"):
        # Table row: swap one for one so the columns stay lined up.
        line = re.sub(f"[{WIDE}]", " ", line)
    else:
        line = re.sub(f"[{WIDE}]+$", "", line)
        line = re.sub(f" *[{WIDE}][ {WIDE}]*", " ", line)
    return line.replace(PLACEHOLDER, NBSP)


def find_files(paths):
    for path in map(Path, paths):
        if path.is_dir():
            yield from sorted(p for p in path.rglob("*") if p.suffix in SUFFIXES)
        else:
            yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="remove the stray spaces instead of only listing them")
    parser.add_argument("paths", nargs="*", default=DEFAULT_FOLDERS, help="files or folders (default: _posts _pages)")
    args = parser.parse_args()

    count = 0
    for path in find_files(args.paths):
        lines = path.read_text(encoding="utf-8").split("\n")
        found = 0
        for number, line in enumerate(lines, start=1):
            shown = hide_kept(line).replace(PLACEHOLDER, " ")
            for match in STRAY.finditer(shown):
                found += 1
                context = STRAY.sub("[*]", shown[max(0, match.start() - 25) : match.end() + 25])
                print(f"{path}:{number}:{match.start() + 1}: U+{ord(match[0]):04X} {context.strip()}")
        if found and args.fix:
            path.write_text("\n".join(map(fix_line, lines)), encoding="utf-8")
        count += found

    if count:
        print(f"{'Removed' if args.fix else 'Found'} {count} stray invisible space(s).")
        if not args.fix:
            print("Run 'make fix-nbsp' to remove them.")
    return 1 if count and not args.fix else 0


if __name__ == "__main__":
    sys.exit(main())
