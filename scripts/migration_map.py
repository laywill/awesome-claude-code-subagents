"""Compare two catalog trees and classify every agent and plugin.

The agent and plugin migration map for an upgrade guide, built from two
snapshots of the repository and a hand-reviewed overlay. Standard library
only. `gen_migration_map.py` is the command line; this module holds the
logic so the tests can drive it with in-memory trees.

Each agent name seen at either ref gets one status:

    unchanged  same name, same category directory
    moved      same name, another category directory
    renamed    gone; the overlay names the agent new at the new ref that is
               the same agent under another name
    merged     gone; the overlay names the catalog agent that absorbed it
    deleted    gone; the overlay names a Claude Code built-in, or nothing
    added      new at the new ref, and not the new name of a renamed agent

Git records a merge of two agents as a deletion, so a removed agent with no
overlay entry is a problem, and so is an overlay entry for an agent that was
not removed. Each plugin at the old ref is matched by name at the new ref,
or else through the new marketplace's `renames` map.
"""

from __future__ import annotations

import json
import re

# git runs from PATH with an argument list and no shell. nosec: B404
import subprocess  # nosec B404
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import PurePosixPath
from typing import Any, Protocol

# Both v2's numbered directories (categories/03-analysis-and-review/) and
# v3's plain ones (categories/review/) match: the directory is any one
# path segment.
AGENT_RE = re.compile(r"^categories/([^/]+)/([^/]+)\.md$")
PLUGIN_RE = re.compile(r"^categories/([^/]+)/\.claude-plugin/plugin\.json$")
MARKETPLACE = ".claude-plugin/marketplace.json"
FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$")

# Claude Code's own agents, which an overlay may name as a successor.
BUILTINS = frozenset({"Explore", "Plan", "general-purpose", "claude"})

# What each overlay fate may name as its successor, given the agents at the
# old and new refs. A rename's new name must not exist at the old ref, or the
# entry describes a merge.
SuccessorRule = Callable[[str | None, Mapping[str, Any], Mapping[str, Any]], bool]
SUCCESSOR_RULES: dict[str, SuccessorRule] = {
    "merged": lambda to, _old, new: to in new,
    "renamed": lambda to, old, new: to in new and to not in old,
    "deleted": lambda to, _old, _new: to is None or to in BUILTINS,
}
SUCCESSOR_EXPECTED = {
    "merged": "an agent at the new ref",
    "renamed": "an agent new at the new ref",
    "deleted": "null or a built-in (" + ", ".join(sorted(BUILTINS)) + ")",
}


class Tree(Protocol):
    """The two operations a snapshot needs from a repository tree."""

    def paths(self) -> list[str]:
        """Every file path in the tree, relative to the repository root."""

    def read(self, path: str) -> str:
        """The text of one file."""


@dataclass(frozen=True)
class GitTree:
    """A tree read from git objects at `ref`, without a checkout."""

    ref: str
    repo: str = "."

    def git(self, *args: str, stdin: bytes = b"") -> bytes:
        """Run git in the repository and return its stdout."""
        # git from PATH, an argument list, no shell. nosec: B603 B607
        done = subprocess.run(  # nosec B603 B607
            ["git", "-C", self.repo, *args],
            check=True,
            capture_output=True,
            input=stdin,
        )
        return done.stdout

    def paths(self) -> list[str]:
        """The catalog's file paths at `ref`."""
        return list(self.blobs)

    def read(self, path: str) -> str:
        """The text of `path` at `ref`."""
        return self.blobs[path]

    @cached_property
    def blobs(self) -> dict[str, str]:
        """Every file under categories/, and the marketplace manifest.

        One `git cat-file --batch` reads them all: a process per file is
        slow enough on Windows to matter at two hundred agents.
        """
        listing = self.git(
            "ls-tree", "-r", "--name-only", self.ref, "--", "categories", MARKETPLACE
        )
        paths = listing.decode("utf-8").splitlines()
        request = "".join(f"{self.ref}:{path}\n" for path in paths)
        out = self.git("cat-file", "--batch", stdin=request.encode("utf-8"))
        blobs: dict[str, str] = {}
        for path in paths:
            header, out = out.split(b"\n", 1)
            size = int(header.split()[2])
            blobs[path] = out[:size].decode("utf-8")
            out = out[size + 1 :]
        return blobs


@dataclass(frozen=True)
class Agent:
    """One agent file's place and grants."""

    category: str
    plugin: str | None
    tools: tuple[str, ...]
    model: str | None

    def as_json(self) -> dict[str, Any]:
        """The agent as a JSON object."""
        return {
            "category": self.category,
            "plugin": self.plugin,
            "tools": list(self.tools),
            "model": self.model,
        }


@dataclass(frozen=True)
class Plugin:
    """One plugin manifest."""

    name: str
    directory: str
    version: str | None

    def as_json(self) -> dict[str, Any]:
        """The plugin as a JSON object."""
        return {"name": self.name, "directory": self.directory, "version": self.version}


@dataclass(frozen=True)
class Snapshot:
    """Every agent and plugin at one ref, and the marketplace's renames."""

    agents: Mapping[str, Agent]
    plugins: Mapping[str, Plugin]
    renames: Mapping[str, str | None]
    duplicates: tuple[str, ...] = ()


@dataclass(frozen=True)
class Fate:
    """One overlay entry: what became of a removed agent."""

    fate: str
    to: str | None
    reason: str
    prs: tuple[int, ...]
    via: tuple[str, ...] = field(default=())


def frontmatter(text: str) -> dict[str, str]:
    """Return the top-level scalar keys of a file's YAML frontmatter."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        match = FIELD_RE.match(line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("\"'")
    return fields


def tool_list(value: str | None) -> tuple[str, ...]:
    """Split a `tools` value, plain or in brackets, into sorted names."""
    if not value:
        return ()
    names = {name.strip().strip("\"'") for name in value.strip("[]").split(",")}
    return tuple(sorted(name for name in names if name))


def read_plugins(tree: Tree, paths: list[str]) -> dict[str, Plugin]:
    """Every plugin manifest under categories/, keyed by directory."""
    plugins: dict[str, Plugin] = {}
    for path in paths:
        match = PLUGIN_RE.match(path)
        if match:
            manifest = json.loads(tree.read(path))
            directory = match.group(1)
            plugins[directory] = Plugin(
                manifest["name"], directory, manifest.get("version")
            )
    return plugins


def read_snapshot(tree: Tree) -> Snapshot:
    """Read every agent, plugin and the renames map from `tree`."""
    paths = sorted(tree.paths())
    by_dir = read_plugins(tree, paths)
    agents: dict[str, Agent] = {}
    duplicates: list[str] = []
    for path in paths:
        match = AGENT_RE.match(path)
        if not match or PurePosixPath(path).stem == "README":
            continue
        directory, name = match.groups()
        if name in agents:
            duplicates.append(name)
        fields = frontmatter(tree.read(path))
        plugin = by_dir.get(directory)
        agents[name] = Agent(
            directory,
            plugin.name if plugin else None,
            tool_list(fields.get("tools")),
            fields.get("model"),
        )
    renames: dict[str, str | None] = {}
    if MARKETPLACE in paths:
        renames = dict(json.loads(tree.read(MARKETPLACE)).get("renames", {}))
    plugins = {plugin.name: plugin for plugin in by_dir.values()}
    return Snapshot(agents, plugins, renames, tuple(sorted(duplicates)))


def is_pr_list(value: Any) -> bool:
    """A non-empty list of PR numbers (ints, not bools)."""
    return (
        isinstance(value, list)
        and bool(value)
        and all(isinstance(pr, int) and not isinstance(pr, bool) for pr in value)
    )


# The overlay's schema: each key, what its value must satisfy, and how a
# FAIL line describes that. `via` is the only optional key; an explicit
# `"to": null` is required so that a misspelt `to` can't pass as null.
ENTRY_SCHEMA: dict[str, tuple[Callable[[Any], bool], str]] = {
    "fate": (lambda v: v in SUCCESSOR_RULES, "merged, renamed or deleted"),
    "to": (lambda v: v is None or isinstance(v, str), "a string or null"),
    "reason": (lambda v: isinstance(v, str) and bool(v.strip()), "a non-empty string"),
    "prs": (is_pr_list, "a non-empty list of PR numbers"),
    "via": (
        lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v),
        "a list of agent names",
    ),
}
OPTIONAL_KEYS = frozenset({"via"})


def entry_problems(name: str, entry: Any) -> list[str]:
    """Every way an overlay entry breaks the schema; empty when it fits."""
    if not isinstance(entry, dict):
        return [f"overlay entry {name} is not an object"]
    problems = [
        f"overlay entry {name} has unknown key {key!r}"
        for key in sorted(set(entry) - set(ENTRY_SCHEMA))
    ]
    problems += [
        f"overlay entry {name} lacks {key!r}"
        for key in sorted(set(ENTRY_SCHEMA) - OPTIONAL_KEYS - set(entry))
    ]
    problems += [
        f"overlay entry {name}: {key} must be {expected}, not {entry[key]!r}"
        for key, (valid, expected) in ENTRY_SCHEMA.items()
        if key in entry and not valid(entry[key])
    ]
    return problems


def parse_overlay(raw: Mapping[str, Any]) -> tuple[dict[str, Fate], list[str]]:
    """Parse an overlay, skipping `_` keys; return entries and problems."""
    fates: dict[str, Fate] = {}
    problems: list[str] = []
    for name, entry in sorted(raw.items()):
        if name.startswith("_"):
            continue
        entry_faults = entry_problems(name, entry)
        if entry_faults:
            problems += entry_faults
            continue
        fates[name] = Fate(
            entry["fate"],
            entry["to"],
            entry["reason"].strip(),
            tuple(sorted(entry["prs"])),
            tuple(sorted(entry.get("via", []))),
        )
    return fates, problems


def fate_problems(name: str, fate: Fate, old: Snapshot, new: Snapshot) -> list[str]:
    """What is wrong with the successor and chain an entry names."""
    problems = []
    if not SUCCESSOR_RULES[fate.fate](fate.to, old.agents, new.agents):
        problems.append(
            f"{name} is {fate.fate} into {fate.to!r}, which is not "
            f"{SUCCESSOR_EXPECTED[fate.fate]}"
        )
    problems += [
        f"{name} passes via {gone}, which is still an agent"
        for gone in fate.via
        if gone in new.agents
    ]
    return problems


def tools_diff(old: Agent, new: Agent) -> dict[str, list[str]]:
    """The tools an agent kept under its name gained and lost."""
    return {
        "tools_added": sorted(set(new.tools) - set(old.tools)),
        "tools_removed": sorted(set(old.tools) - set(new.tools)),
    }


def kept_row(old: Agent | None, new: Agent) -> dict[str, Any]:
    """The row for an agent present at the new ref."""
    if old is None:
        return {"status": "added", "new": new.as_json()}
    status = "unchanged" if old.category == new.category else "moved"
    return {"status": status, "new": new.as_json(), **tools_diff(old, new)}


def removed_row(before: Agent, fate: Fate, new: Snapshot) -> dict[str, Any]:
    """The row for an agent gone from the new ref, as its overlay entry says.

    A renamed agent is the same agent, so its row also carries the tools
    diff against its new name.
    """
    successor = new.agents.get(fate.to) if fate.to else None
    renamed = fate.fate == "renamed"
    return {
        **(tools_diff(before, successor) if renamed and successor else {}),
        "status": fate.fate,
        "new": successor.as_json() if successor else None,
        "successor": fate.to,
        "via": list(fate.via),
        "prs": list(fate.prs),
        "reason": fate.reason,
    }


ROW_DEFAULTS: dict[str, Any] = {
    "old": None,
    "new": None,
    "successor": None,
    "via": [],
    "prs": [],
    "reason": None,
    "tools_added": [],
    "tools_removed": [],
}


def agent_rows(
    old: Snapshot, new: Snapshot, fates: Mapping[str, Fate]
) -> tuple[list[dict[str, Any]], list[str]]:
    """One row per agent name at either ref, and the problems found."""
    rows: list[dict[str, Any]] = []
    problems: list[str] = []
    # A new name is reported on its old name's renamed row, not as added.
    new_names = {f.to for f in fates.values() if f.fate == "renamed"}
    for name in sorted(set(old.agents) | (set(new.agents) - new_names)):
        before, after = old.agents.get(name), new.agents.get(name)
        row: dict[str, Any] = {**ROW_DEFAULTS, "name": name}
        row["old"] = before.as_json() if before else None
        if after is not None:
            row.update(kept_row(before, after))
            if name in fates:
                problems.append(f"overlay entry {name} applies to no removed agent")
        elif before is not None and name in fates:
            row.update(removed_row(before, fates[name], new))
            problems += fate_problems(name, fates[name], old, new)
        else:
            problems.append(f"{name} was removed and the overlay has no entry")
            continue
        rows.append(row)
    stale = sorted(set(fates) - set(old.agents) - set(new.agents))
    problems += [f"overlay entry {name} names no agent at either ref" for name in stale]
    return rows, problems


def resolve_rename(name: str, new: Snapshot) -> tuple[str | None, str | None]:
    """Follow `renames` from `name`; return (plugin or None, problem)."""
    seen = {name}
    target: str | None = name
    while target is not None and target not in new.plugins:
        if target not in new.renames:
            return None, f"plugin {name} is gone and renames does not map it"
        target = new.renames[target]
        if target in seen:
            return None, f"plugin {name} has a renames cycle"
        seen.add(target or "")
    return target, None


def plugin_status(old: Plugin, new: Plugin | None) -> str:
    """How one old plugin reached the new ref."""
    if new is None:
        return "removed"
    if new.name != old.name:
        return "renamed"
    return "unchanged" if new.directory == old.directory else "moved"


def plugin_rows(old: Snapshot, new: Snapshot) -> tuple[list[dict[str, Any]], list[str]]:
    """One row per plugin at either ref, and the problems found."""
    rows: list[dict[str, Any]] = []
    problems: list[str] = []
    reached: set[str] = set()
    for name in sorted(old.plugins):
        target, problem = resolve_rename(name, new)
        if problem:
            problems.append(problem)
            continue
        after = new.plugins[target] if target else None
        reached.add(target or "")
        rows.append(
            {
                "status": plugin_status(old.plugins[name], after),
                "old": old.plugins[name].as_json(),
                "new": after.as_json() if after else None,
            }
        )
    rows += [
        {"status": "added", "old": None, "new": new.plugins[name].as_json()}
        for name in sorted(set(new.plugins) - reached)
    ]
    return rows, problems


def build_document(
    refs: tuple[str, str],
    old: Snapshot,
    new: Snapshot,
    overlay: Mapping[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """The whole migration map, and every problem found building it."""
    fates, problems = parse_overlay(overlay)
    problems += [f"duplicate agent name at {refs[0]}: {n}" for n in old.duplicates]
    problems += [f"duplicate agent name at {refs[1]}: {n}" for n in new.duplicates]
    agents, agent_problems = agent_rows(old, new, fates)
    plugins, plugin_problems = plugin_rows(old, new)
    doc = {
        "old_ref": refs[0],
        "new_ref": refs[1],
        "summary": {
            "agents_old": len(old.agents),
            "agents_new": len(new.agents),
            "agent_status": dict(sorted(Counter(r["status"] for r in agents).items())),
            "plugins_old": len(old.plugins),
            "plugins_new": len(new.plugins),
            "plugin_status": dict(
                sorted(Counter(r["status"] for r in plugins).items())
            ),
        },
        "agents": agents,
        "plugins": plugins,
    }
    return doc, problems + agent_problems + plugin_problems


def dumps(doc: Mapping[str, Any]) -> str:
    """The document as deterministic JSON text: sorted keys, LF, final newline."""
    return json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
