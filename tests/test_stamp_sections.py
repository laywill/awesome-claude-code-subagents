"""Behaviour of scripts/stamp_sections.py."""

# Test names say what each test checks, and `== []` shows the unexpected
# findings in pytest's failure diff where `not ...` would not.
# pylint: disable=missing-function-docstring
# pylint: disable=use-implicit-booleaness-not-comparison

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stamp_sections
from agent_file import Profile, split_lines
from builders import (
    FINDINGS,
    LIVE,
    LOCAL,
    ROOT,
    TEMPLATES,
    lint,
    make_agent,
    stamp_block,
)


def unstamped(profile: Profile = FINDINGS, **overrides: Any) -> str:
    """make_agent() with its stamp removed, as a pre-stamp file looks."""
    return (
        make_agent(profile, **overrides)
        .replace(stamp_block(profile) + "\n\n", "")
        .replace("\n\n" + stamp_block(profile), "")
    )


def stamped(text: str, profile: Profile) -> str:
    """Run stamp() over text and join the result as the file would be written."""
    new_lines = stamp_sections.stamp(split_lines(text), TEMPLATES[profile])
    return "".join(line + "\n" for line in new_lines)


@pytest.mark.parametrize("profile", list(Profile))
def test_insert_restores_the_valid_file(profile: Profile) -> None:
    # findings and local end at the stamp; live puts it before ## Rollback.
    assert stamped(unstamped(profile), profile) == make_agent(profile)


def test_insert_collapses_blank_lines_after_output() -> None:
    text = unstamped().replace("Findings.\n", "Findings.\n\n\n\n")
    assert stamped(text, FINDINGS) == make_agent()


def test_refresh_replaces_a_drifted_block_in_place() -> None:
    drifted = make_agent(LIVE).replace("Undo steps are under Rollback.", "Old wording.")
    assert stamped(drifted, LIVE) == make_agent(LIVE)


def test_refresh_replaces_a_legacy_tier_block_in_place() -> None:
    legacy = make_agent(LOCAL).replace("profile=local", "tier=2")
    assert stamped(legacy, LOCAL) == make_agent(LOCAL)


def test_restamp_is_idempotent() -> None:
    once = stamped(unstamped(LIVE), LIVE)
    assert stamped(once, LIVE) == once


def test_markers_and_output_inside_code_are_ignored() -> None:
    code = "```markdown\n## Output\n" + stamp_block(FINDINGS) + "\n```"
    text = unstamped().replace("Domain detail.", code)
    assert lint(stamped(text, FINDINGS)) == []


@pytest.mark.parametrize(
    ("text", "wording"),
    [
        (
            make_agent() + stamp_block(FINDINGS).splitlines()[0] + "\n",
            "one BEGIN and one END",
        ),
        (unstamped().replace("## Output", "## Results"), "no ## Output heading"),
    ],
)
def test_unstampable_files(text: str, wording: str) -> None:
    with pytest.raises(stamp_sections.StampError, match=wording):
        stamp_sections.stamp(split_lines(text), TEMPLATES[FINDINGS])


# -- stamp_file(): profile choice and writing ------------------------------------


@pytest.fixture(name="repo")
def repo_fixture(tmp_path: Path) -> Path:
    """A throwaway repo root holding templates/."""
    (tmp_path / "templates").mkdir()
    for profile in Profile:
        name = f"operating-notes-{profile}.md"
        (tmp_path / "templates" / name).write_bytes(
            (ROOT / "templates" / name).read_bytes()
        )
    return tmp_path


def write_agent(repo: Path, text: str, directory: str = "categories/any") -> Path:
    """Write text as <directory>/sample-agent.md under repo."""
    path = repo / directory / "sample-agent.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    return path


@pytest.mark.parametrize(
    ("tools", "live", "profile"),
    [
        ("Read, Grep", False, FINDINGS),
        ("Read, Bash", False, FINDINGS),
        ("Read, Edit", False, LOCAL),
        ("Read, Bash", True, LIVE),
        ("Read, Edit", True, LIVE),
    ],
)
def test_stamp_file_chooses_profile(
    repo: Path, tools: str, live: bool, profile: Profile
) -> None:
    path = write_agent(repo, unstamped(tools=tools))
    message = stamp_sections.stamp_file(path, repo, live=live)
    assert message.endswith(f"stamped {path} (profile={profile})")
    assert stamp_block(profile) in path.read_text()


@pytest.mark.parametrize("tools", ["Read, Grep", "Read, Edit"])
def test_restamp_keeps_live(repo: Path, tools: str) -> None:
    path = write_agent(repo, unstamped(tools=tools))
    stamp_sections.stamp_file(path, repo, live=True)
    message = stamp_sections.stamp_file(path, repo)
    assert message.endswith("already current (profile=live)")


def test_restamp_follows_tools_when_not_live(repo: Path) -> None:
    path = write_agent(repo, make_agent(tools="Read, Write"))
    assert stamp_sections.stamp_file(path, repo).endswith("(profile=local)")
    assert stamp_block(LOCAL) in path.read_text()


def test_legacy_tier_marker_is_not_a_live_declaration(repo: Path) -> None:
    path = write_agent(repo, make_agent(LIVE).replace("profile=live", "tier=5"))
    assert stamp_sections.stamp_file(path, repo).endswith("(profile=local)")


def test_stamp_file_normalises_crlf_and_reports_current(repo: Path) -> None:
    path = write_agent(repo, make_agent().replace("\n", "\r\n"))
    assert "stamped" in stamp_sections.stamp_file(path, repo)
    assert path.read_bytes() == make_agent().encode()
    assert "already current" in stamp_sections.stamp_file(path, repo)


def test_stamp_file_anywhere(repo: Path) -> None:
    path = write_agent(repo, unstamped(), directory="elsewhere")
    assert "stamped" in stamp_sections.stamp_file(path, repo)
    assert path.read_text() == make_agent()


def test_main_requires_paths(capsys: pytest.CaptureFixture[str]) -> None:
    assert stamp_sections.main([]) == 1
    assert "Usage" in capsys.readouterr().err


def test_main_live_flag(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(stamp_sections, "ROOT", repo)
    path = write_agent(repo, unstamped())
    assert stamp_sections.main(["--live", str(path)]) == 0
    assert "(profile=live)" in capsys.readouterr().out
    assert stamp_block(LIVE) in path.read_text()


def test_main_reports_missing_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert stamp_sections.main(["no/such/file.md"]) == 1
    assert "does not exist" in capsys.readouterr().err
