# Bug Fixing & Debugging Subagents

Bug Fixing & Debugging subagents diagnose and fix defects in application code. They specialise in reproducing and diagnosing bugs, analysing logs, and identifying regression-introducing commits. These agents can both diagnose problems (read-only) and fix them (write), always pairing fixes with regression tests to prevent recurrence.

**Risk Tier: 🟡 Tier 2 — Medium** — Modifies source code to fix defects; changes are local and reviewable. Fixes include regression tests.

## When to Use Bug Fixing & Debugging Agents

Use these subagents when you need to:
- **Diagnose a bug** — Systematically trace the root cause of a defect
- **Fix a reported issue** — Implement a fix with a corresponding regression test
- **Analyse log output** — Extract root cause from application or system logs
- **Find regression commits** — Identify which commit introduced a bug

## Available Subagents

### [**debugger**](debugger.md) — Systematically diagnose code defects
Works methodically through a defect — reproducing it, isolating variables, testing hypotheses, and identifying the root cause. Produces a diagnosis report before recommending a fix.

**Use when:** A bug is complex or non-obvious and you need systematic investigation before implementing a fix.

### [**log-analyzer**](log-analyzer.md) — Analyse application logs to identify root causes
Parses and analyses application, system, or infrastructure logs to identify error patterns, anomalies, and root causes. Correlates events across log sources and timelines.

**Use when:** A problem is visible in logs but the pattern or cause isn't immediately clear, especially in distributed systems.

### [**regression-hunter**](regression-hunter.md) — Find the commit that introduced a bug
Uses git bisect, blame, and history analysis to identify which commit introduced a regression. Produces a commit reference and explanation of the change that caused the issue.

**Use when:** A bug wasn't present in a previous version and you need to find exactly when and how it was introduced.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Systematically investigate a complex bug | **debugger** | Methodical diagnosis before implementing a fix |
| Parse confusing logs | **log-analyzer** | Pattern extraction, anomaly detection, correlation |
| Find which commit broke something | **regression-hunter** | Git bisect, blame, history analysis |

## Getting Started

1. **Share the error information** — Provide stack traces, error messages, logs, and steps to reproduce.
2. **Start with diagnosis** — Use **debugger** before jumping to fixes; understanding the root cause prevents recurring issues.
3. **Always add a regression test** — After fixing a bug, ensure **debugger** adds a test that would have caught the bug.
4. **Check for related issues** — After fixing, run **code-reviewer** (Analysis category) on the affected area to spot similar patterns.
