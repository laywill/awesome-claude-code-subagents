"""Behaviour of scripts/catalog_lint.py: the ratchet, allowlist and templates."""

# pylint: disable=missing-function-docstring
# pylint: disable=use-implicit-booleaness-not-comparison

from __future__ import annotations

import re
from pathlib import Path

import agent_file
import catalog_lint
import pytest
from agent_file import Profile
from agent_lint import Finding
from builders import CATEGORY, ROOT, TEMPLATES, make_agent
from lint_content import RETIRED_FILE, Roster
from lint_model import Severity


def test_parse_enforced() -> None:
    text = "# comment\n\nreview\n  production  # note\r\n"
    assert catalog_lint.parse_enforced(text) == [
        "review",
        "production",
    ]


RULE = "sonnet-instead-of-opus"


@pytest.mark.parametrize(
    ("line", "wording"),
    [
        (f"a-agent: {RULE}", "is not '<agent-name>: <rule> # <reason>'"),
        (f"a-agent: {RULE} #   ", "has no reason"),
        (f"nobody: {RULE} # why", "not an agent"),
        ("a-agent: tier=5 # why", "unknown rule 'tier=5' (sonnet-instead-of-opus)"),
        ("a-agent: tier1-bash # why", "unknown rule 'tier1-bash'"),
    ],
)
def test_check_allowlist(line: str, wording: str) -> None:
    failures = catalog_lint.check_allowlist(line + "\n", {"a-agent", "b-agent"})
    assert len(failures) == 1 and wording in failures[0], failures


def test_check_allowlist_accepts_valid_and_rejects_repeats() -> None:
    names = {"a-agent", "b-agent"}
    text = f"a-agent: {RULE} # why\nb-agent: {RULE} # why\n"
    assert catalog_lint.check_allowlist(text, names) == []
    failures = catalog_lint.check_allowlist(text + f"a-agent: {RULE} # again\n", names)
    assert failures == [f"{agent_file.ALLOWLIST_FILE}:3 repeats a-agent: {RULE}"]


AGENTS = {"a-agent", "b-agent"}


@pytest.mark.parametrize(
    ("line", "wording"),
    [
        ("old-agent: a-agent", "is not '<retired-name>: <replacement> # <reason>'"),
        ("Old-Agent: a-agent # why", "is not '<retired-name>"),
        ("old-agent: a-agent #  ", "has no reason"),
        ("a-agent: - # why", "a-agent is still an agent"),
        ("old-agent: gone-agent # why", "replacement gone-agent is not an agent"),
        ("old-agent: old-agent # why", "replacement old-agent is not an agent"),
    ],
)
def test_check_retired(line: str, wording: str) -> None:
    failures = catalog_lint.check_retired(line + "\n", AGENTS)
    assert len(failures) == 1 and wording in failures[0], failures


def test_check_retired_accepts_valid_and_rejects_repeats() -> None:
    text = (
        "# header: comment\n\nold-agent: a-agent # merged\n"
        "gone-agent: - # deleted\nexplorer-2.0: Explore # built-in\n"
    )
    assert catalog_lint.check_retired(text, AGENTS) == []
    failures = catalog_lint.check_retired(text + "old-agent: - # again\n", AGENTS)
    assert failures == [f"{RETIRED_FILE}:6 repeats old-agent"]


def test_retired_file_records_every_name_decision_0002_removes() -> None:
    """Each deleted or merged row of 0002's triage table, with its keeper.

    A keeper later renamed or removed is itself retired, so the expected
    replacement follows that chain to the surviving name.
    """
    record = agent_file.read_text(
        ROOT / "docs/decisions/0002-triage-agents-before-uplift.md"
    )
    row = re.compile(
        r"\| `([a-z0-9.-]+)` \| [a-z-]+ \| (delete|merge) \| *`?([a-z-]*)`? *\|"
    )
    removed = {m[1]: m[3] or "-" for m in row.finditer(record)}
    retired = Roster.parse_retired(agent_file.read_text(ROOT / RETIRED_FILE))

    def surviving(keeper: str) -> str:
        while keeper in retired:
            keeper = retired[keeper]
        return keeper

    assert len(removed) == 169
    assert {name: retired.get(name) for name in removed} == {
        name: surviving(keeper) for name, keeper in removed.items()
    }


def test_templates_match_guidelines_section_7() -> None:
    guidelines = agent_file.read_text(ROOT / catalog_lint.GUIDELINES_FILE)
    assert catalog_lint.check_templates(guidelines, TEMPLATES) == []


def test_guideline_blocks_are_read_by_heading() -> None:
    guide = (
        "## 7. Notes\n\n### Profile `local`\n\n```markdown\nB\n```\n\n"
        "### Profile `findings`\n\nProse.\n\n```markdown\nA\n```\n\n"
        "### Not a profile\n\n```markdown\nZ\n```\n\n"
        "## 8. Next\n\n### Profile `live`\n\n```markdown\nX\n```\n"
    )
    assert catalog_lint.guideline_blocks(guide) == {
        Profile.LOCAL: ["B"],
        Profile.FINDINGS: ["A"],
    }


def test_check_templates_reports_drift_and_missing() -> None:
    guide = (
        "## 7. Notes\n\n### Profile `local`\n\n```markdown\ntwo\n```\n\n"
        "### Profile `findings`\n\n```markdown\none\n```\n"
    )
    templates = {Profile.FINDINGS: ["one"], Profile.LOCAL: ["changed"]}
    assert catalog_lint.check_templates(guide, templates) == [
        (
            "templates/operating-notes-local.md differs from the block under "
            "'### Profile `local`' in AGENT_SECURITY_GUIDELINES.md §7"
        ),
        "templates/operating-notes-live.md does not exist",
    ]
    templates[Profile.LOCAL] = ["two"]
    templates[Profile.LIVE] = ["three"]
    assert catalog_lint.check_templates(guide, templates) == [
        "AGENT_SECURITY_GUIDELINES.md §7 has no block under '### Profile `live`'"
    ]


def test_ratchet() -> None:
    def finding(severity: Severity, category: str) -> Finding:
        return Finding(severity, "r", f"categories/{category}/x.md", "m")

    findings = [
        finding(Severity.RATCHETED, "03-enforced"),
        finding(Severity.RATCHETED, "04-other"),
        finding(Severity.FAIL, "04-other"),
        finding(Severity.WARN, "03-enforced"),
    ]
    failures, warnings = catalog_lint.ratchet(findings, {"03-enforced"})
    assert failures == [findings[0], findings[2]]
    assert warnings == [findings[1], findings[3]]


# -- run(): the whole pipeline over a throwaway repo ---------------------------


@pytest.fixture(name="repo")
def repo_fixture(tmp_path: Path) -> Path:
    """A minimal repo: templates, guidelines, ratchet files, one clean agent."""
    for rel in ["templates", "scripts"]:
        (tmp_path / rel).mkdir()
    for profile in Profile:
        name = f"templates/operating-notes-{profile}.md"
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    guidelines = catalog_lint.GUIDELINES_FILE
    (tmp_path / guidelines).write_bytes((ROOT / guidelines).read_bytes())
    (tmp_path / catalog_lint.ENFORCED_FILE).write_text("# none yet\n")
    (tmp_path / agent_file.ALLOWLIST_FILE).write_text("# none yet\n")
    (tmp_path / RETIRED_FILE).write_text("old-agent: clean-agent # merged\n")
    add_agent(tmp_path, "clean-agent", make_agent(name="clean-agent"))
    return tmp_path


def add_agent(repo: Path, name: str, text: str) -> None:
    """Write an agent file into repo's one category."""
    path = repo / CATEGORY / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_run_clean_repo(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 0
    assert "warning" not in capsys.readouterr().out


def test_run_warns_outside_enforced_category(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_agent(repo, "bad-agent", make_agent(name="bad-agent", color="blue"))
    assert catalog_lint.run(repo, verbose=True, detail=set()) == 0
    out = capsys.readouterr().out
    assert "WARN  categories/analysis-and-review/bad-agent.md: [color-profile]" in out
    assert "1 warning(s), not enforced" in out


def test_run_fails_inside_enforced_category(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_agent(repo, "bad-agent", make_agent(name="bad-agent", color="blue"))
    (repo / catalog_lint.ENFORCED_FILE).write_text("analysis-and-review\n")
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1
    assert "[color-profile]" in capsys.readouterr().err


def test_run_fails_on_missing_ratchet_files(repo: Path) -> None:
    (repo / catalog_lint.ENFORCED_FILE).unlink()
    (repo / agent_file.ALLOWLIST_FILE).unlink()
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 2


def test_run_fails_on_unknown_enforced_category(repo: Path) -> None:
    (repo / catalog_lint.ENFORCED_FILE).write_text("99-nothing\n")
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1


def test_run_fails_on_missing_or_bad_retired_file(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (repo / RETIRED_FILE).write_text("clean-agent: - # still here\n")
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1
    # Reported once, against the list, not again in clean-agent's own file.
    err = capsys.readouterr().err
    assert "clean-agent is still an agent" in err
    assert "[handoff-retired]" not in err
    (repo / RETIRED_FILE).unlink()
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1


def test_run_fails_on_a_retired_name_outside_enforced_categories(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    text = make_agent(name="new-agent").replace("Sample scope.", "Ask old-agent.")
    add_agent(repo, "new-agent", text)
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1
    err = capsys.readouterr().err
    assert "new-agent.md: [handoff-retired]" in err
    assert "name `clean-agent` instead" in err


def test_run_warns_on_an_unknown_handoff_but_knows_every_agent(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scope = "Route to `clean-agent`, not `ghost-agent`."
    text = make_agent(name="new-agent").replace("Sample scope.", scope)
    add_agent(repo, "new-agent", text)
    only = [f"{CATEGORY}/new-agent.md"]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    out = capsys.readouterr().out
    assert "[handoff-unknown]" in out and "`ghost-agent`" in out
    assert "`clean-agent` is not an agent" not in out


def test_run_fails_on_template_drift(repo: Path) -> None:
    (repo / "templates/operating-notes-local.md").write_text("changed\n")
    assert catalog_lint.run(repo, verbose=False, detail=set()) == 1


# -- run(only=...): the single-file mode agent-uplifter uses (#367) -------------


def test_run_only_lists_every_finding_for_named_files(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_agent(repo, "bad-agent", make_agent(name="bad-agent", color="blue"))
    add_agent(repo, "sibling", make_agent(name="sibling", color="blue"))
    only = [str(repo / CATEGORY / "bad-agent.md")]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    out = capsys.readouterr().out
    assert "WARN  categories/analysis-and-review/bad-agent.md: [color-profile]" in out
    assert "sibling" not in out
    assert "Warnings by rule" not in out
    assert out.rstrip().endswith("1 finding(s) in 1 file(s).")


def test_run_only_does_not_read_siblings(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_agent(repo, "sibling", make_agent(name="sibling"))
    read: list[Path] = []
    real_read_text = agent_file.read_text

    def recording_read_text(path: Path) -> str:
        read.append(path)
        return real_read_text(path)

    monkeypatch.setattr(catalog_lint, "read_text", recording_read_text)
    only = [str(repo / CATEGORY / "clean-agent.md")]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    agents_read = [p.name for p in read if "categories" in p.parts]
    assert agents_read == ["clean-agent.md"]


@pytest.mark.parametrize("prefix", ["", "./"])
def test_run_only_takes_relative_paths_from_the_repo(
    repo: Path, prefix: str, capsys: pytest.CaptureFixture[str]
) -> None:
    only = [f"{prefix}{CATEGORY}/clean-agent.md"]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    assert capsys.readouterr().out.rstrip().endswith("0 finding(s) in 1 file(s).")


def test_run_only_lints_a_repeated_file_once(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rel = f"{CATEGORY}/clean-agent.md"
    only = [rel, f"./{rel}", str(repo / rel)]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    assert capsys.readouterr().out.rstrip().endswith("0 finding(s) in 1 file(s).")


def test_run_only_keeps_the_ratchet(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_agent(repo, "bad-agent", make_agent(name="bad-agent", color="blue"))
    (repo / catalog_lint.ENFORCED_FILE).write_text("analysis-and-review\n")
    only = [str(repo / CATEGORY / "bad-agent.md")]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 1
    captured = capsys.readouterr()
    assert "FAIL  categories/analysis-and-review/bad-agent.md: [color-profile]" in (
        captured.err
    )
    assert captured.out.rstrip().endswith("1 finding(s) in 1 file(s).")


def test_run_only_clean_file(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    only = [str(repo / CATEGORY / "clean-agent.md")]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 0
    assert capsys.readouterr().out.rstrip().endswith("0 finding(s) in 1 file(s).")


@pytest.mark.parametrize(
    "path",
    ["categories/analysis-and-review/missing.md", "README.md", "../outside.md"],
)
def test_run_only_rejects_non_agent_paths(
    repo: Path, path: str, capsys: pytest.CaptureFixture[str]
) -> None:
    only = [path, f"{CATEGORY}/clean-agent.md"]
    assert catalog_lint.run(repo, verbose=False, detail=set(), only=only) == 1
    captured = capsys.readouterr()
    assert "is not an agent file under categories/" in captured.err
    assert "finding(s)" not in captured.out


def test_main_rejects_file_with_categories() -> None:
    with pytest.raises(SystemExit) as exc:
        catalog_lint.main(["--file", "x.md", "review"])
    assert exc.value.code == 2


def test_main_passes_files_to_run(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(catalog_lint, "ROOT", repo)
    assert catalog_lint.main(["--file", f"{CATEGORY}/clean-agent.md"]) == 0
    assert capsys.readouterr().out.rstrip().endswith("0 finding(s) in 1 file(s).")
