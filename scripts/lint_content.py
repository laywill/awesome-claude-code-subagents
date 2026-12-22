"""Content rules: retired scaffolding, generic gates, invented metrics, hand-offs.

Functions over the parsed AgentDoc (scripts/lint_model.py), reporting
through an Emit callback. Unlike the body rules, some of these look inside
fenced code and frontmatter too, because the content is wrong wherever it
appears.

The hand-off rules (#376) check the agent names a file mentions against a
Roster: the catalog's agent names and scripts/retired-agents.txt.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property

from agent_file import split_lines
from lint_model import AgentDoc, BodyLine, Emit, HeadingKind, LineKind, Severity, norm

BANNED_HEADING_RE = re.compile(
    r"(security safeguards|emergency stop.*|blast radius controls"
    r"|input validation|rollback procedures|development workflow"
    r"|environment note|environment adaptability.*)"
)
ENV_PREAMBLE_RE = re.compile(r"\*\*environment (note|adaptability)")
METRIC_RES = (
    re.compile(r"[0-9]+ *% *(coverage|accuracy|confidence|success|uptime)"),
    re.compile(
        r"(coverage|accuracy|confidence|score|latency|uptime|success rate)"
        r" *(of|is|at|:) *[<>]?=? *[0-9]"
    ),
    re.compile(r"[<>]=? *[0-9]+ *(ms|sec|secs|seconds|min|mins|minutes)( |$)"),
)

# Banned on any line of the file: (rule, what it is, test on the line and
# its lower-cased form).
LineTest = Callable[[str, str], bool]
WHOLE_FILE_BANS: tuple[tuple[str, str, LineTest], ...] = (
    (
        "template-leftover",
        "leftover template guidance",
        lambda s, _: s.startswith("# TEMPLATE:") or "<!-- TEMPLATE:" in s,
    ),
    (
        "banned-when-invoked",
        "'When invoked:' / 'On invocation:' label",
        lambda s, _: "When invoked:" in s or "On invocation:" in s,
    ),
    (
        "banned-emergency-stop",
        "EMERGENCY_STOP stop-file check",
        lambda s, _: "EMERGENCY_STOP" in s,
    ),
    (
        "banned-approval-gate",
        "generic approval gate (change ticket or read -p prompt)",
        lambda s, low: "change ticket" in low or "read -p" in s,
    ),
    (
        "banned-environment-preamble",
        "hand-written environment preamble, replaced by the stamped operating notes",
        lambda _, low: bool(ENV_PREAMBLE_RE.search(low)),
    ),
)


def check_whole_file(doc: AgentDoc, emit: Emit) -> None:
    """Bans that apply to every line: frontmatter, prose and code alike."""
    for no, line in enumerate(doc.lines, start=1):
        low = line.lower()
        for rule, what, banned in WHOLE_FILE_BANS:
            if banned(line, low):
                emit(Severity.RATCHETED, rule, f"line {no}: {what}: {line}")


def check_body_content(doc: AgentDoc, emit: Emit) -> None:
    """Retired headings and invented metrics in prose; -auto-approve in a
    rollback section, code included."""
    for b in doc.body:
        if b.kind is LineKind.FENCE:
            continue
        if b.heading.kind is HeadingKind.ATX:
            _check_banned_heading(b, emit)
        _check_auto_approve(b, emit)
        if b.kind is LineKind.PROSE and any(
            r.search(b.text.lower()) for r in METRIC_RES
        ):
            emit(
                Severity.WARN,
                "metric-invented",
                f"line {b.line_no}: possible invented metric: {b.text}",
            )


def _check_banned_heading(b: BodyLine, emit: Emit) -> None:
    """Headings retired by #354 and #315."""
    text = b.heading.text
    if BANNED_HEADING_RE.fullmatch(norm(text)):
        emit(
            Severity.RATCHETED,
            "banned-heading",
            f"line {b.line_no}: retired heading: {b.text}",
        )
    elif text.strip(" \t") == "Approval Gates":
        emit(
            Severity.RATCHETED,
            "banned-heading",
            f"line {b.line_no}: retired generic heading "
            f"(the v3 heading is '## Approval gates'): {b.text}",
        )


def _check_auto_approve(b: BodyLine, emit: Emit) -> None:
    """-auto-approve has no place on a rollback path."""
    if "-auto-approve" in b.text and "rollback" in b.section.lower():
        emit(
            Severity.RATCHETED,
            "banned-auto-approve",
            f"line {b.line_no}: -auto-approve in a rollback path: {b.text}",
        )


# -- Hand-offs (#376) ----------------------------------------------------------

RETIRED_FILE = "scripts/retired-agents.txt"
NO_REPLACEMENT = "-"
# Claude Code's own agents: a valid hand-off and a valid replacement.
BUILT_IN_AGENTS = frozenset({"Explore", "Plan", "general-purpose", "claude"})
# "<retired-name>: <replacement> # <reason>"; the reason may be empty here,
# which catalog_lint.check_retired() reports.
RETIRED_ENTRY_RE = re.compile(r"([a-z0-9][a-z0-9.-]*):[ \t]+(\S+)[ \t]+#(.*)")
# Where an unknown name in backticks is taken for a hand-off.
HANDOFF_SECTIONS = frozenset({"## Scope", "## Output"})
# Kebab case, with a dot only between digits, as in a version
# (powershell-5.1-expert), so a file name like package-lock.json isn't one.
AGENT_SHAPED_RE = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+(?:\.[0-9]+)*)+")
CODE_SPAN_RE = re.compile(r"`([^`]+)`")


@dataclass(frozen=True)
class Roster:
    """The agent names a hand-off may use, and the retired ones it may not.

    retired maps each retired name to its replacement, or to NO_REPLACEMENT.
    """

    agents: frozenset[str]
    retired: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def parse_retired(cls, text: str) -> dict[str, str]:
        """Read scripts/retired-agents.txt leniently; catalog_lint checks it."""
        entries = (RETIRED_ENTRY_RE.fullmatch(line) for line in split_lines(text))
        return {m[1]: m[2] for m in entries if m}

    @cached_property
    def retired_re(self) -> re.Pattern[str] | None:
        """Any retired name as a whole token, or None when there are none.

        A token is bounded by anything but a letter, digit, "_" or "-", so a
        path or the end of a sentence still matches and a longer name doesn't.
        """
        if not self.retired:
            return None
        names = "|".join(map(re.escape, sorted(self.retired, key=len, reverse=True)))
        return re.compile(rf"(?<![\w-])({names})(?![\w-])")

    def known(self, name: str) -> bool:
        """Whether name is a catalog agent or a built-in."""
        return name in self.agents or name in BUILT_IN_AGENTS


def check_handoffs(doc: AgentDoc, roster: Roster, emit: Emit) -> None:
    """Retired names anywhere outside code fail; unknown hand-offs warn."""
    for no, text in _checked_lines(doc):
        _check_retired(no, text, roster, emit)
    for b in doc.body:
        if b.kind is LineKind.PROSE and b.h2 in HANDOFF_SECTIONS and not b.in_stamp:
            _check_unknown(b, roster, emit)


def _checked_lines(doc: AgentDoc) -> Iterator[tuple[int, str]]:
    """(line number, text) of the frontmatter and of body prose outside the stamp."""
    start = doc.frontmatter.body_start if doc.frontmatter else 0
    yield from enumerate(doc.lines[:start], start=1)
    for b in doc.body:
        if b.kind is LineKind.PROSE and not b.in_stamp:
            yield b.line_no, b.text


def _check_retired(no: int, text: str, roster: Roster, emit: Emit) -> None:
    """A retired name is never right: the agent it names doesn't exist."""
    pattern = roster.retired_re
    for name in pattern.findall(text) if pattern else ():
        replacement = roster.retired[name]
        advice = (
            "it has no replacement: remove the hand-off"
            if replacement == NO_REPLACEMENT
            else f"name `{replacement}` instead"
        )
        emit(
            Severity.FAIL,
            "handoff-retired",
            f"line {no}: `{name}` is a retired agent; {advice}: {text}",
        )


def _check_unknown(b: BodyLine, roster: Roster, emit: Emit) -> None:
    """An agent-shaped name in backticks that no agent answers to, in a hand-off
    section. A heuristic: `pre-commit` is shaped like an agent too."""
    for token in CODE_SPAN_RE.findall(b.text):
        if (
            AGENT_SHAPED_RE.fullmatch(token)
            and not roster.known(token)
            and token not in roster.retired
        ):
            emit(
                Severity.WARN,
                "handoff-unknown",
                f"line {b.line_no}: `{token}` is not an agent in the catalog; "
                f"a hand-off names one: {b.text}",
            )
