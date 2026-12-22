"""Behaviour of scripts/agent_lint.py, one rule at a time."""

# Test names say what each test checks, and `== []` shows the unexpected
# findings in pytest's failure diff where `not ...` would not.
# pylint: disable=missing-function-docstring
# pylint: disable=use-implicit-booleaness-not-comparison

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import agent_file
import agent_lint
import pytest
from agent_file import Allowlist, Profile
from builders import (
    FINDINGS,
    LIVE,
    LOCAL,
    ROSTER,
    TEMPLATES,
    lint,
    make_agent,
    rules,
    stamp_block,
)
from lint_model import Severity

# -- Baseline -----------------------------------------------------------------


@pytest.mark.parametrize("profile", list(Profile))
def test_valid_agent_is_clean(profile: Profile) -> None:
    assert lint(make_agent(profile)) == []


def test_crlf_file_reads_like_lf() -> None:
    assert lint(make_agent(LIVE).replace("\n", "\r\n")) == []


def test_lone_cr_is_not_a_line_break() -> None:
    # How git and editorconfig-checker see it: one line, so no closing fence.
    text = make_agent().replace("\n", "\r")
    assert rules(lint(text)) == set()  # no opening "---" line either


def test_file_without_frontmatter_only_gets_whole_file_checks() -> None:
    text = "# Title\n\nWhen invoked:\n"
    assert rules(lint(text)) == {"banned-when-invoked"}


@pytest.mark.parametrize(
    "directory",
    ["categories/22-deployment-and-release", "categories/anything", "elsewhere"],
)
def test_directory_plays_no_part(directory: str) -> None:
    path = f"{directory}/x.md"
    text = make_agent(name="x")
    assert agent_lint.lint_file(path, text, TEMPLATES, Allowlist(), ROSTER) == []
    bad = make_agent(name="x", color="red")
    findings = agent_lint.lint_file(path, bad, TEMPLATES, Allowlist(), ROSTER)
    assert rules(findings) == {"color-profile"}


# -- Frontmatter ----------------------------------------------------------------


def test_unclosed_frontmatter() -> None:
    assert rules(lint("---\nname: sample-agent\n")) == {"frontmatter"}


def test_duplicate_key() -> None:
    text = make_agent().replace("model: sonnet", "model: sonnet\nmodel: sonnet")
    assert rules(lint(text)) == {"frontmatter-duplicate-key"}


@pytest.mark.parametrize(
    ("key", "wording"),
    [
        ("permissionMode", "forbidden"),
        ("isolation", "doesn't use"),
        ("maxturns", "not a recognised key"),
    ],
)
def test_frontmatter_keys(key: str, wording: str) -> None:
    fields: dict[str, Any] = {key: "x"}
    findings = lint(make_agent(**fields))
    assert [f.rule for f in findings] == ["frontmatter-key"]
    assert wording in findings[0].message


def test_quoted_values_are_unquoted() -> None:
    assert lint(make_agent(model="'sonnet'", color='"green"')) == []


@pytest.mark.parametrize("name", ["Sample", "sample_agent", "sample-", "-sample", ""])
def test_name_format(name: str) -> None:
    assert "name-format" in rules(lint(make_agent(name=name)))


def test_description_limit_counts_characters_not_bytes() -> None:
    at_limit = "é" * 250
    assert lint(make_agent(description=at_limit)) == []
    findings = lint(make_agent(description=at_limit + "e"))
    assert [f.rule for f in findings] == ["description-length"]
    assert "251 characters" in findings[0].message


@pytest.mark.parametrize(
    "description",
    [
        "|",
        ">-",
        '"First line.\\nSecond line."',
        "Starts here\n  and continues",
    ],
)
def test_multiline_description(description: str) -> None:
    assert rules(lint(make_agent(description=description))) == {"description-format"}


def test_description_example_block() -> None:
    assert rules(lint(make_agent(description="Do it. <example>x</example>"))) == {
        "description-format"
    }


def test_comment_after_description_is_not_a_continuation() -> None:
    text = make_agent().replace("model:", "# note\nmodel:")
    assert lint(text) == []


@pytest.mark.parametrize("model", ["fable", "inherit", "claude-sonnet-5", ""])
def test_model_value(model: str) -> None:
    assert rules(lint(make_agent(model=model))) == {"model-value"}


@pytest.mark.parametrize(
    ("tools", "wording"),
    [
        ("Read, Bash(git *)", "specifier"),
        ("Read, mcp__github__get", "specifier or MCP"),
        ("Read, Grepp", "unrecognised"),
    ],
)
def test_tool_names(tools: str, wording: str) -> None:
    findings = [f for f in lint(make_agent(tools=tools)) if f.rule == "tools-format"]
    assert len(findings) == 1 and wording in findings[0].message


@pytest.mark.parametrize("value", ["Write, Edit, NotebookEdit", "Bash"])
def test_disallowed_tools_is_reported(value: str) -> None:
    findings = lint(make_agent(disallowedTools=value))
    assert [f.rule for f in findings] == ["disallowed-tools"]
    assert "tools already excludes" in findings[0].message


@pytest.mark.parametrize("profile", list(Profile))
def test_color_follows_profile(profile: Profile) -> None:
    findings = lint(make_agent(profile, color="blue"))
    assert rules(findings) == {"color-profile"}
    findings = lint(make_agent(profile, color=None))
    assert "'<absent>'" in findings[0].message
    assert f"profile {profile}" in findings[0].message


def test_findings_agent_may_hold_bash_and_then_needs_expert_practice() -> None:
    text = make_agent(tools="Read, Grep, Glob, Bash")
    findings = lint(text)
    assert [f.rule for f in findings] == ["heading-missing"]
    assert "Bash" in findings[0].message and "## Expert practice" in findings[0].message
    with_expert = text.replace(
        "## Output", "## Expert practice\n\nDry run.\n\n## Output"
    )
    assert lint(with_expert) == []


@pytest.mark.parametrize(
    ("profile", "overrides", "expected"),
    [
        (FINDINGS, {"effort": "medium"}, "not allowed"),
        (FINDINGS, {"model": "opus", "effort": "high"}, "absent on opus"),
        (FINDINGS, {"model": "haiku", "effort": "high"}, "absent on haiku"),
        (LIVE, {"effort": None}, "live sonnet agents require effort: high"),
        (FINDINGS, {"effort": "high"}, "sonnet-instead-of-opus"),
        (LOCAL, {"effort": "high"}, "sonnet-instead-of-opus"),
    ],
)
def test_effort(profile: Profile, overrides: dict[str, Any], expected: str) -> None:
    messages = [f.message for f in lint(make_agent(profile, **overrides))]
    assert any(expected in m for m in messages), messages


@pytest.mark.parametrize("profile", [FINDINGS, LOCAL])
def test_effort_allowlisted_when_not_live(profile: Profile) -> None:
    allow = Allowlist(exemptions={("sample-agent", "sonnet-instead-of-opus")})
    assert lint(make_agent(profile, effort="high"), allow=allow) == []


def test_sonnet_instead_of_opus_on_a_live_agent_always_fails() -> None:
    allow = Allowlist(exemptions={("sample-agent", "sonnet-instead-of-opus")})
    findings = lint(make_agent(LIVE), allow=allow)
    assert [(f.severity, f.rule) for f in findings] == [
        (Severity.FAIL, "allowlist-misapplied")
    ]


@pytest.mark.parametrize("max_turns", ["1", "25", "40"])
def test_live_max_turns_up_to_40(max_turns: str) -> None:
    assert lint(make_agent(LIVE, maxTurns=max_turns)) == []


@pytest.mark.parametrize(
    ("profile", "max_turns", "expected"),
    [
        (LIVE, "abc", "not a positive integer"),
        (LIVE, "025", "not a positive integer"),
        (LIVE, "41", "at most 40, got '41'"),
        (LIVE, None, "live agents require maxTurns"),
        (LOCAL, "10", "profile local must not set maxTurns"),
        (FINDINGS, "10", "profile findings must not set maxTurns"),
    ],
)
def test_max_turns(profile: Profile, max_turns: str | None, expected: str) -> None:
    messages = [f.message for f in lint(make_agent(profile, maxTurns=max_turns))]
    assert any(expected in m for m in messages), messages


# -- Stamp ------------------------------------------------------------------------


def test_stamp_missing() -> None:
    text = make_agent().replace(stamp_block(FINDINGS), "")
    assert rules(lint(text)) == {"stamp-missing"}


def test_stamp_drift_always_fails() -> None:
    text = make_agent().replace("You return findings", "You return findings, mostly")
    findings = lint(text)
    assert [(f.severity, f.rule) for f in findings] == [(Severity.FAIL, "stamp-drift")]


def test_bash_alone_keeps_the_findings_profile() -> None:
    text = make_agent(LOCAL, stamp=FINDINGS, tools="Read, Grep, Glob, Bash")
    assert lint(text.replace("color: yellow", "color: green")) == []


@pytest.mark.parametrize("tool", ["Write", "Edit", "NotebookEdit"])
def test_a_file_writing_tool_makes_the_profile_local(tool: str) -> None:
    findings = lint(make_agent(tools=f"Read, Grep, Glob, {tool}"))
    assert rules(findings) == {"stamp-drift", "color-profile"}
    drift = next(f for f in findings if f.rule == "stamp-drift")
    assert "templates/operating-notes-local.md" in drift.message


def test_live_is_declared_by_the_marker_whatever_the_tools() -> None:
    # penetration-tester's shape: commands but no file tools, and live.
    assert lint(make_agent(LIVE, tools="Read, Grep, Glob, Bash")) == []


def test_without_the_live_marker_a_live_skeleton_is_local() -> None:
    findings = lint(make_agent(LIVE, stamp=LOCAL))
    assert rules(findings) == {"color-profile", "effort", "maxturns"}


@pytest.mark.parametrize("marker", ["tier=2", "profile=bogus", "profile=findings"])
def test_other_markers_drift(marker: str) -> None:
    text = make_agent(LOCAL).replace("profile=local", marker)
    findings = lint(text)
    assert [(f.severity, f.rule) for f in findings] == [(Severity.FAIL, "stamp-drift")]


@pytest.mark.parametrize(
    "mangle",
    [
        lambda s: s + "\n" + stamp_block(FINDINGS).splitlines()[0],  # two BEGIN
        lambda s: s.replace(stamp_block(FINDINGS).splitlines()[-1], ""),  # no END
        lambda s: agent_file.END_MARK + "\n\n" + s.replace(agent_file.END_MARK, ""),
    ],
)
def test_stamp_malformed_always_fails(mangle: Callable[[str], str]) -> None:
    body_at = make_agent().index("You are")
    text = make_agent()
    text = text[:body_at] + mangle(text[body_at:])
    assert (Severity.FAIL, "stamp-malformed") in {
        (f.severity, f.rule) for f in lint(text)
    }


def test_stamp_markers_inside_code_are_ignored() -> None:
    text = make_agent().replace(
        "Domain detail.",
        "Domain detail.\n\n```markdown\n" + stamp_block(FINDINGS) + "\n```",
    )
    assert lint(text) == []


def test_text_between_stamp_and_next_h2() -> None:
    text = make_agent(LIVE).replace("## Rollback", "Stray text.\n\n## Rollback")
    assert rules(lint(text)) == {"stamp-position"}


# -- Body skeleton ---------------------------------------------------------------


def test_opening_must_be_you_are() -> None:
    text = make_agent().replace("You are a sample reviewer.", "This agent reviews.")
    assert rules(lint(text)) == {"opening-paragraph"}


def test_opening_you_are_an() -> None:
    assert lint(make_agent().replace("You are a sample", "You are an example")) == []


def test_only_one_paragraph_before_first_h2() -> None:
    text = make_agent().replace("reviewer.", "reviewer.\n\nSecond paragraph.\n\nThird.")
    findings = lint(text)
    assert [f.rule for f in findings] == ["opening-paragraph"]  # reported once


def test_heading_before_first_h2() -> None:
    text = make_agent().replace("reviewer.", "reviewer.\n### Aside")
    assert "opening-paragraph" in rules(lint(text))


def test_no_opening_paragraph() -> None:
    text = make_agent().replace("You are a sample reviewer.\n\n", "")
    findings = lint(text)
    assert [f.rule for f in findings] == ["opening-paragraph"]
    assert "no opening" in findings[0].message


def test_empty_body() -> None:
    assert "opening-paragraph" in rules(lint("---\nname: sample-agent\n---\n\n\n"))


@pytest.mark.parametrize(
    ("profile", "heading", "wording"),
    [
        (FINDINGS, "## Scope", "missing '## Scope'"),
        (FINDINGS, "## How you work", "missing '## How you work'"),
        (FINDINGS, "## Output", "missing '## Output'"),
        (LOCAL, "## Expert practice", "tools that hold Bash require"),
        (LIVE, "## Expert practice", "profile live requires"),
        (LIVE, "## Rollback", "profile live requires '## Rollback'"),
    ],
)
def test_required_headings(profile: Profile, heading: str, wording: str) -> None:
    text = make_agent(profile).replace(heading + "\n", "## Renamed\n")
    findings = [f for f in lint(text) if f.rule == "heading-missing"]
    assert len(findings) == 1 and wording in findings[0].message


def test_live_requires_expert_practice_without_bash() -> None:
    text = make_agent(LIVE, tools="Read, Grep, Glob, WebFetch")
    text = text.replace("## Expert practice\n\nPlan before apply.\n\n", "")
    assert rules(lint(text)) == {"heading-missing"}


@pytest.mark.parametrize("heading", ["## Rollback", "## Approval gates"])
def test_findings_forbids_rollback_and_gates(heading: str) -> None:
    text = make_agent() + f"\n{heading}\n\nText.\n"
    findings = [f for f in lint(text) if f.rule == "heading-forbidden"]
    assert len(findings) == 1 and "profile findings" in findings[0].message


@pytest.mark.parametrize("profile", [LOCAL, LIVE])
def test_rollback_and_gates_allowed_beyond_findings(profile: Profile) -> None:
    text = make_agent(profile)
    if profile is LOCAL:
        text += "\n## Rollback\n\n```bash\nrm -rf .venv\n```\n"
    assert lint(text + "\n## Approval gates\n\nDBA sign-off.\n") == []


def test_section_order() -> None:
    text = make_agent().replace("## Scope\n\nSample scope.\n\n", "")
    text = text.replace("## Output", "## Scope\n\nSample scope.\n\n## Output")
    findings = [f for f in lint(text) if f.rule == "heading-order"]
    assert findings and "comes before" in findings[0].message


def test_domain_section_after_output() -> None:
    text = make_agent().replace("## Output", "## Late domain\n\nText.\n\n## Output")
    text = text.replace("## Sample domain\n\nDomain detail.\n\n", "")
    assert lint(text) == []
    text = make_agent() + "\n## Trailing domain\n\nText.\n"
    assert rules(lint(text)) == {"heading-order"}


def test_domain_section_before_how_you_work() -> None:
    text = make_agent().replace("## Scope", "## Early\n\nText.\n\n## Scope")
    assert "heading-order" in rules(lint(text))


def test_duplicate_fixed_heading() -> None:
    text = make_agent().replace("## Sample domain", "## Scope")
    assert "heading-duplicate" in rules(lint(text))


def test_operating_notes_heading_outside_stamp() -> None:
    text = make_agent().replace("## Sample domain", "## Operating notes")
    assert "heading-operating-notes" in rules(lint(text))


@pytest.mark.parametrize(
    ("heading", "rule"),
    [
        ("## scope", "heading-near-miss"),
        ("##  Scope", "heading-near-miss"),
        ("##Scope", "heading-near-miss"),
        ("##Sample domain", "heading-format"),
        ("## Sample domain ", "heading-format"),
        ("#  Sample domain", "heading-level"),
        ("#### Sample domain", "heading-level"),
    ],
)
def test_heading_format(heading: str, rule: str) -> None:
    text = make_agent().replace(
        "## Scope" if "cope" in heading else "## Sample domain", heading
    )
    assert rule in rules(lint(text))


def test_h3_format_and_placement() -> None:
    text = make_agent().replace("Domain detail.", "### Detail \n\nText.")
    assert rules(lint(text)) == {"heading-format"}
    text = make_agent().replace("2. Report.", "2. Report.\n\n### Step detail")
    assert rules(lint(text)) == {"heading-h3"}


# -- How you work ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("how", "wording"),
    [
        ("Prose first.\n1. Read.", "must open with '1. '"),
        ("1. Read.\n- bullet", "not a numbered item"),
        ("1. Read.\n  two-space continuation", "not a numbered item"),
        ("", "holds no numbered list"),
    ],
)
def test_how_you_work_is_a_numbered_list(how: str, wording: str) -> None:
    text = make_agent().replace("1. Read.\n2. Report.\n   Continued.", how)
    messages = [f.message for f in lint(text) if f.rule == "how-you-work"]
    assert len(messages) == 1 and wording in messages[0]


# -- Markup ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("line", "rule"),
    [
        ("Setext\n===", "heading-setext"),
        ("Setext\n  ---", "heading-setext"),
        ("**Bold only**", "bold-only-line"),
        ("**Bold label**:", "bold-only-line"),
        ("<!-- note -->", "html-comment"),
        ("  ## Indented", "heading-format"),
    ],
)
def test_markup(line: str, rule: str) -> None:
    text = make_agent().replace("Domain detail.", line)
    assert rule in rules(lint(text))


@pytest.mark.parametrize(
    "line",
    [
        "- item\n---",  # a thematic break after a list, not a setext underline
        "Text with **bold** inside.",
        "    # indented four spaces is code, not a heading",
    ],
)
def test_markup_false_positives(line: str) -> None:
    assert lint(make_agent().replace("Domain detail.", line)) == []


def test_code_fences_hide_markup() -> None:
    code = "~~~~\n# comment\n**bold**\n<!-- x -->\n```\nstill code\n~~~~"
    assert lint(make_agent().replace("Domain detail.", code)) == []


# -- Banned content --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("line", "rule"),
    [
        ("# TEMPLATE: fill in", "template-leftover"),
        ("See <!-- TEMPLATE: x -->", "template-leftover"),
        ("When invoked:", "banned-when-invoked"),
        ("On invocation: do it", "banned-when-invoked"),
        ("touch EMERGENCY_STOP", "banned-emergency-stop"),
        ("Open a Change Ticket first.", "banned-approval-gate"),
        ("read -p 'Continue?'", "banned-approval-gate"),
        ("**Environment note:** local", "banned-environment-preamble"),
    ],
)
def test_banned_content(line: str, rule: str) -> None:
    assert rule in rules(lint(make_agent().replace("Domain detail.", line)))


def test_banned_content_in_frontmatter_and_code() -> None:
    text = make_agent(description="When invoked: review.")
    assert "banned-when-invoked" in rules(lint(text))
    text = make_agent().replace("Domain detail.", "```\nWhen invoked:\n```")
    assert "banned-when-invoked" in rules(lint(text))


@pytest.mark.parametrize(
    "heading",
    [
        "## Security Safeguards",
        "### Emergency Stop Procedures",
        "## Input validation",
        "## Environment Adaptability (all)",
        "## Approval Gates",
    ],
)
def test_retired_headings(heading: str) -> None:
    text = make_agent(LIVE).replace("## Sample domain", heading)
    assert "banned-heading" in rules(lint(text))


def test_auto_approve_only_banned_under_rollback() -> None:
    apply = "terraform apply -auto-approve"
    text = make_agent(LIVE).replace("helm rollback sample 1", apply)
    findings = [f for f in lint(text) if f.rule == "banned-auto-approve"]
    assert len(findings) == 1
    assert lint(make_agent(LIVE).replace("Domain detail.", apply)) == []


@pytest.mark.parametrize(
    "line",
    [
        "Reach 95% coverage.",
        "Accuracy of 99.",
        "Latency: <= 200 in tests.",
        "Respond in < 5 min always.",
    ],
)
def test_invented_metric_only_warns(line: str) -> None:
    findings = lint(make_agent().replace("Domain detail.", line))
    assert [(f.severity, f.rule) for f in findings] == [
        (Severity.WARN, "metric-invented")
    ]


# -- Shared parsing ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("tools", "profile"),
    [
        ([], FINDINGS),
        (["Read", "Grep", "Glob"], FINDINGS),
        (["Read", "Bash", "WebFetch"], FINDINGS),
        (["Read", "Write"], LOCAL),
        (["Edit"], LOCAL),
        (["NotebookEdit", "Bash"], LOCAL),
    ],
)
def test_derived_profile(tools: list[str], profile: Profile) -> None:
    assert agent_file.derived_profile(tools) is profile


@pytest.mark.parametrize(
    ("marker", "tools", "profile"),
    [
        (agent_file.begin_marker(LIVE), ["Read"], LIVE),
        (agent_file.begin_marker(LIVE), ["Read", "Write"], LIVE),
        (agent_file.begin_marker(FINDINGS), ["Read", "Write"], LOCAL),
        (agent_file.begin_marker(LOCAL), ["Read"], FINDINGS),
        ("<!-- BEGIN GENERATED: operating-notes tier=5 -->", ["Read"], FINDINGS),
        (None, ["Write"], LOCAL),
    ],
)
def test_profile_of(marker: str | None, tools: list[str], profile: Profile) -> None:
    assert agent_file.profile_of(tools, marker) is profile


def test_begin_marker_and_marker_profile_round_trip() -> None:
    for profile in Profile:
        marker = agent_file.begin_marker(profile)
        assert marker == f"<!-- BEGIN GENERATED: operating-notes profile={profile} -->"
        assert agent_file.marker_profile(marker) == str(profile)
    legacy = "<!-- BEGIN GENERATED: operating-notes tier=2 -->"
    assert agent_file.marker_profile(legacy) is None


def test_split_lines() -> None:
    assert agent_file.split_lines("a\r\nb\n") == ["a", "b"]
    assert agent_file.split_lines("a\rb") == ["a\rb"]
    assert agent_file.split_lines("a\n\n") == ["a", ""]
    assert agent_file.split_lines("") == []


def test_allowlist_parse() -> None:
    allow = Allowlist.parse(
        "# header: comment\nx-agent: sonnet-instead-of-opus # why\n"
    )
    assert allow.allows("x-agent", "sonnet-instead-of-opus")
    assert not allow.allows("header", "comment")
