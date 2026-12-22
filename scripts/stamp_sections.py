#!/usr/bin/env python3
"""Write or refresh the stamped operating-notes block in agent files.

The block comes from templates/operating-notes-{findings,local,live}.md, whose
wording is AGENT_SECURITY_GUIDELINES.md section 7. It is never hand-edited:
change the template, then re-stamp.

Usage:

    python3 scripts/stamp_sections.py [--live] <agent-file.md> [more files...]

There is no "stamp everything" default: with no paths it refuses, so a
category is only touched by its own uplift.

The profile is chosen exactly as scripts/agent_lint.py checks it (the two
share agent_file.profile_of), per decision record 0001 in docs/decisions/:

    1. live with --live, or when the file's existing BEGIN marker already says
       profile=live, so a plain re-stamp keeps it; else
    2. findings when `tools` holds none of Write, Edit or NotebookEdit; else
    3. local.

A pre-#390 tier=N marker is not a live declaration: re-stamp a live agent's
legacy block with --live.

An existing block, with either kind of marker, is replaced in place. Otherwise
the block goes after the "## Output" section, before the next H2 (Rollback,
Approval gates) or at the end of the file. Running it twice changes nothing
the second time. Output is always LF-terminated.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from agent_file import (
    BLANK_RE,
    ROOT,
    TEMPLATE_DIR,
    Profile,
    parse_frontmatter,
    profile_of,
    read_text,
    split_lines,
)
from lint_model import AgentDoc, parse_lines

USAGE = "Usage: stamp_sections.py [--live] <agent-file.md> [more files...]"


class StampError(Exception):
    """A file that can't be stamped without a hand fix first."""


def stamp(lines: list[str], template: list[str]) -> list[str]:
    """Return lines with the operating-notes block written or refreshed.

    The file is read through lint_model.parse_lines(), exactly as the lint
    reads it, so markers and headings inside fenced code are ignored.
    """
    doc = parse_lines(lines)
    markers = doc.stamp_markers()
    if not markers.present:
        return _insert(doc, template)
    if markers.span is None:
        raise StampError("expected one BEGIN and one END marker; fix by hand first")
    begin, end = markers.span
    # Line numbers are 1-based: a line's number is the index after it.
    return lines[: begin - 1] + template + lines[end:]


def _insert(doc: AgentDoc, template: list[str]) -> list[str]:
    """Add the block after the Output section: before the next H2, or at the end.

    Blank lines closing the Output section are replaced by exactly one.
    """
    lines = list(doc.lines)
    output = doc.h2_line("## Output")
    if output is None:
        raise StampError("no ## Output heading; add the skeleton first")
    next_h2 = doc.next_h2(output)
    insert = len(lines) if next_h2 is None else next_h2 - 1
    last = insert - 1
    while last >= output and BLANK_RE.match(lines[last]):
        last -= 1
    tail = ["", *lines[insert:]] if insert < len(lines) else []
    return [*lines[: last + 1], "", *template, *tail]


def stamp_file(path: Path, root: Path, live: bool = False) -> str:
    """Stamp one file in place; return the message to print.

    live declares the live profile; without it, a block already marked live
    stays live and any other file takes the profile its tools give.
    """
    text = read_text(path)
    lines = split_lines(text)
    fm = parse_frontmatter(lines)
    tools = fm.tool_set("tools") if fm else []
    begin_line = parse_lines(lines).begin_line()
    profile = Profile.LIVE if live else profile_of(tools, begin_line)

    template_path = root / TEMPLATE_DIR / f"operating-notes-{profile}.md"
    if not template_path.is_file():
        raise StampError(f"{template_path} does not exist")
    new_lines = stamp(lines, split_lines(read_text(template_path)))

    new_text = "".join(line + "\n" for line in new_lines)
    if new_text == text:
        return f"stamp-sections: {path} already current (profile={profile})"
    path.write_bytes(new_text.encode("utf-8", "surrogateescape"))
    return f"stamp-sections: stamped {path} (profile={profile})"


def main(argv: list[str] | None = None) -> int:
    """Entry point; exits 1 when any file couldn't be stamped."""
    parser = argparse.ArgumentParser(usage=USAGE.removeprefix("Usage: "))
    parser.add_argument(
        "--live",
        action="store_true",
        help="declare the live profile: the agent changes state outside the checkout",
    )
    parser.add_argument("paths", nargs="*", help="agent files to stamp")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if not args.paths:
        print(USAGE, file=sys.stderr)
        return 1

    status = 0
    for arg in args.paths:
        path = Path(arg)
        if not path.is_file():
            print(f"stamp-sections: {arg} does not exist", file=sys.stderr)
            status = 1
            continue
        try:
            print(stamp_file(path, ROOT, args.live))
        except StampError as err:
            print(f"stamp-sections: {arg}: {err}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
