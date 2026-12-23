# Maintenance Subagents

**Plugin:** `laywill-maintenance`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-maintenance@laywill-subagents
```

Maintenance subagents do the recurring upkeep of a codebase and the project around it: clearing lint violations at scale, upgrading dependencies in batches by semver risk, moving legacy .NET onto a supported release, generating changelogs from commit history, and planning and tracking work from an externally tracked backlog. Changes stay in the local working tree for review and should be verified by tests before merging; `project-manager` also updates the issue tracker itself, applying the plan it writes only when you tell it to.

## When to Use Maintenance Agents

Use these subagents when you need to:

- **Fix lint violations** — Resolve style and formatting issues across a codebase
- **Update outdated dependencies** — Upgrade packages in batches, patch and minor before major
- **Modernise legacy .NET** — Move .NET Framework or out-of-support .NET Core to a supported release
- **Generate changelogs** — Produce release notes from commit history or PR descriptions
- **Plan and track from the backlog** — Break an epic into ordered tasks, baseline a schedule, and report status and risks from GitHub issues, projects and milestones

## Available Subagents

### [**changelog-generator**](changelog-generator.md) — Generate changelogs from commit history

Reads git tags, conventional commits and PR descriptions and writes CHANGELOG.md in Keep a Changelog format: commits mapped to Added, Changed, Deprecated, Removed, Fixed and Security, breaking changes called out, version-diff links checked against real tags. Runs on a cheap model because the output follows mechanically from the history.

**Use when:** Preparing a release and you need to generate or update CHANGELOG.md for a tag range or everything since the last release.

### [**dependency-upgrader**](dependency-upgrader.md) — Upgrade dependencies, patch CVEs, repair lockfiles

Upgrades dependencies and frameworks in batches ordered by semver risk, with the build and tests run between batches. It reads the migration guide for each major version boundary, patches a named CVE with the smallest change that clears the audit, and fixes lockfile conflicts by regenerating rather than hand-editing. Covers npm, pip, Poetry, uv, Cargo, Go, NuGet, Maven, Gradle, Bundler and Hex.

**Use when:** You want to upgrade many dependencies or a framework major version without breakage, patch a specific advisory, or repair a lockfile after a merge conflict.

### [**dotnet-modernizer**](dotnet-modernizer.md) — Migrate legacy .NET to a supported release

Migrates applications on any .NET Framework version, or on an out-of-support .NET Core or .NET release, to the release the caller targets (the current LTS by default) one project at a time, choosing target frameworks by whether each project is an application or a published library: SDK-style projects, multi-targeting, `System.Web` to ASP.NET Core behind a YARP strangler fig, WCF to CoreWCF or gRPC, Web Forms rewrites, AppDomain and `BinaryFormatter` replacements, and Windows services to worker services.

**Use when:** Moving a .NET Framework or old .NET Core solution to a supported .NET release, assessing what blocks that move, or replacing a Framework-only technology such as WCF, Web Forms or `System.Web`.

### [**linter-fixer**](linter-fixer.md) — Clear linter and formatter violations

Runs the project's own linters and formatters, applies their autofixes, then fixes the remaining violations rule by rule where the rule determines the fix, running the tests after each batch. Violations that need a design decision are returned grouped by rule rather than fixed, and it never silences a rule to reach zero. Runs on a cheap model because the work is mechanical.

**Use when:** Onboarding a linter to an existing codebase, cleaning up accumulated violations, or enforcing a consistent code style.

### [**project-manager**](project-manager.md) — Plan and track work from the backlog

Reads a backlog tracked outside the repository through `gh` (issues, projects, milestones, pull requests), keeping the issue contents out of your context, and produces task breakdowns with dependencies and critical path, schedule and budget baselines, a risk register, status reports with variance, and scope-change assessments. It applies tracker edits itself, one step at a time, only when told to apply, with an undo for each.

**Use when:** Managing a project whose backlog lives in GitHub and you need a plan, a status report, a sprint plan or an assessment of a scope change.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Fix linter/formatter violations at scale | **linter-fixer** | ESLint, Ruff, Clippy, golangci-lint, RuboCop |
| Upgrade dependencies or a framework major, patch a CVE, fix a lockfile | **dependency-upgrader** | Batches by semver risk, tests between batches |
| Migrate .NET Framework or old .NET Core to a supported release | **dotnet-modernizer** | SDK-style projects, System.Web, WCF, Web Forms |
| Generate CHANGELOG.md for a release | **changelog-generator** | Parses git log and conventional commits |
| Plan and track work from a GitHub-tracked backlog | **project-manager** | Task breakdowns, baselines, risks, status |

## Getting Started

1. **Run tests before and after** — Establish a baseline before a lint sweep, upgrade or migration, and run the suite again afterwards to catch regressions.
2. **Work incrementally** — Upgrade patch and minor versions before major ones, and break large migrations into PRs that each pass tests on their own.
3. **Review lockfile diffs** — After any dependency change, review the lockfile diff to understand exactly what changed.
4. **Review drafts** — Changelogs and plans are drafts; check them for accuracy before publishing.
5. **Review the plan before applying** — `project-manager` writes its tracker changes to a plan file first; read it, then tell it to apply.
