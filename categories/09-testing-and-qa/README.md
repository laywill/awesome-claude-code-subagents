# Testing & Quality Assurance Subagents

Testing & QA subagents write and maintain automated tests across all testing levels — by closing coverage gaps. They help you build confidence in your code by increasing coverage and maintaining snapshot suites as your application evolves. All changes are limited to test files and fixtures in the working directory.

**Risk Tier: 🟡 Tier 2 — Medium** — Creates and modifies test files in the working directory; changes are local and reviewable via git diff.

## When to Use Testing & QA Agents

Use these subagents when you need to:
- **Add test coverage** — Write tests for existing untested code paths
- **Maintain test suites** — Update snapshots and fix tests after intentional changes
- **Fill coverage gaps** — Identify and address the highest-risk untested areas

## Available Subagents

### [**coverage-gap-filler**](coverage-gap-filler.md) — Identify and fill test coverage gaps
Analyses code coverage reports to find untested paths, identifies the highest-value gaps based on risk and complexity, and writes tests to close them.

**Use when:** Coverage is below target, before a major release, or after a bug is found in untested code (to prevent regression).

### [**snapshot-updater**](snapshot-updater.md) — Update snapshot tests after intentional changes
Reviews and updates snapshot tests after intentional UI or output changes. Validates that changes are expected and correct before approving snapshot updates.

**Use when:** You've made deliberate UI or output changes that caused snapshot failures and need to update the baseline thoughtfully.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Update snapshot test baselines | **snapshot-updater** | After intentional UI or output changes |
| Improve coverage metrics | **coverage-gap-filler** | Risk-based gap prioritisation |

## Getting Started

1. **Match the test type to the concern** — Coverage gaps for untested logic, snapshot updates for intentional output changes.
2. **Provide implementation context** — Share the code under test, existing test patterns, and testing framework in use.
3. **Track coverage trends** — Use **coverage-gap-filler** regularly to keep coverage growing in the highest-risk areas.
