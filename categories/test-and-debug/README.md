# Test and Debug Subagents

**Plugin:** `laywill-test-debug`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-test-debug@laywill-subagents
```

Test and Debug subagents write and maintain tests, and diagnose and fix defects, in the local working tree; `log-analyzer` is read-only. They close the highest-risk coverage gaps, update snapshot baselines after intentional changes, reproduce and isolate bugs, extract root causes from logs, and find the commit that introduced a regression. Their changes are local and reviewable with `git diff`, and fixes come with a regression test.

## When to Use Test and Debug Agents

Use these subagents when you need to:

- **Add test coverage** — Write tests for existing untested code paths, highest risk first
- **Maintain test suites** — Update snapshots and fix tests after intentional changes
- **Diagnose a bug** — Systematically trace the root cause of a defect
- **Fix a reported issue** — Implement a fix with a corresponding regression test
- **Analyse log output** — Extract root cause from application or system logs
- **Find regression commits** — Identify which commit introduced a bug

## Available Subagents

### [**coverage-gap-filler**](coverage-gap-filler.md) — Identify and fill test coverage gaps

Reads coverage reports (lcov, Cobertura, Istanbul, JaCoCo, coverage.py), ranks the untested paths by risk, and writes the unit, integration and end-to-end tests that close them, then reruns coverage.

**Use when:** Coverage is below target, before a major release, or after a bug is found in untested code (to prevent regression).

### [**debugger**](debugger.md) — Systematically diagnose code defects

Reproduces a bug first, proves the root cause from the stack trace, code and experiments, makes the smallest fix, and adds a regression test that fails before the fix.

**Use when:** You have a bug, a stack trace or a failing test and want it reproduced, fixed and covered by a regression test.

### [**log-analyzer**](log-analyzer.md) — Analyse application logs to identify root causes

Reads application, system and service logs, ranks distinct errors, finds the first deviation, and correlates events across services into a timeline with quoted evidence and a confidence level. Read-only.

**Use when:** A problem is visible in logs but the pattern or cause isn't immediately clear, especially in distributed systems.

### [**regression-hunter**](regression-hunter.md) — Find the commit that introduced a bug

Verifies a test predicate on both boundary commits, runs `git bisect run` in a scratch worktree, and explains from the culprit diff why behaviour changed.

**Use when:** A bug wasn't present in a previous version and you need to find exactly when and how it was introduced.

### [**snapshot-updater**](snapshot-updater.md) — Update snapshot tests after intentional changes

Reads each failing snapshot diff against the intended change, updates only the baselines that change explains, and returns the rest as suspected regressions.

**Use when:** You've made deliberate UI or output changes that caused snapshot failures and need to update the baseline thoughtfully.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Improve coverage metrics | **coverage-gap-filler** | Risk-based gap prioritisation |
| Update snapshot test baselines | **snapshot-updater** | After intentional UI or output changes |
| Systematically investigate a complex bug | **debugger** | Methodical diagnosis before implementing a fix |
| Parse confusing logs | **log-analyzer** | Pattern extraction, anomaly detection, correlation |
| Find which commit broke something | **regression-hunter** | Git bisect, blame, history analysis |

## Getting Started

1. **Share the error information** — Provide stack traces, error messages, logs, and steps to reproduce, or the code under test and the testing framework in use.
2. **Pick the starting point** — Use **log-analyzer** when the evidence is in logs, **regression-hunter** when it used to work, and **debugger** to reproduce, fix and add a regression test.
3. **Always add a regression test** — After fixing a bug, ensure **debugger** adds a test that would have caught it.
4. **Check for related issues** — After fixing, run **code-reviewer** (review plugin) on the affected area to spot similar patterns.
