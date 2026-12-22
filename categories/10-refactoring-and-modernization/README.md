# Refactoring & Modernisation Subagents

Refactoring & Modernisation subagents restructure and improve existing code without changing observable behaviour. They help you clear lint violations at scale and modernise .NET Framework codebases. All changes stay in the local working tree and should be verified by tests before merging.

**Risk Tier: 🟡 Tier 2 — Medium** — Modifies existing source code; changes are local and reviewable. Always run tests after refactoring to verify behaviour is preserved.

## When to Use Refactoring & Modernisation Agents

Use these subagents when you need to:
- **Fix lint violations** — Automatically resolve style and formatting issues at scale

## Available Subagents

### [**dotnet-modernizer**](dotnet-modernizer.md) — Migrate legacy .NET to a supported release
Migrates applications on any .NET Framework version, or on an out-of-support .NET Core or .NET release, to the release the user targets (the current LTS by default) one project at a time, choosing target frameworks by whether each project is an application or a published library: SDK-style projects, multi-targeting, `System.Web` to ASP.NET Core behind a YARP strangler fig, WCF to CoreWCF or gRPC, Web Forms rewrites, AppDomain and `BinaryFormatter` replacements, and Windows services to worker services.

**Use when:** Moving a .NET Framework or old .NET Core solution to a supported .NET release, assessing what blocks that move, or replacing a Framework-only technology such as WCF, Web Forms or `System.Web`.

### [**linter-fixer**](linter-fixer.md) — Auto-fix lint and formatter violations
Applies automatic fixes for ESLint, Pylint, RuboCop, golangci-lint, and other linter violations across the codebase. Handles both auto-fixable rules and more complex manual fixes.

**Use when:** Onboarding a linter to an existing codebase, cleaning up accumulated violations, or enforcing a consistent code style.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Migrate .NET Framework or old .NET Core to a supported release | **dotnet-modernizer** | SDK-style projects, System.Web, WCF, Web Forms |
| Fix linter/formatter violations at scale | **linter-fixer** | ESLint, Pylint, golangci-lint, RuboCop |

## Getting Started

1. **Run tests first** — Before refactoring, ensure you have adequate test coverage so you can verify behaviour is preserved.
2. **Choose your scope** — Targeted refactoring (single function/class) vs. broad modernisation (whole codebase) call for different agents.
3. **Work incrementally** — Break large refactoring efforts into smaller PRs; each should pass tests independently.
4. **Commit at safe points** — Commit after each logical refactoring step so you can revert to any known-good state.
