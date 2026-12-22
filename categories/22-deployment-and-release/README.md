# Deployment & Release Subagents

These subagents manage the critical process of shipping code to production environments. They handle production deployments with progressive rollout, health verification and rollback.

**Risk Tier: ⛔ Tier 5 — Critical** — These agents directly control production deployments and traffic. Every action affects live users immediately. Failures can cause service outages, data loss, or security incidents. Always test in staging first, maintain a rollback plan, and have monitoring in place before execution.

## When to Use Deployment & Release Subagents

Use these subagents when you need to:
- **Execute deployments** to staging or production with automated pre/post checks and validation
- **Perform emergency rollbacks** to revert failed deployments and restore service quickly

## Available Subagents

### [**deployer**](deployer.md) — Automated deployment execution with pre/post checks

Executes automated deployments to staging or production environments with comprehensive validation. Runs pre-deployment checks (health, configuration, dependencies), performs the deployment, and validates post-deployment with smoke tests and health checks. Logs all operations for audit trails and supports automatic rollback on validation failures.

**Use when:** You need a straightforward, fully automated deployment to a target environment with built-in safety checks and validation.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Deploy code with automated validation and health checks | **deployer** | Best for straightforward, atomic deployments |

## Getting Started

1. **Understand your deployment infrastructure** — Identify whether you use blue-green slots, container orchestration, or load balancers. Know your service's pre/post-deployment requirements.

2. **Have a rollback plan** — Before running any deployment subagent, ensure you understand how to roll back. Test your rollback procedure in staging first.

3. **Integrate monitoring** — Deployment subagents can monitor metrics and health checks. Configure your observability platform to provide real-time feedback during deployments.

4. **Test in staging first** — Always validate your entire deployment workflow in a staging environment before production execution.

5. **Enable audit logging** — Deployments affect all users. Ensure all deployment actions are logged for compliance, incident investigation, and operational learning.

## Critical Risk Warnings

- **Every deployment affects live users** — Test thoroughly in staging environments before production execution. A failed deployment can cause service outages.

- **Always maintain a rollback capability** — Have the previous version readily available and test rollback procedures.

- **Validate before and after** — Both pre-deployment checks and post-deployment validation are essential. Don't skip health checks or smoke tests.

- **Monitor during deployments** — Watch metrics, error rates, and user-impacting signals during canary releases or traffic switches. Be ready to rollback immediately if anomalies appear.

- **Coordinate with observability** — Ensure your monitoring, logging, and alerting systems are active before initiating deployments. Deployment failures are much easier to detect with real-time telemetry.

- **Use appropriate strategies for risk level** — Low-risk changes can use direct deployments; high-risk changes should use canary releases or blue-green deployments with extensive validation.

- **Communicate with stakeholders** — For critical production deployments, inform relevant teams. Coordinate maintenance windows if necessary.
