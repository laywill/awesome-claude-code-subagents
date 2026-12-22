"""Frontmatter rules for scripts/agent_lint.py: keys, values and profile rules.

Every check reports through an Emit callback, so this module knows nothing of
findings or files. The profile (scripts/agent_file.py) sets color, effort and
maxTurns, per the profile table in decision record 0001 (docs/decisions/).
"""

from __future__ import annotations

import re

from agent_file import Allowlist, Frontmatter, Profile
from lint_model import Emit, Severity

C, F = Severity.RATCHETED, Severity.FAIL

ALLOWED_KEYS = {
    "name",
    "description",
    "tools",
    "model",
    "color",
    "effort",
    "maxTurns",
}
FORBIDDEN_KEYS = {"permissionMode", "hooks", "mcpServers", "initialPrompt"}
NOT_USED_KEYS = {
    "isolation",
    "memory",
    "skills",
    "background",
    "omitClaudeMd",
    "experimental",
}
REAL_TOOLS = {
    "Agent",
    "AskUserQuestion",
    "Bash",
    "Edit",
    "ExitPlanMode",
    "Glob",
    "Grep",
    "LSP",
    "NotebookEdit",
    "PowerShell",
    "Read",
    "Skill",
    "Task",
    "TodoWrite",
    "WebFetch",
    "WebSearch",
    "Write",
}
MODELS = ("haiku", "sonnet", "opus")
PROFILE_COLOR = {
    Profile.FINDINGS: "green",
    Profile.LOCAL: "yellow",
    Profile.LIVE: "red",
}
LIVE_MAX_TURNS = 40
NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
ALLOWLIST_NOTE = "scripts/lint-allowlist.txt"
SONNET_RULE = "sonnet-instead-of-opus"


def check_frontmatter(
    fm: Frontmatter, profile: Profile, allow: Allowlist, emit: Emit
) -> None:
    """Keys, values and per-profile rules for one file."""
    check_keys(fm, emit)
    name, model = fm.get("name"), fm.get("model")
    if not NAME_RE.fullmatch(name):
        emit(C, "name-format", f"name '{name}' is not kebab-case")
    check_description(fm, emit)
    if model not in MODELS:
        emit(C, "model-value", f"model '{model}' is not haiku, sonnet or opus")
    check_tool_names("tools", fm.tool_set("tools"), emit)

    color = fm.get("color")
    if color != PROFILE_COLOR[profile]:
        emit(
            C,
            "color-profile",
            f"color is '{color or '<absent>'}', profile {profile} requires "
            f"'{PROFILE_COLOR[profile]}'",
        )
    sonnet_exempt = allow.allows(name, SONNET_RULE)
    if sonnet_exempt and profile is Profile.LIVE:
        emit(
            F,
            "allowlist-misapplied",
            f"{ALLOWLIST_NOTE} has '{name}: {SONNET_RULE}', which applies only to "
            "agents that are not live; live sonnet agents set effort: high anyway",
        )
    check_effort(model, fm.get("effort"), profile, sonnet_exempt, emit)
    check_max_turns(fm.get("maxTurns"), profile, emit)


def check_keys(fm: Frontmatter, emit: Emit) -> None:
    """Only the keys the catalog uses; misspellings are silently ignored."""
    for key in fm.keys:
        if key in ALLOWED_KEYS:
            continue
        if key == "disallowedTools":
            emit(
                C,
                "disallowed-tools",
                "disallowedTools is not used: tools already excludes every tool it "
                "doesn't list; delete the line",
            )
            continue
        if key in FORBIDDEN_KEYS:
            msg = f"'{key}' is forbidden: plugin agents ignore it"
        elif key in NOT_USED_KEYS:
            msg = f"'{key}' is a Claude Code field this catalog doesn't use"
        else:
            msg = (
                f"'{key}' is not a recognised key "
                "(Claude Code silently ignores misspellings)"
            )
        emit(C, "frontmatter-key", msg)


def check_description(fm: Frontmatter, emit: Emit) -> None:
    """One line, no examples, at most 250 characters."""
    desc = fm.get("description")
    if len(desc) > 250:
        emit(
            C,
            "description-length",
            f"description is {len(desc)} characters, over the 250 limit",
        )
    if "<example" in desc:
        emit(C, "description-format", "description holds an <example> block")
    # A block scalar (| or >) reads back as its indicator; an escaped \n is a
    # second line in disguise.
    block_scalar = re.fullmatch(r"[|>][-+]?", desc)
    if fm.description_multiline or block_scalar or "\\n" in desc:
        emit(C, "description-format", "description spans more than one line")


def check_tool_names(key: str, tools: list[str], emit: Emit) -> None:
    """Every entry is a plain, real tool name."""
    for tool in tools:
        if "(" in tool or tool.startswith("mcp__"):
            emit(C, "tools-format", f"{key} holds a specifier or MCP pattern: {tool}")
        elif tool not in REAL_TOOLS:
            emit(C, "tools-format", f"{key} holds an unrecognised tool name: {tool}")


def check_effort(
    model: str, effort: str, profile: Profile, sonnet_exempt: bool, emit: Emit
) -> None:
    """effort: high on a live sonnet agent, or an allowlisted one that isn't live."""
    if effort and effort != "high":
        emit(
            C,
            "effort",
            f"effort '{effort}' is not allowed; the only allowed value is high",
        )
    if effort and model in ("haiku", "opus"):
        emit(C, "effort", f"effort must be absent on {model}")
    if model == "sonnet":
        check_sonnet_effort(effort, profile, sonnet_exempt, emit)


def check_sonnet_effort(
    effort: str, profile: Profile, sonnet_exempt: bool, emit: Emit
) -> None:
    """Required on live; elsewhere only with an allowlist entry."""
    if profile is Profile.LIVE and effort != "high":
        emit(C, "effort", "live sonnet agents require effort: high")
    if profile is not Profile.LIVE and effort and not sonnet_exempt:
        emit(
            C,
            "effort",
            f"profile {profile} sets effort without a {SONNET_RULE} entry in "
            f"{ALLOWLIST_NOTE}",
        )


def check_max_turns(max_turns: str, profile: Profile, emit: Emit) -> None:
    """Required on live, at most 40; absent otherwise."""
    if max_turns and not re.fullmatch(r"[1-9][0-9]*", max_turns):
        emit(C, "maxturns", f"maxTurns '{max_turns}' is not a positive integer")
        return
    if profile is not Profile.LIVE:
        if max_turns:
            emit(C, "maxturns", f"profile {profile} must not set maxTurns")
        return
    if not max_turns:
        emit(C, "maxturns", f"live agents require maxTurns, at most {LIVE_MAX_TURNS}")
    elif int(max_turns) > LIVE_MAX_TURNS:
        emit(
            C,
            "maxturns",
            f"live agents set maxTurns at most {LIVE_MAX_TURNS}, got '{max_turns}'",
        )
