# Production Data Operations Subagents

Production Data Operations subagents perform direct operations on live production data — migrations, backups and restores, and retention enforcement. These operations often have irreversible consequences: a failed migration may corrupt live data, and retention enforcement permanently deletes records. This is the highest-risk category — use maximum caution, always backup first, and always test in a staging environment with production-like data.

**Risk Tier: ⛔ Tier 5 — Critical** — Direct operations on live production data with potentially irreversible consequences. Always backup first, test in staging, and have explicit rollback plans. Some actions (data deletion under GDPR) cannot be undone.

## When to Use Production Data Operations Agents

Use these subagents when you need to:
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

### [**retention-policy-enforcer**](retention-policy-enforcer.md) — Apply data retention and deletion policies
Implements and executes data retention and deletion policies in compliance with GDPR, CCPA, HIPAA, and internal data governance requirements. Manages scheduled deletion jobs, audit trails, and deletion verification.

**Use when:** Implementing a data retention policy, responding to GDPR right-to-erasure requests, or setting up automated data lifecycle management.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Set up or verify backups | **backup-restore-manager** | Scheduling, integrity verification, restore procedures |
| Restore from backup | **backup-restore-manager** | Point-in-time recovery, cross-region restore |
| Run a production data migration | **data-migrator** | Zero-downtime patterns, large-volume transforms |
| Enforce GDPR/CCPA deletion policies | **retention-policy-enforcer** | Automated deletion, audit trails, compliance verification |

## Getting Started

> **There is no undo for data deletion. Treat every operation here as irreversible until proven otherwise.**

1. **Backup before anything** — Always run **backup-restore-manager** to verify a tested backup exists before any production data operation.
2. **Test with production-like data in staging** — Use a production-like staging dataset and test operations there first.
3. **Use zero-downtime patterns** — **data-migrator** should always use expand/contract or dual-write patterns for production; never lock tables on a live database.
4. **Document everything** — Log all production data operations with timestamps, operators, and scope; this is critical for audit trails and incident recovery.
5. **Plan the rollback** — Before executing any operation, define exactly what rollback looks like and verify it's feasible given your backup state.
