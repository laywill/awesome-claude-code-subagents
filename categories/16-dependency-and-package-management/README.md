# Dependency & Package Management Subagents

Dependency & Package Management subagents upgrade project dependencies in batches by semver risk. Because dependency changes affect the entire project's build and can introduce supply-chain risk, this tier requires careful review — always check what changed and verify tests pass after updates.

**Risk Tier: 🟠 Tier 3 — Medium-High** — Modifies dependency trees and lock files; can break builds, introduce incompatibilities, or expose supply-chain risk. Review changes carefully and run the full test suite after updates.

## When to Use Dependency Management Agents

Use these subagents when you need to:
- **Update outdated dependencies** — Systematically upgrade packages to current versions

## Available Subagents

### [**dependency-upgrader**](dependency-upgrader.md) — Upgrade dependencies with compatibility checks
Systematically upgrades dependencies to newer versions, checks for breaking changes in changelogs and migration guides, and updates code where necessary to maintain compatibility.

**Use when:** You want to upgrade multiple dependencies while minimising breakage risk, especially for minor and patch version bumps across many packages.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Upgrade all deps to latest | **dependency-upgrader** | Breaking change analysis, automated code updates |

## Getting Started

1. **Run tests before and after** — Always run the full test suite before upgrading dependencies to establish a baseline, and again after to catch regressions.
2. **Upgrade incrementally** — Don't upgrade all dependencies at once; start with patch and minor versions before tackling major upgrades.
3. **Review lockfile diffs** — After any dependency change, review the lockfile diff to understand exactly what changed.
4. **Use a staging environment** — Test dependency changes in a staging environment before applying to production builds.
