# Planning & Estimation Subagents

Planning & Estimation subagents keep project plans and tracker state current, reading and updating issues and boards so that plans match what the team is doing. These agents produce plans and recommendations — they never write implementation code or modify infrastructure.

**Risk Tier: 🟢 Tier 1 — Low** — Produces plans, estimates, and risk assessments only; no code or infrastructure changes.

## When to Use Planning & Estimation Agents

Use these subagents when you need to:

## Available Subagents

### [**project-manager**](project-manager.md) — Plan projects and track progress
Creates project plans with milestones, dependencies, and resource allocations. Tracks progress, identifies blockers, and manages scope changes to keep projects on schedule.

**Use when:** Managing a medium-to-large project with multiple workstreams and dependencies that need active coordination.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Manage a multi-workstream project | **project-manager** | Milestones, dependencies, resource allocation |

## Getting Started

1. **Define your goal** — Is it a long-running project with several workstreams and external tracker state to keep current?
2. **Provide context** — Share requirements, tech stack, team size, and constraints so estimates and plans are realistic.
3. **Use outputs as inputs** — Task breakdowns feed sprint planning; release plans feed deployment agents.
4. **Iterate** — Plans change; re-run planning agents as requirements evolve to keep plans current.
