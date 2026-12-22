# Documentation & Technical Writing Subagents

Documentation & Technical Writing subagents write and maintain all forms of project documentation — starting with changelogs generated from commit history. They transform code, commit history, and domain knowledge into clear, structured documents that help teams build, operate, and understand systems. All agents in this category write documentation files only.

**Risk Tier: 🟢 Tier 1 — Low** — Writes documentation files only; no code, infrastructure, or configuration is modified.

## When to Use Documentation Agents

Use these subagents when you need to:
- **Generate changelogs** — Produce release notes from commit history or PR descriptions

## Available Subagents

### [**changelog-generator**](changelog-generator.md) — Generate changelogs from commit history
Parses git commit history, PR titles, and conventional commit messages to produce structured changelogs grouped by type (features, fixes, breaking changes). Follows Keep a Changelog conventions.

**Use when:** Preparing a release and need to generate or update CHANGELOG.md from recent commits and merged PRs.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Generate CHANGELOG.md for a release | **changelog-generator** | Parses git log and conventional commits |

## Getting Started

1. **Identify what's missing** — Choose the documentation type most needed (a changelog).
2. **Provide source material** — Share the commit history or merged PR list for the release.
3. **Specify your audience** — Changelogs read differently for developers and for end users.
4. **Review and refine** — Documentation agents produce drafts; review for accuracy and completeness before publishing.
5. **Keep it updated** — Re-run agents after major changes to keep documentation current.
