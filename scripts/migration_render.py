"""Render the migration map's tables into marked regions of a Markdown file.

Each region sits between a pair of comment markers, for example

    <!-- BEGIN GENERATED: migration-agents -->
    ...
    <!-- END GENERATED: migration-agents -->

and is rewritten whole from the JSON document that `migration_map.py`
builds, so CI's freshness check covers the tables as well as the JSON.
Standard library only.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from typing import Any

BEGIN = "<!-- BEGIN GENERATED: migration-{} -->"
END = "<!-- END GENERATED: migration-{} -->"

AGENT_HEADER = ("v2 agent", "Status", "v2 plugin", "In v3", "PR", "Why")
PLUGIN_HEADER = (
    "v2 plugin",
    "v2 directory",
    "v2 version",
    "Status",
    "v3 plugin",
    "v3 directory",
    "v3 version",
)
TOOLS_HEADER = ("Agent", "v3 plugin", "Tools removed", "Tools added")
NO_TOOL_CHANGES = "No surviving agent has a different `tools` list."


def code(value: str | None) -> str:
    """A value in backticks, or a dash when there is none."""
    return f"`{value}`" if value else "-"


def cell(text: str) -> str:
    """Escape a value for a table cell."""
    return text.replace("|", "\\|").replace("\n", " ")


def table(header: tuple[str, ...], rows: Sequence[tuple[str, ...]]) -> str:
    """A Markdown table, one line per row."""
    lines = ["| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join("---" for _ in header) + " |")
    lines += ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def plugin_of(side: Mapping[str, Any] | None) -> str | None:
    """The plugin name on one side of a row, if that side exists."""
    return side["plugin"] if side else None


def where_now(row: Mapping[str, Any]) -> str:
    """Where an agent's job lives in v3."""
    successor = row["successor"]
    if successor and row["new"]:
        return f"{code(successor)} in {code(row['new']['plugin'])}"
    if successor:
        return f"built-in {code(successor)}"
    if row["new"]:
        return f"{code(row['name'])} in {code(row['new']['plugin'])}"
    return "nothing"


def agent_line(row: Mapping[str, Any]) -> tuple[str, ...]:
    """One row of the agent table."""
    return (
        code(row["name"]),
        row["status"],
        code(plugin_of(row["old"])),
        where_now(row),
        ", ".join(f"#{pr}" for pr in row["prs"]) or "-",
        row["reason"] or "-",
    )


def render_agents(doc: Mapping[str, Any]) -> str:
    """Every agent: what happened to it, and where its job is now."""
    return table(AGENT_HEADER, [agent_line(row) for row in doc["agents"]])


def plugin_side(side: Mapping[str, Any] | None) -> tuple[str, str, str]:
    """Name, directory and version on one side of a plugin row."""
    if not side:
        return "-", "-", "-"
    return code(side["name"]), code(side["directory"]), side["version"] or "-"


def render_plugins(doc: Mapping[str, Any]) -> str:
    """Every plugin: its v2 and v3 name, directory and version."""
    rows = [
        (*plugin_side(row["old"]), row["status"], *plugin_side(row["new"]))
        for row in doc["plugins"]
    ]
    return table(PLUGIN_HEADER, rows)


def render_tools(doc: Mapping[str, Any]) -> str:
    """Agents kept, under their name or a new one, whose `tools` changed."""
    rows = [
        (
            code(row["name"]),
            code(plugin_of(row["new"])),
            ", ".join(row["tools_removed"]) or "-",
            ", ".join(row["tools_added"]) or "-",
        )
        for row in doc["agents"]
        if row["tools_added"] or row["tools_removed"]
    ]
    return table(TOOLS_HEADER, rows) if rows else NO_TOOL_CHANGES


def counted(count: int, noun: str) -> str:
    """`count` and `noun`, plural unless the count is one."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def render_summary(doc: Mapping[str, Any]) -> str:
    """The headline counts, and the new plugins by name."""
    summary, status = doc["summary"], doc["summary"]["agent_status"]
    plugins = sorted({row["new"]["name"] for row in doc["plugins"] if row["new"]})
    return (
        f"{doc['old_ref']} had {counted(summary['agents_old'], 'agent')} in "
        f"{counted(summary['plugins_old'], 'plugin')}. v3 has "
        f"{counted(summary['agents_new'], 'agent')} in "
        f"{counted(summary['plugins_new'], 'plugin')}: "
        + ", ".join(code(name) for name in plugins)
        + ". Of the old agents, "
        f"{status.get('unchanged', 0) + status.get('moved', 0)} survive under "
        f"their own name, {status.get('renamed', 0)} survive under a new name, "
        f"{status.get('merged', 0)} were merged into another "
        f"agent and {status.get('deleted', 0)} were deleted. v3 adds "
        f"{counted(status.get('added', 0), 'agent')}."
    )


RENDERERS: dict[str, Callable[[Mapping[str, Any]], str]] = {
    "summary": render_summary,
    "agents": render_agents,
    "plugins": render_plugins,
    "tools": render_tools,
}


def replace_region(text: str, name: str, body: str) -> str:
    """Replace the content of region `name` in `text` with `body`."""
    begin, end = re.escape(BEGIN.format(name)), re.escape(END.format(name))
    pattern = re.compile(f"({begin})\n.*?({end})", re.DOTALL)
    if len(pattern.findall(text)) != 1:
        raise ValueError(f"expected one migration-{name} region with both markers")
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text)


def update_regions(text: str, doc: Mapping[str, Any]) -> str:
    """Rewrite every generated region in `text` from `doc`."""
    for name, render in RENDERERS.items():
        text = replace_region(text, name, render(doc))
    return text
