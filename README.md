<div align="center">
    <strong>An awesome collection of Claude Code subagents.</strong>
    <br />
    <br />
</div>

<div align="center">

![Subagent Count](https://img.shields.io/badge/subagents-25-blue?style=flat-square)
[![Last Update](https://img.shields.io/github/last-commit/laywill/awesome-claude-code-subagents?label=Last%20update&style=flat-square)](https://github.com/laywill/awesome-claude-code-subagents)
[![GitHub forks](https://img.shields.io/github/forks/laywill/awesome-claude-code-subagents?style=social)](https://github.com/laywill/awesome-claude-code-subagents/network/members)

</div>

# Awesome Claude Code Subagents

A small set of 25 Claude Code subagents, each doing a job Claude Code's built-in agents don't, grouped into five plugins by function, with tools sized to the job. Each draws a boundary the main session can't: it keeps noise out of your context, limits its tools, reviews with fresh eyes, runs on a cheaper model, or works on a live system behind a turn cap.

## Installation

### As Claude Code Plugin

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install <plugin-name>@laywill-subagents
```

Examples:

```bash
claude plugin install laywill-review@laywill-subagents          # Code, security, dependency, licence and accessibility review; research
claude plugin install laywill-test-debug@laywill-subagents      # Coverage gaps, snapshots, debugging, logs, regressions
claude plugin install laywill-maintenance@laywill-subagents     # Lint fixes, dependency upgrades, .NET modernisation, changelogs, plans
claude plugin install laywill-infrastructure@laywill-subagents  # Terraform, Kubernetes, Windows Server, secret rotation (live systems)
claude plugin install laywill-production@laywill-subagents      # Deployments, incidents, data migrations, backups, retention (live systems)
```

See [Plugins](#-plugins) below for every plugin and its agents. Upgrading from v2? Read [UPGRADING.md](UPGRADING.md) first.

### Vendoring or offline use

Plugins are the only supported install path ([decision record 0003](docs/decisions/0003-retire-install-agents.md)). If you can't use the marketplace, or want to vendor agents into a repository, copy the agent files you need from the [v3.0.0 release or later](https://github.com/laywill/awesome-claude-code-subagents/releases) into `.claude/agents/` (one project) or `~/.claude/agents/` (every project). In the release archive, the agent files are `categories/<plugin>/*.md`; skip each folder's `README.md`.

A copied file is pinned: it never updates, and it outranks a plugin agent of the same name. To clean up copies left over from v2, follow the section on copied files in [UPGRADING.md](UPGRADING.md).

<br />

## Uninstall

Run the `/plugins` command to see which plugins you have installed. Agents installed as files live in `~/.claude/agents/` and `.claude/agents/`.

### As Claude Code Plugin

```bash
claude plugin uninstall <plugin-name>@laywill-subagents
```

Examples:

```bash
claude plugin uninstall laywill-review@laywill-subagents
```

### Agents copied as files

Delete the agent files you no longer want from `~/.claude/agents/` or a project's `.claude/agents/`.

## 📚 Plugins

### [Review](categories/review/)

**Plugin:** `laywill-review`

Review subagents return findings with evidence: code review, security, dependency and licence audits, accessibility audits, and cited external research.

- [**accessibility-tester**](categories/review/accessibility-tester.md) - WCAG 2.2 audit of web and mobile UI code
- [**code-reviewer**](categories/review/code-reviewer.md) - Fresh-eyes review of a diff or PR with file:line evidence
- [**dependency-auditor**](categories/review/dependency-auditor.md) - CVE, deprecation and supply-chain audit of dependencies
- [**license-auditor**](categories/review/license-auditor.md) - Licence compliance by distribution model
- [**research-analyst**](categories/review/research-analyst.md) - Cited research on markets, competitors, trends, datasets and technology choices
- [**security-auditor**](categories/review/security-auditor.md) - Security audit of code, IaC, CI, IAM and Active Directory

Codebase search and plan-mode research are covered by Claude Code's built-in `Explore` and `Plan` agents, so this plugin does not duplicate them.

### [Test and Debug](categories/test-and-debug/)

**Plugin:** `laywill-test-debug`

Test and debug subagents close coverage gaps, update snapshot baselines, diagnose defects, analyse logs and bisect regressions in the local checkout.

- [**coverage-gap-filler**](categories/test-and-debug/coverage-gap-filler.md) - Unit, integration and e2e tests for the riskiest coverage gaps
- [**debugger**](categories/test-and-debug/debugger.md) - Reproduce, root-cause and fix bugs with a regression test
- [**log-analyzer**](categories/test-and-debug/log-analyzer.md) - Log timelines and cross-service root cause with quoted evidence
- [**regression-hunter**](categories/test-and-debug/regression-hunter.md) - Find the culprit commit with a verified git bisect predicate
- [**snapshot-updater**](categories/test-and-debug/snapshot-updater.md) - Update snapshot baselines for intended changes only

### [Maintenance](categories/maintenance/)

**Plugin:** `laywill-maintenance`

Maintenance subagents do the recurring upkeep of a codebase: lint fixes at scale, dependency upgrades by semver risk, legacy .NET modernisation, changelogs and tracker state.

- [**changelog-generator**](categories/maintenance/changelog-generator.md) - Generate CHANGELOG.md in Keep a Changelog format from tags, conventional commits and PRs
- [**dependency-upgrader**](categories/maintenance/dependency-upgrader.md) - Upgrade dependencies and frameworks by semver risk, patch CVEs, repair lockfiles
- [**dotnet-modernizer**](categories/maintenance/dotnet-modernizer.md) - Migrate legacy .NET Framework or out-of-support .NET Core to a supported release
- [**linter-fixer**](categories/maintenance/linter-fixer.md) - Clear linter and formatter violations: autofix first, then rule by rule, tests after each batch
- [**project-manager**](categories/maintenance/project-manager.md) - Plan and track a GitHub backlog through gh: task breakdowns, baselines, risks, status and scope changes

### [Infrastructure](categories/infrastructure/)

**Plugin:** `laywill-infrastructure`

Infrastructure subagents change live infrastructure with Terraform, Kubernetes and Windows Server tooling, and rotate secrets, planning before they apply.

- [**kubernetes-specialist**](categories/infrastructure/kubernetes-specialist.md) - Container orchestration master
- [**secret-rotator**](categories/infrastructure/secret-rotator.md) - Secret rotation and management specialist
- [**terraform-engineer**](categories/infrastructure/terraform-engineer.md) - Infrastructure as Code expert
- [**windows-infra-admin**](categories/infrastructure/windows-infra-admin.md) - Active Directory and Windows infrastructure expert

### [Production](categories/production/)

**Plugin:** `laywill-production`

Production subagents act on live production systems: deployments and rollbacks, incident response, data migrations, backup and restore, and retention enforcement.

- [**backup-restore-manager**](categories/production/backup-restore-manager.md) - Backup and recovery specialist
- [**data-migrator**](categories/production/data-migrator.md) - Data migration specialist
- [**deployer**](categories/production/deployer.md) - Deployment automation specialist
- [**incident-responder**](categories/production/incident-responder.md) - System incident response expert
- [**retention-policy-enforcer**](categories/production/retention-policy-enforcer.md) - Data retention policy management

<br />

## 🤖 Understanding Subagents

Subagents are specialised AI assistants that enhance Claude Code's capabilities by providing task-specific expertise. They act as dedicated helpers that Claude Code can call upon when encountering particular types of work.

### What Makes Subagents Special?

**Independent Context Windows**
Every subagent operates within its own isolated context space, preventing cross-contamination between different tasks and maintaining clarity in the primary conversation thread.

**Domain-Specific Intelligence**
Subagents come equipped with carefully crafted instructions tailored to their area of expertise, resulting in superior performance on specialised tasks.

**Shared Across Projects**
After creating a subagent, you can utilise it throughout various projects and distribute it among team members to ensure consistent development practices.

**Granular Tool Permissions**
You can configure each subagent with specific tool access rights, enabling fine-grained control over which capabilities are available for different task types.

### Core Advantages

- **Memory Efficiency**: Isolated contexts prevent the main conversation from becoming cluttered with task-specific details
- **Enhanced Accuracy**: Specialised prompts and configurations lead to better results in specific domains
- **Workflow Consistency**: Team-wide subagent sharing ensures uniform approaches to common tasks
- **Security Control**: Tool access can be restricted based on subagent type and purpose

### Getting Started with Subagents

**1. Create the File**

A subagent is a markdown file with YAML frontmatter. Put it in `.claude/agents/` for one project or `~/.claude/agents/` for all of them, or ask Claude to write one for you. Since Claude Code v2.1.198 the `/agents` command no longer opens an interactive manager; it prints a reminder pointing at these locations.

**2. Define Your Subagent**

- Provide detailed descriptions of the subagent's purpose and activation triggers
- Configure tool access (leave empty to inherit all available tools)
- Write the system prompt as the body of the file

**3. Deploy and Utilise**
Your subagent is picked up without a restart, unless it is the first file in a new `agents` directory or lives in an `--add-dir` directory; then restart the session. Claude Code will automatically engage it when suitable, or you can explicitly request its help:

Implicitly requesting an agent:
```plaintext
> Have the code-reviewer subagent analyse my latest commits
```

Explicitly requesting an agent with `@agent` syntax:
```plaintext
> Have the @"code-reviewer (agent)" analyse my latest commits
```

### Subagent Storage Locations

| Type              | Path                | Availability         | Precedence |
| ----------------- | ------------------- | -------------------- | ---------- |
| Project Subagents | `.claude/agents/`   | Current project only | Higher     |
| Global Subagents  | `~/.claude/agents/` | All projects         | Lower      |

Note: When naming conflicts occur, project-specific subagents override global ones.

## 📖 Subagent Structure

Every subagent is a Markdown file with YAML frontmatter, built from [`templates/agent-template.md`](templates/agent-template.md). The frontmatter policy, the required section skeleton and the banned content are defined in [CLAUDE.md, "Agent File Format"](CLAUDE.md#agent-file-format).

## 📝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **New Subagent**: Create a new `.md` file in the appropriate plugin directory under `categories/`
2. **Update Plugin README**: Add your subagent to that directory's `README.md`
3. **Update Main README**: Add a link in this file under the correct plugin
4. **Plugin Update**: Verify the `.claude-plugin/plugin.json` includes your agent
5. **Test**: Verify the agent works as intended in Claude Code

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Support

- **Questions?** Open an issue on GitHub
- **Found a bug?** Report it with a detailed example
- **Want to suggest improvements?** We'd love to hear your ideas!

---

**Built with ❤️ by the Claude Code community**
