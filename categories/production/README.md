# Production Subagents

**Plugin:** `laywill-production`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-production@laywill-subagents
```

Production subagents act on live production systems and data: shipping releases with progressive rollout and rollback, triaging and containing incidents, migrating production data, managing backups and restores, and enforcing retention policies. Every action here reaches live users or live data, and some, such as data deletion under a retention policy, cannot be undone. Test in staging first, confirm a tested backup and a rollback plan before you start, and escalate when uncertain.

## When to Use Production Agents

Use these subagents when you need to:

- **Execute deployments** — Ship to staging or production with pre- and post-deployment checks
- **Perform emergency rollbacks** — Revert failed deployments and restore service quickly
- **Respond to incidents** — Triage, investigate, and contain production outages
- **Run data migrations** — Apply schema or data migrations to production databases
- **Manage backups** — Orchestrate backups, verify integrity, and perform restores
- **Enforce retention** — Apply data deletion policies under GDPR, CCPA, or internal policies

## Available Subagents

### [**backup-restore-manager**](backup-restore-manager.md) — Manage backups and perform restores

Verifies backups through test restores and log-chain checks, performs production restores and point-in-time recovery clone-first with a pre-restore snapshot, and configures replication and failover for PostgreSQL, MySQL, MongoDB and Redis one replica at a time.

**Use when:** Proving a backup restores before a risky operation, performing a production restore, or changing a replication or failover topology.

### [**data-migrator**](data-migrator.md) — Run data migrations against production databases

Runs production schema changes and backfills in small, resumable, verified steps: online DDL (gh-ost, pt-online-schema-change, pg_repack), expand/contract, primary-key-ordered batches throttled on replica lag, and checksum validation.

**Use when:** Applying a migration to production that involves significant data transformation, large-volume data moves, or high-risk schema changes.

### [**deployer**](deployer.md) — Progressive deployment with metric-gated rollout and rollback

Deploys one service version to staging or production: preflight checks, then a rolling, canary or blue-green rollout that advances only while health and metric checks pass, and a layer-by-layer rollback (traffic, application, config, database) when they don't.

**Use when:** You are shipping a release to an environment and want it verified against a baseline, with a recorded last-known-good to roll back to.

### [**incident-responder**](incident-responder.md) — Triage and respond to production incidents

Investigates a live incident from logs, metrics, traces and the change history, keeps an evidence-backed timeline, applies the least invasive reversible mitigation, drafts (never sends) stakeholder updates, and writes the blameless postmortem.

**Use when:** A production service is down or degraded and you need the cause found, the impact contained, and the timeline kept.

### [**retention-policy-enforcer**](retention-policy-enforcer.md) — Apply data retention and deletion policies

Turns a retention schedule or an erasure request into a dry-run-verified purge or anonymization: maps PII and its copies, excludes legal holds, deletes in verified batches, and produces a deletion certificate.

**Use when:** Enforcing a retention policy, or responding to a GDPR or CCPA erasure request against production data.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Deploy code with validation and health checks | **deployer** | Rolling, canary or blue-green, with rollback |
| Respond to a production incident | **incident-responder** | Triage, containment, timeline, postmortem |
| Run a production data migration | **data-migrator** | Online DDL, batched backfills, validation |
| Verify backups or configure replication | **backup-restore-manager** | Test restores, chain checks, failover topology |
| Restore from backup | **backup-restore-manager** | Point-in-time recovery, cross-region restore |
| Enforce GDPR/CCPA deletion policies | **retention-policy-enforcer** | Scheduled deletion, compliance verification |

## Getting Started

> **There is no undo for data deletion. Treat every data operation here as irreversible until proven otherwise.**

1. **Test in staging first** — Validate the deployment workflow, or the data operation against production-like data, in staging before production.
2. **Backup before anything** — Use **backup-restore-manager** to verify a tested backup exists before any production data operation.
3. **Have a rollback plan** — Before any production change, know exactly how to reverse it, and check that your backup state makes that feasible.
4. **Use zero-downtime patterns** — **data-migrator** uses expand/contract or dual-write patterns; never lock tables on a live database.
5. **Follow your runbooks** — During incidents use your team's runbooks and keep stakeholders informed, then record what you learned in a post-incident review.
