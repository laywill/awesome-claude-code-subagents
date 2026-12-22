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

Manages database backup schedules, verifies backup integrity through test restores, and performs production restores when needed. Handles point-in-time recovery, cross-region backup replication, and backup retention policies.

**Use when:** Setting up automated backups, verifying backup integrity before a risky operation, or performing a production database restore.

### [**data-migrator**](data-migrator.md) — Run data migrations against production databases

Executes data migrations on production databases — schema changes, data transformations, and large-scale data moves. Implements zero-downtime migration patterns (expand/contract, dual-write, shadow tables).

**Use when:** Applying a migration to production that involves significant data transformation, large-volume data moves, or high-risk schema changes.

### [**deployer**](deployer.md) — Deployment execution with pre/post checks

Executes deployments to staging or production environments with validation. Runs pre-deployment checks (health, configuration, dependencies), performs the deployment, and validates post-deployment with smoke tests and health checks, rolling back when validation fails.

**Use when:** You need a straightforward deployment to a target environment with built-in checks and validation.

### [**incident-responder**](incident-responder.md) — Triage and respond to production incidents

Leads structured incident response — establishing severity, coordinating response, updating stakeholders, executing mitigation steps, and conducting post-incident reviews. Follows ICS/ITIL frameworks.

**Use when:** A production incident requires coordinated response, stakeholder communication, and structured mitigation execution.

### [**retention-policy-enforcer**](retention-policy-enforcer.md) — Apply data retention and deletion policies

Implements and executes data retention and deletion policies in compliance with GDPR, CCPA, HIPAA, and internal data governance requirements. Manages scheduled deletion jobs and deletion verification.

**Use when:** Implementing a data retention policy, responding to GDPR right-to-erasure requests, or setting up automated data lifecycle management.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Deploy code with validation and health checks | **deployer** | Best for straightforward, atomic deployments |
| Respond to a production incident | **incident-responder** | Triage, coordination, stakeholder comms |
| Run a production data migration | **data-migrator** | Zero-downtime patterns, large-volume transforms |
| Set up or verify backups | **backup-restore-manager** | Scheduling, integrity verification, restore procedures |
| Restore from backup | **backup-restore-manager** | Point-in-time recovery, cross-region restore |
| Enforce GDPR/CCPA deletion policies | **retention-policy-enforcer** | Scheduled deletion, compliance verification |

## Getting Started

> **There is no undo for data deletion. Treat every data operation here as irreversible until proven otherwise.**

1. **Test in staging first** — Validate the deployment workflow, or the data operation against production-like data, in staging before production.
2. **Backup before anything** — Use **backup-restore-manager** to verify a tested backup exists before any production data operation.
3. **Have a rollback plan** — Before any production change, know exactly how to reverse it, and check that your backup state makes that feasible.
4. **Use zero-downtime patterns** — **data-migrator** uses expand/contract or dual-write patterns; never lock tables on a live database.
5. **Follow your runbooks** — During incidents use your team's runbooks and keep stakeholders informed, then record what you learned in a post-incident review.
