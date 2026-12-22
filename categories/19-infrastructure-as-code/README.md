# Infrastructure as Code Subagents

Infrastructure as Code subagents change live infrastructure through Terraform, Kubernetes and Windows infrastructure tooling. These agents define real cloud resources that incur costs and affect team infrastructure when applied. Always review `plan`/`dry-run` output before applying changes, and test in non-production environments first.

**Risk Tier: 🔴 Tier 4 — High** — Authors cloud infrastructure definitions that affect shared resources and may incur costs when applied. Always review plans before applying; use separate environments for testing.

## When to Use Infrastructure as Code Agents

Use these subagents when you need to:
- **Provision cloud resources** — Define AWS, Azure, or GCP infrastructure as Terraform
- **Manage Kubernetes** — Apply manifests and cluster configuration changes
- **Manage Windows infrastructure** — Configure Windows Server and Active Directory

## Available Subagents

### [**kubernetes-specialist**](kubernetes-specialist.md) — Kubernetes manifests and cluster configuration
Authors and manages Kubernetes manifests — Deployments, Services, ConfigMaps, RBAC, NetworkPolicies, HPA, and custom resources. Handles cluster configuration and operator deployment.

**Use when:** Deploying applications to Kubernetes, configuring cluster policies, or troubleshooting Kubernetes workloads.

### [**terraform-engineer**](terraform-engineer.md) — Write Terraform modules and configurations
Authors Terraform modules, provider configurations, state management setups, and workspace strategies. Works across all major cloud providers and third-party Terraform providers.

**Use when:** Managing infrastructure with Terraform — from single-resource configurations to complex multi-module, multi-environment setups.

### [**windows-infra-admin**](windows-infra-admin.md) — Windows Server and Active Directory
Configures Windows Server infrastructure — Active Directory, Group Policy, RSAT management, Windows services, and IIS. Automates administration with PowerShell and DSC.

**Use when:** Managing Windows Server environments, configuring Active Directory, or automating Windows infrastructure tasks.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Terraform modules and state | **terraform-engineer** | All providers, modules, workspace strategy |
| Kubernetes manifests and RBAC | **kubernetes-specialist** | Deployments, Services, NetworkPolicies, HPA |
| Windows Server / Active Directory | **windows-infra-admin** | PowerShell automation, GPO, AD management |

## Getting Started

> **Always run `plan` before `apply`.** Review Terraform plans and kubectl dry-runs before making any changes to cloud resources.

1. **Test in a separate environment first** — Use a dev or staging account/namespace before applying to production.
2. **Version control all IaC** — Every infrastructure change should go through code review in git.
3. **Use remote state** — Configure Terraform remote state (S3, GCS, Azure Blob) for team collaboration.
4. **Apply least privilege** — Ensure IaC roles have minimum necessary permissions.
5. **Review cost before provisioning** — Check resource costs before creating cloud resources, especially databases, load balancers, and compute instances.
