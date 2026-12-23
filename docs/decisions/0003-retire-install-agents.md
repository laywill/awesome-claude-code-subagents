# 0003: Retire `install-agents.sh`

- **Status:** decided by the owner on 2026-12-23 ([#320 comment](https://github.com/laywill/awesome-claude-code-subagents/issues/320#issuecomment-7972977005)); in force once its PR merges
- **Date:** 2026-12-23
- **Applies to:** v3.0.0, on `release/v3.0.0`
- **Supersedes:** [0001](0001-group-by-function-derive-capability.md)'s install-route rows and upgrade-guide step for `install-agents.sh`, which assumed the script would stay and learn to remove stale copies; #320's "if the script stays" scope and its `.agents-manifest` work

## Summary

`install-agents.sh` is deleted. Plugins installed from the marketplace are the only install path. Anyone who can't use the marketplace copies agent files by hand from a tagged release.

## Context

- **Copied files go stale and win.** The script copied agent files into `~/.claude/agents/` or a project's `.claude/agents/`. A copied file never updates, and it outranks a plugin agent of the same name, so a user who installed with the script and later added the plugin kept running the old copy without knowing.
- **The catalog is small now.** [0002](0002-triage-agents-before-uplift.md) cut the catalog to 25 agents, which #391 grouped into five plugins by function. Choosing a plugin is one command per plugin; an interactive picker over 25 agents adds little.
- **The marketplace covers updates.** A plugin updates through `claude plugin marketplace update`, and `marketplace.json`'s `renames` map carries v2 plugin names over to v3 ([UPGRADING.md](../../UPGRADING.md)). A copy made by the script has no equivalent.
- **Keeping it had a cost.** For v3 the script would have had to read the migration map, find and offer to delete stale v2 copies, drop its numbered-category discovery and show derived capability (#320's scope after #389). It still would have had no record of which files it had installed.

## Decision

Retire the script. Plugins are the only documented and supported install path. The README documents the plugin commands, plus a short note on vendoring or offline use.

## Consequences

- **Air-gapped, policy-restricted and vendoring users** copy the agent `.md` files they need by hand from a [tagged release](https://github.com/laywill/awesome-claude-code-subagents/releases) into `.claude/agents/` or `~/.claude/agents/`. They accept that the copy is pinned to that release, and that it outranks a plugin agent of the same name.
- **Stale v2 copies** are removed with the bash and PowerShell commands in [UPGRADING.md](../../UPGRADING.md), which read `docs/migration/v2-to-v3.json` and list each file before deleting it. No installer migrates them.
- **`tools/subagent-catalog`** is #314's to handle, after this decision.
- **Repository references** to the script are removed: the README sections, `CLAUDE.md`, `AGENT_SECURITY_GUIDELINES.md`, `.gitattributes` and `pyproject.toml`. Decision records 0001 and 0002 keep theirs as history.
