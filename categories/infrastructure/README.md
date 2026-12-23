# Infrastructure Subagents

**Plugin:** `laywill-infrastructure`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-infrastructure@laywill-subagents
```

Infrastructure subagents change live infrastructure through Terraform, Kubernetes and Windows Server tooling, and rotate the secrets and credentials that infrastructure depends on. Their commands act on real cloud accounts, clusters, directories and secret stores, which incur costs and affect shared systems. Review `plan` and dry-run output before applying, and test in non-production environments first.

## When to Use Infrastructure Agents

Use these subagents when you need to:

- **Provision cloud resources** — Define AWS, Azure, or GCP infrastructure as Terraform
- **Manage Kubernetes** — Apply manifests and cluster configuration changes
- **Manage Windows infrastructure** — Configure Windows Server and Active Directory
- **Manage credentials** — Rotate API keys, tokens, and certificates safely

## Available Subagents

### [**kubernetes-specialist**](kubernetes-specialist.md) — Kubernetes manifests and cluster configuration

Authors and manages Kubernetes manifests — Deployments, Services, ConfigMaps, RBAC, NetworkPolicies, HPA, and custom resources. Handles cluster configuration and operator deployment.

**Use when:** Deploying applications to Kubernetes, configuring cluster policies, or troubleshooting Kubernetes workloads.

### [**secret-rotator**](secret-rotator.md) — Rotate credentials safely

Safely rotates API keys, database passwords, tokens, and other credentials — updating all dependent systems, verifying the new credentials work, and revoking the old ones. Prevents credential rotation outages.

**Use when:** Rotating credentials as part of regular security hygiene, after a suspected credential exposure, or implementing automated rotation.

### [**terraform-engineer**](terraform-engineer.md) — Write Terraform modules and configurations

Authors Terraform modules, provider configurations, state management setups, and workspace strategies. Works across all major cloud providers and third-party Terraform providers.

**Use when:** Managing infrastructure with Terraform — from single-resource configurations to complex multi-module, multi-environment setups.

### [**windows-infra-admin**](windows-infra-admin.md) — Windows Server and Active Directory

Configures Windows Server infrastructure — Active Directory, Group Policy, RSAT management, Windows services, and IIS. Automates administration with PowerShell and DSC.

**Use when:** Managing Windows Server environments, configuring Active Directory, or automating Windows infrastructure tasks.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Terraform modules and state | **terraform-engineer** | All providers, modules, workspace strategy |
| Kubernetes manifests and RBAC | **kubernetes-specialist** | Deployments, Services, NetworkPolicies, HPA |
| Windows Server / Active Directory | **windows-infra-admin** | PowerShell automation, GPO, AD management |
| Rotate credentials safely | **secret-rotator** | Zero-downtime rotation with verification |

## Getting Started

> **Always run `plan` before `apply`.** Review Terraform plans and kubectl dry-runs before making any changes to cloud resources.

1. **Test in a separate environment first** — Use a dev or staging account or namespace before applying to production.
2. **Version control all IaC** — Every infrastructure change should go through code review in git.
3. **Use remote state** — Configure Terraform remote state (S3, GCS, Azure Blob) for team collaboration.
4. **Apply least privilege** — Ensure IaC roles have minimum necessary permissions.
5. **Rotate before you revoke** — Use **secret-rotator** so every dependent system has the new credential before the old one is revoked.
