# Upgrading from v2 to v3

v3 is a breaking release. Most agent names are gone, every plugin name has changed, and the interactive installer was retired. This guide covers what to do for each way you might have installed v2. The tables at the end come from [`docs/migration/v2-to-v3.json`](docs/migration/v2-to-v3.json), which is generated from git and checked in CI.

## What changed and why

v2 shipped one plugin per category and ranked the categories by risk in five tiers. v3 drops the risk tiers and culls the catalog to a small set of agents in a few plugins grouped by function. These counts are generated from the map:

<!-- BEGIN GENERATED: migration-summary -->
v2.2.0 had 203 agents in 24 plugins. v3 has 25 agents in 5 plugins: `laywill-infrastructure`, `laywill-maintenance`, `laywill-production`, `laywill-review`, `laywill-test-debug`. Of the old agents, 23 survive under their own name, 36 were merged into another agent and 144 were deleted. v3 adds 2 agents.
<!-- END GENERATED: migration-summary -->

An agent stays in v3 only if it draws a boundary that the main session can't: it keeps a noisy side task out of your context, limits its tools, reviews with fresh eyes, runs on a cheaper model, or works on a live system behind a turn cap. Knowing a language or playing a role doesn't count. Most v2 agents were a persona and a keyword list, so they were deleted. Where two agents did the same job, one was merged into the other.

- [Decision record 0001](docs/decisions/0001-group-by-function-derive-capability.md) replaces the risk tiers with function groups, and derives each agent's capability from its `tools`.
- [Decision record 0002](docs/decisions/0002-triage-agents-before-uplift.md) records the verdict on every agent: kept, merged into another agent, or deleted, each with a reason.
- [Decision record 0003](docs/decisions/0003-retire-install-agents.md) retires `install-agents.sh`, leaving plugins as the only install path.

Every surviving agent is in a plugin with a new name, so its scoped name changes too. For example, `laywill-analysis-review:code-reviewer` becomes `laywill-review:code-reviewer`.

## If you installed from the marketplace

Refresh the marketplace catalog, then update the plugins. In a Claude Code session:

```text
/plugin marketplace update laywill-subagents
```

Or from your shell:

```bash
claude plugin marketplace update laywill-subagents
claude plugin list
claude plugin update <plugin-name>@laywill-subagents   # for each installed plugin
```

`claude plugin marketplace update` only refreshes the catalog. `claude plugin update`, or auto-update where it is on, updates an installed plugin; restart Claude Code to apply it.

`marketplace.json` has a `renames` map that covers every v2 plugin name, so you don't have to reinstall by hand:

- **A v2 plugin that has a v3 successor** loads under its new name. Claude Code rewrites the old key to the new one in `enabledPlugins` and `pluginConfigs` in your user, project and local settings, and shows a "Renamed to" notice once. Several v2 plugins map to one v3 plugin, so you may get more agents than before. For example, a user who had only `laywill-research-discovery` gets every agent in `laywill-review`.
- **A v2 plugin mapped to `null`** had no surviving agents. Claude Code drops its key from your settings and shows a "Removed from the marketplace" notice.
- **A plugin enabled in managed settings** still loads under its new name, but Claude Code can't rewrite managed settings, so the notice comes back until an admin updates `enabledPlugins` there.

If Claude Code reports that a renamed plugin is not cached, run `/reload-plugins` in a session. The plugin table below shows where each v2 plugin went.

## If you installed with `install-agents.sh` or copied files

`install-agents.sh` was retired in v3 ([decision record 0003](docs/decisions/0003-retire-install-agents.md), #320); install from the marketplace instead. If you used it, or copied agent files by hand, the copies are still in `~/.claude/agents/` or a project's `.claude/agents/`. Those copies never update, and a file there outranks a plugin agent of the same name. The v2 agents that were merged or deleted stay installed until you remove them. If you keep vendoring rather than move to the marketplace, also replace the surviving copies with the v3 files from the v3.0.0 release (see [Copies of agents that survived](#copies-of-agents-that-survived)). If you are offline, take `docs/migration/v2-to-v3.json` from that release archive and point the commands at your local copy (`$tmp/v2-to-v3.json` in bash, `$map` in PowerShell) instead of downloading it.

The commands below read the migration map, list every agent file whose name was merged or deleted, and remove those files only after you've reviewed the list. They don't contain a list of agent names; the map is the only source. Run them from the root of each project that has a `.claude/agents/` folder. Any agent you wrote yourself under one of the removed names is listed too, so check the list before you delete anything.

### Bash (Linux, macOS, Git Bash, WSL)

Requires `curl` and `jq`.

```bash
# Every file these steps write goes in a temporary directory, not your project
tmp=$(mktemp -d)
curl -fsSL -o "$tmp/v2-to-v3.json" \
  https://raw.githubusercontent.com/laywill/awesome-claude-code-subagents/main/docs/migration/v2-to-v3.json

# Names that are gone in v3
jq -r '.agents[] | select(.status == "merged" or .status == "deleted") | .name' \
  "$tmp/v2-to-v3.json" > "$tmp/removed-names.txt"

# List the copies, and check the list
find "$HOME/.claude/agents" .claude/agents -type f -name '*.md' 2>/dev/null |
  while IFS= read -r file; do
    if grep -Fxq -- "$(basename "$file" .md)" "$tmp/removed-names.txt"; then
      printf '%s\n' "$file"
    fi
  done > "$tmp/stale-agents.txt"
cat "$tmp/stale-agents.txt"

# Then delete them
while IFS= read -r file; do rm -v -- "$file"; done < "$tmp/stale-agents.txt"
```

To see what replaced each one, look the name up in the agent table below, or run:

```bash
jq -r '.agents[] | select(.status == "merged" or .status == "deleted")
  | "\(.name) -> \(.successor // "nothing")"' "$tmp/v2-to-v3.json"
```

### PowerShell (Windows)

```powershell
$url = 'https://raw.githubusercontent.com/laywill/awesome-claude-code-subagents/main/docs/migration/v2-to-v3.json'
$map = (Invoke-WebRequest -Uri $url -UseBasicParsing).Content | ConvertFrom-Json

# Names that are gone in v3
$removed = $map.agents | Where-Object { $_.status -in 'merged', 'deleted' } |
  ForEach-Object { $_.name }

# List the copies, and check the list
$dirs = @("$HOME\.claude\agents", '.claude\agents') | Where-Object { Test-Path $_ }
$stale = @()
if ($dirs) {
  $stale = Get-ChildItem -Path $dirs -Recurse -File -Filter '*.md' |
    Where-Object { $_.BaseName -in $removed }
}
$stale | Select-Object -ExpandProperty FullName

# Then delete them, confirming each file
$stale | Remove-Item -Confirm
```

To see what replaced each one:

```powershell
$map.agents | Where-Object { $_.status -in 'merged', 'deleted' } |
  Select-Object name, status, successor
```

### Copies of agents that survived

A copy of a surviving agent, such as `code-reviewer.md`, also outranks the plugin's v3 version and never updates. If you install the v3 plugins, list those copies the same way, in the same shell (the bash version reuses `$tmp`), and remove the ones you didn't change yourself.

```bash
jq -r '.agents[] | select(.status == "moved" or .status == "unchanged") | .name' \
  "$tmp/v2-to-v3.json" > "$tmp/kept-names.txt"
find "$HOME/.claude/agents" .claude/agents -type f -name '*.md' 2>/dev/null |
  while IFS= read -r file; do
    if grep -Fxq -- "$(basename "$file" .md)" "$tmp/kept-names.txt"; then
      printf '%s\n' "$file"
    fi
  done
```

```powershell
$kept = $map.agents | Where-Object { $_.status -in 'moved', 'unchanged' } |
  ForEach-Object { $_.name }
if ($dirs) {
  Get-ChildItem -Path $dirs -Recurse -File -Filter '*.md' |
    Where-Object { $_.BaseName -in $kept } |
    Select-Object -ExpandProperty FullName
}
```

## If you installed the `subagent-catalog` commands

v2 shipped `tools/subagent-catalog/`, a set of `/subagent-catalog:*` slash commands you copied into `~/.claude/commands/`. v3 deletes it (#314): the catalog is now small enough that there is nothing to search, and `/plugin` lists every agent. The command files themselves never updated, so remove them and their cache:

```bash
rm -rv -- "$HOME/.claude/commands/subagent-catalog" "$HOME/.claude/cache/subagent-catalog.md"
```

```powershell
Remove-Item -Recurse -Confirm "$HOME\.claude\commands\subagent-catalog", "$HOME\.claude\cache\subagent-catalog.md"
```

If you used `/subagent-catalog:fetch` to save agents into `~/.claude/agents/`, those files are copies like any other: remove them as [If you installed with `install-agents.sh` or copied files](#if-you-installed-with-install-agentssh-or-copied-files) describes.

## Names in your own configuration

Search your `CLAUDE.md` files, prompts, slash commands and hooks for agent names from v2. Replace each one as the agent table says. A hook that matches on an agent's scoped name needs the new plugin name, since every surviving agent's plugin was renamed.

## Agents whose tools changed

These agents kept their name, but their `tools` list is different in v3:

<!-- BEGIN GENERATED: migration-tools -->
| Agent | v3 plugin | Tools removed | Tools added |
| --- | --- | --- | --- |
| `code-reviewer` | `laywill-review` | Edit, Write | - |
| `dependency-auditor` | `laywill-review` | - | Bash |
| `log-analyzer` | `laywill-test-debug` | Edit, Write | - |
| `project-manager` | `laywill-maintenance` | WebFetch, WebSearch | Bash |
| `regression-hunter` | `laywill-test-debug` | Edit | - |
| `security-auditor` | `laywill-review` | - | Bash |
| `snapshot-updater` | `laywill-test-debug` | Write | - |
<!-- END GENERATED: migration-tools -->

A permission rule can't be scoped to a subagent, so none of your existing rules depended on an agent's old grants. What changes is how an agent behaves:

- **Default (manual approval) mode:** an agent that gained a tool asks you before it uses it.
- **`dontAsk` mode:** Claude Code denies any tool call that your permission rules don't allow, so an agent that gained a tool can't use it until you add an allow rule for it, for example `Bash(gh issue *)`. An agent that lost a tool can't use it in any mode.

## Plugins

<!-- BEGIN GENERATED: migration-plugins -->
| v2 plugin | v2 directory | v2 version | Status | v3 plugin | v3 directory | v3 version |
| --- | --- | --- | --- | --- | --- | --- |
| `laywill-analysis-review` | `03-analysis-and-review` | 2.1.0 | renamed | `laywill-review` | `review` | 3.0.0 |
| `laywill-api-service-integration` | `18-api-and-service-integration` | 2.1.0 | removed | - | - | - |
| `laywill-architecture-design` | `02-architecture-and-design` | 2.1.0 | removed | - | - | - |
| `laywill-bug-fixing-debugging` | `11-bug-fixing-and-debugging` | 2.1.0 | renamed | `laywill-test-debug` | `test-and-debug` | 3.0.0 |
| `laywill-build-ci-cd` | `17-build-and-ci-cd` | 2.1.0 | removed | - | - | - |
| `laywill-business-product` | `06-business-and-product` | 2.1.0 | removed | - | - | - |
| `laywill-data-database` | `14-data-and-database` | 2.1.0 | removed | - | - | - |
| `laywill-data-science-ai` | `15-data-science-and-ai` | 2.1.0 | removed | - | - | - |
| `laywill-dependency-management` | `16-dependency-and-package-management` | 2.1.0 | renamed | `laywill-maintenance` | `maintenance` | 3.0.0 |
| `laywill-deployment-release` | `22-deployment-and-release` | 2.1.0 | renamed | `laywill-production` | `production` | 3.0.0 |
| `laywill-developer-experience` | `13-developer-experience-and-tooling` | 2.1.0 | removed | - | - | - |
| `laywill-documentation` | `04-documentation` | 2.1.0 | renamed | `laywill-maintenance` | `maintenance` | 3.0.0 |
| `laywill-frontend-ui` | `12-frontend-and-ui` | 2.1.0 | removed | - | - | - |
| `laywill-general-development` | `08-general-development` | 2.1.0 | removed | - | - | - |
| `laywill-infrastructure-code` | `19-infrastructure-as-code` | 2.1.0 | renamed | `laywill-infrastructure` | `infrastructure` | 3.0.0 |
| `laywill-language-specialists` | `07-language-and-framework-specialists` | 2.1.0 | removed | - | - | - |
| `laywill-planning-estimation` | `05-planning-and-estimation` | 2.1.0 | renamed | `laywill-maintenance` | `maintenance` | 3.0.0 |
| `laywill-production-data-ops` | `24-production-data-ops` | 2.1.0 | renamed | `laywill-production` | `production` | 3.0.0 |
| `laywill-production-ops` | `23-production-ops-and-observability` | 2.1.0 | renamed | `laywill-production` | `production` | 3.0.0 |
| `laywill-refactoring-modernization` | `10-refactoring-and-modernization` | 2.1.0 | renamed | `laywill-maintenance` | `maintenance` | 3.0.0 |
| `laywill-research-discovery` | `01-research-and-discovery` | 2.1.0 | renamed | `laywill-review` | `review` | 3.0.0 |
| `laywill-security-secrets` | `20-security-and-secrets` | 2.1.0 | renamed | `laywill-infrastructure` | `infrastructure` | 3.0.0 |
| `laywill-specialized-domains` | `21-specialized-domains` | 2.1.0 | removed | - | - | - |
| `laywill-testing-qa` | `09-testing-and-qa` | 2.1.0 | renamed | `laywill-test-debug` | `test-and-debug` | 3.0.0 |
<!-- END GENERATED: migration-plugins -->

## Agents

Each v2 agent and each new agent, with what happened to it. "merged" means another v3 agent took over its job. "deleted" means nothing in the catalog did, though a Claude Code built-in may have. The PR column names the pull requests that made the change; #400 is the cull that applied decision record 0002.

<!-- BEGIN GENERATED: migration-agents -->
| v2 agent | Status | v2 plugin | In v3 | PR | Why |
| --- | --- | --- | --- | --- | --- |
| `accessibility-tester` | moved | `laywill-analysis-review` | `accessibility-tester` in `laywill-review` | - | - |
| `ad-security-reviewer` | merged | `laywill-security-secrets` | `security-auditor` in `laywill-review` | #400 | Short read-only audit list (DCSync, Kerberoasting, delegation); belongs as an AD section in the single security auditor. |
| `adr-author` | deleted | `laywill-documentation` | nothing | #400 | Writing an ADR in the caller's repo needs the caller's context, not isolation; Nygard/MADR template and lifecycle make a good skill. |
| `ai-engineer` | deleted | `laywill-data-science-ai` | nothing | #400 | Opus persona with keyword lists; no method; overlaps ml-engineer and llm-architect. |
| `alert-configurator` | deleted | `laywill-production-ops` | nothing | #400 | Burn-rate and alert-fatigue guidance is SRE-workbook default; alert audit then promtool/amtool validation fits a skill. |
| `angular-architect` | deleted | `laywill-language-specialists` | nothing | #400 | Persona plus Angular keyword lists and invented targets (<3s load, >85% coverage); main session writes Angular without it. |
| `api-client-generator` | deleted | `laywill-api-service-integration` | nothing | #400 | Codegen tool list is model knowledge; validate spec, generate to temp dir, diff, type-check is a reusable procedure. |
| `api-designer` | deleted | `laywill-architecture-design` | nothing | #400 | Keyword list of REST/GraphQL topics the model already knows; generic safeguards; no checkable criteria or boundary need. |
| `api-documenter` | deleted | `laywill-documentation` | nothing | #400 | Generic API documentation checklist; writes files the main loop writes equally well. |
| `architect-reviewer` | merged | `laywill-architecture-design` | `code-reviewer` in `laywill-review` | #400 | Generic pattern checklist; macro-level design review is a scope of the fresh-eyes reviewer, not a separate agent. |
| `artifact-publisher` | deleted | `laywill-build-ci-cd` | nothing | #400 | Registry, signing and retention knowledge is model-default; the cosign/provenance/lifecycle-rule sequence is a reusable procedure, not an agent job. |
| `azure-infra-engineer` | merged | `laywill-infrastructure-code` | `terraform-engineer` in `laywill-infrastructure` | #400 | Thin body; Bicep what-if before deploy is the same plan-then-apply live job as terraform-engineer. |
| `backend-developer` | deleted | `laywill-general-development` | nothing | #400 | Generic backend role persona; it is what the main session already does with the same tools. |
| `backup-restore-manager` | moved | `laywill-production-data-ops` | `backup-restore-manager` in `laywill-production` | - | - |
| `blockchain-developer` | deleted | `laywill-specialized-domains` | nothing | #400 | Persona lists; chain-ID check, immutability and pre-deploy Slither/proxy review are a solid skill rather than an agent. |
| `blue-green-switcher` | merged | `laywill-deployment-release` | `deployer` in `laywill-production` | #400 | Slot switch with drain, smoke test and instant revert is one strategy of the production deploy job. |
| `bug-fixer` | merged | `laywill-bug-fixing-debugging` | `debugger` in `laywill-test-debug` | #400 | Its reproduce-first, failing-regression-test-before-fix method is the best body for the debugger keeper; same job. |
| `build-engineer` | deleted | `laywill-developer-experience` | nothing | #400 | Keyword lists and invented targets (cache hit >90%); no method; overlaps build-optimizer in 17. |
| `build-optimizer` | deleted | `laywill-build-ci-cd` | nothing | #400 | Generic caching and parallelism advice; the measure-baseline-then-change-one-thing loop suits a skill, and the work needs no boundary. |
| `business-analyst` | deleted | `laywill-business-product` | nothing | #400 | Generic BA checklist; requirements elicitation needs stakeholders a subagent cannot reach. |
| `canary-release-controller` | merged | `laywill-deployment-release` | `deployer` in `laywill-production` | #400 | Metrics-gated canary steps (Flagger/Argo analysis) are the best deploy content; fold into deployer and keep the gate procedure. |
| `certificate-manager` | merged | `laywill-security-secrets` | `secret-rotator` in `laywill-infrastructure` | #400 | Certificate renewal is the same issue-deploy-verify-revoke rotation job; ACME and cert-manager specifics fold into secret-rotator. |
| `changelog-generator` | moved | `laywill-documentation` | `changelog-generator` in `laywill-maintenance` | - | - |
| `chaos-engineer` | deleted | `laywill-testing-qa` | nothing | #400 | Persona plus generic checklists and invented thresholds; no experiment procedure or tooling a built-in would not already apply. |
| `cli-developer` | deleted | `laywill-general-development` | nothing | #400 | CLI design checklist with invented startup/memory targets; no non-default method or boundary. |
| `cloud-architect` | deleted | `laywill-infrastructure-code` | nothing | #400 | Persona with invented targets (99.99%, >30% savings); multi-cloud design checklists are model-default and opus is unjustified. |
| `cloudformation-builder` | merged | `laywill-infrastructure-code` | `terraform-engineer` in `laywill-infrastructure` | #400 | Changeset review flagging Replacement=True on stateful resources is the strongest content; belongs in one IaC plan/apply agent. |
| `code-reviewer` | moved | `laywill-analysis-review` | `code-reviewer` in `laywill-review` | - | - |
| `codebase-explorer` | deleted | `laywill-research-discovery` | built-in `Explore` | #356 | Duplicated Claude Code's built-in Explore agent; codebase search goes to the built-in. |
| `competitive-analyst` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #356 | Folded into research-analyst as a competitive analysis section. |
| `complexity-analyzer` | deleted | `laywill-analysis-review` | nothing | #400 | Claims to compute cyclomatic, Halstead and LCOM with only Read/Grep/Glob, so numbers would be invented; threshold table is reusable. |
| `compliance-auditor` | merged | `laywill-analysis-review` | `security-auditor` in `laywill-review` | #400 | Generic framework list (GDPR, SOC 2, ISO); control-mapping against code and config is one section of a security audit. |
| `content-marketer` | deleted | `laywill-business-product` | nothing | #400 | Marketing persona with invented engagement targets; nothing a frontier model lacks. |
| `cors-policy-manager` | deleted | `laywill-security-secrets` | nothing | #400 | Header audit across origin, CDN and gateway with curl, CSP report-only first, is a good skill; no agent boundary needed. |
| `coverage-gap-filler` | moved | `laywill-testing-qa` | `coverage-gap-filler` in `laywill-test-debug` | - | - |
| `cpp-pro` | deleted | `laywill-language-specialists` | nothing | #400 | Lists of C++20 features and sanitizers a frontier model already applies; code writing in the caller's place, no boundary. |
| `csharp-developer` | deleted | `laywill-language-specialists` | nothing | #374, #400 | Merged into dotnet-expert (#374), which record 0002 then deleted (#400): real non-default .NET Framework knowledge (C# 7.3 limits, packages.config, binding redirects) but it is code writing with no boundary; load as a skill. |
| `customer-success-manager` | deleted | `laywill-business-product` | nothing | #400 | CRM and churn persona with invented NPS targets; no repository work or boundary reason. |
| `dashboard-builder` | deleted | `laywill-production-ops` | nothing | #400 | Golden-signals dashboard authoring is model knowledge; no live risk or boundary worth an agent. |
| `data-analyst` | deleted | `laywill-data-science-ai` | nothing | #400 | BI keyword lists; no analysis procedure or boundary. |
| `data-anonymizer` | merged | `laywill-production-data-ops` | `retention-policy-enforcer` in `laywill-production` | #400 | Destructive PII transformation with data-owner gate and clone-first is the same privacy data-ops job as retention enforcement. |
| `data-engineer` | deleted | `laywill-data-database` | nothing | #400 | Technology name dump with invented SLAs; no pipeline method or boundary. |
| `data-flow-designer` | deleted | `laywill-architecture-design` | nothing | #400 | Thirty-line keyword dump on pipelines and lineage; main loop with the same tools does this equally well. |
| `data-migrator` | moved | `laywill-production-data-ops` | `data-migrator` in `laywill-production` | - | - |
| `data-researcher` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #356 | Dataset finding and vetting folded into research-analyst as a dataset sourcing section. |
| `data-scientist` | deleted | `laywill-data-science-ai` | nothing | #400 | Statistics and ML keyword lists; model defaults, no checkable method. |
| `data-validator` | deleted | `laywill-data-database` | nothing | #400 | Zod/Pydantic/CHECK constraint guidance is model-default; writing validators belongs in the main loop. |
| `database-administrator` | deleted | `laywill-production-ops` | nothing | #400 | DBA persona with invented RTO/RPO; tuning duplicates category 14, backups duplicate backup-restore-manager. |
| `database-optimizer` | deleted | `laywill-data-database` | nothing | #400 | Generic tuning keywords with invented targets and retired gate content; overlaps postgres-pro, sql-pro and database-administrator. |
| `debugger` | moved | `laywill-bug-fixing-debugging` | `debugger` in `laywill-test-debug` | - | - |
| `dependency-auditor` | moved | `laywill-analysis-review` | `dependency-auditor` in `laywill-review` | - | - |
| `dependency-manager` | merged | `laywill-dependency-management` | `dependency-auditor` in `laywill-review` | #400 | Generic audit-and-update lists; the audit half belongs to dependency-auditor, the update half to dependency-upgrader. |
| `dependency-upgrader` | moved | `laywill-dependency-management` | `dependency-upgrader` in `laywill-maintenance` | - | - |
| `deployer` | moved | `laywill-deployment-release` | `deployer` in `laywill-production` | - | - |
| `deployment-engineer` | deleted | `laywill-deployment-release` | nothing | #400 | CI/CD pipeline persona with invented DORA targets on haiku; duplicates pipeline work and deployer. |
| `devops-engineer` | deleted | `laywill-infrastructure-code` | nothing | #400 | Role persona spanning IaC, CI, k8s and culture; duplicates terraform-engineer, kubernetes-specialist and pipeline work. |
| `devops-incident-responder` | merged | `laywill-production-ops` | `incident-responder` in `laywill-production` | #400 | Same live incident job; its containment-first, least-invasive-first remediation ladder should move into incident-responder. |
| `django-developer` | deleted | `laywill-language-specialists` | nothing | #400 | Django feature keyword lists and generic checklist; nothing beyond model defaults and no reason to leave the main session. |
| `docker-composer` | deleted | `laywill-infrastructure-code` | nothing | #400 | Dockerfile best practices and hadolint are model-default; container authoring needs no boundary. |
| `documentation-engineer` | deleted | `laywill-documentation` | nothing | #400 | Docs-site keyword list with invented targets; no method or boundary reason. |
| `dotnet-core-expert` | deleted | `laywill-language-specialists` | nothing | #374, #400 | Merged into dotnet-expert (#374), which record 0002 then deleted (#400): real non-default .NET Framework knowledge (C# 7.3 limits, packages.config, binding redirects) but it is code writing with no boundary; load as a skill. |
| `dotnet-framework-4.8-expert` | merged | `laywill-language-specialists` | `dotnet-modernizer` in `laywill-maintenance` | #369, #374, #400 | Replaced by dotnet-modernizer, scoped to migrating .NET Framework to modern .NET (#369); Framework maintenance moved to dotnet-expert (#374), which record 0002 deleted (#400), so only the migration half has a successor. |
| `dotnet-modernizer` | added | - | `dotnet-modernizer` in `laywill-maintenance` | - | - |
| `dx-optimizer` | deleted | `laywill-developer-experience` | nothing | #400 | Generic DX keyword lists with invented targets (HMR <100ms); no checkable method. |
| `e2e-test-writer` | merged | `laywill-testing-qa` | `coverage-gap-filler` in `laywill-test-debug` | #400 | Same write-tests-then-run job; keep its run-three-times flakiness check and Playwright/Cypress specifics as a section of the merged test writer. |
| `effort-estimator` | deleted | `laywill-planning-estimation` | nothing | #400 | Overlaps Plan; three-point/PERT estimation and anti-pattern list are a reusable procedure, not an agent boundary. |
| `electron-pro` | deleted | `laywill-general-development` | nothing | #400 | contextIsolation/nodeIntegration checklist is standard Electron guidance in model defaults; code writer, no boundary. |
| `elixir-expert` | deleted | `laywill-language-specialists` | nothing | #400 | OTP/Phoenix keyword inventory with no checkable method; writes code the main session should write. |
| `embedded-systems` | deleted | `laywill-specialized-domains` | nothing | #400 | Capability lists are model knowledge; verify device ID and image checksum and back up firmware before flashing is a skill. |
| `environment-configurator` | deleted | `laywill-build-ci-cd` | nothing | #400 | Editing .env.example and pipeline variable references is routine file editing any general-purpose agent does unprompted. |
| `error-detective` | merged | `laywill-bug-fixing-debugging` | `log-analyzer` in `laywill-test-debug` | #400 | Generic keyword lists on cross-service error correlation; log-analyzer covers the same job with a real method. |
| `feasibility-assessor` | deleted | `laywill-research-discovery` | nothing | #400 | Generic go/no-go checklist with no method beyond what Plan or research-analyst already apply; nothing checkable. |
| `feature-flag-manager` | deleted | `laywill-deployment-release` | nothing | #400 | Stale-flag audit (grep keys, zero evaluations, remove code before archiving) is a reusable procedure; platform toggling needs no agent. |
| `fintech-engineer` | deleted | `laywill-specialized-domains` | nothing | #400 | Invented 100% accuracy targets; decimal money types, IBAN/ABA checksums and idempotency keys suit a domain skill. |
| `flutter-expert` | deleted | `laywill-language-specialists` | nothing | #400 | Flutter keyword lists and invented 60fps/80% targets; duplicates mobile roles and adds no boundary. |
| `framework-upgrader` | merged | `laywill-refactoring-modernization` | `dependency-upgrader` in `laywill-maintenance` | #400 | Read-migration-guide-then-step upgrade is the same loop as dependency-upgrader's major-version path; no framework-specific knowledge. |
| `frontend-developer` | deleted | `laywill-general-development` | nothing | #400 | Pure role persona with no domain method; duplicates React/Vue/Angular agents and 12-frontend-and-ui. |
| `fsharp-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Generic functional-programming vocabulary (DUs, railway errors) the model knows; code-writing persona with no boundary. |
| `fullstack-developer` | deleted | `laywill-general-development` | nothing | #400 | Describes the main session's own job across layers; no method or boundary. |
| `game-developer` | deleted | `laywill-general-development` | nothing | #400 | Broad game-dev topic list with invented metrics (crash <0.1%); no procedure or boundary. |
| `git-workflow-manager` | deleted | `laywill-developer-experience` | nothing | #400 | Branching-strategy keyword lists; the model knows Git Flow and trunk-based development. |
| `golang-pro` | deleted | `laywill-language-specialists` | nothing | #400 | Restates Effective Go idioms and pprof/race-detector basics already in model defaults; no boundary reason. |
| `graphql-architect` | deleted | `laywill-architecture-design` | nothing | #400 | Persona plus federation keywords and invented thresholds; writes code in the caller's context so gains nothing from isolation. |
| `haskell-expert` | deleted | `laywill-language-specialists` | nothing | #400 | Type-system and monad keyword lists with no procedure; code writing in the main session's place. |
| `helm-chart-builder` | merged | `laywill-infrastructure-code` | `kubernetes-specialist` in `laywill-infrastructure` | #400 | helm lint, template, diff before upgrade is cluster change discipline; fold into the single Kubernetes live-ops agent. |
| `i18n-extractor` | deleted | `laywill-frontend-ui` | nothing | #400 | Bulk string extraction with key-naming and plural rules is a solid procedure but a skill, not a separate context. |
| `iam-policy-author` | merged | `laywill-security-secrets` | `security-auditor` in `laywill-review` | #400 | Escalation-path detection (iam:PassRole combos) and policy simulator checks are audit method; authoring itself is IaC work. |
| `incident-responder` | moved | `laywill-production-ops` | `incident-responder` in `laywill-production` | - | - |
| `integration-test-writer` | merged | `laywill-testing-qa` | `coverage-gap-filler` in `laywill-test-debug` | #400 | Generic integration test advice duplicating the test-writer keeper; testcontainers/WireMock notes fold in as one section. |
| `iot-engineer` | deleted | `laywill-specialized-domains` | nothing | #400 | Generic IoT architecture lists with invented targets; no method or boundary. |
| `java-architect` | deleted | `laywill-language-specialists` | nothing | #400 | Enterprise Java/Spring buzzword list overlapping spring-boot-engineer; no method, no boundary. |
| `javascript-pro` | deleted | `laywill-language-specialists` | nothing | #400 | ES2023/Node feature inventory the model already knows; generic code-writer persona. |
| `kotlin-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Coroutines/KMP/Compose keyword lists with invented coverage targets; no boundary. |
| `kubernetes-specialist` | moved | `laywill-infrastructure-code` | `kubernetes-specialist` in `laywill-infrastructure` | - | - |
| `language-modernizer` | deleted | `laywill-refactoring-modernization` | nothing | #400 | Lists var-to-const, f-strings, records; idioms any frontier model applies unprompted, no boundary needed. |
| `laravel-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Laravel ecosystem keyword list plus retired rollback-service prose; no non-default method. |
| `legacy-modernizer` | deleted | `laywill-refactoring-modernization` | nothing | #400 | Persona and keyword lists (strangler fig, facade) with invented thresholds; no checkable method. |
| `legal-advisor` | deleted | `laywill-business-product` | nothing | #400 | Generic legal topics with drafting role a model should not own; code-relevant licence work lives in license-auditor. |
| `license-auditor` | added | - | `license-auditor` in `laywill-review` | - | - |
| `linter-fixer` | moved | `laywill-refactoring-modernization` | `linter-fixer` in `laywill-maintenance` | - | - |
| `llm-architect` | deleted | `laywill-data-science-ai` | nothing | #400 | LLM serving/RAG keyword lists with invented latency targets; no method. |
| `lockfile-resolver` | merged | `laywill-dependency-management` | `dependency-upgrader` in `laywill-maintenance` | #400 | Regenerate-not-hand-merge and second-install idempotency check are a section of the upgrader, not a separate agent. |
| `log-analyzer` | moved | `laywill-bug-fixing-debugging` | `log-analyzer` in `laywill-test-debug` | - | - |
| `log-pipeline-manager` | deleted | `laywill-production-ops` | nothing | #400 | Fluent Bit, ELK and Loki config knowledge is model-default; single-service-first rollout is generic. |
| `lua-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Roblox/LOVE/Defold topic lists without concrete procedure; code writing with no boundary. |
| `m365-admin` | merged | `laywill-specialized-domains` | `windows-infra-admin` in `laywill-infrastructure` | #400 | Thin M365 checklist; capture-state-then-change Graph/EXO admin is the same Microsoft live-admin job as windows-infra-admin. |
| `machine-learning-engineer` | deleted | `laywill-data-science-ai` | nothing | #400 | Serving keyword lists; duplicate of ml-engineer, which is also generic. |
| `market-researcher` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #356 | Folded into research-analyst as a market sizing and segmentation section. |
| `mcp-developer` | deleted | `laywill-general-development` | nothing | #400 | Generic MCP/JSON-RPC topic list without current spec detail; main session builds MCP servers. |
| `message-queue-configurator` | deleted | `laywill-api-service-integration` | nothing | #400 | Broker feature catalogue (Kafka, RabbitMQ, SQS) is generic; nothing a general-purpose agent with Bash would not already apply. |
| `microservices-architect` | deleted | `laywill-architecture-design` | nothing | #400 | Generic cloud-native checklist with invented resource ranges; design work the main loop or Plan already does. |
| `migration-planner` | deleted | `laywill-planning-estimation` | nothing | #400 | Phased-plan checklist is what Plan already produces; retired JSON progress output. |
| `ml-engineer` | deleted | `laywill-data-science-ai` | nothing | #400 | ML lifecycle keyword lists with invented targets; no method or boundary. |
| `mlops-engineer` | deleted | `laywill-data-science-ai` | nothing | #400 | Generic platform lists plus embedded code and retired emergency-stop/blast-radius content; no method. |
| `mobile-app-developer` | deleted | `laywill-general-development` | nothing | #400 | Mobile topic list with invented targets; duplicates mobile-developer, flutter-expert and swift-expert. |
| `mobile-developer` | deleted | `laywill-general-development` | nothing | #400 | React Native keyword list with invented battery/FPS numbers; duplicates mobile-app-developer. |
| `monorepo-manager` | deleted | `laywill-dependency-management` | nothing | #400 | Workspace config reference (turbo/nx/pnpm) is knowledge, not method; no boundary. |
| `network-engineer` | deleted | `laywill-infrastructure-code` | nothing | #400 | Generic topology and protocol lists with invented SLAs; cloud network changes belong to the IaC agent. |
| `nextjs-developer` | deleted | `laywill-language-specialists` | nothing | #400 | App Router keyword list and invented Web Vitals scores; main session handles Next.js work. |
| `nlp-engineer` | deleted | `laywill-data-science-ai` | nothing | #400 | NLP task keyword lists with invented F1 targets; no method. |
| `ocaml-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | OCaml/dune topic lists with duplicated sections and no checkable method; no boundary. |
| `orm-model-builder` | deleted | `laywill-data-database` | nothing | #400 | ORM syntax per framework is model knowledge; no boundary needed for generating models. |
| `package-publisher` | deleted | `laywill-dependency-management` | nothing | #400 | Its merge target artifact-publisher is deleted; publishing to a registry is a release step the caller runs with the project's own tooling. |
| `pattern-migrator` | deleted | `laywill-refactoring-modernization` | nothing | #400 | Catalogue-all-instances, order by dependency, migrate in batches is a good reusable codemod procedure, not an agent. |
| `payment-integration` | deleted | `laywill-specialized-domains` | nothing | #400 | Duplicates fintech-engineer and third-party-integrator; test-key vs live-key check is a one-line rule. |
| `penetration-tester` | deleted | `laywill-security-secrets` | nothing | #400 | Body is bullet lists of attack categories with no method; active exploitation needs rules of engagement the file never defines. |
| `performance-engineer` | deleted | `laywill-analysis-review` | nothing | #400 | Generic profiling and load-test keywords with invented parameter ranges; no method a model lacks. |
| `php-pro` | deleted | `laywill-language-specialists` | nothing | #400 | PHP 8.3 feature list and PHPStan/PSR checklist the model applies unprompted; overlaps laravel-specialist. |
| `pipeline-builder` | deleted | `laywill-build-ci-cd` | nothing | #400 | Platform syntax lists for GitHub Actions, GitLab and Jenkins restate model knowledge; writing YAML needs no context isolation or tool limit. |
| `platform-engineer` | deleted | `laywill-infrastructure-code` | nothing | #400 | IDP and Backstage persona with invented adoption metrics; no checkable method, opus unjustified. |
| `postgres-pro` | deleted | `laywill-data-database` | nothing | #400 | Postgres feature list with invented targets; overlaps database-administrator and sql-pro; no method. |
| `powershell-5.1-expert` | deleted | `laywill-language-specialists` | nothing | #369, #400 | Merged into powershell-expert (#369), which record 0002 then deleted (#400): real Desktop-vs-Core edition and encoding knowledge, but it writes code in the caller's place; better loaded as a skill. |
| `powershell-7-expert` | deleted | `laywill-language-specialists` | nothing | #369, #400 | Merged into powershell-expert (#369), which record 0002 then deleted (#400): real Desktop-vs-Core edition and encoding knowledge, but it writes code in the caller's place; better loaded as a skill. |
| `powershell-module-architect` | deleted | `laywill-language-specialists` | nothing | #369, #400 | Merged into powershell-expert (#369), which record 0002 then deleted (#400): real Desktop-vs-Core edition and encoding knowledge, but it writes code in the caller's place; better loaded as a skill. |
| `powershell-security-hardening` | merged | `laywill-security-secrets` | `windows-infra-admin` in `laywill-infrastructure` | #400 | JEA, logging and WinRM hardening are Windows host changes with the same backup-first discipline as windows-infra-admin. |
| `powershell-ui-architect` | deleted | `laywill-language-specialists` | nothing | #369, #400 | Merged into powershell-expert (#369), which record 0002 then deleted (#400): real Desktop-vs-Core edition and encoding knowledge, but it writes code in the caller's place; better loaded as a skill. |
| `product-manager` | deleted | `laywill-planning-estimation` | nothing | #400 | Persona with invented satisfaction metrics; product strategy needs no tool limit or isolation. |
| `project-manager` | moved | `laywill-planning-estimation` | `project-manager` in `laywill-maintenance` | - | - |
| `prompt-engineer` | deleted | `laywill-developer-experience` | nothing | #400 | Generic prompt-pattern lists with invented accuracy targets; no evaluation procedure. |
| `python-pro` | deleted | `laywill-language-specialists` | nothing | #400 | Generic Python tech-stack list with invented 90% coverage target; nothing beyond defaults. |
| `qa-expert` | deleted | `laywill-analysis-review` | nothing | #400 | QA strategy checklist with invented coverage targets; overlaps category 09 test agents and Plan. |
| `quant-analyst` | deleted | `laywill-business-product` | nothing | #400 | Keyword list of pricing and backtesting topics the model knows; generic safeguards; no method beyond defaults. |
| `r-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Tidyverse/Shiny topic lists; no procedure or boundary beyond the main session. |
| `rails-expert` | deleted | `laywill-language-specialists` | nothing | #400 | Rails keyword list with inconsistent versions (8.1 vs 7.x) and invented 95% coverage; no boundary. |
| `react-specialist` | deleted | `laywill-language-specialists` | nothing | #400 | Bulleted React vocabulary with invented scores; duplicates frontend roles and 12-frontend-and-ui. |
| `readme-generator` | deleted | `laywill-documentation` | nothing | #400 | README section template and discovery list are a procedure, not an agent; needs no context isolation. |
| `refactoring-specialist` | deleted | `laywill-refactoring-modernization` | nothing | #400 | Fowler catalogue names and generic safety advice; the model already knows them and needs no separate context. |
| `regression-hunter` | moved | `laywill-bug-fixing-debugging` | `regression-hunter` in `laywill-test-debug` | - | - |
| `release-planner` | deleted | `laywill-planning-estimation` | nothing | #400 | Plan-shaped output; staged rollout and per-stage go/no-go criteria could be a release-planning skill. |
| `replication-configurator` | merged | `laywill-production-data-ops` | `backup-restore-manager` in `laywill-production` | #400 | Replication and failover topology changes are HA/DR operations; one replica at a time with lag checks folds into the DR agent. |
| `research-analyst` | moved | `laywill-research-discovery` | `research-analyst` in `laywill-review` | - | - |
| `responsive-adapter` | deleted | `laywill-frontend-ui` | nothing | #400 | Mobile-first, clamp(), container queries and 44px targets are model defaults; no boundary. |
| `retention-policy-enforcer` | moved | `laywill-production-data-ops` | `retention-policy-enforcer` in `laywill-production` | - | - |
| `risk-assessor` | deleted | `laywill-planning-estimation` | nothing | #400 | Likelihood/impact register duplicates feasibility work and Plan; a scoring grid the model applies unprompted. |
| `risk-manager` | deleted | `laywill-business-product` | nothing | #400 | Enterprise risk framework keywords (Basel, COSO) with no procedure; no boundary reason. |
| `rollback-manager` | merged | `laywill-deployment-release` | `deployer` in `laywill-production` | #400 | Rollback is the inverse of deploy; layer order traffic, app, DB, config and pinning last-good belong in deployer. |
| `runbook-writer` | deleted | `laywill-documentation` | nothing | #400 | Runbook structure (diagnose before remediate, expected output, escalation) is a reusable template best as a skill. |
| `rust-engineer` | deleted | `laywill-language-specialists` | nothing | #400 | Ownership/clippy/Miri checklist already default for a frontier model; code-writing persona. |
| `sales-engineer` | deleted | `laywill-business-product` | nothing | #400 | Pre-sales persona with invented conversion rates; nothing tied to a codebase. |
| `scaling-manager` | deleted | `laywill-production-ops` | nothing | #400 | HPA/ASG/VMSS settings are model knowledge with invented limits; capacity work needs no dedicated agent. |
| `schema-designer` | deleted | `laywill-architecture-design` | nothing | #400 | Normalisation and indexing keywords any model knows; overlaps data-layer agents; no boundary reason. |
| `schema-migrator` | deleted | `laywill-data-database` | nothing | #400 | Migration safety review (CONCURRENTLY, NOT VALID then VALIDATE, expand/contract, lock duration) is a strong skill; authoring needs no isolation. |
| `scrum-master` | merged | `laywill-planning-estimation` | `project-manager` in `laywill-maintenance` | #400 | Ceremony facilitation persona; nothing it can do from a repository with these tools. |
| `sdk-wrapper-builder` | deleted | `laywill-api-service-integration` | nothing | #400 | Adapter-plus-in-memory-double pattern is textbook; interface-first wrapper procedure fits a skill, no agent boundary needed. |
| `search-specialist` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #356 | Search method folded into research-analyst as a search strategy section; code search is left to the built-in Explore. |
| `secret-rotator` | moved | `laywill-security-secrets` | `secret-rotator` in `laywill-infrastructure` | - | - |
| `security-auditor` | moved | `laywill-analysis-review` | `security-auditor` in `laywill-review` | - | - |
| `security-engineer` | deleted | `laywill-security-secrets` | nothing | #400 | DevSecOps persona with invented targets; duplicates security-auditor and secret-rotator; opus unjustified for generic content. |
| `seed-data-generator` | deleted | `laywill-data-database` | nothing | #400 | Topological FK insert order, idempotent upsert and production guard make a good skill; merge with test-fixture-generator content. |
| `seo-specialist` | deleted | `laywill-business-product` | nothing | #400 | Generic SEO audit list; technical checks overlap accessibility/frontend work and need no agent boundary. |
| `sla-monitor` | deleted | `laywill-production-ops` | nothing | #400 | Overlaps alert-configurator; error-budget and multi-window burn-rate calculation with report template suits a skill. |
| `slack-expert` | deleted | `laywill-developer-experience` | nothing | #400 | Slack API knowledge the model has; best practices fit a skill or docs lookup; overlaps third-party-integrator. |
| `snapshot-updater` | moved | `laywill-testing-qa` | `snapshot-updater` in `laywill-test-debug` | - | - |
| `solution-architect` | deleted | `laywill-architecture-design` | nothing | #400 | Single-paragraph architecture keyword list; duplicates Plan for end-to-end design. |
| `spring-boot-engineer` | deleted | `laywill-language-specialists` | nothing | #400 | Spring Boot keyword list duplicating java-architect; no method or boundary. |
| `sql-pro` | deleted | `laywill-language-specialists` | nothing | #400 | Generic SQL tuning topics with invented limits; overlaps 14 database-optimizer and postgres-pro. |
| `sre-engineer` | deleted | `laywill-production-ops` | nothing | #400 | SRE persona restating SLO, incident and chaos content held elsewhere; mostly embedded gate and audit code. |
| `stack-trace-interpreter` | merged | `laywill-bug-fixing-debugging` | `debugger` in `laywill-test-debug` | #400 | Reading a trace and mapping frames to source is step one of debugging; the model does it unprompted. |
| `style-refactorer` | deleted | `laywill-frontend-ui` | nothing | #400 | CSS methodology summaries and dead-CSS advice; generic and needs no isolation. |
| `swift-expert` | deleted | `laywill-language-specialists` | nothing | #400 | Swift/SwiftUI feature inventory; duplicates mobile roles, no boundary. |
| `system-modeler` | deleted | `laywill-architecture-design` | nothing | #400 | Diagram types listed (C4, sequence, state) that the model produces unprompted in Mermaid; no boundary need. |
| `task-planner` | merged | `laywill-planning-estimation` | `project-manager` in `laywill-maintenance` | #400 | Epic decomposition with dependency ordering is exactly the built-in Plan agent's job. |
| `tech-debt-reducer` | deleted | `laywill-refactoring-modernization` | nothing | #400 | Grep for to-do and fix-me markers and fix them in batches; generic, no domain method or boundary. |
| `technical-writer` | deleted | `laywill-documentation` | nothing | #400 | Generic writing checklist with invented readability score; duplicates documentation-engineer and the main loop. |
| `technology-researcher` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #400 | Technology comparison is a research question; its ecosystem-health and maturity indicators fold into research-analyst as one section. |
| `terraform-engineer` | moved | `laywill-infrastructure-code` | `terraform-engineer` in `laywill-infrastructure` | - | - |
| `test-automator` | deleted | `laywill-testing-qa` | nothing | #400 | Generic framework-building checklist with invented targets (coverage >80%, flaky <1%); overlaps qa-expert and the test-writer keeper. |
| `test-fixture-generator` | deleted | `laywill-testing-qa` | nothing | #400 | Factory/fixture generation needs no agent boundary; FK-ordered, deterministic, PII-free generation is a reusable skill (pair with seed-data-generator). |
| `theme-generator` | deleted | `laywill-frontend-ui` | nothing | #400 | Token generation with computed WCAG contrast per pair is a reusable procedure; no agent boundary. |
| `third-party-integrator` | deleted | `laywill-api-service-integration` | nothing | #400 | Sandbox-first, env-var credentials and retries are defaults; overlaps sdk-wrapper-builder and webhook-configurator. |
| `tooling-engineer` | deleted | `laywill-developer-experience` | nothing | #400 | Generic CLI/tooling persona; duplicates cli-developer and has no method. |
| `trend-analyst` | merged | `laywill-research-discovery` | `research-analyst` in `laywill-review` | #356 | Folded into research-analyst as a trend and foresight analysis section. |
| `typescript-pro` | deleted | `laywill-language-specialists` | nothing | #400 | Advanced-type keyword list the model knows; code writing in the main session's place. |
| `ui-component-builder` | deleted | `laywill-frontend-ui` | nothing | #400 | APG pattern, keyboard and axe checklist is useful as a skill; component building belongs in the main loop; review side covered by accessibility-tester. |
| `ui-designer` | deleted | `laywill-general-development` | nothing | #400 | Design-process bullet lists with no checkable output; overlaps 12-frontend-and-ui agents. |
| `unit-test-writer` | merged | `laywill-testing-qa` | `coverage-gap-filler` in `laywill-test-debug` | #400 | Writing unit tests is what the coverage keeper does; mocking and edge-case lists are model defaults. |
| `ux-researcher` | deleted | `laywill-business-product` | nothing | #400 | User research needs participants a subagent cannot reach; checklist is model default knowledge. |
| `vault-configurator` | merged | `laywill-security-secrets` | `secret-rotator` in `laywill-infrastructure` | #400 | Secrets-manager engine and policy setup overlaps secret-rotator; scoped test token validation is the useful part. |
| `vue-expert` | deleted | `laywill-language-specialists` | nothing | #400 | Vue 3/Nuxt keyword list with invented targets; no method beyond defaults. |
| `vulnerability-patcher` | merged | `laywill-dependency-management` | `dependency-upgrader` in `laywill-maintenance` | #400 | Minimum-fixed-version CVE patching with audit rescan is a mode of the upgrader; keep its transitive-override ladder. |
| `webhook-configurator` | deleted | `laywill-api-service-integration` | nothing | #400 | Raw-body HMAC, constant-time compare and delivery-ID dedupe are a concrete checklist better shipped as a skill than an agent. |
| `websocket-engineer` | deleted | `laywill-general-development` | nothing | #400 | Thin WebSocket topic list with no method; main session handles it. |
| `windows-infra-admin` | moved | `laywill-infrastructure-code` | `windows-infra-admin` in `laywill-infrastructure` | - | - |
| `wordpress-master` | deleted | `laywill-language-specialists` | nothing | #400 | WordPress topic list with invented targets (99.99% uptime); nonce and prepare rules are model defaults. |
| `workflow-author` | deleted | `laywill-build-ci-cd` | nothing | #400 | Reusable workflow authoring is ordinary editing; SHA pinning, least-privilege permissions and actionlint checks make a good skill checklist. |
<!-- END GENERATED: migration-agents -->
