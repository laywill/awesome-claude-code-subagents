"""Behaviour of the hand-off rules in scripts/lint_content.py (#376).

Retired agent names fail wherever they appear outside code; an agent-shaped
name in backticks in Scope or Output that no agent answers to warns.
"""

# pylint: disable=missing-function-docstring
# pylint: disable=use-implicit-booleaness-not-comparison

from __future__ import annotations

import pytest
from builders import lint, make_agent, rules
from lint_content import Roster
from lint_model import Severity


def in_scope(sentence: str, section: str = "Sample scope.") -> str:
    """A clean agent with sentence in place of one section's text."""
    return make_agent().replace(section, sentence)


@pytest.mark.parametrize(
    ("sentence", "wording"),
    [
        ("Hand bugs to `bug-fixer`.", "name `debugger` instead"),
        ("Hand bugs to bug-fixer.", "name `debugger` instead"),
        ("Use codebase-explorer first.", "name `Explore` instead"),
        ("Route .NET work to `dotnet-expert`.", "has no replacement"),
        ("See categories/x/bug-fixer.md.", "name `debugger` instead"),
        ("Not powershell-7.1-expert, ever.", "has no replacement"),
    ],
)
def test_retired_name_fails_and_names_the_replacement(
    sentence: str, wording: str
) -> None:
    findings = lint(in_scope(sentence))
    assert [(f.severity, f.rule) for f in findings] == [
        (Severity.FAIL, "handoff-retired")
    ]
    assert wording in findings[0].message


@pytest.mark.parametrize(
    "section", ["Sample scope.", "Domain detail.", "Findings.", "   Continued."]
)
def test_retired_name_fails_in_any_section(section: str) -> None:
    sentence = "   bug-fixer." if section.startswith(" ") else "bug-fixer."
    assert rules(lint(in_scope(sentence, section))) == {"handoff-retired"}


def test_retired_name_fails_in_the_description() -> None:
    text = make_agent(description='"Review code; hand fixes to bug-fixer."')
    assert rules(lint(text)) == {"handoff-retired"}


@pytest.mark.parametrize(
    "sentence",
    [
        "Not a bug-fixer-pro or debug-fixer or bug-fixers.",
        "Not powershell-7x1-expert either.",
        "Not Bug-Fixer, which is prose.",
        "```text\nbug-fixer\n```",
    ],
)
def test_retired_name_needs_a_whole_token_outside_code(sentence: str) -> None:
    assert lint(in_scope(sentence)) == []


@pytest.mark.parametrize("section", ["Sample scope.", "Findings."])
@pytest.mark.parametrize("name", ["licence-checker", "dotnet-framework-4.9-expert"])
def test_unknown_quoted_name_in_scope_or_output_warns(section: str, name: str) -> None:
    findings = lint(in_scope(f"Route this to `{name}`.", section))
    assert [(f.severity, f.rule) for f in findings] == [
        (Severity.WARN, "handoff-unknown")
    ]
    assert f"`{name}`" in findings[0].message


@pytest.mark.parametrize(
    "sentence",
    [
        "Route reviews to `code-reviewer`.",
        "Route searches to `general-purpose` or `Explore`.",
        "Run `pytest` and `npm ci`, not `--force`.",
        "Edit `.pre-commit-config.yaml` and `package-lock.json`.",
    ],
)
def test_known_or_non_agent_tokens_do_not_warn(sentence: str) -> None:
    assert lint(in_scope(sentence)) == []


def test_unknown_quoted_name_elsewhere_does_not_warn() -> None:
    assert lint(in_scope("Run `pre-commit` first.", "Domain detail.")) == []


def test_retired_quoted_name_is_not_also_unknown() -> None:
    assert rules(lint(in_scope("Hand it to `bug-fixer`."))) == {"handoff-retired"}


def test_roster_parse_retired_is_lenient() -> None:
    text = "# x: y # header\n\nbug-fixer: debugger # why\nbroken line\nold: - #\n"
    assert Roster.parse_retired(text) == {"bug-fixer": "debugger", "old": "-"}
