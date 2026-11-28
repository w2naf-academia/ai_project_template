#!/usr/bin/env python3
"""Print the whole AI usage log in time order.

The log keeps one file per pull request under ai/log/<year>/<date>_<branch>.md, so open pull
requests never conflict over it. Entries made before that layout stay in ai/ai_usage_log.md.
This script reads both and prints every entry, oldest first, with its source file. Its output is
for reading only: do not commit it, or the single-file conflicts come straight back.

    python3 ai/show_log.py                    # everything
    python3 ai/show_log.py --since 2026-11-01  # entries on or after a date
"""
import argparse
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADING = re.compile(r"(?m)^## \[(\d{4}-\d{2}-\d{2})[ T](\d{1,2}:\d{2})[^\]]*\]")


def entries(path):
    """(date, time, source, text) for each '## [YYYY-MM-DD HH:MM TZ]' entry in a file."""
    text = path.read_text(encoding="utf-8")
    marks = list(HEADING.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        yield m.group(1), m.group(2).zfill(5), path.relative_to(HERE.parent), text[m.start():end].rstrip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since", help="only entries on or after this date (YYYY-MM-DD)")
    args = ap.parse_args()

    files = [HERE / "ai_usage_log.md"] + sorted((HERE / "log").glob("*/*.md"))
    rows = [e for f in files if f.exists() for e in entries(f)]
    if args.since:
        rows = [r for r in rows if r[0] >= args.since]
    # Timestamps carry their own time zones; ordering by date and clock time is close enough to
    # read the log, and entries within one file keep their written order.
    rows.sort(key=lambda r: (r[0], r[1]))
    for date, _, source, text in rows:
        print(f"{text}\n- **Source**: `{source}`\n")
    n = len({r[2] for r in rows})
    print(f"{len(rows)} entries from {n} file{'' if n == 1 else 's'}.")


if __name__ == "__main__":
    main()
