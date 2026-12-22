# Maintenance Subagents

**Plugin:** `laywill-maintenance`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-maintenance@laywill-subagents
```

Maintenance subagents do the recurring upkeep of a codebase and the project around it: clearing lint violations at scale, upgrading dependencies in batches by semver risk, moving legacy .NET onto a supported release, generating changelogs from commit history, and keeping project plans and tracker state current. Code changes stay in the local working tree and should be verified by tests before merging.

## When to Use Maintenance Agents

Use these subagents when you need to:

- **Fix lint violations** — Resolve style and formatting issues across a codebase
- **Update outdated dependencies** — Upgrade packages in batches, patch and minor before major
- **Modernise legacy .NET** — Move .NET Framework or out-of-support .NET Core to a supported release
- **Generate changelogs** — Produce release notes from commit history or PR descriptions
- **Keep a project plan current** — Milestones, dependencies and tracker state for a multi-workstream project

## Available Subagents

### [**changelog-generator**](changelog-generator.md) — Generate changelogs from commit history

Parses git commit history, PR titles, and conventional commit messages to produce structured changelogs grouped by type (features, fixes, breaking changes). Follows Keep a Changelog conventions.

**Use when:** Preparing a release and need to generate or update CHANGELOG.md from recent commits and merged PRs.

### [**dependency-upgrader**](dependency-upgrader.md) — Upgrade dependencies with compatibility checks

Systematically upgrades dependencies to newer versions, checks for breaking changes in changelogs and migration guides, and updates code where necessary to maintain compatibility.

**Use when:** You want to upgrade multiple dependencies while minimising breakage risk, especially for minor and patch version bumps across many packages.

### [**dotnet-modernizer**](dotnet-modernizer.md) — Migrate legacy .NET to a supported release

Migrates applications on any .NET Framework version, or on an out-of-support .NET Core or .NET release, to the release the user targets (the current LTS by default) one project at a time, choosing target frameworks by whether each project is an application or a published library: SDK-style projects, multi-targeting, `System.Web` to ASP.NET Core behind a YARP strangler fig, WCF to CoreWCF or gRPC, Web Forms rewrites, AppDomain and `BinaryFormatter` replacements, and Windows services to worker services.

**Use when:** Moving a .NET Framework or old .NET Core solution to a supported .NET release, assessing what blocks that move, or replacing a Framework-only technology such as WCF, Web Forms or `System.Web`.

### [**linter-fixer**](linter-fixer.md) — Auto-fix lint and formatter violations

Applies automatic fixes for ESLint, Pylint, RuboCop, golangci-lint, and other linter violations across the codebase. Handles both auto-fixable rules and more complex manual fixes.

**Use when:** Onboarding a linter to an existing codebase, cleaning up accumulated violations, or enforcing a consistent code style.

### [**project-manager**](project-manager.md) — Plan projects and track progress

Creates project plans with milestones, dependencies, and resource allocations. Tracks progress, identifies blockers, and manages scope changes to keep projects on schedule.

**Use when:** Managing a medium-to-large project with multiple workstreams and dependencies that need active coordination.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Fix linter/formatter violations at scale | **linter-fixer** | ESLint, Pylint, golangci-lint, RuboCop |
| Upgrade all deps to latest | **dependency-upgrader** | Breaking change analysis, automated code updates |
| Migrate .NET Framework or old .NET Core to a supported release | **dotnet-modernizer** | SDK-style projects, System.Web, WCF, Web Forms |
| Generate CHANGELOG.md for a release | **changelog-generator** | Parses git log and conventional commits |
| Manage a multi-workstream project | **project-manager** | Milestones, dependencies, resource allocation |

## Getting Started

1. **Run tests before and after** — Establish a baseline before a lint sweep, upgrade or migration, and run the suite again afterwards to catch regressions.
2. **Work incrementally** — Upgrade patch and minor versions before major ones, and break large migrations into PRs that each pass tests on their own.
3. **Review lockfile diffs** — After any dependency change, review the lockfile diff to understand exactly what changed.
4. **Review drafts** — Changelogs and plans are drafts; check them for accuracy before publishing.
