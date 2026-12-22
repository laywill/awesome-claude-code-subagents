# Security & Secrets Subagents

Security & Secrets subagents rotate credentials. These agents touch cloud resources, credentials, and security boundaries — mistakes can expose sensitive data, lock out systems, or create security gaps. Always work in non-production environments first, and ensure proper authorisation before running penetration tests.

**Risk Tier: 🔴 Tier 4 — High** — Manages credentials, access policies, and security configurations affecting shared systems. Never rotate production credentials without a tested rollback plan.

## When to Use Security & Secrets Agents

Use these subagents when you need to:
- **Manage credentials** — Rotate API keys, tokens, and certificates safely

## Available Subagents

### [**secret-rotator**](secret-rotator.md) — Rotate credentials safely
Safely rotates API keys, database passwords, tokens, and other credentials — updating all dependent systems, verifying the new credentials work, and revoking the old ones. Prevents credential rotation outages.

**Use when:** Rotating credentials as part of regular security hygiene, after a suspected credential exposure, or implementing automated rotation.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Rotate credentials safely | **secret-rotator** | Zero-downtime rotation with verification |

## Getting Started

> **Security agents work on real systems — proceed with care.**

1. **Rotate credentials safely** — Always use **secret-rotator** for credential rotation; never just delete old credentials before updating all dependents.
2. **Log all security changes** — Security configuration changes should always be in version control and review-tracked.
