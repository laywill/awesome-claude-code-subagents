# Infrastructure Subagents

**Plugin:** `laywill-infrastructure`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-infrastructure@laywill-subagents
```

Infrastructure subagents change live infrastructure through Terraform, Kubernetes and Windows Server tooling, and rotate the secrets and credentials that infrastructure depends on. Their commands act on real cloud accounts, clusters, directories and secret stores, which incur costs and affect shared systems. Review `plan` and dry-run output before applying, and test in non-production environments first.

## When to Use Infrastructure Agents

Use these subagents when you need to:

- **Provision cloud resources** — Change AWS, Azure, or GCP infrastructure with Terraform, CloudFormation or Bicep
- **Manage Kubernetes** — Apply manifests, Helm releases and cluster configuration changes
- **Manage Windows infrastructure** — Configure Windows Server, Active Directory and Microsoft 365
- **Manage credentials** — Rotate API keys, secrets, and certificates safely

## Available Subagents

### [**kubernetes-specialist**](kubernetes-specialist.md) — Kubernetes and Helm changes on live clusters

Changes live clusters through kubectl, Helm and GitOps tooling: manifests, charts and releases, RBAC, NetworkPolicy, HPA, rollouts and node maintenance. Checks the context, then reads a server-side dry-run and diff before every apply.

**Use when:** Deploying applications to Kubernetes, writing or upgrading Helm charts and releases, configuring cluster policies, or troubleshooting Kubernetes workloads.

### [**secret-rotator**](secret-rotator.md) — Rotate credentials and certificates

Rotates API keys, database passwords, Vault, Secrets Manager and Key Vault secrets, and TLS certificates. Maps every consumer, runs a dual-active window, verifies each consumer, and revokes the old credential only afterwards.

**Use when:** Rotating credentials or certificates as part of regular hygiene, after a suspected exposure, or setting up automated rotation.

### [**terraform-engineer**](terraform-engineer.md) — Terraform, CloudFormation and Bicep

Plans and applies Terraform, CloudFormation/SAM and Bicep changes: modules, remote state, imports, change sets and what-if review. Surfaces every delete and replacement of a stateful resource before anything is applied.

**Use when:** Managing cloud infrastructure with Terraform, CloudFormation or Bicep, from a single resource to multi-module, multi-environment setups.

### [**windows-infra-admin**](windows-infra-admin.md) — Windows Server, Active Directory and Microsoft 365

Administers Windows Server, Active Directory, DNS, DHCP and Group Policy, Microsoft 365 through Graph and Exchange Online, and PowerShell hardening. Exports affected objects and runs -WhatIf before every change.

**Use when:** Managing Windows Server environments, changing Active Directory, DNS or Group Policy, administering Microsoft 365, or hardening PowerShell.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Terraform, CloudFormation, Bicep | **terraform-engineer** | Modules, state, change sets, what-if |
| Kubernetes and Helm | **kubernetes-specialist** | Manifests, charts, RBAC, NetworkPolicy, rollouts |
| Windows Server, AD, Microsoft 365 | **windows-infra-admin** | PowerShell, GPO, DNS, Graph, hardening |
| Rotate credentials and certificates | **secret-rotator** | Dual-active rotation with consumer verification |

## Getting Started

> **Always run `plan` before `apply`.** Review Terraform plans and kubectl dry-runs before making any changes to cloud resources.

1. **Test in a separate environment first** — Use a dev or staging account or namespace before applying to production.
2. **Version control all IaC** — Every infrastructure change should go through code review in git.
3. **Use remote state** — Configure Terraform remote state (S3, GCS, Azure Blob) for team collaboration.
4. **Apply least privilege** — Ensure IaC roles have minimum necessary permissions.
5. **Rotate before you revoke** — Use **secret-rotator** so every dependent system has the new credential before the old one is revoked.
