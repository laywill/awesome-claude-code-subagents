# 0003: Retire `install-agents.sh`

- **Status:** decided by the owner on 2026-12-23 ([#320 comment](https://github.com/laywill/awesome-claude-code-subagents/issues/320#issuecomment-7972977005)); in force once its PR merges
- **Date:** 2026-12-23
- **Applies to:** v3.0.0, on `release/v3.0.0`
- **Supersedes:** [0001](0001-group-by-function-derive-capability.md)'s install-route rows and upgrade-guide step for `install-agents.sh`, which assumed the script would stay and learn to remove stale copies; #320's "if the script stays" scope and its `.agents-manifest` work

## Summary

`install-agents.sh` is deleted. Plugins installed from the marketplace are the only supported install path. Anyone who can't use the marketplace copies agent files by hand from the v3.0.0 release or later.

## Context

- **Copied files go stale and win.** The script copied agent files into `~/.claude/agents/` or a project's `.claude/agents/`. A copied file never updates, and it outranks a plugin agent of the same name, so a user who installed with the script and later added the plugin kept running the old copy without knowing.
- **A copy loses the plugin metadata.** As #320 sets out, a copied file has none of what a plugin carries: versioning, the `/plugin` detail view listing what will be installed, the context-cost estimate, the last-updated date, and the "not used recently" tracking that helps people prune agents they stopped using.
- **The catalog is small.** [0002](0002-triage-agents-before-uplift.md) cut it to 25 agents, which #391 grouped into five plugins by function, one install command each.
- **The marketplace covers updates.** `claude plugin marketplace update` refreshes the catalog, and `claude plugin update <plugin>@laywill-subagents`, or auto-update where it is on, updates an installed plugin. `marketplace.json`'s `renames` map carries v2 plugin names over to v3 ([UPGRADING.md](../../UPGRADING.md)). A copy made by the script has no equivalent.
- **Keeping it had a cost.** For v3 the script would have had to read the migration map, find and offer to delete stale v2 copies, and show each agent's derived capability (#320's scope after #389). It still would have had no record of which files it had installed.

## Decision

Retire the script. Plugins are the only supported install path. The README documents the plugin commands, plus a short note on vendoring or offline use.

## Consequences

- **Air-gapped, policy-restricted and vendoring users** copy the agent `.md` files they need by hand from the [v3.0.0 release or later](https://github.com/laywill/awesome-claude-code-subagents/releases) (`categories/<plugin>/*.md` in the archive, skipping each folder's `README.md`) into `.claude/agents/` or `~/.claude/agents/`. They accept that the copy is pinned to that release, and that it outranks a plugin agent of the same name.
- **Stale v2 copies** are removed with the bash and PowerShell commands in [UPGRADING.md](../../UPGRADING.md), which read `docs/migration/v2-to-v3.json` and list each file before deleting it. No installer migrates them.
- **`tools/subagent-catalog`** is #314's to handle, after this decision.
- **Repository references** to the script are removed: the README sections, `CLAUDE.md`, `AGENT_SECURITY_GUIDELINES.md`, `.gitattributes` and `pyproject.toml`. Decision records 0001 and 0002 keep theirs as history.
