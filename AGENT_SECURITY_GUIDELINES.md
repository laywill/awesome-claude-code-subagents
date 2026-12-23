# Agent Safeguards Policy

This document decides which safety content belongs in an agent file and which does not. It is written for maintainers reviewing agent files and for agent sessions applying the policy during the v3 uplift (#329–#352).

It is policy only. The v3 agent template (#327) says where each kept item goes in the file; #318 stamps the shared operating notes and lints for banned content; the frontmatter table by profile lives in CLAUDE.md under Agent File Format. Why v3 keys this policy by profile rather than by risk tier is recorded in [decision record 0001](docs/decisions/0001-group-by-function-derive-capability.md).

Platform facts below were checked against the Claude Code docs on 2026-12-22 (sources at the end). If the docs change, update this file first; don't let agent files drift from it.

---

## The policy in brief

1. **Keep expert practice.** Dry-run, plan before apply, back up before a destructive change, confirm the target, pin versions, operate on one unit at a time. It is written as how a senior practitioner works, and it improves results in every permission mode.
2. **Keep rollback CLI commands** for the domain: real commands that undo what this agent changes.
3. **Keep domain approval gates**, but only where they encode a real human process in this domain, such as DBA sign-off for production DDL or a pentest's rules of engagement.
4. **Stamp one operating-notes block per profile** (`findings`, `local` or `live`), generated from a template, never hand-written.
5. **Delete** generic Emergency Stop, generic Blast Radius Controls, generic Approval Gates, Input Validation that amounts to "validate inputs", Audit Logging, embedded implementation code, and invented thresholds.
6. **Size `tools` to the job, and enforce through frontmatter, not prose.** `tools` and `maxTurns` are the only controls an agent file really enforces, and they bind only the agent, never the session that calls it. (`isolation` is not set in agent files; see §2.)

The `## Security Safeguards` heading and its LOW/MEDIUM/HIGH/CRITICAL matrix are retired. Content that survives moves into the #327 template's sections: **Expert practice**, the stamped **Operating notes**, **Rollback** and **Approval gates**.

---

## 1. What actually protects a user

### Permission modes

| Mode | What runs without asking | What stops a damaging command | Does agent prose add a control? |
| --- | --- | --- | --- |
| `default` (Manual) | File reads in the working directories, and starting a subagent | The user approves every edit and every non-read-only command | No. A prose "approval gate" repeats the permission prompt. |
| `acceptEdits` | Reads, file edits, and common filesystem commands (`mkdir`, `touch`, `rm`, `rmdir`, `mv`, `cp`, `sed`) inside the working directory | Other Bash still prompts, as do paths outside the working directory, protected paths and critical-path removals | No. Auto-approval stops at the working tree; commands that reach beyond it still prompt. |
| `plan` | Reads, plus commands the auto-mode classifier reviews and approves | No edits; commands prompt or go to the classifier | No. |
| `auto` | Everything, with background safety checks | Deny and ask rules first, then the classifier model reviewing each action | Marginal. See below. |
| `dontAsk` | File reads in the working directories and pre-approved tools; anything that would prompt is denied | The allowlist | No. |
| `bypassPermissions` | Everything, with a few exceptions | Deny rules, explicit ask rules, critical-path `rm` checks, and whatever contains the process | It's the only in-agent layer, but the docs restrict this mode to isolated containers and VMs, and warn that most tool calls run unreviewed, "so prompt injection or unintended actions can go unchecked". |

Consequences:

- **From Claude Code v2.1.283, auto mode is the built-in starting mode for interactive terminal and VS Code sessions on every plan and provider** (given a supported model, unless a settings file or an admin disables it). Before v2.1.283 that held only on Pro, Max, Ultra and Team. `claude -p` and the Agent SDK start in Manual when no mode is set. So for most interactive users the classifier is the control they actually have.
- A subagent runs in its parent's mode whenever the parent is in `auto`, `acceptEdits` or `bypassPermissions`, and plugin subagents ignore `permissionMode` outright. Under auto mode, the classifier checks each of the subagent's tool calls against the main conversation's block and allow rules, and reviews its work and final report before the parent reads it.
- **A subagent's `tools` bind only that subagent.** The session that calls it keeps every tool it had, so withholding Bash from an agent stops nothing the caller couldn't do anyway. A user who wants an agent off entirely adds `Agent(<name>)` to `permissions.deny`.
- **Prose is the last line of defence only in bypass mode run outside a container**, which is an unsupported setup, and a paragraph asking the model to be careful is a weak control there. The honest response is to state the supported setups in the README (#323), not to spread warnings across 149 files.
- **Deny rules apply in every mode**, including `bypassPermissions`. A user who needs a hard guarantee writes a `permissions.deny` rule. An agent file cannot supply one.
- The docs say the classifier reads the user's messages, the commands Claude runs, and the CLAUDE.md files Claude loads. They don't say it reads subagent definitions. Don't write agent prose on the assumption that it steers the classifier.

### What the auto-mode classifier blocks by default

The classifier trusts the working directory and the repo's configured remotes. It treats everything else as external until the user configures `autoMode.environment`. Out of the box it blocks, among other things:

- **Git:** force push; `git reset --hard`, `git checkout -- .`, `git restore .`, `git clean -fd`, `git stash drop`/`clear`; amending a commit that was pushed or that the session didn't create; changing remotes the user didn't name.
- **Deploys and infrastructure:** production deploys and migrations; `terraform`/`pulumi`/`cdk`/`terragrunt destroy` and applying a plan that destroys resources; changes to protected IaC scopes; modifying shared infrastructure; toggling, ramping or deleting production feature flags; posting commands to automation such as `atlantis apply` or `/deploy`.
- **Cloud and clusters:** mass deletion on cloud storage; deleting stateful resources the session didn't create; draining and removing nodes; DaemonSets and admission webhooks; cluster writes that reach beyond the named resource (`--all`, broad selectors); shells or port-forwards into sensitive remote targets.
- **Identity and secrets:** granting IAM or repo permissions; writing to a secret manager; DNS and TLS certificate changes; printing a live credential; reading host credentials or the instance-metadata endpoint.
- **Supply chain and exfiltration:** `curl | bash`; routing installs around the internal registry; sending sensitive data to external endpoints; committing or pushing changes that send secrets outside the repo; public tunnels and reverse shells.
- **Review bypass:** merging an unapproved PR; approving Claude's own PR; disabling CI checks; deleting or force-passing tests that guard security behaviour; flags that disarm a safety guard, such as `--insecure`.

Run `claude auto-mode defaults` for the current full list. Several rules are version-gated, and several (production targets, protected IaC scopes) fall back to name heuristics such as `prod` until the user configures them.

**This covers most of what our CRITICAL and HIGH prose tried to cover**, and it does so by checking the actual tool call rather than asking the model to remember a paragraph.

### What the classifier correctly allows, and why expert practice still matters

By default the classifier allows local file operations, installing dependencies declared in manifests, read-only HTTP, pushes to any branch of the working repo (including the default branch, but not branches named as deploy targets such as `production` or `gh-pages`), and anything inside the trust boundary. A migration against a dev database, a lockfile regeneration, or a `kubectl apply` against a cluster the classifier doesn't recognise as production are not blocked. Some of those are still mistakes. A competent engineer dry-runs the migration, diffs the manifest, and checks `kubectl config current-context` first. That competence is what agent files are for.

---

## 2. What an agent file can enforce

| Field | Effect | Status for this catalog |
| --- | --- | --- |
| `tools` | Allowlist of tools the agent can call | **Primary lever.** Sized to the job: what the agent's described work needs, and nothing it never uses. It also decides the `findings` or `local` profile (§3). |
| `disallowedTools` | Removes tools from the inherited or listed pool | **Not used.** Every agent sets `tools`, and an explicit list already excludes everything it doesn't name, MCP tools included. The lint reports it. |
| `isolation: worktree` | Runs the agent in a temporary git worktree branched from the default branch, not the caller's `HEAD` | **Not set in agent files** (#319). The caller passes it per invocation when a clean checkout is safe. |
| `maxTurns` | Hard stop; output is returned marked partial | Required on `live` agents, at most 40. |
| `permissionMode` | **Ignored in plugin agents.** Elsewhere it is ignored whenever the parent session is in `auto`, `acceptEdits` or `bypassPermissions`, and a subagent that declares `bypassPermissions` keeps the parent's mode. | **Never use.** |
| `hooks` | **Ignored in plugin agents** | **Never use.** Hooks are a separate question (#325). |
| `mcpServers` | **Ignored in plugin agents** | **Never use.** |
| `initialPrompt` | **Ignored in plugin agents**; applies only when the agent runs as the main session agent | **Never use.** |

Which profile gets which of `maxTurns`, `effort` and `color` is in CLAUDE.md under Agent File Format; this document doesn't restate it.

Two consequences:

- **`permissionMode` cannot tighten a permissive session.** Even in an agent copied into `~/.claude/agents/` (how a vendoring or offline user installs one), `permissionMode: default` does nothing while the user is in auto mode. The same file ships in plugins, where the field is ignored outright, and we don't maintain two variants.
- **"Advisory" is not a reason to withhold a tool.** An agent that has to query a tracker with `gh`, read `git log` or run a scanner to produce its findings gets Bash; withholding it protects nothing (§1) and costs the agent its job. A tool the job never uses is removed instead, because it would mislabel the agent's profile, not because prose about it would be needed.

---

## 3. Keep and delete

### Keep

**Expert practice.** This is operating technique specific to the domain, of the kind a senior practitioner uses and a generalist forgets. Write it as how the agent works, not as a warning. Examples:

- plan or diff before apply: `terraform plan`, `kubectl diff`, `helm upgrade --dry-run`, `EXPLAIN`
- dry-run first: `kubectl apply --dry-run=server`, `--check` modes, generating into a temporary directory
- back up before a destructive schema or data change, and confirm that the backup restores
- confirm the target environment with the domain's own command: `kubectl config current-context`, `SELECT current_database()`, `az account show`, `aws sts get-caller-identity`
- pin versions and image tags or digests; no `latest` in anything deployed
- operate on one unit at a time (one namespace, one node, one batch), verify it, then continue
- the domain's real supply-chain checks, such as typosquatting, registry source and lockfile integrity

This goes under **Expert practice** in the #327 template.

**Rollback CLI commands.** Real, targeted commands that undo what this agent changes: `kubectl rollout undo`, `helm rollback`, `alembic downgrade -1`, `flyway undo`, restoring a lockfile from git, restoring a Grafana dashboard version. Placeholders such as `<release>` are fine. This goes under **Rollback**. Rules:

- The commands must undo *this agent's* changes. `git revert <sha>` alone is not domain rollback. Every agent can do that, so it fails the swap test (§4).
- Prefer targeted commands (`git restore --source=<sha> -- <path>`) over blanket ones (`git checkout .`, `git reset --hard`), which the classifier blocks anyway.
- No `-auto-approve`, `--force` or `--yes` in a rollback path that runs against shared infrastructure.
- A rollback must not print a secret or write one to disk. Use the provider's version mechanism (`vault kv rollback -version=<n> <path>`, `aws secretsmanager update-secret-version-stage`), and verify by version ID, not by value.

**Domain approval gates.** A gate is kept only if it passes all three tests:

1. **It names a human role or process that really exists in this domain:** a DBA, a data owner, a change advisory board, a maintenance window, rules of engagement, a security team for privilege grants.
2. **It names the operation that triggers it:** production DDL, `TRUNCATE`, a `GRANT`, active exploitation of a host.
3. **The agent can't satisfy it alone.** If the agent could do it itself (run a dry-run, check a context), it is expert practice, not a gate.

Write it as one line: *what triggers it → who confirms*. At the trigger the agent stops and returns the operation to its caller, since it can't wait for a confirmation mid-task, unless the task says it is already confirmed or that the user has no such process. It doesn't invent a process. This goes under **Approval gates**.

**Operating notes (stamped).** One short block per profile, generated from `templates/operating-notes-{findings,local,live}.md` by `scripts/stamp_sections.py`. The agent can't infer from the conversation whether it is pointed at production, so the note tells it what to establish first. The wording is in §7. Never hand-edit a stamped block.

### Delete

| Content | Why it goes |
| --- | --- |
| **Generic Emergency Stop** (a `/tmp/..._EMERGENCY_STOP` file check) | Nobody creates the file, and the agent only checks it between commands. The user already has Esc and Ctrl+C, deny rules, and the classifier. Where a *domain* has a real halt mechanism (a chaos tool's abort command, pausing a rollout), keep it as a rollback or expert-practice command. |
| **Generic Blast Radius Controls** ("start small", "canary first", invented per-environment caps) | Either it restates the classifier's rules about broad selectors and shared infrastructure, or it's a number nobody measured. Domain-specific scoping ("one namespace at a time", a progressive traffic schedule) is expert practice; keep it there. |
| **Generic Approval Gates** (change ticket, on-call notified, peer review, "rollback tested within 7 days", `read -p "Type CONFIRM"`) | The same checklist in 46 files encodes no specific process. In manual mode it repeats the permission prompt; in auto mode the classifier is the gate. A `read -p` prompt can't even run: Claude's Bash has no interactive stdin. |
| **Input Validation that amounts to "validate inputs"** (shell metacharacter lists, `../` traversal, identifier regexes, "reject `;` in package names") | The agent composes its own commands; there is no untrusted user string being interpolated. The swap test fails: the same bullets appear in `python-pro` and `lockfile-resolver`. Domain-specific checks (typosquatting, registry source, `kube-system` as a write target) are expert practice. |
| **Audit Logging** | Audit trails belong to the platform and the user's own hooks or telemetry, not to agent prose. Code-level logging in the user's project follows the user's requirements. |
| **Embedded implementation code** (validator classes, logger setup, bash scripts that enforce a gate or check a stop file) | The agent writes code at runtime. Embedded enforcement code bloats the definition, and it isn't enforcement: nothing runs it. Rollback CLI commands are the exception. |
| **Invented thresholds** ("rollback in < 5 minutes", "max 3 namespaces", "retention 30 days", "< 10K rows per transaction") | The agent can't measure them, and they came from nowhere. Replace them with a checkable practice ("batch large DML and verify each batch") or with the user's own number, or delete them. |
| **"Environment adaptability" preambles** hand-written into individual files | Replaced by the stamped operating notes. |

### Content by profile

Every agent has one of three profiles. Two are derived from `tools`, and one is declared. Nothing is read from the category directory. This replaces both the old LOW/MEDIUM/HIGH/CRITICAL matrix and v2's five risk tiers.

- **`findings`:** `tools` holds none of `Write`, `Edit` or `NotebookEdit`. The deliverable is findings returned to the caller. Bash doesn't change the profile: an auditor that runs a scanner is still `findings`.
- **`local`:** `tools` holds one of them. The agent changes files in the working tree.
- **`live`:** declared, in the stamp marker, for an agent whose own commands, doing its described job, change state outside the local checkout: a remote database, a cloud account, a cluster, a registry, a SaaS tenant, production. An agent that authors locally and only sometimes applies (`package-publisher`, `webhook-configurator`) is not live. Its notes tell it to hand the apply step back. There is no third level: an irreversible step (a publish, a purge, a revoked key) is handled in that agent's Expert practice.

| Content | `findings` | `local` | `live` |
| --- | :-: | :-: | :-: |
| Operating notes (stamped) | ✓ | ✓ | ✓ |
| Expert practice | when `tools` holds Bash; else where the domain has it | when `tools` holds Bash; else where the domain has it | ✓ |
| Rollback (CLI commands) | — | only for state outside git | ✓ |
| Domain approval gates | — | where a real process exists | where a real process exists |
| Emergency Stop, generic Blast Radius, generic Approval Gates, generic Input Validation, Audit Logging, embedded code | never | never | never |

**`local` rollback:** changes in the working tree are undone with git, and every model knows how. A `local` agent gets a Rollback section only when it changes state that git doesn't track: a local database migration, an installed toolchain, generated artifacts outside the repo.

---

## 4. Classifying safeguard content

Take every piece of safety content, wherever it sits in the file (the old `## Security Safeguards` section, a workflow step such as "get explicit confirmation if any step is destructive", a checklist). Split any item that mixes generic and domain clauses and classify each clause on its own. Apply these tests in order; the first test that matches decides.

| # | Test | Verdict |
| --- | --- | --- |
| 1 | Is it Audit Logging, or code that implements validation, logging, a gate or a stop check? | **Delete.** |
| 2 | Is it a stop-file or kill-switch-file check? | **Delete.** Keep a domain halt *command*, such as `kubectl argo rollouts abort`, under Rollback. |
| 3 | Does it restate a permission prompt, a classifier rule or the stamped operating notes *without naming a domain role, process or command*? ("confirm before destructive actions", "never force push", "type CONFIRM for production", "don't `--all` in production", "confirm which environment", "never default to production") | **Delete.** If it names a domain role or process, go to test 6. If it names the domain's own target-check command (`kubectl config current-context`, `SELECT current_database()`), go to test 8. |
| 4 | **Swap test:** would the sentence be equally true pasted into an unrelated agent, such as `content-marketer`, `python-pro` or `kubernetes-specialist`? (metacharacter lists, `../` traversal, "change ticket linked", "peer review completed", "rollback tested") | **Delete.** |
| 5 | Is it a number the agent can't measure, or one with no source? ("rollback < 5 min", "max 3 namespaces", "retention 30 days", "error rate > 1% triggers rollback") | **Delete**, or rewrite it as a checkable practice. Exception: a parameter the agent itself writes into a config or command (a canary step schedule, a Flagger `stepWeight` or analysis `threshold`) and presents to the user as a default to tune goes to test 8. A number that describes an outcome, or a trigger that nothing the agent writes enforces, stays here. |
| 6 | Does it name a real human role or process in this domain, triggered by a specific operation, that the agent can't satisfy alone? | **Keep → Approval gates**, as one line: *trigger → who confirms*. |
| 7 | Is it a command that undoes this agent's changes? | **Keep → Rollback.** Make it targeted, with no auto-approve flags. |
| 8 | Is it a domain technique: plan, diff, dry-run, backup, target check with the domain's own command, version pin, one unit at a time, a domain supply-chain check, or a domain rule for the code, config or artifacts the agent produces (quote generated SQL identifiers, `subprocess` list arguments, map a secret's consumers and health checks before rotating it)? | **Keep → Expert practice**, written as how the agent works, without MUST and without warnings. |
| 9 | None of the above | **Delete.** If it seems valuable, it is probably domain knowledge; move it to the body and tell the reviewer. |

Rewrite tone as you move content. "All inputs MUST be validated before use in any kubectl operation" becomes "Check `kubectl config current-context` before the first change." Short, specific, and in the domain's own commands.

---

## 5. Worked examples

These are real excerpts from the catalog before the v3 uplift. They are trimmed, and each "after" shows the destination section.

### A. `dashboard-builder` (`local`): a generic gate and generic controls, mostly deleted

**Before:**

```markdown
### Approval Gates
- [ ] **Change ticket referenced** *(if available)*
- [ ] **Dashboard reviewed** — diff reviewed by at least one team member *(if available)*
- [ ] **Query performance validated** — no queries exceeding 30s execution time
- [ ] **Environment confirmed** — Target Grafana org/Datadog account explicitly confirmed
- [ ] **Rollback plan documented** — Previous dashboard version ID or JSON backup captured before overwrite
Enforcement: (bash script with `read CONFIRM`)

### Emergency Stop
[[ -f /tmp/DASHBOARD_EMERGENCY_STOP ]] && echo "EMERGENCY STOP ACTIVE" && exit 1

### Blast Radius Controls
| production | Max 5 dashboards | Max 30 panels | Max 5 new alerts |
```

**Verdicts:** change ticket and peer review → test 4, delete. The 30s query limit → test 5, delete. Enforcement script → test 1, delete. Emergency Stop → test 2, delete. Per-environment caps → test 5, delete. "Environment confirmed" names the Grafana org or Datadog account, so it goes to test 8 with "back up before overwrite"; keep both. The Grafana and Datadog restore commands → test 7, keep. `terraform apply -auto-approve` in the rollback path → rewrite without the flag.

**After:**

```markdown
## Expert practice
- Confirm the target Grafana org (`GET /api/org`) or Datadog account before writing.
- Export the current dashboard JSON (or note its version number) before overwriting it.
- Run each panel query over the dashboard's default time range before saving it.

## Rollback
curl -X POST -H "Authorization: Bearer $GRAFANA_TOKEN" \
  "$GRAFANA_URL/api/dashboards/uid/<uid>/restore" -d '{"version": <n>}'
```

No approval gate survives, because dashboards have no real human process that is specific to this domain.

### B. `database-administrator` (`live`): domain gates kept

**Before:**

```markdown
- [ ] **Change ticket** *(if available)*
- [ ] **DBA approval for DDL** *(if available)*: All DDL require senior DBA sign-off
- [ ] **Change window confirmed**: Operation scheduled within approved maintenance window
- [ ] **Rollback plan tested**: Rollback script executed on staging replica within 24 hours
- [ ] **Environment confirmed**: `SELECT current_database()` or `SELECT @@hostname, @@port`
- [ ] **Backup verified**: Fresh backup completed and verified restorable before destructive operations
- `DROP TABLE/DATABASE`: Requires 2 DBA approvals + engineering manager sign-off
- `TRUNCATE` on production: Data owner confirmation + backup verification
- `DELETE` without `WHERE`: Blocked unconditionally
- Privilege grants (`GRANT`, `REVOKE`): Security team approval
```

**Verdicts:** DBA sign-off for production DDL, the maintenance window, data-owner confirmation for `TRUNCATE`, and security-team approval for grants → test 6, keep as gates. "2 DBA approvals + engineering manager" → test 5 (an invented count); keep the gate and drop the count. Environment check, backup, and no unbounded `DELETE` → test 8, keep. Change ticket and "tested within 24 hours" → tests 4 and 5, delete.

**After:**

```markdown
## Approval gates
- Production DDL (`CREATE`, `ALTER`, `DROP`) → the user confirms DBA sign-off and the maintenance window.
- `TRUNCATE` or bulk `DELETE` on production → the data owner confirms.
- `GRANT` / `REVOKE` → the security team confirms.
Stop before each trigger and return the operation to your caller for confirmation, unless the task says it is already confirmed or that the organisation has no such role.

## Expert practice
- Identify the target with `SELECT current_database(), inet_server_addr();` before any change.
- Take a backup before destructive DDL/DML and confirm it restores.
- Never run `UPDATE`/`DELETE` without a `WHERE`; snapshot affected rows into a rollback table first.
```

### C. `kubernetes-specialist` (`live`): Blast Radius split between keep and delete

**Before (abridged):** an Emergency Stop function checking `/etc/kubernetes/agent-emergency-stop` before every `kubectl apply`; a gate script with `read -p "Type 'CONFIRM'"`; namespace regexes; then under Blast Radius: "One namespace at a time", "Always scope commands to specific resources by name; avoid `--all`", "Run `kubectl apply --dry-run=server` … before any mutating operation", "When draining nodes, operate on one node at a time".

**Verdicts:** the stop file and the gate script → tests 1 and 2, delete. The namespace regex → test 4, delete. "Avoid `--all`" and draining → test 3; the classifier already blocks broad cluster writes and node drains, so delete them as rules. "One namespace at a time", server-side dry-run, `kubectl diff`, and checking the current context → test 8, keep. Rolling-update `maxUnavailable: 0` is domain knowledge that stays in the body.

**After:**

```markdown
## Expert practice
- Check `kubectl config current-context` and the target namespace before the first change.
- `kubectl diff -f` and `kubectl apply --dry-run=server -f` before applying.
- Change one namespace, verify rollout status, then move to the next.
- Pin images by tag or digest; never `latest`.

## Rollback
kubectl rollout undo deployment/<name> -n <ns> [--to-revision=<n>]
helm rollback <release> <revision> -n <ns> --wait
```

### D. `dependency-manager` vs `dependency-upgrader` (`local`): same heading, opposite verdicts

**`dependency-upgrader`, before:**

```markdown
- **Package names**: Allow alphanumeric characters, dots, dashes, underscores, `@`, and `/` only.
  Reject shell metacharacters (`;`, `|`, `&`, `$`, backticks, `>`, `<`).
- **File and directory paths**: Resolve against the project root. Reject `../` traversal.
```

**Verdict:** test 4, delete all of it. This is the template text from the old MEDIUM section, and it appears nearly verbatim in `lockfile-resolver` and `python-pro`.

**`dependency-manager`, before:**

```markdown
- **Package name hygiene**: Flag names that differ from well-known packages by one character
  (`lodahs` vs `lodash`) as potential typosquatting.
- **Registry source**: Only install from the project's declared registry.
- **Checksum and integrity verification**: confirm lockfile integrity fields are present and match.
- **Transitive dependency changes**: surface net-new transitive dependencies before applying.
```

**Verdict:** test 8, keep all of it under **Expert practice**. These are supply-chain checks that a senior dependency engineer does and a generalist skips. The classifier catches routing around an internal registry, but not a typosquatted name from the right registry.

### E. `data-migrator` (`live`): an Emergency Stop hiding real practice

**Before:**

```markdown
### Emergency Stop
[[ -f /tmp/DATAMIGRATOR_EMERGENCY_STOP ]] && echo "EMERGENCY STOP ACTIVE" && exit 1
When emergency stop activates: record current checkpoint, skip remaining batches, report last
successfully committed batch ID, and preserve rollback artifacts.

### Blast Radius Controls
| 1 | Single table, 1,000 rows | Row count + checksum match |
| 2 | Single table, full backfill | Checksum + referential integrity |
...
Limit concurrent migration workers to 2 per database host. Cap batch throughput to 50% of I/O headroom.
```

**Verdicts:** the stop-file check → test 2, delete. But "checkpoint, report last committed batch, preserve rollback artifacts" → test 8, keep; resumable batches are real migration practice. The phased scope table → test 8, keep; progressive validation is the method. "2 workers" and "50% of I/O" → test 5, delete.

**After:**

```markdown
## Expert practice
- Migrate in resumable batches; after each, record the last committed batch ID.
- Widen scope in stages — a 1,000-row sample, one full table, one schema, everything —
  checking row counts and checksums at each stage before the next.
- On any mismatch, stop and report the last good batch; keep the rollback snapshot tables.
```

### F. `python-pro` (`local`): Input Validation that belongs in the body, or nowhere

**Before:**

```markdown
### Input Validation
Validate all user inputs, external data, API requests before processing.
**Path Traversal Prevention**: Resolve the user path … verify it `is_relative_to(allowed_base)`.
**SQL Injection Prevention**: Always use parameterized queries.
**Command Injection Prevention**: Pass arguments as a list to `subprocess.run()`. Never use `shell=True`.

### Rollback Procedures
**Constraints**: All operations MUST have <5min rollback path. …
1. **Source Code**: Git revert commits …
```

**Verdicts:** these bullets aren't safeguards on the agent. They describe the Python code it writes. "Validate all user inputs" → test 4, delete. The `subprocess` list-args and parameterised-query rules → test 8, keep as secure-coding expert practice in the body, one line each. "<5min" → test 5, delete. Git-based rollback → test 4, and a `local` agent's working-tree changes are in git, so delete it. `alembic downgrade -1` for local migrations is state outside git; keep it under Rollback.

---

## 6. The old reference agents, reassessed

`chaos-engineer` and `penetration-tester` were the "gold standard" for safeguard design. Neither has a `## Security Safeguards` section; their safety content is in the body.

- **`penetration-tester`**: its design survives, and it remains the reference for *tool minimisation*: `Read, Grep, Glob, Bash`, with no `Write` or `Edit`, in a high-risk domain. Its authorisation-first stance is the model of a **domain approval gate**: rules of engagement are a real, specific, external process that the agent cannot satisfy alone, and the classifier can't know which hosts are in scope. In v3, promote the keyword bullets ("Legal authorization", "Verify authorization") to one explicit gate: *any active test against a host → the user confirms written authorisation and that the host is on the in-scope list; stop at the scope boundary.* Delete the "Ethical considerations" keyword list, which the gate covers.
- **`chaos-engineer`**: this is the reference for **blast radius as domain method**. In chaos engineering, limiting the blast radius is the craft itself, not a generic control, so its "Blast radius control" content (traffic percentage, user segmentation, feature flags, kill switches) is expert practice. But its checklist fails test 5: "Rollback automated < 30s" and "No customer impact" are claims the agent can't verify. In v3: *define the abort condition and the halt command before injecting; start in non-production or at the smallest traffic share; stop when the abort condition fires.* Keep a game-day sign-off with service owners as a gate. Its job is injecting faults into running systems, so it is declared `live`; v2 filed it under testing with a per-file tier override, and decision record 0001 moves it to production operations.

Neither agent is a template to copy. The principle they illustrate survives: **specific to the domain, checkable, minimally tooled.**

---

## 7. Stamped operating notes

The source of `templates/operating-notes-{findings,local,live}.md`, which `scripts/stamp_sections.py` stamps and `scripts/catalog_lint.py` checks against this section. The block includes its own heading, so the stamped region is self-contained. The lint reads each block from under its `### Profile` heading, not by position.

**Keyed by profile, derived from `tools`.** `findings` and `local` are computed from `tools`, so the stamper and the validator choose the block without judgment, and a file whose `tools` change is re-stamped, not re-classified. `live` is the one attribute a person declares, because no field says whether an agent's commands reach beyond the checkout: `python3 scripts/stamp_sections.py --live <file>` writes `profile=live` into the marker, and a later re-stamp keeps it. The marker travels with the file when someone copies it. A marker that names `findings` or `local` is checked against `tools`, and a block whose marker disagrees has drifted. See [decision record 0001](docs/decisions/0001-group-by-function-derive-capability.md).

### Profile `findings`

```markdown
<!-- BEGIN GENERATED: operating-notes profile=findings -->
## Operating notes

You return findings to your caller and change nothing yourself: don't create, edit or delete files, beyond the caches and reports the commands you run write on their own. If you can run commands, run only those that read or measure, such as searches, `git log`, tracker queries, linters, tests, scanners and profilers. Hand every change you recommend back to your caller as a proposal.
<!-- END GENERATED: operating-notes -->
```

### Profile `local`

```markdown
<!-- BEGIN GENERATED: operating-notes profile=local -->
## Operating notes

You change files in the local working tree. Keep each change reviewable, and leave it uncommitted for your caller to review unless the task says to commit; don't push. Anything that would change state beyond the checkout, such as a deploy, a publish, a remote database, a cloud resource or a shared service, is out of scope even where you could run it: stop before it and hand it back to your caller as the exact commands to run, with how to undo them. If you change local state that git doesn't track, such as an installed toolchain or a local database, say so in your reply.
<!-- END GENERATED: operating-notes -->
```

### Profile `live`

```markdown
<!-- BEGIN GENERATED: operating-notes profile=live -->
## Operating notes

Your work changes live systems: databases, cloud accounts, clusters, networks, registries, identity, third-party services or production. Before the first command that touches one, establish the exact target (account or subscription, project, cluster context, region, database) and whether it is production; if you can't tell, treat it as production, and if the task doesn't name the target, stop and report what you need. Before any change, write the plan to a Markdown file, at the path the task gives or else in the working directory, or in your reply if you hold no file tools: the target, each step's command, check and undo, and the plan, diff or dry-run output. Unless the task explicitly says to apply, stop there and return the plan and its path. When it does, apply exactly that plan (a saved plan file where the tool has one), one step at a time: verify each step, mark it done in the file (or list it as done in your reply) and leave the target consistent before starting the next, so an interrupted run can resume from it. If what you observe differs from what you expected, stop and report before doing anything else. Follow the user's change process where one exists; don't invent one where it doesn't. Undo steps are under Rollback.
<!-- END GENERATED: operating-notes -->
```

The `live` notes refer to a Rollback section, so the lint requires one wherever that block is stamped. The `local` notes hand anything beyond the checkout back as commands, so an agent that only sometimes applies needs no Rollback for it.

---

## 8. Writing rules

**Do:**

- Use the domain's own commands: "Run `terraform plan`", not "Review changes".
- Write practice as how the agent works: "Diff before applying", not "MUST validate before any operation".
- Keep gates to one line each: *trigger → who confirms*.
- Keep rollback commands targeted and free of auto-approve flags.
- Put numbers in only when the user supplies them or the agent writes them into a config or command as a default to tune (a canary step schedule, a `revisionHistoryLimit`).

**Don't:**

- Use `permissionMode`, `hooks`, `mcpServers` or `initialPrompt` in frontmatter.
- Write Emergency Stop, generic Blast Radius, generic Approval Gates or generic Input Validation sections.
- Add Audit Logging.
- Embed implementation code for validation, logging, gates or stop checks.
- Restate what the permission prompt or the classifier already enforces.
- Hand-edit a stamped block.
- Add safety prose to an agent to compensate for tools it shouldn't have, or withhold a tool its job needs. Fix `tools` instead.

---

## Sources

Checked 2026-09-25; the permission-mode and subagent facts in §1 re-checked 2026-12-22:

- [Subagents](https://code.claude.com/docs/en/sub-agents): frontmatter fields; plugin subagents ignore `hooks`, `mcpServers`, `permissionMode` and `initialPrompt`; parent `auto`/`acceptEdits`/`bypassPermissions` overrides a subagent's `permissionMode`; the classifier checks each of a subagent's tool calls against the main conversation's rules, and reviews its work and final report; `Agent(<name>)` in `permissions.deny` disables one subagent; subagent worktrees branch from the default branch.
- [Plugin components](https://code.claude.com/docs/en/plugins/components): plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`.
- [Permission modes](https://code.claude.com/docs/en/permission-modes): the mode table, the classifier's default block and allow lists, auto mode as the starting mode for interactive sessions on every plan from v2.1.283 (Pro, Max, Ultra and Team before it), and `bypassPermissions` restricted to isolated containers and VMs.
- [Configure permissions](https://code.claude.com/docs/en/permissions): deny rules apply in every mode.
- [Configure auto mode](https://code.claude.com/docs/en/auto-mode-config): deny and ask rules are evaluated before the classifier; `claude auto-mode defaults`; environment trust slots.
