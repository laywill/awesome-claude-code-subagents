"""Shared builders for agent-file tests.

make_agent() returns a file that passes every lint rule for its profile; each
test changes one thing and asserts on the rule that fires.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import agent_file
import agent_lint
from agent_file import Profile
from lint_content import Roster

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = agent_file.load_templates(ROOT / "templates")

FINDINGS, LOCAL, LIVE = Profile.FINDINGS, Profile.LOCAL, Profile.LIVE

# The catalog names a hand-off may and may not use, for every lint() call.
ROSTER = Roster(
    agents=frozenset({"sample-agent", "code-reviewer"}),
    retired={
        "bug-fixer": "debugger",
        "dotnet-expert": "-",
        "codebase-explorer": "Explore",
        "powershell-7.1-expert": "-",
    },
)

# Any directory under categories/ will do: nothing is read from its name.
CATEGORY = "categories/analysis-and-review"

FRONTMATTER = {
    FINDINGS: {
        "tools": "Read, Grep, Glob",
        "model": "sonnet",
        "color": "green",
    },
    LOCAL: {
        "tools": "Read, Write, Edit, Bash, Glob, Grep",
        "model": "sonnet",
        "color": "yellow",
    },
    LIVE: {
        "tools": "Read, Write, Edit, Bash, Glob, Grep",
        "model": "sonnet",
        "color": "red",
        "effort": "high",
        "maxTurns": "40",
    },
}


def stamp_block(profile: Profile) -> str:
    """The operating-notes block for profile, as in templates/."""
    return "\n".join(TEMPLATES[profile])


def make_agent(
    profile: Profile = FINDINGS,
    name: str = "sample-agent",
    stamp: Profile | None = None,
    **overrides: str | None,
) -> str:
    """A v3 agent file that lints clean for profile.

    overrides replace frontmatter values; None removes a key. stamp picks the
    stamped block when it differs from profile. The body holds Expert practice
    when the profile's tools hold Bash or the profile is live, and Rollback
    when it is live.
    """
    stamp = stamp or profile
    fields: dict[str, str | None] = {
        "name": name,
        "description": '"Reviews sample code for sample defects."',
        **FRONTMATTER[profile],
    }
    fields.update(overrides)
    front = "\n".join(f"{k}: {v}" for k, v in fields.items() if v is not None)
    sections = [
        "You are a sample reviewer.",
        "## Scope\n\nSample scope.",
        "## How you work\n\n1. Read.\n2. Report.\n   Continued.",
        "## Sample domain\n\nDomain detail.",
    ]
    if profile is not FINDINGS:
        sections.append("## Expert practice\n\nPlan before apply.")
    sections += ["## Output\n\nFindings.", stamp_block(stamp)]
    if profile is LIVE:
        sections.append("## Rollback\n\n```bash\nhelm rollback sample 1\n```")
    return f"---\n{front}\n---\n\n" + "\n\n".join(sections) + "\n"


def lint(
    text: str,
    name: str = "sample-agent",
    allow: agent_file.Allowlist | None = None,
) -> list[agent_lint.Finding]:
    """Lint text as categories/<a category>/<name>.md, against ROSTER."""
    path = f"{CATEGORY}/{name}.md"
    return agent_lint.lint_file(
        path, text, TEMPLATES, allow or agent_file.Allowlist(), ROSTER
    )


def rules(findings: list[agent_lint.Finding]) -> set[str]:
    """The distinct rules that fired."""
    return {f.rule for f in findings}


def load_compress_descriptions() -> ModuleType:
    """Import scripts/compress-descriptions.py, whose hyphen blocks import."""
    name = "compress_descriptions"
    if name in sys.modules:
        return sys.modules[name]
    path = ROOT / "scripts" / "compress-descriptions.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
