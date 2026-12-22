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

This repository serves as the definitive collection of Claude Code subagents, specialized AI assistants designed for specific development tasks. Organized into 13 categories with a risk-tiered structure for production-safe automation.

## Installation

### As Claude Code Plugin (Recommended)

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install <plugin-name>
```

Examples:

```bash
claude plugin install laywill-research-discovery         # category 01 Research and Discovery
claude plugin install laywill-analysis-review            # category 03 Analysis and Review
claude plugin install laywill-documentation              # category 04 Documentation
claude plugin install laywill-planning-estimation        # category 05 Planning and Estimation
claude plugin install laywill-testing-qa                 # category 09 Testing and QA
claude plugin install laywill-refactoring-modernization  # category 10 Refactoring and Modernization of legacy code
claude plugin install laywill-bug-fixing-debugging       # category 11 Debugging and bug fixing
claude plugin install laywill-dependency-management      # category 16 Dependency Management
claude plugin install laywill-infrastructure-code        # category 19 Infrastructure as Code
claude plugin install laywill-security-secrets           # category 20 Security and Secrets management
claude plugin install laywill-deployment-release         # category 22 Deployment and Release
claude plugin install laywill-production-ops             # category 23 Production and Operations
claude plugin install laywill-production-data-ops        # category 24 Production Data Operations
```

See [Categories](#-categories) below for all available plugins.

### Manual Installation

1. Clone this repository
2. Copy desired agent files to:
   - `~/.claude/agents/` for global access
   - `.claude/agents/` for project-specific use
3. Customize based on your project requirements

### Interactive Installer

```bash
git clone https://github.com/laywill/awesome-claude-code-subagents.git
cd awesome-claude-code-subagents
./install-agents.sh
```

This interactive script lets you browse categories, select agents, and install/uninstall them with a single command.

### Option 3: Standalone Installer (no clone required)

```bash
curl -sO https://raw.githubusercontent.com/laywill/awesome-claude-code-subagents/main/install-agents.sh
chmod +x install-agents.sh
./install-agents.sh
```

Downloads agents directly from GitHub without cloning the repository. Requires `curl`.

<br />

## Uninstall

Run the `/plugins` command to see which plugins you have installed. Agents installed as files live in `~/.claude/agents/` and `.claude/agents/`.

### As Claude Code Plugin (Recommended)

```bash
claude plugin uninstall <plugin-name>
```

Examples:

```bash
claude plugin install laywill-research-discovery         # category 01 Research and Discovery
```

### Manual Uninstallation

1. Delete no-longer desired agent files from:
   - `~/.claude/agents/` for agents with global access
   - `.claude/agents/` for project-specific agents

### Interactive Installer

```bash
git clone https://github.com/laywill/awesome-claude-code-subagents.git
cd awesome-claude-code-subagents
./install-agents.sh
```

This interactive script lets you browse categories, select agents, and uninstall them with a single command.

## 🔒 Risk Tiers at a Glance

| Tier | Icon | Categories | Risk Level | Key Characteristics |
|------|------|------------|------------|---------------------|
| 1 | 🟢 | 01–05 | Low (Read-Only/Advisory) | Analysis, research, planning, documentation |
| 2 | 🟡 | 09–11 | Medium (Local Code) | Testing, refactoring, debugging |
| 3 | 🟠 | 16 | Medium-High (Data/Deps/Build) | Dependencies |
| 4 | 🔴 | 19–20 | High (External Systems) | Infrastructure, secrets |
| 5 | ⛔ | 22–24 | Critical (Production) | Deployment, operations, data migration |

<br />

## 📚 Categories

### 🟢 01. [Research and Discovery](categories/01-research-and-discovery/)

**Plugin:** `laywill-research-discovery`

Research and discovery subagents research markets, competitors, trends and datasets with cited sources.

- [**research-analyst**](categories/01-research-and-discovery/research-analyst.md) - Cited research on markets, competitors, trends and datasets

Codebase search and plan-mode research are covered by Claude Code's built-in `Explore` and `Plan` agents, so this category does not duplicate them.

### 🟢 03. [Analysis and Review](categories/03-analysis-and-review/)

**Plugin:** `laywill-analysis-review`

Analysis and review subagents audit code quality, security, dependencies, licences, and accessibility. They identify risks and improvements before code reaches production.

- [**accessibility-tester**](categories/03-analysis-and-review/accessibility-tester.md) - A11y compliance expert
- [**code-reviewer**](categories/03-analysis-and-review/code-reviewer.md) - Code quality guardian
- [**dependency-auditor**](categories/03-analysis-and-review/dependency-auditor.md) - Dependency audit and risk assessment
- [**license-auditor**](categories/03-analysis-and-review/license-auditor.md) - License compliance by distribution model
- [**security-auditor**](categories/03-analysis-and-review/security-auditor.md) - Security vulnerability expert

### 🟢 04. [Documentation](categories/04-documentation/)

**Plugin:** `laywill-documentation`

Documentation subagents generate changelogs from commit history.

- [**changelog-generator**](categories/04-documentation/changelog-generator.md) - Changelog creation expert

### 🟢 05. [Planning and Estimation](categories/05-planning-and-estimation/)

**Plugin:** `laywill-planning-estimation`

Planning and estimation subagents keep project plans and tracker state current.

- [**project-manager**](categories/05-planning-and-estimation/project-manager.md) - Project management specialist

### 🟡 09. [Testing and QA](categories/09-testing-and-qa/)

**Plugin:** `laywill-testing-qa`

Testing and QA subagents close coverage gaps and update snapshot tests.

- [**coverage-gap-filler**](categories/09-testing-and-qa/coverage-gap-filler.md) - Test coverage improvement specialist
- [**snapshot-updater**](categories/09-testing-and-qa/snapshot-updater.md) - Snapshot test management

### 🟡 10. [Refactoring and Modernization](categories/10-refactoring-and-modernization/)

**Plugin:** `laywill-refactoring-modernization`

Refactoring and modernization subagents clear lint violations at scale and modernize legacy .NET codebases.

- [**dotnet-modernizer**](categories/10-refactoring-and-modernization/dotnet-modernizer.md) - Legacy .NET (Framework or old .NET Core) migration specialist
- [**linter-fixer**](categories/10-refactoring-and-modernization/linter-fixer.md) - Linting and code style automation

### 🟡 11. [Bug Fixing and Debugging](categories/11-bug-fixing-and-debugging/)

**Plugin:** `laywill-bug-fixing-debugging`

Bug fixing and debugging subagents diagnose and fix bugs, analyze logs, and hunt regressions. They help teams resolve production issues quickly.

- [**debugger**](categories/11-bug-fixing-and-debugging/debugger.md) - Advanced debugging specialist
- [**log-analyzer**](categories/11-bug-fixing-and-debugging/log-analyzer.md) - Log analysis and diagnostics expert
- [**regression-hunter**](categories/11-bug-fixing-and-debugging/regression-hunter.md) - Regression detection specialist

### 🟠 16. [Dependency and Package Management](categories/16-dependency-and-package-management/)

**Plugin:** `laywill-dependency-management`

Dependency and package management subagents upgrade dependencies in batches by semver risk.

- [**dependency-upgrader**](categories/16-dependency-and-package-management/dependency-upgrader.md) - Dependency upgrade automation specialist

### 🔴 19. [Infrastructure as Code](categories/19-infrastructure-as-code/)

**Plugin:** `laywill-infrastructure-code`

Infrastructure as code subagents change live infrastructure through Terraform, Kubernetes, and Windows infrastructure tooling.

- [**kubernetes-specialist**](categories/19-infrastructure-as-code/kubernetes-specialist.md) - Container orchestration master
- [**terraform-engineer**](categories/19-infrastructure-as-code/terraform-engineer.md) - Infrastructure as Code expert
- [**windows-infra-admin**](categories/19-infrastructure-as-code/windows-infra-admin.md) - Active Directory and Windows infrastructure expert

### 🔴 20. [Security and Secrets](categories/20-security-and-secrets/)

**Plugin:** `laywill-security-secrets`

Security and secrets subagents rotate secrets and credentials.

- [**secret-rotator**](categories/20-security-and-secrets/secret-rotator.md) - Secret rotation and management specialist

### ⛔ 22. [Deployment and Release](categories/22-deployment-and-release/)

**Plugin:** `laywill-deployment-release`

Deployment and release subagents manage production deployments and rollbacks.

- [**deployer**](categories/22-deployment-and-release/deployer.md) - Deployment automation specialist

### ⛔ 23. [Production Ops and Observability](categories/23-production-ops-and-observability/)

**Plugin:** `laywill-production-ops`

Production ops and observability subagents triage and contain production incidents.

- [**incident-responder**](categories/23-production-ops-and-observability/incident-responder.md) - System incident response expert

### ⛔ 24. [Production Data Ops](categories/24-production-data-ops/)

**Plugin:** `laywill-production-data-ops`

Production data ops subagents manage production data migrations, backup and restore, and retention policies.

- [**backup-restore-manager**](categories/24-production-data-ops/backup-restore-manager.md) - Backup and recovery specialist
- [**data-migrator**](categories/24-production-data-ops/data-migrator.md) - Data migration specialist
- [**retention-policy-enforcer**](categories/24-production-data-ops/retention-policy-enforcer.md) - Data retention policy management

<br />

## 🤖 Understanding Subagents

Subagents are specialized AI assistants that enhance Claude Code's capabilities by providing task-specific expertise. They act as dedicated helpers that Claude Code can call upon when encountering particular types of work.

### What Makes Subagents Special?

**Independent Context Windows**
Every subagent operates within its own isolated context space, preventing cross-contamination between different tasks and maintaining clarity in the primary conversation thread.

**Domain-Specific Intelligence**
Subagents come equipped with carefully crafted instructions tailored to their area of expertise, resulting in superior performance on specialized tasks.

**Shared Across Projects**
After creating a subagent, you can utilize it throughout various projects and distribute it among team members to ensure consistent development practices.

**Granular Tool Permissions**
You can configure each subagent with specific tool access rights, enabling fine-grained control over which capabilities are available for different task types.

### Core Advantages

- **Memory Efficiency**: Isolated contexts prevent the main conversation from becoming cluttered with task-specific details
- **Enhanced Accuracy**: Specialized prompts and configurations lead to better results in specific domains
- **Workflow Consistency**: Team-wide subagent sharing ensures uniform approaches to common tasks
- **Security Control**: Tool access can be restricted based on subagent type and purpose

### Getting Started with Subagents

**1. Create the File**

A subagent is a markdown file with YAML frontmatter. Put it in `.claude/agents/` for one project or `~/.claude/agents/` for all of them, or ask Claude to write one for you. Since Claude Code v2.1.198 the `/agents` command no longer opens an interactive manager; it prints a reminder pointing at these locations.

**2. Define Your Subagent**

- Provide detailed descriptions of the subagent's purpose and activation triggers
- Configure tool access (leave empty to inherit all available tools)
- Write the system prompt as the body of the file

**3. Deploy and Utilize**
Your subagent is picked up without a restart, unless it is the first file in a new `agents` directory or lives in an `--add-dir` directory; then restart the session. Claude Code will automatically engage it when suitable, or you can explicitly request its help:

Implicitly requesting an agent:
```plaintext
> Have the code-reviewer subagent analyze my latest commits
```

Explicitly requesting an agent with `@agent` syntax:
```plaintext
> Have the @"code-reviewer (agent)" analyze my latest commits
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

1. **New Subagent**: Create a new `.md` file in the appropriate category directory
2. **Update Category README**: Add your subagent to the category's `README.md`
3. **Update Main README**: Add a link in this file under the correct category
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
