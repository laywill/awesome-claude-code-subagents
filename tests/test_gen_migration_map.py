"""Behaviour of the v2 to v3 migration map (#392).

scripts/migration_map.py classifies agents and plugins between two trees,
scripts/migration_render.py renders the tables, and
scripts/gen_migration_map.py ties them to git. The trees here are built in
memory, except one end-to-end run against a throwaway git repository.
"""

# pylint: disable=missing-function-docstring

from __future__ import annotations

import json

# The end-to-end test drives git in a temporary repository. nosec: B404
import subprocess  # nosec B404
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from gen_migration_map import main
from migration_map import (
    Snapshot,
    build_document,
    dumps,
    frontmatter,
    parse_overlay,
    read_snapshot,
    tool_list,
)
from migration_render import NO_TOOL_CHANGES, update_regions

MARKETPLACE = ".claude-plugin/marketplace.json"


@dataclass(frozen=True)
class DictTree:
    """A tree held in memory, path to text."""

    files: dict[str, str]

    def paths(self) -> list[str]:
        return list(self.files)

    def read(self, path: str) -> str:
        return self.files[path]


def agent_file(tools: str = "Read, Grep", model: str = "sonnet") -> str:
    return f"---\nname: x\ntools: {tools}\nmodel: {model}\n---\n\nYou are x.\n"


def make_tree(
    agents: dict[str, str],
    plugins: dict[str, str],
    renames: dict[str, str | None] | None = None,
) -> DictTree:
    """agents: path under categories/ to tools; plugins: directory to name."""
    files = {f"categories/{path}": agent_file(tools) for path, tools in agents.items()}
    for directory, name in plugins.items():
        manifest = {"name": name, "version": "1.0.0"}
        files[f"categories/{directory}/.claude-plugin/plugin.json"] = json.dumps(
            manifest
        )
        files[f"categories/{directory}/README.md"] = "# not an agent\n"
    if renames is not None:
        files[MARKETPLACE] = json.dumps({"renames": renames})
    return DictTree(files)


def snap(
    agents: dict[str, str],
    plugins: dict[str, str],
    renames: dict[str, str | None] | None = None,
) -> Snapshot:
    return read_snapshot(make_tree(agents, plugins, renames))


def entry(fate: str, to: str | None = None, **extra: Any) -> dict[str, Any]:
    return {"fate": fate, "to": to, "reason": "Because.", "prs": [9], **extra}


OLD = snap(
    {
        "review/same.md": "Read",
        "01-research/moved.md": "Read, Grep",
        "01-research/absorbed.md": "Read",
        "07-lang/gone.md": "Read, Write",
        "07-lang/explorer.md": "Read",
        "01-research/oldname.md": "Read, Grep",
    },
    {"review": "p-review", "01-research": "p-research", "07-lang": "p-lang"},
)
NEW = snap(
    {
        "review/same.md": "Read",
        "review/moved.md": "Read, Bash",
        "review/fresh.md": "Read",
        "review/newname.md": "Read, Write",
    },
    {"review": "p-review"},
    {"p-research": "p-review", "p-lang": None},
)
OVERLAY: dict[str, Any] = {
    "_comment": "ignored",
    "absorbed": entry("merged", "moved"),
    "gone": entry("deleted", via=["older"]),
    "explorer": entry("deleted", "Explore"),
    "oldname": entry("renamed", "newname"),
}


def build(
    overlay: dict[str, Any] | None = None,
    old: Snapshot = OLD,
    new: Snapshot = NEW,
) -> tuple[dict[str, Any], list[str]]:
    return build_document(
        ("v2", "v3"), old, new, OVERLAY if overlay is None else overlay
    )


def rows_by_name() -> dict[str, dict[str, Any]]:
    doc, problems = build()
    assert problems == []
    return {row["name"]: row for row in doc["agents"]}


@pytest.mark.parametrize(
    ("name", "status"),
    [
        ("same", "unchanged"),
        ("moved", "moved"),
        ("absorbed", "merged"),
        ("gone", "deleted"),
        ("explorer", "deleted"),
        ("fresh", "added"),
        ("oldname", "renamed"),
    ],
)
def test_each_agent_gets_its_status(name: str, status: str) -> None:
    assert rows_by_name()[name]["status"] == status


def test_summary_counts_statuses() -> None:
    doc, _ = build()
    assert doc["summary"]["agent_status"] == {
        "added": 1,
        "deleted": 2,
        "merged": 1,
        "moved": 1,
        "renamed": 1,
        "unchanged": 1,
    }
    assert (doc["summary"]["agents_old"], doc["summary"]["agents_new"]) == (6, 4)


def test_merged_row_carries_the_successor_and_where_it_lives() -> None:
    row = rows_by_name()["absorbed"]
    assert row["successor"] == "moved"
    assert row["new"]["plugin"] == "p-review"
    assert row["old"] == {
        "category": "01-research",
        "plugin": "p-research",
        "tools": ["Read"],
        "model": "sonnet",
    }
    assert (row["prs"], row["reason"]) == ([9], "Because.")


def test_renamed_row_carries_its_new_name_and_tools_diff() -> None:
    row = rows_by_name()["oldname"]
    assert (row["successor"], row["new"]["plugin"]) == ("newname", "p-review")
    assert (row["tools_added"], row["tools_removed"]) == (["Write"], ["Grep"])


def test_a_rename_target_gets_no_added_row_of_its_own() -> None:
    assert "newname" not in rows_by_name()


def test_deleted_row_has_no_new_side_but_keeps_its_chain() -> None:
    row = rows_by_name()["gone"]
    assert (row["new"], row["successor"], row["via"]) == (None, None, ["older"])
    assert rows_by_name()["explorer"]["successor"] == "Explore"


def test_tools_diff_is_reported_for_agents_kept_under_their_name() -> None:
    rows = rows_by_name()
    assert (rows["moved"]["tools_added"], rows["moved"]["tools_removed"]) == (
        ["Bash"],
        ["Grep"],
    )
    assert rows["same"]["tools_added"] == rows["same"]["tools_removed"] == []


@pytest.mark.parametrize(
    ("overlay", "problem"),
    [
        (
            {k: v for k, v in OVERLAY.items() if k != "gone"},
            "gone was removed and the overlay has no entry",
        ),
        (
            {**OVERLAY, "absorbed": entry("merged", "nowhere")},
            "absorbed is merged into 'nowhere', which is not an agent at the new ref",
        ),
        (
            {**OVERLAY, "absorbed": entry("merged", "Explore")},
            "absorbed is merged into 'Explore', which is not an agent",
        ),
        (
            {**OVERLAY, "gone": entry("deleted", "moved")},
            "gone is deleted into 'moved', which is not null or a built-in",
        ),
        (
            {**OVERLAY, "gone": entry("deleted", via=["same"])},
            "gone passes via same, which is still an agent",
        ),
        (
            {**OVERLAY, "same": entry("deleted")},
            "overlay entry same applies to no removed agent",
        ),
        (
            {**OVERLAY, "ghost": entry("deleted")},
            "overlay entry ghost names no agent at either ref",
        ),
        (
            {**OVERLAY, "gone": entry("lost")},
            "overlay entry gone: fate must be merged, renamed or deleted, not 'lost'",
        ),
        (
            {**OVERLAY, "oldname": entry("renamed", "nowhere")},
            "oldname is renamed into 'nowhere', which is not an agent new at the new",
        ),
        (
            {**OVERLAY, "oldname": entry("renamed", "same")},
            "oldname is renamed into 'same', which is not an agent new at the new",
        ),
        ({**OVERLAY, "gone": entry("deleted", reason=" ")}, "reason must be a non"),
        ({**OVERLAY, "gone": entry("deleted", reason=7)}, "reason must be a non"),
        ({**OVERLAY, "gone": entry("deleted", prs=[])}, "prs must be a non-empty"),
        ({**OVERLAY, "gone": entry("deleted", prs=["#400"])}, "prs must be a non"),
        ({**OVERLAY, "gone": entry("deleted", prs=[True])}, "prs must be a non"),
        ({**OVERLAY, "gone": entry("deleted", prs=400)}, "prs must be a non"),
        (
            {**OVERLAY, "gone": entry("deleted", via="older")},
            "overlay entry gone: via must be a list of agent names, not 'older'",
        ),
        ({**OVERLAY, "gone": entry("deleted", via=[1])}, "via must be a list"),
        ({**OVERLAY, "gone": {**entry("deleted"), "to": ["x"]}}, "to must be a string"),
        (
            {**OVERLAY, "gone": entry("deleted", too="x")},
            "overlay entry gone has unknown key 'too'",
        ),
        (
            {**OVERLAY, "gone": {"fate": "deleted", "reason": "R.", "prs": [9]}},
            "overlay entry gone lacks 'to'",
        ),
        ({**OVERLAY, "gone": "deleted"}, "overlay entry gone is not an object"),
    ],
)
def test_overlay_problems_are_reported(overlay: dict[str, Any], problem: str) -> None:
    _, problems = build(overlay)
    assert any(problem in p for p in problems), problems


def test_a_malformed_entry_also_leaves_its_agent_unexplained() -> None:
    _, problems = build({**OVERLAY, "gone": {"fate": "deleted"}})
    assert "gone was removed and the overlay has no entry" in problems


def test_every_schema_fault_in_an_entry_is_reported() -> None:
    _, problems = build({**OVERLAY, "gone": {"fate": "x", "prs": "9", "also": []}})
    assert [p for p in problems if p.startswith("overlay entry gone")] == [
        "overlay entry gone has unknown key 'also'",
        "overlay entry gone lacks 'reason'",
        "overlay entry gone lacks 'to'",
        "overlay entry gone: fate must be merged, renamed or deleted, not 'x'",
        "overlay entry gone: prs must be a non-empty list of PR numbers, not '9'",
    ]


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def retired_successors() -> dict[str, str]:
    """scripts/retired-agents.txt as name -> replacement ("-" for none)."""
    text = (SCRIPTS / "retired-agents.txt").read_text(encoding="utf-8")
    entries = (line.split(":", 1) for line in text.splitlines() if line[:1].isalnum())
    return {name: rest.split("#", 1)[0].strip() for name, rest in entries}


def test_the_real_overlay_agrees_with_retired_agents() -> None:
    """Both files name each removed agent's successor; they must not drift."""
    overlay = json.loads((SCRIPTS / "migration-overlay.json").read_text("utf-8"))
    fates, problems = parse_overlay(overlay)
    assert not problems
    assert fates
    retired = retired_successors()
    found = {name: retired.get(name) for name in fates}
    assert found == {name: fate.to or "-" for name, fate in fates.items()}


def test_duplicate_agent_names_are_problems() -> None:
    old = snap({"a/dup.md": "Read", "b/dup.md": "Read"}, {"a": "pa", "b": "pb"})
    new = snap({"a/dup.md": "Read"}, {"a": "pa"}, {"pb": None})
    _, problems = build({}, old, new)
    assert problems == ["duplicate agent name at v2: dup"]


def plugin_statuses(
    old_plugins: dict[str, str],
    new_plugins: dict[str, str],
    renames: dict[str, str | None],
) -> tuple[list[tuple[str | None, str, str | None]], list[str]]:
    old, new = snap({}, old_plugins), snap({}, new_plugins, renames)
    doc, problems = build({}, old, new)
    rows = [
        (
            r["old"]["name"] if r["old"] else None,
            r["status"],
            r["new"]["name"] if r["new"] else None,
        )
        for r in doc["plugins"]
    ]
    return rows, problems


def test_plugins_are_matched_by_name_then_renames() -> None:
    rows, problems = plugin_statuses(
        {"01-a": "pa", "02-b": "pb", "03-c": "pc", "04-d": "pd", "keep": "pk"},
        {"a": "pa", "z": "pz", "keep": "pk", "fresh": "pf"},
        {"pb": "pz", "pc": None, "pd": "pe", "pe": "pz"},
    )
    assert problems == []
    assert rows == [
        ("pa", "moved", "pa"),
        ("pb", "renamed", "pz"),
        ("pc", "removed", None),
        ("pd", "renamed", "pz"),
        ("pk", "unchanged", "pk"),
        (None, "added", "pf"),
    ]


@pytest.mark.parametrize(
    ("renames", "problem"),
    [
        ({}, "plugin pa is gone and renames does not map it"),
        ({"pa": "pq"}, "plugin pa is gone and renames does not map it"),
        ({"pa": "pq", "pq": "pa"}, "plugin pa has a renames cycle"),
    ],
)
def test_unexplained_plugin_removal_is_a_problem(
    renames: dict[str, str | None], problem: str
) -> None:
    _, problems = plugin_statuses({"01-a": "pa"}, {"b": "pb"}, renames)
    assert problems == [problem]


def test_discovery_handles_numbered_and_plain_directories() -> None:
    snapshot = snap(
        {"07-language-specialists/old.md": "Read", "review/new.md": "Read"},
        {"07-language-specialists": "p-lang", "review": "p-review"},
    )
    assert {n: a.category for n, a in snapshot.agents.items()} == {
        "old": "07-language-specialists",
        "new": "review",
    }
    assert {n: a.plugin for n, a in snapshot.agents.items()} == {
        "old": "p-lang",
        "new": "p-review",
    }


def test_discovery_ignores_files_outside_a_category_and_plugin_less_dirs() -> None:
    tree = make_tree({"loose/x.md": "Read"}, {})
    tree.files["categories/top.md"] = agent_file()
    tree.files["categories/a/b/deep.md"] = agent_file()
    snapshot = read_snapshot(tree)
    assert list(snapshot.agents) == ["x"]
    assert snapshot.agents["x"].plugin is None
    assert snapshot.renames == {}


@pytest.mark.parametrize(
    "text",
    [
        "---\ntools: Read, Grep\nmodel: haiku\n---\n",
        "---\r\ntools: Read, Grep\r\nmodel: haiku\r\n---\r\n",
        "---\rtools: Read, Grep\rmodel: haiku\r---\r",
        "---\ntools: \"Read, Grep\"\nmodel: 'haiku'\n---\nmodel: opus\n",
    ],
)
def test_frontmatter_reads_any_line_ending_and_stops_at_the_fence(text: str) -> None:
    assert frontmatter(text) == {"tools": "Read, Grep", "model": "haiku"}


def test_frontmatter_without_a_fence_is_empty() -> None:
    assert not frontmatter("# Title\ntools: Read\n")


@pytest.mark.parametrize(
    ("value", "tools"),
    [
        ("Read, Grep, Read", ("Grep", "Read")),
        ("[Write, 'Edit']", ("Edit", "Write")),
        ("", ()),
        (None, ()),
    ],
)
def test_tool_list_is_sorted_and_unique(
    value: str | None, tools: tuple[str, ...]
) -> None:
    assert tool_list(value) == tools


def test_output_is_deterministic_whatever_the_listing_order() -> None:
    forward = make_tree({"a/x.md": "Read", "b/y.md": "Read"}, {"a": "pa"})
    backward = DictTree(dict(reversed(list(forward.files.items()))))
    docs = [
        dumps(build({}, read_snapshot(t), read_snapshot(t))[0])
        for t in (forward, backward)
    ]
    assert docs[0] == docs[1]
    assert docs[0].endswith("}\n")
    assert list(json.loads(docs[0])) == sorted(json.loads(docs[0]))


def test_document_records_the_refs_and_no_timestamp() -> None:
    doc, _ = build()
    assert set(doc) == {"old_ref", "new_ref", "summary", "agents", "plugins"}
    assert (doc["old_ref"], doc["new_ref"]) == ("v2", "v3")


REGIONS = "".join(
    f"<!-- BEGIN GENERATED: migration-{name} -->\nstale\n"
    f"<!-- END GENERATED: migration-{name} -->\n"
    for name in ("summary", "agents", "plugins", "tools")
)


def rendered() -> str:
    doc, _ = build()
    return update_regions("# Guide\n\n" + REGIONS, doc)


@pytest.mark.parametrize(
    "line",
    [
        (
            "| `absorbed` | merged | `p-research` | `moved` in `p-review` "
            "| #9 | Because. |"
        ),
        "| `explorer` | deleted | `p-lang` | built-in `Explore` | #9 | Because. |",
        "| `gone` | deleted | `p-lang` | nothing | #9 | Because. |",
        (
            "| `oldname` | renamed | `p-research` | `newname` in `p-review` "
            "| #9 | Because. |"
        ),
        "| `oldname` | `p-review` | Grep | Write |",
        "| `moved` | moved | `p-research` | `moved` in `p-review` | - | - |",
        "| `fresh` | added | - | `fresh` in `p-review` | - | - |",
        "| `p-lang` | `07-lang` | 1.0.0 | removed | - | - | - |",
        (
            "| `p-research` | `01-research` | 1.0.0 | renamed | `p-review` "
            "| `review` | 1.0.0 |"
        ),
        "| `moved` | `p-review` | Grep | Bash |",
    ],
)
def test_tables_render_each_kind_of_row(line: str) -> None:
    assert line in rendered().splitlines()


def test_rendering_replaces_stale_content_and_is_idempotent() -> None:
    doc, _ = build()
    once = rendered()
    assert "stale" not in once
    assert once.startswith("# Guide\n\n<!-- BEGIN GENERATED: migration-summary -->\n")
    assert update_regions(once, doc) == once


def test_a_cell_with_a_pipe_is_escaped() -> None:
    doc, _ = build({**OVERLAY, "gone": entry("deleted", reason="a | b")})
    assert "| a \\| b |" in update_regions(REGIONS, doc)


def test_no_tool_changes_renders_a_sentence() -> None:
    doc, _ = build(old=NEW)
    assert NO_TOOL_CHANGES in update_regions(REGIONS, doc)


@pytest.mark.parametrize(
    "text",
    [
        REGIONS.replace("<!-- END GENERATED: migration-tools -->\n", ""),
        REGIONS + REGIONS,
    ],
)
def test_a_missing_or_repeated_region_is_an_error(text: str) -> None:
    doc, _ = build()
    with pytest.raises(ValueError, match="migration-"):
        update_regions(text, doc)


def git(repo: Path, *args: str) -> None:
    # git from PATH, an argument list, no shell. nosec: B603 B607
    subprocess.run(  # nosec B603 B607
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@e", *args],
        check=True,
        capture_output=True,
    )


def commit_tree(repo: Path, tree: DictTree, message: str) -> None:
    git(repo, "rm", "-r", "-q", "--ignore-unmatch", "categories")
    for path, text in tree.files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


@pytest.fixture(name="repo")
def fixture_repo(tmp_path: Path) -> Path:
    """A git repo tagged `old` at a v2-shaped tree, with HEAD at a v3 one."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    old = make_tree({"01-a/kept.md": "Read", "01-a/gone.md": "Read"}, {"01-a": "pa"})
    commit_tree(repo, old, "v2")
    git(repo, "tag", "old")
    commit_tree(repo, make_tree({"a/kept.md": "Read"}, {"a": "pa"}, {}), "v3")
    (repo / "overlay.json").write_text(
        json.dumps({"gone": entry("deleted")}), encoding="utf-8"
    )
    (repo / "GUIDE.md").write_text(REGIONS, encoding="utf-8")
    return repo


def run(repo: Path, overlay: str = "overlay.json") -> int:
    return main(
        [
            "old",
            "HEAD",
            "--repo",
            str(repo),
            "--overlay",
            str(repo / overlay),
            "--out",
            str(repo / "out" / "map.json"),
            "--upgrading",
            str(repo / "GUIDE.md"),
        ]
    )


def test_end_to_end_against_a_git_repository(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(repo) == 0
    doc = json.loads((repo / "out" / "map.json").read_text(encoding="utf-8"))
    assert doc["summary"]["agent_status"] == {"deleted": 1, "moved": 1}
    assert "| `gone` | deleted | `pa` | nothing | #9 | Because. |" in (
        repo / "GUIDE.md"
    ).read_text(encoding="utf-8")
    assert "agents 2 -> 1" in capsys.readouterr().out
    first = (repo / "out" / "map.json").read_bytes()
    assert run(repo) == 0
    assert (repo / "out" / "map.json").read_bytes() == first
    assert b"\r\n" not in first


def test_an_unexplained_removal_fails_and_writes_nothing(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (repo / "empty.json").write_text("{}", encoding="utf-8")
    assert run(repo, "empty.json") == 1
    assert not (repo / "out").exists()
    assert (repo / "GUIDE.md").read_text(encoding="utf-8") == REGIONS
    assert "FAIL  gone was removed and the overlay has no entry" in (
        capsys.readouterr().err
    )


def test_a_broken_region_marker_fails_and_writes_nothing(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    broken = REGIONS.replace("<!-- END GENERATED: migration-tools -->\n", "")
    (repo / "GUIDE.md").write_text(broken, encoding="utf-8")
    assert run(repo) == 1
    assert not (repo / "out").exists()
    assert (repo / "GUIDE.md").read_text(encoding="utf-8") == broken
    assert "expected one migration-tools region" in capsys.readouterr().err


def test_summary_region_states_the_counts() -> None:
    text = rendered()
    assert (
        "v2 had 6 agents in 3 plugins. v3 has 4 agents in 1 plugin: `p-review`. "
        "Of the old agents, 2 survive under their own name, 1 survive under a "
        "new name, 1 were merged into another agent and 2 were deleted. v3 adds "
        "1 agent."
    ) in text
