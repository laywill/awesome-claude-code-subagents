#!/usr/bin/env python3
"""Generate the v2 to v3 agent and plugin migration map from two git refs.

Reads both trees from git objects, so it needs no checkout and never touches
the working tree. Standard library only. The committed map and the tables
in UPGRADING.md come from:

    python3 scripts/gen_migration_map.py v2.2.0 HEAD \
        --overlay scripts/migration-overlay.json \
        --out docs/migration/v2-to-v3.json --upgrading UPGRADING.md

CI runs the same command and fails on any diff, so commit the result after
changing an agent, a plugin or the overlay. Exits 1, writing nothing, when
an agent was removed and the overlay doesn't say what replaced it, or the
overlay or `renames` doesn't fit the trees. See migration_map.py for the
statuses.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from migration_map import GitTree, build_document, dumps, read_snapshot
from migration_render import update_regions


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """The command line."""
    parser = argparse.ArgumentParser(
        description=(__doc__ or "").split("\n", maxsplit=1)[0]
    )
    parser.add_argument("old_ref", help="the earlier ref, such as v2.2.0")
    parser.add_argument("new_ref", help="the later ref, such as HEAD")
    parser.add_argument("--overlay", type=Path, required=True)
    parser.add_argument("--out", type=Path, help="write the JSON map here")
    parser.add_argument(
        "--upgrading", type=Path, help="rewrite the generated tables in this file"
    )
    parser.add_argument("--repo", default=".", help="the git repository")
    return parser.parse_args(argv)


def summary(doc: dict[str, Any]) -> str:
    """A short report of the counts."""
    s = doc["summary"]
    return (
        f"{doc['old_ref']} -> {doc['new_ref']}: agents {s['agents_old']} -> "
        f"{s['agents_new']} {s['agent_status']}; plugins {s['plugins_old']} -> "
        f"{s['plugins_new']} {s['plugin_status']}"
    )


def write(path: Path, text: str) -> None:
    """Write UTF-8 text with LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    """Build the map, check it, and write the outputs asked for."""
    args = parse_args(argv)
    overlay = json.loads(args.overlay.read_text(encoding="utf-8"))
    old = read_snapshot(GitTree(args.old_ref, args.repo))
    new = read_snapshot(GitTree(args.new_ref, args.repo))
    doc, problems = build_document((args.old_ref, args.new_ref), old, new, overlay)
    # Render every output before writing any, so a failure writes nothing.
    outputs: dict[Path, str] = {}
    if args.out:
        outputs[args.out] = dumps(doc)
    if args.upgrading and not problems:
        try:
            text = args.upgrading.read_text(encoding="utf-8")
            outputs[args.upgrading] = update_regions(text, doc)
        except ValueError as error:
            problems.append(f"{args.upgrading}: {error}")
    if problems:
        for problem in problems:
            print(f"FAIL  {problem}", file=sys.stderr)
        return 1
    for path, rendered in outputs.items():
        write(path, rendered)
    print(summary(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
