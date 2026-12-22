# Production Operations & Observability Subagents

Production Operations & Observability subagents respond to production incidents, triaging and containing them from logs and metrics. Every action in this category has immediate impact on live users — proceed with care, escalate when uncertain, and always have rollback plans ready.

**Risk Tier: ⛔ Tier 5 — Critical** — Direct impact on live users and production systems. Changes to production configurations, incident response actions, and database operations are often irreversible in real time. Maximum caution required.

## When to Use Production Operations Agents

Use these subagents when you need to:
- **Respond to incidents** — Triage, investigate, and resolve production outages

## Available Subagents

### [**incident-responder**](incident-responder.md) — Triage and respond to production incidents
Leads structured incident response — establishing severity, coordinating response, updating stakeholders, executing mitigation steps, and conducting post-incident reviews. Follows ICS/ITIL frameworks.

**Use when:** A production incident requires coordinated response, stakeholder communication, and structured mitigation execution.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Respond to a production incident | **incident-responder** | Triage, coordination, stakeholder comms |

## Getting Started

> **These agents operate on production systems with live user impact. Always confirm the blast radius before taking any action.**

1. **Declare incidents clearly** — Use **incident-responder** to establish a clear incident structure before taking action; ad-hoc responses cause confusion.
2. **Have rollback plans ready** — Before any production change, know exactly how to reverse it.
3. **Communicate proactively** — Keep stakeholders informed during incidents; silence is worse than bad news.
4. **Follow runbooks** — Use your team's runbooks during incidents rather than improvising.
5. **Conduct post-incident reviews** — Every significant incident should result in documented learnings and reliability improvements.
