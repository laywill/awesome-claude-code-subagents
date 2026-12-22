# 0002: Triage every agent before the uplift

- **Status:** proposed (#395); in force once its PR merges
- **Date:** 2026-12-22
- **Applies to:** v3.0.0, on `release/v3.0.0`
- **Amends:** [0001](0001-group-by-function-derive-capability.md) §2 (the category list). 0001's rules on `tools`, `live` and profiles stand for every agent that survives.
- **Extends:** #322, which applied the same test to category 01 only

## Summary

194 agents become 25. 139 are deleted and 30 merge into a keeper. A subagent earns its place by drawing a boundary the main session can't: it keeps noise out, limits tools, reviews with fresh eyes, runs on a cheaper model, or works on a live system behind a turn cap. Knowing a language or playing a role is not such a boundary. The cut happens before the uplift, so no one spends time uplifting files that are about to go.

## Context

- **What the platform says.** Anthropic's guidance gives a subagent three jobs: isolating context, constraining tools and routing to a cheaper model ([sub-agents docs](https://code.claude.com/docs/en/sub-agents); [How and when to use subagents](https://claude.com/blog/subagents-in-claude-code), April 2026). The guidance warns that a large roster makes automatic delegation less reliable, and most teams settle on a handful. [When to fold subagents into your main agent loop](https://claude.com/blog/building-agents-when-to-fold-subagents-into-your-main-agent-loop) (22 October 2026) found that a single agent with skills often beats a subagent design on quality, cost and latency. That article is aimed at platform agent builders rather than Claude Code users, so it is evidence of direction, not a rule.
- **What the catalog is.** Most of the 194 files are a persona ("You are a senior X"), keyword lists of what a frontier model already knows, and invented targets ("coverage > 85%"). An agent like that writes code in the caller's place. It costs a description in every session and gives delegation one more near-match to pick wrongly, and it adds no boundary in return.
- **Timing.** Only 4 of 194 files carry the v3 template. Cutting now avoids 23 uplifts' worth of work on files that wouldn't survive them.

## The test

An agent stays only if it passes all three:

1. **It beats the built-ins.** It does something `Explore`, `Plan` or `general-purpose` with the same tools does not: a domain method with checkable criteria the model would not apply unprompted, or specific, current knowledge outside the model's defaults.
2. **It needs an agent boundary.** At least one of these applies:
   - `noise`: it keeps a noisy side task out of the caller's context (searches, logs, test or scanner output, plans).
   - `read-only`: its tool limit matters.
   - `fresh-eyes`: it reviews without having seen the conversation.
   - `cheap-model`: the work is mechanical enough for a cheaper model.
   - `live`: it changes a live system, where the turn cap acts as a checkpoint.
3. **It is not a duplicate.** If another keeper does the same job, it merges into that keeper.

Each verdict came from reading the file in full on `release/v3.0.0` at `55db4ac`, as in #322. Evals (#316) were not a prerequisite, and they can overturn any verdict later.

## Decision

### Keepers

25 agents, listed with the boundary each one stands on:

| Agent | Category now | Boundary |
| --- | --- | --- |
| `research-analyst` | research-and-discovery | noise, read-only |
| `accessibility-tester` | analysis-and-review | noise, read-only |
| `code-reviewer` | analysis-and-review | fresh-eyes, read-only |
| `dependency-auditor` | analysis-and-review | noise, read-only |
| `license-auditor` | analysis-and-review | noise, read-only |
| `security-auditor` | analysis-and-review | fresh-eyes, read-only |
| `changelog-generator` | documentation | cheap-model, noise |
| `project-manager` | planning-and-estimation | noise |
| `coverage-gap-filler` | testing-and-qa | noise |
| `snapshot-updater` | testing-and-qa | noise, cheap-model |
| `dotnet-modernizer` | refactoring-and-modernization | noise |
| `linter-fixer` | refactoring-and-modernization | noise, cheap-model |
| `debugger` | bug-fixing-and-debugging | noise |
| `log-analyzer` | bug-fixing-and-debugging | noise, read-only |
| `regression-hunter` | bug-fixing-and-debugging | noise |
| `dependency-upgrader` | dependency-and-package-management | noise |
| `kubernetes-specialist` | infrastructure-as-code | live, noise |
| `terraform-engineer` | infrastructure-as-code | live, noise |
| `windows-infra-admin` | infrastructure-as-code | live |
| `secret-rotator` | security-and-secrets | live |
| `deployer` | deployment-and-release | live, noise |
| `incident-responder` | production-ops-and-observability | live, noise |
| `backup-restore-manager` | production-data-ops | live |
| `data-migrator` | production-data-ops | live, noise |
| `retention-policy-enforcer` | production-data-ops | live |

### Merges

The cull PR deletes the merged files outright. When a keeper is uplifted, its uplift reads each merged file at `55db4ac` (`git show 55db4ac:categories/<dir>/<agent>.md`) and carries over whatever passes the test: a method or a checkable criterion, never a persona or a target.

| Keeper | Absorbs |
| --- | --- |
| `research-analyst` | `technology-researcher` |
| `code-reviewer` | `architect-reviewer` |
| `security-auditor` | `compliance-auditor`, `ad-security-reviewer`, `iam-policy-author` |
| `dependency-auditor` | `dependency-manager` |
| `project-manager` | `scrum-master`, `task-planner` |
| `coverage-gap-filler` | `unit-test-writer`, `integration-test-writer`, `e2e-test-writer` |
| `debugger` | `bug-fixer`, `stack-trace-interpreter`. Its body is rebuilt from `bug-fixer`, whose method is better: reproduce first, then a regression test that fails before the fix |
| `log-analyzer` | `error-detective` |
| `dependency-upgrader` | `framework-upgrader`, `lockfile-resolver`, `vulnerability-patcher` |
| `kubernetes-specialist` | `helm-chart-builder` |
| `terraform-engineer` | `cloudformation-builder`, `azure-infra-engineer` |
| `windows-infra-admin` | `m365-admin`, `powershell-security-hardening` |
| `secret-rotator` | `vault-configurator`, `certificate-manager` |
| `deployer` | `blue-green-switcher`, `canary-release-controller`, `rollback-manager` |
| `incident-responder` | `devops-incident-responder` |
| `backup-restore-manager` | `replication-configurator` |
| `retention-policy-enforcer` | `data-anonymizer` |

### Deletions and skill candidates

139 agents are deleted with nothing merged into a keeper. In the triage table, 31 of the deleted or merged agents are tagged as skill candidates: each holds a real procedure (ADR lifecycle, three-point estimation, migration lock-safety checks, webhook HMAC verification, .NET Framework and PowerShell edition specifics). v3 ships agents only. Skills are a scope change for a repo named for subagents, so that is the owner's call, and #397 (post-v3) holds the list.

### Overrides by the lead

- **`project-manager` is kept, not deleted.** The triage deleted all of category 05 as duplicates of `Plan`. On PR #379 the owner described a job `Plan` doesn't do: manage a backlog tracked externally, through `gh`, so that the issue contents stay out of the caller's context. That is a `noise` boundary. `scrum-master` and `task-planner` merge into it.
- **`package-publisher` is deleted, not merged.** Its proposed target, `artifact-publisher`, is deleted too.

### Points for the owner's review

1. **The language specialists all go, including the two built this autumn:** `dotnet-expert` (#372) and `powershell-expert` (#357). They carry real knowledge the model doesn't have by default, but they write code in the caller's place, and that is not a boundary. Both are skill candidates. `dotnet-modernizer` stays, on knowledge rather than method, which makes it the weakest keeper. Its hand-off to `dotnet-expert` is removed at uplift (#376).
2. **Some keepers survive on their job, not their text.** These bodies need rewriting at uplift, not just reformatting: `code-reviewer`, `security-auditor`, `accessibility-tester`, `terraform-engineer`, `kubernetes-specialist`, `incident-responder` and `debugger`. `code-reviewer` also loses `Write` and `Edit`.
3. **`terraform-engineer` absorbs CloudFormation and Bicep.** Renaming it `iac-engineer` at uplift would describe that better. Every scoped name changes in v3 anyway (§Consequences), so a rename now costs nothing extra.
4. **No agent runs security tests.** `penetration-tester` is deleted: its body is lists of attack categories, and active testing needs rules of engagement the file never defined. `security-auditor` is read-only.
5. **Weakest keepers, for a smaller cut:** `dotnet-modernizer`, `windows-infra-admin`, `retention-policy-enforcer`, `accessibility-tester` and `snapshot-updater`.

## Consequences

- **Eleven of the 24 categories empty out:** architecture-and-design, business-and-product, language-and-framework-specialists, general-development, frontend-and-ui, developer-experience-and-tooling, data-and-database, data-science-and-ai, build-and-ci-cd, api-and-service-integration and specialized-domains. Ten of the other 13 keep one to three agents, so one plugin per v2 category no longer makes sense. **#391 is rescoped** to group the 25 survivors into a few plugins by function. The recommended starting point:
  - `review` (read-only findings): `research-analyst`, `code-reviewer`, `security-auditor`, `dependency-auditor`, `license-auditor`, `accessibility-tester`
  - `test-and-debug`: `coverage-gap-filler`, `snapshot-updater`, `debugger`, `log-analyzer`, `regression-hunter`
  - `maintenance`: `linter-fixer`, `dependency-upgrader`, `dotnet-modernizer`, `changelog-generator`, `project-manager`
  - `infrastructure` (live): `terraform-engineer`, `kubernetes-specialist`, `windows-infra-admin`, `secret-rotator`
  - `production` (live): `deployer`, `incident-responder`, `data-migrator`, `backup-restore-manager`, `retention-policy-enforcer`

  This reverses 0001's choice to keep the functional categories, which rested on low upgrade cost at 194 agents. With 169 names gone, every v2 user has to act on the upgrade anyway, and five plugins of five agents load fewer descriptions than twelve small ones. Most v2 plugin names go in `marketplace.json`'s `renames` map as `null`.
- **Uplifts:** the per-category issues #329–#351 are replaced by one issue per new plugin, filed after #391. Category issues whose agents are all gone are closed.
- **#392:** every removed name goes in the migration map, as its merge target or as `null`.
- **#390** applies unchanged, to 25 files instead of 194.
- **#313 (stack bundles)** is closed. With 25 agents, none of them language-specific, there is nothing to bundle by stack.
- **The open uplift PRs #378–#381** are closed. Their surviving agents (`research-analyst`, `changelog-generator`, `project-manager`) are redone in the new plugin uplifts.

## Triage table

One row per agent on the train at `55db4ac`. `Into` is the merge target. `Skill` marks a skill candidate.

| Agent | Category now | Verdict | Into | Skill | Reason |
| --- | --- | --- | --- | --- | --- |
| `accessibility-tester` | analysis-and-review | keep |  |  | WCAG success-criterion audit with axe/pa11y-style scans gives checkable findings; scanner output stays out of caller context. Body needs rewrite. |
| `ad-security-reviewer` | security-and-secrets | merge | `security-auditor` |  | Short read-only audit list (DCSync, Kerberoasting, delegation); belongs as an AD section in the single security auditor. |
| `adr-author` | documentation | delete |  | yes | Writing an ADR in the caller's repo needs the caller's context, not isolation; Nygard/MADR template and lifecycle make a good skill. |
| `ai-engineer` | data-science-and-ai | delete |  |  | Opus persona with keyword lists; no method; overlaps ml-engineer and llm-architect. |
| `alert-configurator` | production-ops-and-observability | delete |  | yes | Burn-rate and alert-fatigue guidance is SRE-workbook default; alert audit then promtool/amtool validation fits a skill. |
| `angular-architect` | language-and-framework-specialists | delete |  |  | Persona plus Angular keyword lists and invented targets (<3s load, >85% coverage); main session writes Angular without it. |
| `api-client-generator` | api-and-service-integration | delete |  | yes | Codegen tool list is model knowledge; validate spec, generate to temp dir, diff, type-check is a reusable procedure. |
| `api-designer` | architecture-and-design | delete |  |  | Keyword list of REST/GraphQL topics the model already knows; generic safeguards; no checkable criteria or boundary need. |
| `api-documenter` | documentation | delete |  |  | Generic API documentation checklist; writes files the main loop writes equally well. |
| `architect-reviewer` | architecture-and-design | merge | `code-reviewer` |  | Generic pattern checklist; macro-level design review is a scope of the fresh-eyes reviewer, not a separate agent. |
| `artifact-publisher` | build-and-ci-cd | delete |  | yes | Registry, signing and retention knowledge is model-default; the cosign/provenance/lifecycle-rule sequence is a reusable procedure, not an agent job. |
| `azure-infra-engineer` | infrastructure-as-code | merge | `terraform-engineer` |  | Thin body; Bicep what-if before deploy is the same plan-then-apply live job as terraform-engineer. |
| `backend-developer` | general-development | delete |  |  | Generic backend role persona; it is what the main session already does with the same tools. |
| `backup-restore-manager` | production-data-ops | keep |  |  | Distinct live DR job: verify chain, pre-restore snapshot, restore to clone first, row-count and checksum comparison. |
| `blockchain-developer` | specialized-domains | delete |  | yes | Persona lists; chain-ID check, immutability and pre-deploy Slither/proxy review are a solid skill rather than an agent. |
| `blue-green-switcher` | deployment-and-release | merge | `deployer` |  | Slot switch with drain, smoke test and instant revert is one strategy of the production deploy job. |
| `bug-fixer` | bug-fixing-and-debugging | merge | `debugger` |  | Its reproduce-first, failing-regression-test-before-fix method is the best body for the debugger keeper; same job. |
| `build-engineer` | developer-experience-and-tooling | delete |  |  | Keyword lists and invented targets (cache hit >90%); no method; overlaps build-optimizer in 17. |
| `build-optimizer` | build-and-ci-cd | delete |  | yes | Generic caching and parallelism advice; the measure-baseline-then-change-one-thing loop suits a skill, and the work needs no boundary. |
| `business-analyst` | business-and-product | delete |  |  | Generic BA checklist; requirements elicitation needs stakeholders a subagent cannot reach. |
| `canary-release-controller` | deployment-and-release | merge | `deployer` | yes | Metrics-gated canary steps (Flagger/Argo analysis) are the best deploy content; fold into deployer and keep the gate procedure. |
| `certificate-manager` | security-and-secrets | merge | `secret-rotator` |  | Certificate renewal is the same issue-deploy-verify-revoke rotation job; ACME and cert-manager specifics fold into secret-rotator. |
| `changelog-generator` | documentation | keep |  |  | Mechanical conventional-commit to Keep a Changelog mapping suits haiku and keeps git log output out of caller context. |
| `chaos-engineer` | testing-and-qa | delete |  |  | Persona plus generic checklists and invented thresholds; no experiment procedure or tooling a built-in would not already apply. |
| `cli-developer` | general-development | delete |  |  | CLI design checklist with invented startup/memory targets; no non-default method or boundary. |
| `cloud-architect` | infrastructure-as-code | delete |  |  | Persona with invented targets (99.99%, >30% savings); multi-cloud design checklists are model-default and opus is unjustified. |
| `cloudformation-builder` | infrastructure-as-code | merge | `terraform-engineer` | yes | Changeset review flagging Replacement=True on stateful resources is the strongest content; belongs in one IaC plan/apply agent. |
| `code-reviewer` | analysis-and-review | keep |  |  | Canonical fresh-eyes reviewer of a diff the caller wrote; current body generic with invented metrics, and Write/Edit must go. |
| `complexity-analyzer` | analysis-and-review | delete |  | yes | Claims to compute cyclomatic, Halstead and LCOM with only Read/Grep/Glob, so numbers would be invented; threshold table is reusable. |
| `compliance-auditor` | analysis-and-review | merge | `security-auditor` |  | Generic framework list (GDPR, SOC 2, ISO); control-mapping against code and config is one section of a security audit. |
| `content-marketer` | business-and-product | delete |  |  | Marketing persona with invented engagement targets; nothing a frontier model lacks. |
| `cors-policy-manager` | security-and-secrets | delete |  | yes | Header audit across origin, CDN and gateway with curl, CSP report-only first, is a good skill; no agent boundary needed. |
| `coverage-gap-filler` | testing-and-qa | keep |  |  | Parses lcov/cobertura reports, ranks gaps by risk, writes tests and reruns coverage; checkable delta, keeps test-run output out of caller. |
| `cpp-pro` | language-and-framework-specialists | delete |  |  | Lists of C++20 features and sanitizers a frontier model already applies; code writing in the caller's place, no boundary. |
| `customer-success-manager` | business-and-product | delete |  |  | CRM and churn persona with invented NPS targets; no repository work or boundary reason. |
| `dashboard-builder` | production-ops-and-observability | delete |  |  | Golden-signals dashboard authoring is model knowledge; no live risk or boundary worth an agent. |
| `data-analyst` | data-science-and-ai | delete |  |  | BI keyword lists; no analysis procedure or boundary. |
| `data-anonymizer` | production-data-ops | merge | `retention-policy-enforcer` |  | Destructive PII transformation with data-owner gate and clone-first is the same privacy data-ops job as retention enforcement. |
| `data-engineer` | data-and-database | delete |  |  | Technology name dump with invented SLAs; no pipeline method or boundary. |
| `data-flow-designer` | architecture-and-design | delete |  |  | Thirty-line keyword dump on pipelines and lineage; main loop with the same tools does this equally well. |
| `data-migrator` | production-data-ops | keep |  |  | Production backfills with PK-ordered batches, replica-lag throttling, checkpoints and checksum validation; long noisy live work. |
| `data-scientist` | data-science-and-ai | delete |  |  | Statistics and ML keyword lists; model defaults, no checkable method. |
| `data-validator` | data-and-database | delete |  |  | Zod/Pydantic/CHECK constraint guidance is model-default; writing validators belongs in the main loop. |
| `database-administrator` | production-ops-and-observability | delete |  |  | DBA persona with invented RTO/RPO; tuning duplicates category 14, backups duplicate backup-restore-manager. |
| `database-optimizer` | data-and-database | delete |  |  | Generic tuning keywords with invented targets and retired gate content; overlaps postgres-pro, sql-pro and database-administrator. |
| `debugger` | bug-fixing-and-debugging | keep |  |  | Repro runs, test output and instrumentation stay out of caller context; rebuild body from bug-fixer's reproduce/fail-before-pass method. |
| `dependency-auditor` | analysis-and-review | keep |  |  | Lockfile-wide CVE, deprecation and supply-chain lookups are noisy web work; severity classes are checkable; hands licence to license-auditor. |
| `dependency-manager` | dependency-and-package-management | merge | `dependency-auditor` |  | Generic audit-and-update lists; the audit half belongs to dependency-auditor, the update half to dependency-upgrader. |
| `dependency-upgrader` | dependency-and-package-management | keep |  |  | Batch-by-semver-risk upgrades with build and tests between batches across ecosystems; noisy install/test output, checkable result. |
| `deployer` | deployment-and-release | keep |  |  | Single production deploy/rollback agent: preflight, progressive rollout, health and metric verification; rollout logs stay isolated. |
| `deployment-engineer` | deployment-and-release | delete |  |  | CI/CD pipeline persona with invented DORA targets on haiku; duplicates pipeline work and deployer. |
| `devops-engineer` | infrastructure-as-code | delete |  |  | Role persona spanning IaC, CI, k8s and culture; duplicates terraform-engineer, kubernetes-specialist and pipeline work. |
| `devops-incident-responder` | production-ops-and-observability | merge | `incident-responder` |  | Same live incident job; its containment-first, least-invasive-first remediation ladder should move into incident-responder. |
| `django-developer` | language-and-framework-specialists | delete |  |  | Django feature keyword lists and generic checklist; nothing beyond model defaults and no reason to leave the main session. |
| `docker-composer` | infrastructure-as-code | delete |  |  | Dockerfile best practices and hadolint are model-default; container authoring needs no boundary. |
| `documentation-engineer` | documentation | delete |  |  | Docs-site keyword list with invented targets; no method or boundary reason. |
| `dotnet-expert` | language-and-framework-specialists | delete |  | yes | Real non-default .NET Framework knowledge (C# 7.3 limits, packages.config, binding redirects) but it is code writing with no boundary; load as a skill. |
| `dotnet-modernizer` | refactoring-and-modernization | keep |  |  | Already v3; specific current knowledge (SystemWebAdapters+YARP, CoreWCF limits, BinaryFormatter removal, ICU) and long build/test loops per project. |
| `dx-optimizer` | developer-experience-and-tooling | delete |  |  | Generic DX keyword lists with invented targets (HMR <100ms); no checkable method. |
| `e2e-test-writer` | testing-and-qa | merge | `coverage-gap-filler` |  | Same write-tests-then-run job; keep its run-three-times flakiness check and Playwright/Cypress specifics as a section of the merged test writer. |
| `effort-estimator` | planning-and-estimation | delete |  | yes | Overlaps Plan; three-point/PERT estimation and anti-pattern list are a reusable procedure, not an agent boundary. |
| `electron-pro` | general-development | delete |  |  | contextIsolation/nodeIntegration checklist is standard Electron guidance in model defaults; code writer, no boundary. |
| `elixir-expert` | language-and-framework-specialists | delete |  |  | OTP/Phoenix keyword inventory with no checkable method; writes code the main session should write. |
| `embedded-systems` | specialized-domains | delete |  | yes | Capability lists are model knowledge; verify device ID and image checksum and back up firmware before flashing is a skill. |
| `environment-configurator` | build-and-ci-cd | delete |  |  | Editing .env.example and pipeline variable references is routine file editing any general-purpose agent does unprompted. |
| `error-detective` | bug-fixing-and-debugging | merge | `log-analyzer` |  | Generic keyword lists on cross-service error correlation; log-analyzer covers the same job with a real method. |
| `feasibility-assessor` | research-and-discovery | delete |  |  | Generic go/no-go checklist with no method beyond what Plan or research-analyst already apply; nothing checkable. |
| `feature-flag-manager` | deployment-and-release | delete |  | yes | Stale-flag audit (grep keys, zero evaluations, remove code before archiving) is a reusable procedure; platform toggling needs no agent. |
| `fintech-engineer` | specialized-domains | delete |  | yes | Invented 100% accuracy targets; decimal money types, IBAN/ABA checksums and idempotency keys suit a domain skill. |
| `flutter-expert` | language-and-framework-specialists | delete |  |  | Flutter keyword lists and invented 60fps/80% targets; duplicates mobile roles and adds no boundary. |
| `framework-upgrader` | refactoring-and-modernization | merge | `dependency-upgrader` |  | Read-migration-guide-then-step upgrade is the same loop as dependency-upgrader's major-version path; no framework-specific knowledge. |
| `frontend-developer` | general-development | delete |  |  | Pure role persona with no domain method; duplicates React/Vue/Angular agents and 12-frontend-and-ui. |
| `fsharp-specialist` | language-and-framework-specialists | delete |  |  | Generic functional-programming vocabulary (DUs, railway errors) the model knows; code-writing persona with no boundary. |
| `fullstack-developer` | general-development | delete |  |  | Describes the main session's own job across layers; no method or boundary. |
| `game-developer` | general-development | delete |  |  | Broad game-dev topic list with invented metrics (crash <0.1%); no procedure or boundary. |
| `git-workflow-manager` | developer-experience-and-tooling | delete |  |  | Branching-strategy keyword lists; the model knows Git Flow and trunk-based development. |
| `golang-pro` | language-and-framework-specialists | delete |  |  | Restates Effective Go idioms and pprof/race-detector basics already in model defaults; no boundary reason. |
| `graphql-architect` | architecture-and-design | delete |  |  | Persona plus federation keywords and invented thresholds; writes code in the caller's context so gains nothing from isolation. |
| `haskell-expert` | language-and-framework-specialists | delete |  |  | Type-system and monad keyword lists with no procedure; code writing in the main session's place. |
| `helm-chart-builder` | infrastructure-as-code | merge | `kubernetes-specialist` |  | helm lint, template, diff before upgrade is cluster change discipline; fold into the single Kubernetes live-ops agent. |
| `i18n-extractor` | frontend-and-ui | delete |  | yes | Bulk string extraction with key-naming and plural rules is a solid procedure but a skill, not a separate context. |
| `iam-policy-author` | security-and-secrets | merge | `security-auditor` |  | Escalation-path detection (iam:PassRole combos) and policy simulator checks are audit method; authoring itself is IaC work. |
| `incident-responder` | production-ops-and-observability | keep |  |  | Live incident triage and containment across logs and metrics keeps noisy evidence out of caller context; turn cap is a real checkpoint. |
| `integration-test-writer` | testing-and-qa | merge | `coverage-gap-filler` |  | Generic integration test advice duplicating the test-writer keeper; testcontainers/WireMock notes fold in as one section. |
| `iot-engineer` | specialized-domains | delete |  |  | Generic IoT architecture lists with invented targets; no method or boundary. |
| `java-architect` | language-and-framework-specialists | delete |  |  | Enterprise Java/Spring buzzword list overlapping spring-boot-engineer; no method, no boundary. |
| `javascript-pro` | language-and-framework-specialists | delete |  |  | ES2023/Node feature inventory the model already knows; generic code-writer persona. |
| `kotlin-specialist` | language-and-framework-specialists | delete |  |  | Coroutines/KMP/Compose keyword lists with invented coverage targets; no boundary. |
| `kubernetes-specialist` | infrastructure-as-code | keep |  |  | The one agent for live cluster changes: context check, server dry-run, diff, rollout status; kubectl output stays out of caller context. |
| `language-modernizer` | refactoring-and-modernization | delete |  |  | Lists var-to-const, f-strings, records; idioms any frontier model applies unprompted, no boundary needed. |
| `laravel-specialist` | language-and-framework-specialists | delete |  |  | Laravel ecosystem keyword list plus retired rollback-service prose; no non-default method. |
| `legacy-modernizer` | refactoring-and-modernization | delete |  |  | Persona and keyword lists (strangler fig, facade) with invented thresholds; no checkable method. |
| `legal-advisor` | business-and-product | delete |  |  | Generic legal topics with drafting role a model should not own; code-relevant licence work lives in license-auditor. |
| `license-auditor` | analysis-and-review | keep |  |  | Obligation matrix by distribution model, scanner table and legal-review routing: specific knowledge the model does not apply unprompted. |
| `linter-fixer` | refactoring-and-modernization | keep |  |  | Mechanical run-autofix-rerun-until-zero loop with test check; lint output is noisy and the work suits a cheaper model. |
| `llm-architect` | data-science-and-ai | delete |  |  | LLM serving/RAG keyword lists with invented latency targets; no method. |
| `lockfile-resolver` | dependency-and-package-management | merge | `dependency-upgrader` |  | Regenerate-not-hand-merge and second-install idempotency check are a section of the upgrader, not a separate agent. |
| `log-analyzer` | bug-fixing-and-debugging | keep |  |  | Concrete method: find T0 earliest anomaly, count unique errors not lines, join on trace IDs, quote evidence with confidence; swallows log volume. |
| `log-pipeline-manager` | production-ops-and-observability | delete |  |  | Fluent Bit, ELK and Loki config knowledge is model-default; single-service-first rollout is generic. |
| `lua-specialist` | language-and-framework-specialists | delete |  |  | Roblox/LOVE/Defold topic lists without concrete procedure; code writing with no boundary. |
| `m365-admin` | specialized-domains | merge | `windows-infra-admin` |  | Thin M365 checklist; capture-state-then-change Graph/EXO admin is the same Microsoft live-admin job as windows-infra-admin. |
| `machine-learning-engineer` | data-science-and-ai | delete |  |  | Serving keyword lists; duplicate of ml-engineer, which is also generic. |
| `mcp-developer` | general-development | delete |  |  | Generic MCP/JSON-RPC topic list without current spec detail; main session builds MCP servers. |
| `message-queue-configurator` | api-and-service-integration | delete |  |  | Broker feature catalogue (Kafka, RabbitMQ, SQS) is generic; nothing a general-purpose agent with Bash would not already apply. |
| `microservices-architect` | architecture-and-design | delete |  |  | Generic cloud-native checklist with invented resource ranges; design work the main loop or Plan already does. |
| `migration-planner` | planning-and-estimation | delete |  |  | Phased-plan checklist is what Plan already produces; retired JSON progress output. |
| `ml-engineer` | data-science-and-ai | delete |  |  | ML lifecycle keyword lists with invented targets; no method or boundary. |
| `mlops-engineer` | data-science-and-ai | delete |  |  | Generic platform lists plus embedded code and retired emergency-stop/blast-radius content; no method. |
| `mobile-app-developer` | general-development | delete |  |  | Mobile topic list with invented targets; duplicates mobile-developer, flutter-expert and swift-expert. |
| `mobile-developer` | general-development | delete |  |  | React Native keyword list with invented battery/FPS numbers; duplicates mobile-app-developer. |
| `monorepo-manager` | dependency-and-package-management | delete |  |  | Workspace config reference (turbo/nx/pnpm) is knowledge, not method; no boundary. |
| `network-engineer` | infrastructure-as-code | delete |  |  | Generic topology and protocol lists with invented SLAs; cloud network changes belong to the IaC agent. |
| `nextjs-developer` | language-and-framework-specialists | delete |  |  | App Router keyword list and invented Web Vitals scores; main session handles Next.js work. |
| `nlp-engineer` | data-science-and-ai | delete |  |  | NLP task keyword lists with invented F1 targets; no method. |
| `ocaml-specialist` | language-and-framework-specialists | delete |  |  | OCaml/dune topic lists with duplicated sections and no checkable method; no boundary. |
| `orm-model-builder` | data-and-database | delete |  |  | ORM syntax per framework is model knowledge; no boundary needed for generating models. |
| `package-publisher` | dependency-and-package-management | delete |  |  | Its merge target artifact-publisher is deleted; publishing to a registry is a release step the caller runs with the project's own tooling. |
| `pattern-migrator` | refactoring-and-modernization | delete |  | yes | Catalogue-all-instances, order by dependency, migrate in batches is a good reusable codemod procedure, not an agent. |
| `payment-integration` | specialized-domains | delete |  |  | Duplicates fintech-engineer and third-party-integrator; test-key vs live-key check is a one-line rule. |
| `penetration-tester` | security-and-secrets | delete |  |  | Body is bullet lists of attack categories with no method; active exploitation needs rules of engagement the file never defines. |
| `performance-engineer` | analysis-and-review | delete |  |  | Generic profiling and load-test keywords with invented parameter ranges; no method a model lacks. |
| `php-pro` | language-and-framework-specialists | delete |  |  | PHP 8.3 feature list and PHPStan/PSR checklist the model applies unprompted; overlaps laravel-specialist. |
| `pipeline-builder` | build-and-ci-cd | delete |  |  | Platform syntax lists for GitHub Actions, GitLab and Jenkins restate model knowledge; writing YAML needs no context isolation or tool limit. |
| `platform-engineer` | infrastructure-as-code | delete |  |  | IDP and Backstage persona with invented adoption metrics; no checkable method, opus unjustified. |
| `postgres-pro` | data-and-database | delete |  |  | Postgres feature list with invented targets; overlaps database-administrator and sql-pro; no method. |
| `powershell-expert` | language-and-framework-specialists | delete |  | yes | Real Desktop-vs-Core edition and encoding knowledge, but it writes code in the caller's place; better loaded as a skill. |
| `powershell-security-hardening` | security-and-secrets | merge | `windows-infra-admin` |  | JEA, logging and WinRM hardening are Windows host changes with the same backup-first discipline as windows-infra-admin. |
| `product-manager` | planning-and-estimation | delete |  |  | Persona with invented satisfaction metrics; product strategy needs no tool limit or isolation. |
| `project-manager` | planning-and-estimation | keep |  |  | Owner override: reads and updates an external tracker with gh so issue bodies and board state stay out of the caller; absorbs scrum-master and task-planner. |
| `prompt-engineer` | developer-experience-and-tooling | delete |  |  | Generic prompt-pattern lists with invented accuracy targets; no evaluation procedure. |
| `python-pro` | language-and-framework-specialists | delete |  |  | Generic Python tech-stack list with invented 90% coverage target; nothing beyond defaults. |
| `qa-expert` | analysis-and-review | delete |  |  | QA strategy checklist with invented coverage targets; overlaps category 09 test agents and Plan. |
| `quant-analyst` | business-and-product | delete |  |  | Keyword list of pricing and backtesting topics the model knows; generic safeguards; no method beyond defaults. |
| `r-specialist` | language-and-framework-specialists | delete |  |  | Tidyverse/Shiny topic lists; no procedure or boundary beyond the main session. |
| `rails-expert` | language-and-framework-specialists | delete |  |  | Rails keyword list with inconsistent versions (8.1 vs 7.x) and invented 95% coverage; no boundary. |
| `react-specialist` | language-and-framework-specialists | delete |  |  | Bulleted React vocabulary with invented scores; duplicates frontend roles and 12-frontend-and-ui. |
| `readme-generator` | documentation | delete |  | yes | README section template and discovery list are a procedure, not an agent; needs no context isolation. |
| `refactoring-specialist` | refactoring-and-modernization | delete |  |  | Fowler catalogue names and generic safety advice; the model already knows them and needs no separate context. |
| `regression-hunter` | bug-fixing-and-debugging | keep |  |  | git bisect run with a predicate verified on both boundaries, then culprit diff analysis; long noisy loop with a checkable answer. |
| `release-planner` | planning-and-estimation | delete |  | yes | Plan-shaped output; staged rollout and per-stage go/no-go criteria could be a release-planning skill. |
| `replication-configurator` | production-data-ops | merge | `backup-restore-manager` |  | Replication and failover topology changes are HA/DR operations; one replica at a time with lag checks folds into the DR agent. |
| `research-analyst` | research-and-discovery | keep |  |  | Concrete search, source-triangulation, dataset-provenance and market-sizing method; keeps web search churn out of caller context. |
| `responsive-adapter` | frontend-and-ui | delete |  |  | Mobile-first, clamp(), container queries and 44px targets are model defaults; no boundary. |
| `retention-policy-enforcer` | production-data-ops | keep |  |  | Irreversible purges with legal-hold check, dry-run counts and staged deletion, plus a real data-owner/legal approval process. |
| `risk-assessor` | planning-and-estimation | delete |  |  | Likelihood/impact register duplicates feasibility work and Plan; a scoring grid the model applies unprompted. |
| `risk-manager` | business-and-product | delete |  |  | Enterprise risk framework keywords (Basel, COSO) with no procedure; no boundary reason. |
| `rollback-manager` | deployment-and-release | merge | `deployer` |  | Rollback is the inverse of deploy; layer order traffic, app, DB, config and pinning last-good belong in deployer. |
| `runbook-writer` | documentation | delete |  | yes | Runbook structure (diagnose before remediate, expected output, escalation) is a reusable template best as a skill. |
| `rust-engineer` | language-and-framework-specialists | delete |  |  | Ownership/clippy/Miri checklist already default for a frontier model; code-writing persona. |
| `sales-engineer` | business-and-product | delete |  |  | Pre-sales persona with invented conversion rates; nothing tied to a codebase. |
| `scaling-manager` | production-ops-and-observability | delete |  |  | HPA/ASG/VMSS settings are model knowledge with invented limits; capacity work needs no dedicated agent. |
| `schema-designer` | architecture-and-design | delete |  |  | Normalisation and indexing keywords any model knows; overlaps data-layer agents; no boundary reason. |
| `schema-migrator` | data-and-database | delete |  | yes | Migration safety review (CONCURRENTLY, NOT VALID then VALIDATE, expand/contract, lock duration) is a strong skill; authoring needs no isolation. |
| `scrum-master` | planning-and-estimation | merge | `project-manager` |  | Ceremony facilitation persona; nothing it can do from a repository with these tools. |
| `sdk-wrapper-builder` | api-and-service-integration | delete |  | yes | Adapter-plus-in-memory-double pattern is textbook; interface-first wrapper procedure fits a skill, no agent boundary needed. |
| `secret-rotator` | security-and-secrets | keep |  |  | Distinct live job with a real procedure: dual-active window, verify every consumer, revoke old only after confirmation. |
| `security-auditor` | analysis-and-review | keep |  |  | Read-only, opus security review of code and config is a costly judgement worth isolating; body generic and needs a real threat method. |
| `security-engineer` | security-and-secrets | delete |  |  | DevSecOps persona with invented targets; duplicates security-auditor and secret-rotator; opus unjustified for generic content. |
| `seed-data-generator` | data-and-database | delete |  | yes | Topological FK insert order, idempotent upsert and production guard make a good skill; merge with test-fixture-generator content. |
| `seo-specialist` | business-and-product | delete |  |  | Generic SEO audit list; technical checks overlap accessibility/frontend work and need no agent boundary. |
| `sla-monitor` | production-ops-and-observability | delete |  | yes | Overlaps alert-configurator; error-budget and multi-window burn-rate calculation with report template suits a skill. |
| `slack-expert` | developer-experience-and-tooling | delete |  |  | Slack API knowledge the model has; best practices fit a skill or docs lookup; overlaps third-party-integrator. |
| `snapshot-updater` | testing-and-qa | keep |  |  | Narrow checkable procedure: diff each failing snapshot, flag unintended changes, update only expected ones; swallows large snapshot diffs. |
| `solution-architect` | architecture-and-design | delete |  |  | Single-paragraph architecture keyword list; duplicates Plan for end-to-end design. |
| `spring-boot-engineer` | language-and-framework-specialists | delete |  |  | Spring Boot keyword list duplicating java-architect; no method or boundary. |
| `sql-pro` | language-and-framework-specialists | delete |  |  | Generic SQL tuning topics with invented limits; overlaps 14 database-optimizer and postgres-pro. |
| `sre-engineer` | production-ops-and-observability | delete |  |  | SRE persona restating SLO, incident and chaos content held elsewhere; mostly embedded gate and audit code. |
| `stack-trace-interpreter` | bug-fixing-and-debugging | merge | `debugger` |  | Reading a trace and mapping frames to source is step one of debugging; the model does it unprompted. |
| `style-refactorer` | frontend-and-ui | delete |  |  | CSS methodology summaries and dead-CSS advice; generic and needs no isolation. |
| `swift-expert` | language-and-framework-specialists | delete |  |  | Swift/SwiftUI feature inventory; duplicates mobile roles, no boundary. |
| `system-modeler` | architecture-and-design | delete |  |  | Diagram types listed (C4, sequence, state) that the model produces unprompted in Mermaid; no boundary need. |
| `task-planner` | planning-and-estimation | merge | `project-manager` |  | Epic decomposition with dependency ordering is exactly the built-in Plan agent's job. |
| `tech-debt-reducer` | refactoring-and-modernization | delete |  |  | Grep for TODO/FIXME and fix in batches; generic, no domain method or boundary. |
| `technical-writer` | documentation | delete |  |  | Generic writing checklist with invented readability score; duplicates documentation-engineer and the main loop. |
| `technology-researcher` | research-and-discovery | merge | `research-analyst` | yes | Technology comparison is a research question; its ecosystem-health and maturity indicators fold into research-analyst as one section. |
| `terraform-engineer` | infrastructure-as-code | keep |  |  | The IaC plan/apply agent: state backup, saved plan, destroy-count review; plan output is noisy and apply is live. Absorb CFN and Bicep. |
| `test-automator` | testing-and-qa | delete |  |  | Generic framework-building checklist with invented targets (coverage >80%, flaky <1%); overlaps qa-expert and the test-writer keeper. |
| `test-fixture-generator` | testing-and-qa | delete |  | yes | Factory/fixture generation needs no agent boundary; FK-ordered, deterministic, PII-free generation is a reusable skill (pair with seed-data-generator). |
| `theme-generator` | frontend-and-ui | delete |  | yes | Token generation with computed WCAG contrast per pair is a reusable procedure; no agent boundary. |
| `third-party-integrator` | api-and-service-integration | delete |  |  | Sandbox-first, env-var credentials and retries are defaults; overlaps sdk-wrapper-builder and webhook-configurator. |
| `tooling-engineer` | developer-experience-and-tooling | delete |  |  | Generic CLI/tooling persona; duplicates cli-developer and has no method. |
| `typescript-pro` | language-and-framework-specialists | delete |  |  | Advanced-type keyword list the model knows; code writing in the main session's place. |
| `ui-component-builder` | frontend-and-ui | delete |  | yes | APG pattern, keyboard and axe checklist is useful as a skill; component building belongs in the main loop; review side covered by accessibility-tester. |
| `ui-designer` | general-development | delete |  |  | Design-process bullet lists with no checkable output; overlaps 12-frontend-and-ui agents. |
| `unit-test-writer` | testing-and-qa | merge | `coverage-gap-filler` |  | Writing unit tests is what the coverage keeper does; mocking and edge-case lists are model defaults. |
| `ux-researcher` | business-and-product | delete |  |  | User research needs participants a subagent cannot reach; checklist is model default knowledge. |
| `vault-configurator` | security-and-secrets | merge | `secret-rotator` |  | Secrets-manager engine and policy setup overlaps secret-rotator; scoped test token validation is the useful part. |
| `vue-expert` | language-and-framework-specialists | delete |  |  | Vue 3/Nuxt keyword list with invented targets; no method beyond defaults. |
| `vulnerability-patcher` | dependency-and-package-management | merge | `dependency-upgrader` |  | Minimum-fixed-version CVE patching with audit rescan is a mode of the upgrader; keep its transitive-override ladder. |
| `webhook-configurator` | api-and-service-integration | delete |  | yes | Raw-body HMAC, constant-time compare and delivery-ID dedupe are a concrete checklist better shipped as a skill than an agent. |
| `websocket-engineer` | general-development | delete |  |  | Thin WebSocket topic list with no method; main session handles it. |
| `windows-infra-admin` | infrastructure-as-code | keep |  |  | Only live AD/DNS/GPO change agent: -WhatIf, pre-change Export-Clixml, batch with replication convergence, one DC at a time. |
| `wordpress-master` | language-and-framework-specialists | delete |  |  | WordPress topic list with invented targets (99.99% uptime); nonce and prepare rules are model defaults. |
| `workflow-author` | build-and-ci-cd | delete |  | yes | Reusable workflow authoring is ordinary editing; SHA pinning, least-privilege permissions and actionlint checks make a good skill checklist. |
