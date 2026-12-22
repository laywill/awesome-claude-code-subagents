#!/usr/bin/env python3
"""Content lint for the whole catalog, with the per-category ratchet (#318).

Called by scripts/validate-catalog.sh, which passes its arguments through:

    python3 scripts/catalog_lint.py [--verbose] [category-dir ...]
    python3 scripts/catalog_lint.py --file <agent-file> [--file ...]

It checks the ratchet, allowlist and retired-agents files, checks each operating-notes
template against the block under its profile's heading in
AGENT_SECURITY_GUIDELINES.md section 7, and runs the
per-file rules in scripts/agent_lint.py over every agent file. A finding's
class decides whether it fails:

    C   content finding: FAIL in a category listed in
        scripts/lint-enforced-categories.txt, WARN everywhere else
    F   always FAIL: a stamped block that exists but is malformed or has
        drifted from its template, an allowlist entry the file's own
        profile rules out, or a retired agent name (#376)
    W   always WARN: the invented-metric and unknown-hand-off heuristics

Outside the enforced categories the pre-v3 catalog raises thousands of
warnings, so by default they print as counts by rule and by category.
--verbose prints every warning; naming category directories (e.g.
03-analysis-and-review) prints every warning for those. Those arguments change
only what is printed, never what fails.

--file is different: it narrows what is linted, so it changes what fails, and
validate-catalog.sh refuses it. It lints only the named agent files, which is
what agent-uplifter needs while other uplifts edit sibling files: no other
agent file is read. A relative path is taken from the repository root. Every
finding for the named files prints in full, FAIL or WARN by the same ratchet,
and a count comes last. A path that isn't an agent file fails, and then nothing
is linted and no count prints. The ratchet, allowlist, retired-agents and
template checks still run; they read file names and config, not agent files.
The hand-off rules learn the catalog's agent names from file names, too.

Standard library only: CI runs it with the runner's system Python.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from agent_file import (
    ALLOWLIST_FILE,
    ROOT,
    TEMPLATE_DIR,
    Allowlist,
    Profile,
    load_templates,
    read_text,
    split_lines,
)
from agent_lint import Finding, lint_file
from lint_content import (
    BUILT_IN_AGENTS,
    NO_REPLACEMENT,
    RETIRED_ENTRY_RE,
    RETIRED_FILE,
    Roster,
)
from lint_model import Severity

ENFORCED_FILE = "scripts/lint-enforced-categories.txt"
GUIDELINES_FILE = "AGENT_SECURITY_GUIDELINES.md"
# Whether the rule fits the agent's profile is the per-file lint's check
# (lint_frontmatter.py): live is declared inside the file, and reading every
# file here would break --file's promise to read no sibling.
ALLOWLIST_RULES = ("sonnet-instead-of-opus",)
ALLOWLIST_ENTRY_RE = re.compile(r"([a-z0-9-]+):\s+([a-z0-9=-]+)\s+#\s*(.*)")
PROFILE_HEADING_RE = re.compile(r"### Profile `([a-z]+)`")
PROFILES = {str(p): p for p in Profile}


# -- Checks --------------------------------------------------------------------


def parse_enforced(text: str) -> list[str]:
    """Category names from scripts/lint-enforced-categories.txt."""
    names = []
    for line in split_lines(text):
        name = re.sub(r"\s", "", line.split("#", 1)[0])
        if name:
            names.append(name)
    return names


def check_allowlist(text: str, agent_names: set[str]) -> list[str]:
    """Failures for malformed, duplicate or misapplied allowlist entries."""
    failures = []
    seen: set[tuple[str, str]] = set()
    for no, line in enumerate(split_lines(text), start=1):
        if line.strip() == "" or line.strip().startswith("#"):
            continue
        where = f"{ALLOWLIST_FILE}:{no}"
        match = ALLOWLIST_ENTRY_RE.fullmatch(line)
        if not match:
            failures.append(f"{where} is not '<agent-name>: <rule> # <reason>': {line}")
            continue
        name, rule, reason = match.groups()
        if not reason.strip():
            failures.append(f"{where} has no reason after '#'")
        if (name, rule) in seen:
            failures.append(f"{where} repeats {name}: {rule}")
        seen.add((name, rule))
        if name not in agent_names:
            failures.append(
                f"{where} names {name}, which is not an agent in categories/"
            )
        elif rule not in ALLOWLIST_RULES:
            failures.append(
                f"{where}: unknown rule '{rule}' ({', '.join(ALLOWLIST_RULES)})"
            )
    return failures


def check_retired(text: str, agent_names: set[str]) -> list[str]:
    """Failures for malformed, repeated or impossible retired-agent entries."""
    failures = []
    seen: set[str] = set()
    replacements = agent_names | BUILT_IN_AGENTS | {NO_REPLACEMENT}
    for no, line in enumerate(split_lines(text), start=1):
        if line.strip() == "" or line.strip().startswith("#"):
            continue
        where = f"{RETIRED_FILE}:{no}"
        match = RETIRED_ENTRY_RE.fullmatch(line)
        if not match:
            failures.append(
                f"{where} is not '<retired-name>: <replacement> # <reason>': {line}"
            )
            continue
        name, replacement, reason = match.groups()
        problems = (
            (not reason.strip(), f"{where} has no reason after '#'"),
            (name in seen, f"{where} repeats {name}"),
            (name in agent_names, f"{where}: {name} is still an agent in categories/"),
            (
                replacement not in replacements,
                (
                    f"{where}: replacement {replacement} is not an agent in "
                    f"categories/, a built-in ({', '.join(sorted(BUILT_IN_AGENTS))})"
                    f" or '{NO_REPLACEMENT}'"
                ),
            ),
        )
        failures += [message for problem, message in problems if problem]
        seen.add(name)
    return failures


def section_7(text: str) -> list[str]:
    """The lines of AGENT_SECURITY_GUIDELINES.md section 7, fences included."""
    lines, inside, fence = [], False, False
    for line in split_lines(text):
        if not fence and line.startswith("## "):
            inside = line.startswith("## 7.")
        elif inside:
            fence ^= line.startswith("```")
            lines.append(line)
    return lines


def guideline_blocks(text: str) -> dict[Profile, list[str]]:
    """The first markdown block under each '### Profile `<name>`' heading in §7.

    Read by heading, not by position, so the order of the blocks and any
    prose between them don't matter.
    """
    blocks: dict[Profile, list[str]] = {}
    current: Profile | None = None
    block: list[str] | None = None
    for line in section_7(text):
        if block is not None and line != "```":
            block.append(line)
        elif block is not None:
            if current is not None:
                blocks.setdefault(current, block)
            block = None
        elif line.startswith("### "):
            match = PROFILE_HEADING_RE.fullmatch(line)
            current = PROFILES.get(match.group(1)) if match else None
        elif line == "```markdown":
            block = []
    return blocks


def check_templates(guidelines: str, templates: dict[Profile, list[str]]) -> list[str]:
    """Each template must match the block under its profile's heading in §7."""
    failures = []
    blocks = guideline_blocks(guidelines)
    for profile in Profile:
        template = f"{TEMPLATE_DIR}/operating-notes-{profile}.md"
        heading = f"'### Profile `{profile}`'"
        if profile not in templates:
            failures.append(f"{template} does not exist")
        elif profile not in blocks:
            failures.append(f"{GUIDELINES_FILE} §7 has no block under {heading}")
        elif blocks[profile] != templates[profile]:
            failures.append(
                f"{template} differs from the block under {heading} in "
                f"{GUIDELINES_FILE} §7"
            )
    return failures


def ratchet(
    findings: list[Finding], enforced: set[str]
) -> tuple[list[Finding], list[Finding]]:
    """Split findings into (failures, warnings) by class and category."""
    failures, warnings = [], []
    for f in findings:
        category = f.path.removeprefix("categories/").split("/", 1)[0]
        if f.severity is Severity.FAIL or (
            f.severity is Severity.RATCHETED and category in enforced
        ):
            failures.append(f)
        else:
            warnings.append(f)
    return failures, warnings


# -- Running over the repository ------------------------------------------------


def agent_files(root: Path) -> list[str]:
    """Repo-relative paths of every agent definition, sorted."""
    return sorted(
        p.relative_to(root).as_posix()
        for p in (root / "categories").rglob("*.md")
        if p.name != "README.md"
    )


class Reporter:
    """Prints sections and FAILs in validate-catalog.sh's format."""

    def __init__(self) -> None:
        self.failures = 0

    @staticmethod
    def section(title: str) -> None:
        """Start a titled section."""
        print(f"\n== {title}", flush=True)

    def fail(self, message: str) -> None:
        """Report one failure."""
        print(f"FAIL  {message}", file=sys.stderr, flush=True)
        self.failures += 1


def load_ratchet(
    root: Path, files: list[str], out: Reporter
) -> tuple[set[str], Allowlist]:
    """Read and check the enforced-categories file and the allowlist.

    Enforced everywhere: a typo in either file would otherwise silently
    enforce nothing, or opt nothing out.
    """
    agent_names = {Path(f).stem for f in files}
    enforced: set[str] = set()
    enforced_path = root / ENFORCED_FILE
    if not enforced_path.is_file():
        out.fail(f"{ENFORCED_FILE} does not exist")
    else:
        for name in parse_enforced(read_text(enforced_path)):
            if (root / "categories" / name).is_dir():
                enforced.add(name)
            else:
                out.fail(
                    f"{ENFORCED_FILE} lists {name}, which is not a directory under "
                    "categories/"
                )

    allow = Allowlist()
    allow_path = root / ALLOWLIST_FILE
    if not allow_path.is_file():
        out.fail(f"{ALLOWLIST_FILE} does not exist")
    else:
        allow_text = read_text(allow_path)
        allow = Allowlist.parse(allow_text)
        for message in check_allowlist(allow_text, agent_names):
            out.fail(message)
    return enforced, allow


def load_roster(root: Path, files: list[str], out: Reporter) -> Roster:
    """The hand-off roster: agent names from file names, retired names checked."""
    agent_names = {Path(f).stem for f in files}
    retired: dict[str, str] = {}
    path = root / RETIRED_FILE
    if not path.is_file():
        out.fail(f"{RETIRED_FILE} does not exist")
    else:
        text = read_text(path)
        for message in check_retired(text, agent_names):
            out.fail(message)
        # A retired name that is still an agent has failed above already; it
        # isn't also reported in the agent's own files.
        retired = {
            name: replacement
            for name, replacement in Roster.parse_retired(text).items()
            if name not in agent_names
        }
    return Roster(frozenset(agent_names), retired)


class Config(NamedTuple):
    """The checked config files, as the per-file lint reads them."""

    enforced: set[str]
    allow: Allowlist
    roster: Roster


def load_config(root: Path, files: list[str], out: Reporter) -> Config:
    """Read and check the ratchet, the allowlist and the retired-agents list."""
    out.section("The content-lint ratchet and allowlist are well-formed")
    enforced, allow = load_ratchet(root, files, out)
    out.section(f"{RETIRED_FILE} is well-formed (#376)")
    return Config(enforced, allow, load_roster(root, files, out))


def select_files(
    root: Path, files: list[str], only: list[str], out: Reporter
) -> list[str] | None:
    """The agent files named by only, repo-relative and each once.

    A relative path is taken from root, the repository, whatever the cwd.
    Returns None, after a failure for each, when any path isn't an agent file.
    """
    known = set(files)
    selected: dict[str, None] = {}
    rejected = False
    base = root.resolve()
    for arg in only:
        try:
            rel = (root / arg).resolve().relative_to(base).as_posix()
        except ValueError:
            rel = ""
        if rel in known:
            selected[rel] = None
        else:
            out.fail(f"{arg} is not an agent file under categories/")
            rejected = True
    return None if rejected else list(selected)


def run(
    root: Path, verbose: bool, detail: set[str], only: list[str] | None = None
) -> int:
    """All content-lint checks for the repository at root; returns failures.

    With only, lint just those agent files and list every finding for them.
    """
    out = Reporter()
    files = agent_files(root)

    config = load_config(root, files, out)

    out.section(f"Operating-notes templates match {GUIDELINES_FILE} §7")
    # §7 is the wording's source of truth; templates/ is what gets stamped.
    # Each profile's block sits under its own '### Profile `<name>`' heading.
    templates = load_templates(root / TEMPLATE_DIR)
    for message in check_templates(read_text(root / GUIDELINES_FILE), templates):
        out.fail(message)

    out.section(
        "Agent content: frontmatter, body skeleton, markup, stamp, banned content, "
        "hand-offs (#318, #376)"
    )
    targets = files if only is None else select_files(root, files, only, out)
    if targets is None:
        return out.failures
    findings = [
        finding
        for f in targets
        for finding in lint_file(
            f, read_text(root / f), templates, config.allow, config.roster
        )
    ]
    failures, warnings = ratchet(findings, config.enforced)
    for f in failures:
        out.fail(f"{f.path}: [{f.rule}] {f.message}")
    if only is None:
        report_warnings(warnings, verbose, detail)
    else:
        for f in warnings:
            print(f"WARN  {f.path}: [{f.rule}] {f.message}")
        # Flushed so the count follows the FAIL lines on stderr, too.
        print(f"{len(findings)} finding(s) in {len(targets)} file(s).", flush=True)

    return out.failures


def report_warnings(warnings: list[Finding], verbose: bool, detail: set[str]) -> None:
    """Print warnings in full where asked, and counts by rule and category."""
    if not warnings:
        return
    by_rule: Counter[str] = Counter()
    by_category: Counter[str] = Counter()
    for f in warnings:
        category = f.path.removeprefix("categories/").split("/", 1)[0]
        by_rule[f.rule] += 1
        by_category[category] += 1
        if verbose or category in detail:
            print(f"WARN  {f.path}: [{f.rule}] {f.message}")
    for title, counts in (("rule", by_rule), ("category", by_category)):
        print(f"Warnings by {title}:")
        for key, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  {count:6d}  {key}")
    print(
        f"{len(warnings)} warning(s), not enforced: pass --verbose or a category "
        "directory to list them."
    )


def main(argv: list[str] | None = None) -> int:
    """Entry point; exits 1 when any check fails."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    parser.add_argument("--verbose", action="store_true", help="print every warning")
    parser.add_argument(
        "categories",
        nargs="*",
        help="category directories whose warnings to print in full",
    )
    parser.add_argument(
        "--file",
        action="append",
        metavar="PATH",
        help=(
            "lint only this agent file, relative to the repository root, and "
            "print every finding; repeatable; --verbose has no effect with it"
        ),
    )
    args = parser.parse_args(argv)
    if args.file and args.categories:
        parser.error("--file lints named files; don't also name categories")
    # Findings quote agent text, which can hold characters the console
    # encoding (cp1252 on Windows) or strict UTF-8 can't write.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="backslashreplace")
    detail = {c.rstrip("/").removeprefix("categories/") for c in args.categories}
    failures = run(ROOT, args.verbose, detail, args.file)
    if failures:
        print(f"{failures} content check(s) failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
