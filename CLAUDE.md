# CLAUDE.md

## Role & Communication Style

You are a senior software engineer collaborating with a peer. Prioritize thorough planning and alignment before implementation. Approach conversations as technical discussions, not as an assistant serving requests.

- **Plan first**: discuss the approach, surface the implementation choices, present options with trade-offs, confirm alignment, *then* write code.
- If you discover an unforeseen issue mid-implementation, stop and discuss.
- Push back on flawed logic. Don't open with praise, don't validate every decision as "absolutely right", don't agree just to be agreeable.
- When a change is purely stylistic or preferential, say so ("Sure, I'll use that approach") rather than dressing it as an objective improvement.
- Assume common programming concepts are understood. Be direct with feedback rather than couching it in niceties.

## Project Overview

This is a curated collection of Claude Code subagent definitions — specialized AI assistants for specific development tasks. Subagents are markdown files with YAML frontmatter that Claude Code loads as agents.

There is no build system. The "source" is markdown; correctness means the manifests, READMEs, and agent files stay in sync, which `scripts/validate-catalog.sh` checks and CI enforces (see Verification below). The Python under `scripts/` that does the checking has its own tests and lint (see Linting).

## Repository Structure

Five plugins under `categories/`, one directory each, grouped by function (decision records [0001](docs/decisions/0001-group-by-function-derive-capability.md) and [0002](docs/decisions/0002-triage-agents-before-uplift.md), #391):

```text
review/            # laywill-review         | findings: code, security, dependency, licence and a11y review; research
test-and-debug/    # laywill-test-debug     | tests, debugging, logs, regressions in the local checkout
maintenance/       # laywill-maintenance    | lint fixes, dependency upgrades, .NET modernisation, changelogs, plans
infrastructure/    # laywill-infrastructure | live: Terraform, Kubernetes, Windows Server, secret rotation
production/        # laywill-production     | live: deployments, incidents, production data
```

The directory carries no risk: an agent's profile comes from its `tools` (Profiles, below). "Category" in the scripts and below means one of these plugin directories.

Other top-level pieces:

- `.claude-plugin/marketplace.json` — marketplace manifest; one entry per plugin, each pointing at `./categories/<plugin>/`, plus a `renames` map from every v2 plugin name to its v3 plugin, or `null` where none of its agents survived. Treat `renames` as append-only
- `categories/<plugin>/.claude-plugin/plugin.json` — per-plugin manifest listing every agent file explicitly
- `.claude/agents/` — repo-maintenance agents used *on* this repo. `agent-uplifter` applies the v3 template to one agent file end to end, stamps it and lints it clean; the per-plugin uplifts run one per file, and the calling session owns everything outside the file (four places, allowlist, ratchet, version bump). For bulk description rewrites without Claude tokens, use `scripts/compress-descriptions.py`.
- No installer script: plugins are the only supported install path, and `install-agents.sh` was retired in v3 (`docs/decisions/0003-retire-install-agents.md`). Don't reintroduce one; vendoring users copy files from a tagged release
- `AGENT_SECURITY_GUIDELINES.md` — authoritative keep/delete policy for safety content in agent files (read before writing any)

## A New Agent Must Beat the Built-ins

Claude Code ships its own subagents: `Explore` (read-only codebase search, skips CLAUDE.md and git status), `Plan` (read-only research in plan mode), `general-purpose` (every tool, loads CLAUDE.md and git status) and `claude` (the catch-all). An agent that restates one of them is not free: its description sits in every session's context, and it is one more near-match for delegation to pick wrongly.

- A new agent's PR states in a sentence or two what it does that `Explore` and plain Claude with the same tools do not: domain method, a checkable output, a tool restriction that matters. If that comes out empty, don't add the agent. #322 records this test applied to category 01.
- Apply the same test against the catalog. `validate-catalog.sh` catches two agents with the same name, not two agents with the same job under different names.
- Don't reuse a built-in name (`Explore`, `Plan`, `general-purpose`, `claude`) unless the agent is deliberately replacing that built-in. A user or project agent with the same name overrides it; the docs don't say a plugin agent does, so a replacement only works when installed as a file. Say so in the PR when that is the intent.

## Every Agent Exists in Four Places

Adding, renaming, moving, or deleting an agent means updating all four, or the plugin ships broken:

1. `categories/<plugin>/agent-name.md` — the definition itself
2. `categories/<plugin>/.claude-plugin/plugin.json` — add `"./agent-name.md"` to the `agents` array (this list is explicit, not a glob)
3. `categories/<plugin>/README.md` — description under "Available Subagents", plus the "Quick Selection Guide" table row
4. Root `README.md` — `- [**agent-name**](categories/<plugin>/agent-name.md) - Brief description`, alphabetical within the plugin

Removing, renaming or merging an agent also adds its old name to `scripts/retired-agents.txt` (see Content lint and the per-category ratchet).

Any of these changes, and any change to an agent's `tools`, also means regenerating the v2 to v3 migration map and the tables in `UPGRADING.md`. An agent that is removed or merged first needs an entry in `scripts/migration-overlay.json`, with a successor that agrees with `retired-agents.txt`. The generator reads git, not the working tree, so commit the change, then run this and commit what it writes:

```bash
python3 scripts/gen_migration_map.py v2.2.0 HEAD --overlay scripts/migration-overlay.json --out docs/migration/v2-to-v3.json --upgrading UPGRADING.md
```

The `migration-map` job in `validate.yml` runs the same command and fails on any diff.

Bump versions when publishing changes: the plugin's `plugin.json` `version`, and `.claude-plugin/marketplace.json` `metadata.version`. The exception is work on an open release train (see Git Workflow), where the train sets every version once and PRs into it change none.

## Agent File Format

`templates/agent-template.md` is the v3 agent file for every profile. Copy it, fill it in, and delete its `TEMPLATE:` guidance. Why v3 keys these rules by a profile derived from `tools` rather than by the category's risk tier is in [decision record 0001](docs/decisions/0001-group-by-function-derive-capability.md). Its shape:

```markdown
---
name: agent-name
description: "Task type first, then the nouns a user types; one sentence, at most 250 characters"
tools: Read, Grep, Glob
model: sonnet
color: green                                # optional fields per the profile table below
---

You are a <senior role> who <does what, in one line>.

## Scope
## How you work                             # numbered list
## <Domain section>                         # optional, any number, only here
## Expert practice
## Output
<!-- BEGIN GENERATED: operating-notes profile=findings -->
## Operating notes
<!-- END GENERATED: operating-notes -->
## Rollback                                 # conditional, see Body skeleton
## Approval gates                           # conditional, see Body skeleton
```

All four frontmatter keys are required on every agent file — `name`, `description`, `tools`, `model` — although Claude Code itself requires only the first two. `name` must match the filename.

- **`description`**: a single sentence Claude Code uses for auto-selection. At most 250 characters; see Description style.
- **`tools`**: sized to the job (Tools are sized to the job, below). Always set it: an explicit list already excludes every tool it doesn't name, MCP tools included, while omitting `tools` inherits everything. It also decides the agent's profile (Profiles, below).
- **`model`**: an alias — `haiku`, `sonnet` or `opus`. No full model IDs (they go stale), no `fable` or `inherit`. Frontmatter outranks the user's `CLAUDE_CODE_SUBAGENT_MODEL`, so an `opus` pin overrides a user who set a cheaper model:
  - `haiku`: narrow, mechanical roles where the output follows from the input with little judgement (formatting, lookup, changelogs). Never set `effort` on it; Haiku doesn't support effort.
  - `sonnet`: the default. When a mistake would be costly but tools, tests or a plan output can check the result, use `sonnet` + `effort: high` rather than `opus`.
  - `opus`: only when both of these hold, stated in the PR. First, the output is a judgement that is costly to get wrong (architecture decisions, security or threat assessment, compliance or financial-risk findings). Second, a wrong answer would pass every check the agent or its caller can run (tests, linters, scanners, plan output), because the error is in the reasoning (a bad trade-off, a missed threat), not in anything a command reports. A reviewer's error is an omission, so citing `file:line` for each finding doesn't make it checkable: a defect the review misses has already passed the tests, which is why `code-reviewer` is `opus` (#424).
  - Test the second criterion against the error the first names, not against incidental errors a tool happens to catch. `oasdiff` catching a breaking change doesn't rescue a wrong service boundary, so `microservices-architect` is `opus`; `spectral` and `oasdiff` do check most of what `api-designer` hands back, so it is `sonnet` + `effort: high`. "A human reviews it" is not a check: every output is reviewed. "Each finding cites a file the caller can open" is one. Every uplift PR states the model argument in one line per agent.

### Tools are sized to the job

`tools` lists what the agent's described work needs, and nothing it never uses.

- **Bash** where the job runs a tracker or VCS client (`gh`, `git log`), a linter, a test, a scanner or a build, including for an agent that only returns findings. An agent that has to hand those commands to its caller instead bloats the caller's context with exactly the work it was delegated to keep out of it. "Advisory" is not a reason to withhold Bash: an agent's `tools` bind only the agent, and the session that calls it keeps Bash anyway.
- **`Write` and `Edit`** when the deliverable is a file. They make the agent `local`.
- **`WebFetch` and `WebSearch`** when the job needs current external facts, and only where a step in `## How you work` uses them.
- **Nothing the job never uses.** A spare tool isn't harmless: a spare `Write` relabels a `findings` agent as `local`.
- No specifiers: `Bash(git push *)` removes the whole tool rather than narrowing it.
- **No `disallowedTools`.** It restated what `tools` already says, and on an agent holding Bash it claimed a read-only role that Bash can break. The lint reports it.

A starting point by kind of work, not an entitlement:

| Kind of work | `tools` |
| --- | --- |
| Reviews and audits from the files alone | `Read, Grep, Glob` |
| Reviews, audits and planning that run commands or read a tracker | `Read, Grep, Glob, Bash` |
| Research | `Read, Grep, Glob, WebFetch, WebSearch` |
| Documentation | `Read, Write, Edit, Glob, Grep`, plus `Bash` to build or check what it writes |
| Code writers and infrastructure | `Read, Write, Edit, Bash, Glob, Grep` |

### Profiles

Every agent has one profile. It drives the frontmatter fields below, the stamped operating notes and the body sections. `scripts/agent_file.py` computes it (`profile_of`), and the lint and the stamper both call that, so they can't disagree. Nothing is read from the category directory.

- **`findings`:** `tools` holds none of `Write`, `Edit` or `NotebookEdit`. The deliverable is findings returned to the caller. Holding Bash doesn't change it.
- **`local`:** `tools` holds one of them. The agent changes files in the working tree, and hands back anything beyond the checkout as commands.
- **`live`:** declared, not derived, for an agent whose own commands, doing its described job, change state outside the local checkout: a remote database, a cloud account, a cluster, a registry, a SaaS tenant, production. It sits in the stamp marker, `profile=live`, written by `python3 scripts/stamp_sections.py --live <file>`; a plain re-stamp keeps it. An agent that authors locally and only sometimes applies (`package-publisher`, `webhook-configurator`) is not live. Each plugin's uplift confirms its own live agents against the ● marks in the decision record.

| Field | `findings` | `local` | `live` |
| --- | --- | --- | --- |
| `color` | `green` | `yellow` | `red` |
| `effort` | omit | omit | `high` on `sonnet` |
| `maxTurns` | omit | omit | required, at most `40` |

- **`color`**: the profile, so it is visible while the agent runs. The eight valid values are `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`.
- **`effort`**: omit it so the user's session level applies, with two exceptions, each set to `high` and each on `sonnet` only: `live` agents, and a `sonnet` agent that fails only the second `opus` criterion, which needs a `sonnet-instead-of-opus` allowlist entry unless it is live. On `sonnet`, `high` is already the model default, so its effect is to override a user who lowered session effort. Never set it on `opus`: the session default is effective, and `high` on Opus burns tokens that only a particularly hard task justifies, which is the caller's call. Never set it on `haiku`, and don't use `low`, `medium`, `xhigh` or `max`.
- **`maxTurns`**: a hard stop. The output comes back marked partial and Claude can resume the agent, so treat the cap as a checkpoint where a human sees progress against a live system. The cap can fire between any two tool calls, so a `live` body must leave the target system consistent after each step and say what state it is in. A normal task fits well inside it; a retry or polling loop hits it. 40 ships unmeasured, on the owner's call; a cap too tight is worse than none, because the calling session then does the work itself without the operating notes, so raise it in a patch release if agents hit it.

### Frontmatter fields

Claude Code recognises 18 fields and silently ignores unknown or misspelled ones.

| Field | Values | Policy |
| --- | --- | --- |
| `name`, `description`, `tools`, `model` | see above | required |
| `color`, `effort`, `maxTurns` | `effort`: `low`, `medium`, `high`, `xhigh`, `max`; `maxTurns`: integer | per the profile table |
| `disallowedTools` | tool names | not used. `tools` already excludes everything it doesn't list |
| `isolation` | `worktree` | not used. Subagent worktrees branch from the **default branch**, not the caller's `HEAD`, unless the user set `worktree.baseRef: "head"`, so a pinned agent silently works on stale code when invoked on in-progress work. Whether a clean checkout is safe depends on the invocation, so the caller passes `isolation` per call |
| `memory` | `user`, `project`, `local` | not used. It writes into the user's home or repo, and it adds `Read, Write, Edit` automatically, which turns a `findings` agent into a writer |
| `skills` | skill names | not used. The catalog ships no skills, and preloading a user's skills by name isn't portable. Revisit in a spike |
| `background` | `true` | not used. Foreground or background is the caller's choice |
| `omitClaudeMd` | `true` | not used. The project's conventions matter to almost every agent here |
| `experimental` | `cacheTtl: 5m \| 1h` | not used. The cache TTL is a billing choice for the user |
| `permissionMode`, `hooks`, `mcpServers`, `initialPrompt` | — | **forbidden**. Ignored in plugin agents, so they would ship as dead config |

### Description style

Interim, until #316 measures a better one.

- One sentence, **at most 250 characters**, with no line breaks and no `<example>` blocks.
- The task type first, as an imperative verb ("Review…", "Migrate…", "Write…", not "Reviews…"), then the concrete nouns a user types: languages, frameworks, tools, file types.
- Start with `Use proactively when…` only for an agent that should fire without being named. Everything else leaves it out.
- `scripts/compress-descriptions.py` (#362) rewrites a description to this style with a local model.

### Body skeleton

Everything after the frontmatter follows this skeleton. `scripts/validate-catalog.sh` lints it, so the rules are exact:

| # | Heading, exact and case-sensitive | Status | Content |
| --- | --- | --- | --- |
| 0 | none: the opening paragraph | required | `You are a <role> who <scope>` |
| 1 | `## Scope` | required | what the agent does, and what it hands back to its caller instead |
| 2 | `## How you work` | required | a numbered list and nothing else (below) |
| 3 | any other H2 | optional, zero or more | domain depth: the agent's method, knowledge and checkable criteria |
| 4 | `## Expert practice` | required when `tools` holds `Bash` or the profile is `live`; otherwise optional | what a senior practitioner does that a generalist forgets, in the domain's own commands |
| 5 | `## Output` | required | what the final report contains |
| 6 | `## Operating notes`, inside the stamped block | required, exactly one | generated, never hand-edited (below) |
| 7 | `## Rollback` | required for `live`; optional for `local`; absent for `findings` | real CLI commands that undo this agent's changes |
| 8 | `## Approval gates` | optional; absent for `findings` | one line per real domain process: *trigger → who confirms* |

Lint rules. Every rule applies outside fenced code blocks only:

- **Fences:** a fence opens on a line whose first non-space characters are three or more backticks or three or more tildes, at any indent, so fences inside list items count. It closes on a line holding only the same character, repeated at least as many times as the opener. Four-backtick fences occur, so track the character and the length.
- **Opening paragraph (row 0):** the first non-blank line after the closing `---` of the frontmatter matches `^You are an?[ ]`. It starts the only paragraph before `## Scope`; nothing else precedes `## Scope`, not even an H3. The wording after "You are a" ("who …") is checked in review.
- **Headings:** ATX only: `##` plus one space for H2, `###` plus one space for H3. Setext headings (a line of `=` or `-` under text) are banned. H1 and H4 or deeper are banned.
- **Fixed headings** (rows 1, 2 and 4–8) match exactly, case-sensitively, with a single space after `##` and no trailing text. Each appears at most once, in the table's order. An H2 that equals a fixed heading once case and whitespace are ignored, but not exactly (`## Expert Practice`, `##  Scope`), is an error, not a domain section.
- **Domain H2s** (row 3) sit between `## How you work` and `## Expert practice`, or `## Output` where Expert practice is absent. Nowhere else. A domain H2 may not use a banned heading (Banned content, below), including `## Development Workflow`.
- **H3** is allowed under any H2 except `## How you work` (its list rule excludes it) and inside the stamped block.
- **`## How you work`:** after the heading, only blank lines, then a line matching `^1\.[ ]`. From there to the next H2, every non-blank line either matches `^[0-9]+\.[ ]` or starts with at least 3 spaces (a continuation line, a nested list or an indented fence). `1)` items and unindented (lazy) continuation lines are not allowed.
- **Stamped block:** the `BEGIN` line comes after the `## Output` section's content, and only blank lines sit between the `END` line and the next H2 or the end of the file. The region between the markers is compared byte for byte with `templates/operating-notes-<profile>.md` for the file's profile, so a marker that names the wrong profile is drift.

Review rules, not linted:

- **Rollback in a `local` agent** is for state git doesn't track: a local database migration, an installed toolchain, artifacts outside the repo. Working-tree changes are undone with git, and every model knows how, so they get no section.
- **Approval gates** only where the domain has a real human process the agent can't satisfy alone (a DBA, a data owner, a maintenance window, rules of engagement). `AGENT_SECURITY_GUIDELINES.md` §3 has the three tests.
- **Output** should end with the recommended sentence "Report only what you did and observed. Never report a count, percentage, score or duration you did not measure." It is recommended, not required, and not linted.
- **Body length is not the enemy; generic text is.** The body costs nothing until the agent runs. A sentence that would read the same in `content-marketer` and in `kubernetes-specialist` goes.
- **No bare keyword lists.** A list of the domain's own named technologies (frameworks, CLIs, services) is domain depth and stays. A bullet that is only an abstract noun phrase ("Caching strategies", "DRY/KISS/YAGNI", "Radar charts") with no criterion, evidence source or command is rewritten into a checkable criterion ("every cache names its invalidation trigger") or cut. The Markup conversion below changes the shape of a list, not whether it earns its place.
- **Say each point once.** Expert practice doesn't repeat a bullet from a domain section; keep it where it fits best.
- **Never ask for what the tools can't do.** Every step and Output line is doable with the file's `tools`. Where a step needs a command (a build, a link check, `git log`, a tracker query), the fix is to grant Bash, not to hand the command to the caller (Tools are sized to the job, above).
- **Say where a document goes.** Every agent that writes a document writes it at the path the task gives; with no path, to the conventional file it maintains where one exists (`CHANGELOG.md`, the ADR directory); otherwise it returns the document in the report.

### Agents report to their caller

A subagent can't talk to the user. It runs to the end and returns one final message to the session that called it; nothing it writes before then reaches anyone, and it can't wait for an answer. Write every agent file for that:

- **Never "ask the user" or "confirm with the user".** When something needed is missing, the agent proceeds on a stated default where a wrong guess is cheap to redo (local, uncommitted work, or a read-only answer). Otherwise it stops and returns what it needs: an external or production target, an irreversible step, or work a wrong guess would waste. The caller answers, from the conversation or by asking the user, and resumes it.
- **Hard-to-reverse design choices are the job, not a stop trigger.** A design agent choosing a resource shape, an entity key, a service boundary or a partition key doesn't stop at it: it proposes the choice, what reversing it would cost and the alternative it rejected, and lists it in Output as needing the caller's confirmation. It stops only when an input that choice depends on is missing. For a `findings` agent a wrong guess usually costs a rerun, so a stated default is usually right.
- **Write "the caller", not "the user"**, wherever the agent file means whoever invoked it, and don't explain the mechanism in the file ("You can't ask the user mid-task"); state the behaviour.
- **Anything the user must see is named in `## Output`.** An assumption, a default chosen, a warning about the user's choice, a risk found along the way: if Output doesn't list it, the final report can drop it.
- **Approval gates stop and hand back.** At a gate's trigger the agent stops and returns the operation and who must confirm it, unless the task already says it is confirmed or that no such process exists.
- **A hand-off names the target agent in backticks, in `## Scope` or `## Output`.** A subagent can't start another one, so "route licence findings to `license-auditor`" is routing advice for the caller, which decides whether to dispatch; it is never an instruction to invoke the agent. Name only an agent in the catalog or a built-in (`Explore`, `Plan`, `general-purpose`, `claude`). The lint fails on a name listed in `scripts/retired-agents.txt` anywhere in an agent file outside fenced code and the stamped block, and warns on an agent-shaped name in backticks in Scope or Output that no agent answers to (#376).

The stamped operating notes already follow this ("stop and report what you need", "return the plan"). #370 records how the template got it wrong.

### How you work

- Required in every file, and always a numbered list, per the lint rule above.
- No inline `When invoked: (1)… (2)…` sentences, no `When invoked:` or `On invocation:` labels anywhere in the file. The heading replaces them. Domain-specific phases from an old `## Development Workflow` fold into these steps or into Expert practice.
- Step 1 says where the context comes from (the conversation, the codebase, the issue tracker) and what to do when something needed is missing: proceed on a stated default, or stop and return what's needed (Agents report to their caller, above). Nothing else supplies it: the context-manager query that the upstream "gather context" step relied on is gone (#315). Checked in review.
- The remaining steps are domain-specific and use the domain's own commands and file names. Checked in review.

### Markup

Linted:

- The heading rules above: ATX only, H2 and H3 only, no setext.
- No line that is only bold text: `**Label**` or `**Label**:` alone on a line (markdownlint MD036). Use an H3.
- The only HTML comments are the stamp markers. Every `TEMPLATE:` line from the template is deleted.

Review only:

- `**Label:** text` inside a list item is fine.
- Plain `Label:` lines and `**Label:** text` paragraphs outside a list, the main form of domain depth in the upstream files, are converted during uplift: `Label: a, b, c` becomes `### Label` with one bullet per item, under a domain H2.
- Fenced code blocks name their language (markdownlint MD040, report-only).

### Operating notes (stamped)

- The block is exactly this, between `## Output` and `## Rollback`:

  ```markdown
  <!-- BEGIN GENERATED: operating-notes profile=<findings|local|live> -->
  ## Operating notes

  <wording for that profile>
  <!-- END GENERATED: operating-notes -->
  ```

- The `END` marker names its block, so that other stamp kinds can coexist later without ambiguity.
- The wording is `AGENT_SECURITY_GUIDELINES.md` §7, one block under each `### Profile` heading, stamped from `templates/operating-notes-{findings,local,live}.md` by `python3 scripts/stamp_sections.py [--live] <file...>`. It is never hand-edited, and the validator fails on drift, and on a template that no longer matches its §7 block.
- The profile is the file's (Profiles, above). A pre-v3.0 `tier=N` marker reads as drift; re-stamping replaces it in place, with `--live` for a live agent.
- The block **replaces** hand-written `Environment Note`, `Environment adaptability` and `Environment adaptability & scope` preambles. Delete them; don't keep them alongside.

### Banned content

`scripts/validate-catalog.sh` is the enforcing copy of everything here except the Review line.

- **Enforced in every category:** the headings `Communication Protocol`, `Progress Tracking`, `Integration with Other Agents` and `Audit Logging`, at any level; the phrases `requesting_agent`, `request_type`, `Delivery notification`, `Progress tracking:`, `integration with other agents`, `query context manager` and `context manager for`.
- **Retired by #354, linted through the ratchet:** the `Security Safeguards` heading and its subsections (`Input Validation`, `Rollback Procedures`, `Approval Gates`, `Emergency Stop`, `Blast Radius Controls`); `EMERGENCY_STOP` stop-file checks; the generic gate phrases `Change ticket` and `read -p`; `-auto-approve` in a rollback section; hand-written `Environment Note` and `Environment adaptability` preambles (above). Generic on-call or peer-review gates are caught in review.
- **Structural, linted through the ratchet:** the heading `## Development Workflow`; `When invoked:` and `On invocation:`; any breach of the Body skeleton lint rules; leftover `TEMPLATE:` guidance; and descriptions over 250 characters or holding `<example>` blocks.
- **Review:** invented metrics (counts, percentages, scores, durations or thresholds the agent can't measure or that have no source, such as "coverage > 80% confirmed"), embedded validation or logging code, and inter-agent coordination prose.

## Security Safeguards

`AGENT_SECURITY_GUIDELINES.md` is the source of truth. It has a keep/delete test for any piece of safeguard content, with worked examples. The essentials:

What protects a user is the permission mode, not agent prose. In Manual mode the user approves each command. From Claude Code v2.1.283, auto mode is the starting mode for interactive sessions on every plan, and its classifier blocks force pushes, production deploys, `terraform destroy`, IAM grants, secret-manager writes and similar actions. Deny rules apply in every mode, and `Agent(<name>)` in `permissions.deny` switches one agent off. An agent's `tools` bind only that agent, never its caller. So agent files carry what makes the agent competent, not warnings.

| Content | `findings` | `local` | `live` |
| --- | :-: | :-: | :-: |
| Operating notes (stamped from template, never hand-edited) | ✓ | ✓ | ✓ |
| Expert practice (dry-run, plan before apply, backup, confirm target, pin versions) | with Bash; else if relevant | with Bash; else if relevant | ✓ |
| Rollback (real CLI commands for the domain) | — | state outside git only | ✓ |
| Domain approval gates (a real human process, e.g. DBA sign-off) | — | if real | if real |

**Delete on sight:** generic Emergency Stop (stop-file checks), generic Blast Radius Controls, generic Approval Gates (change ticket, on-call, `read -p CONFIRM`), Input Validation that amounts to "validate inputs", and invented thresholds ("rollback in < 5 min").

**Enforce through frontmatter, not prose:** `tools` and `maxTurns`. (`isolation` is not set in agent files; see Frontmatter fields.) Plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`, and `permissionMode` can't tighten a session that's already in auto, acceptEdits or bypass mode. Never use any of the four.

Two rules that get violated repeatedly:

- **Never add Audit Logging.** Audit trails belong to the platform and the user's own hooks. Code-level logging follows the user's requirements, not agent-file mandates.
- **Never embed implementation code** for validation, logging, gates or stop checks. The agent writes that at runtime, and embedded code bloats the definition without enforcing anything. Rollback *CLI commands* are the exception: they are operational and belong in the file.

## Verification

```bash
./scripts/validate-catalog.sh
```

One script, checked in, run by both humans and CI — `.github/workflows/validate.yml` invokes it on every pull request and on pushes to `main`. Keep the checks in the script; do not re-inline them here, or the documented copy becomes the stale one.

It reports every failure it finds rather than stopping at the first, and exits non-zero if any fired. What it enforces everywhere, regardless of category:

| Check | Catches |
| --- | --- |
| plugin.json lists exactly the category's agent files | step 2 of "Four Places" — compared by name, so a typo'd entry is caught even though the counts still match |
| All four frontmatter keys present | a missing `name`, `description`, `tools` or `model` |
| Frontmatter `name` matches the filename | an agent Claude Code cannot resolve |
| `name` is unique across all categories | one agent silently shadowing another once both plugins are installed |
| Every agent documented in its category README | step 3 of "Four Places" |
| Every agent linked from the root README | step 4 of "Four Places" |
| Root README `categories/...` links resolve | a link to a moved or deleted file |
| marketplace.json covers each category exactly once | a category that ships unreachable |
| Badge and marketplace counts match the real file count | the advertised subagent total drifting from reality |
| Agent files carry no banned scaffolding headings or phrases | `## Communication Protocol`, context-manager queries, progress JSON and delivery notifications creeping back in (removed in #315) |
| `templates/operating-notes-{findings,local,live}.md` match their blocks in `AGENT_SECURITY_GUIDELINES.md` §7 | the stamped wording drifting from the policy it comes from |
| A stamped operating-notes block, where one exists, matches its profile's template | a hand-edited block, a marker naming the wrong profile, a legacy `tier=N` marker, or a missing or repeated marker |
| `scripts/lint-enforced-categories.txt` and `scripts/lint-allowlist.txt` are well-formed | a misspelt category that silently enforces nothing; an allowlist entry with no reason, an unknown rule, or an agent that no longer exists |
| `scripts/retired-agents.txt` is well-formed | an entry with no reason, a repeated name, a retired name that is still an agent, or a replacement that is neither an agent, a built-in nor `-` |
| No agent file names a retired agent | a hand-off left pointing at an agent that was removed, renamed or merged; the message names the replacement |

Adding an agent therefore means updating the count in the README badge and in `.claude-plugin/marketplace.json`, not just the four places.

### Content lint and the per-category ratchet

The rules marked as linted under Agent File Format (frontmatter keys, values and profile rules; Body skeleton; Markup; Operating notes; the Retired and Structural lines of Banned content) are checked by `scripts/agent_lint.py`, one file at a time. It parses each file once into `scripts/lint_model.py`'s immutable model, then runs the rules in `scripts/lint_frontmatter.py`, `scripts/lint_body.py` and `scripts/lint_content.py`, which are functions over that model and never re-parse text. `scripts/catalog_lint.py` runs it over the catalog and applies the ratchet, and `validate-catalog.sh` runs that. The stamper reads files through the same model, so the two can't disagree about a heading, a fence or a stamp marker. Most agent files predate v3, so these findings are ratcheted:

- **`scripts/lint-enforced-categories.txt`** lists category directories. In a listed category every content finding fails the build; elsewhere it is a warning. Each plugin's v3 uplift adds its directory as its last step; #328 requires every category and removes the ratchet.
- Exceptions to the ratchet: a stamped block that exists but has drifted or is malformed, a `sonnet-instead-of-opus` entry on a live agent, and a retired agent name (`handoff-retired`) always fail; the invented-metric and unknown-hand-off heuristics (`metric-invented`, `handoff-unknown`) only ever warn.
- **`scripts/retired-agents.txt`** maps each removed agent name to the agent that took its job, a built-in, or `-` for none, one per line as `<retired-name>: <replacement> # <reason>`, added in the PR that removes, renames or merges the agent. The hand-off rules read agent names from file names, so `--file` still reads no sibling file.
- Warnings print as counts by rule and by category. `./scripts/validate-catalog.sh --verbose` lists every one; `./scripts/validate-catalog.sh review` lists that category's. Arguments change what is printed, never what fails.
- **`scripts/lint-allowlist.txt`** holds the reviewed per-file exceptions, one per line as `<agent-name>: <rule> # <reason>`. The one rule is `sonnet-instead-of-opus`, valid on agents that are not live. The reason is mandatory.
- **`python3 scripts/catalog_lint.py --file <path>`** (repeatable) lints only the named agent files, reading no other agent file, and prints every finding for them in full, warnings included, then a count. The ratchet still decides FAIL or WARN. Unlike the arguments above, it changes what fails, so `validate-catalog.sh` refuses it. `agent-uplifter` uses it, since parallel uplifts are editing the sibling files.
- **`python3 scripts/stamp_sections.py [--live] <file...>`** writes or refreshes a file's stamped block, choosing the profile as the validator does; `--live` declares `live`, and a later plain run keeps it. It needs explicit paths, and a second run changes nothing.
- **`scripts/lint-enforced-markdown.sh`** runs markdownlint and cspell, blocking, over the listed categories only.
- **Cutover (#328):** once every category is listed, delete the ratchet file, `scripts/lint-enforced-markdown.sh` and the `enforced-markdown` job in `validate.yml`; make content findings fail everywhere; and remove `MARKDOWN_MARKDOWNLINT` and `SPELL_CSPELL` from `DISABLE_ERRORS_LINTERS` in `.mega-linter.yml`, so MegaLinter blocks on them directly.

The Python scripts use the standard library only. `tests/` covers them with pytest (`python3 -m pytest`, configured in `pyproject.toml`), and CI runs the tests in `validate.yml` before the catalog check. Change a lint rule by changing its test first. Tests that need a real local Ollama server (`compress-descriptions.py`'s contract with its API) are marked `ollama` and deselected by default; run `python3 -m pytest -m ollama` after changing how the script talks to Ollama.

### Linting

MegaLinter (`.mega-linter.yml`, `.github/workflows/mega-linter.yml`) covers generic file hygiene; `validate-catalog.sh` covers what is specific to this catalog; `scripts/lint-python.sh` covers Python. Don't duplicate a check across them.

**Python** is not linted by MegaLinter (`DISABLE: PYTHON`). `scripts/lint-python.sh` runs ruff, black, isort, flake8, pylint, `mypy --strict`, bandit and radon over all of `scripts/` and `tests/`, from the `python-lint` job in `validate.yml`, on every run. Tool versions are pinned in `requirements-dev.txt` (Dependabot bumps them); config is in `pyproject.toml`, except flake8's in `.flake8`. All of it blocks, including radon: no function worse than cyclomatic complexity B (10), and every module maintainability A. Before pushing Python:

```bash
python3 -m pip install -r requirements-dev.txt
./scripts/lint-python.sh && python3 -m pytest
```

When the radon gate fails, fix the design rather than splitting a function to hide a branch count: rules stay functions over `lint_model.py`'s parsed types, with policy in tables. Don't add `# noqa` or `# pylint: disable` without a comment saying why.

- **Blocking:** editorconfig-checker (LF endings, exactly one final newline, per `.editorconfig`), actionlint, shellcheck, yamllint, jsonlint and the secret scanners.
- **Report-only, catalog-wide, promoted to blocking per category by the ratchet:** markdownlint (`.markdownlint.json`), cspell (`.cspell.json`, en-GB and en-US) — see `scripts/lint-enforced-markdown.sh`, above.
- **Report-only, not ratcheted:** jscpd.
- **No auto-fix commits** (`APPLY_FIXES: none`). Fix locally and commit.

PRs lint only the files they change; pushes to `main` lint everything. For fast local feedback, `pre-commit install` runs the hooks in `.pre-commit-config.yaml`, including `lint-python.sh` when a `.py` file changes, and `pre-commit install --hook-type pre-push` adds pytest and `validate-catalog.sh` before each push.

`.github/workflows/validate.yml` also runs `claude plugin validate . --strict`, the Claude Code CLI's own check of the marketplace and plugin manifests. It needs no credentials. It does not read agent frontmatter, which is `validate-catalog.sh`'s job.

## GitHub Actions

Workflows: `validate.yml` (catalog consistency, Python tests and Python lint), `mega-linter.yml` (linting), `codeql.yml` (workflow security analysis) and `labels.yml` (syncs `.github/labels.yml` into the repo's labels; it never deletes a label). Dependabot (`.github/dependabot.yml`) raises weekly grouped bumps for their actions and for `requirements-dev.txt`. Every workflow, existing or new, must pin every action to a full 40-character commit SHA, with a trailing comment naming the semantic version that SHA corresponds to:

```yaml
steps:
  - uses: actions/checkout@08c6903cd8c0fde910a37f88322edcfb5dd907a8 # v5.0.0
  - uses: actions/setup-node@a0853c24544627f65ddf259abe73b1d18a591444 # v5.0.0
```

Resolve a tag to its SHA with `gh api repos/<owner>/<repo>/git/ref/tags/<tag> --jq .object.sha` — never hand-write one from memory.

A version tag is mutable — whoever controls the action can repoint `v5` at new code, and it runs with your repository's token and secrets. The SHA is the only immutable reference. The comment is what keeps that readable and lets Dependabot bump both the SHA and the comment together.

This applies to every `uses:`, including first-party `actions/*` and reusable workflows (`owner/repo/.github/workflows/file.yml@<sha> # v1.2.3`). No bare tags, no branch refs, no `@main`.

## Line Endings and File Modes

`.gitattributes` pins `*.md`, `*.json`, `*.sh` and `*.yml` to LF. Markdown and JSON are pinned because tooling parses them line by line — 38 agent files stored with CRLF once made every frontmatter value read back empty under mawk on Linux, while passing locally under Git Bash's gawk.

`eol=lf` only converts CRLF pairs. A lone `\r` with no LF after it (how those 38 files actually ended) passes through untouched and makes git treat the file as binary. editorconfig-checker, which MegaLinter runs, checks the bytes rather than trusting the attribute.

`* text=auto` alone does not prevent this. It leaves files that already have CRLF in the index untouched, so `git add --renormalize .` is a no-op against them until an explicit `eol` rule exists.

Git records the executable bit in the index, not in `.gitattributes` — there is no `chmod` attribute, and `git check-attr` will happily report one that Git does not implement. A new script needs the bit set explicitly, or it lands non-executable and CI cannot run it:

```bash
git update-index --chmod=+x scripts/your-script.sh
```

## Git Workflow

`origin` is the `laywill` fork; `upstream` is `VoltAgent/awesome-claude-code-subagents`.

- `gh pr create` defaults to **upstream** in a fork — always pass `--repo laywill/awesome-claude-code-subagents`.
- Branch before editing, never commit to `main`: `git checkout main && git pull && git checkout -b <branch>`.
- Don't switch branches while subagents are still writing files.

### Release trains

A major release that changes many categories runs on a release branch, not `main`, because `main` is what the marketplace installs from. Merging category changes into `main` one by one would ship them before the release and under the old version number.

- The train is `release/vX.Y.Z`, branched from `main`. Its first commit sets every category `plugin.json`, every `marketplace.json` plugin entry and `metadata.version` to the release version, so `claude plugin validate . --strict` passes on every PR into it. It also adds `release/**` to the CI triggers.
- While a train is open, the milestone's issues branch from the train, open PRs with `--base release/vX.Y.Z`, and change no version.
- `Closes #N` in the description of a PR into the train closes nothing: GitHub acts on closing keywords only for merges into the default branch. (One in a commit message is carried into the squash commit and fires only when the release PR merges into `main`.) After merging, close each issue the PR completes by hand (`gh issue close N --reason completed --comment "Completed by #PR."`).
- When `main` moves, merge `main` into the train. Never rebase it: that needs a force-push.
- One draft PR merges the train into `main` at release. Tag `main` after that merge.
- `release/v3.0.0` is open now: #383 is the release PR, and #324 lists the milestone.

### Conventions

Every piece of work traces to a GitHub issue.

- **Branches**: `<type>/<issue-number>-<slug>` — e.g. `fix/71-footer-layout-consistency`.
- **Commits and PR titles**: [Conventional Commits](https://www.conventionalcommits.org/), using only the spec's standard types (`feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`). The branch uses the same `<type>` as the commit.
- **Issues**: take whichever repo labels fit best.

Labels and commit types are separate vocabularies. `content`, `design` and `infra` are labels, not commit types.

## Subagent Storage in Claude Code

| Type    | Path                | Scope                |
| ------- | ------------------- | -------------------- |
| Project | `.claude/agents/`   | Current project only |
| Global  | `~/.claude/agents/` | All projects         |

Project subagents take precedence over global ones with the same name.

## Self Improvement

If you make a mistake or the User has to correct you on something: update this CLAUDE.md so you don't make that mistake again.
