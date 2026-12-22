# Analysis & Review Subagents

Analysis & Review subagents audit existing code and systems, producing findings and recommendations without making any changes. They are your expert reviewers — catching security vulnerabilities, risky dependencies, licence obligations, accessibility violations, and quality gaps before they reach production. All agents in this category are read-only, making them safe to run at any point in your workflow.

**Risk Tier: 🟢 Tier 1 — Low** — Reads code and configurations only; produces findings and recommendations but makes no changes.

## When to Use Analysis & Review Agents

Use these subagents when you need to:
- **Review code quality** — Get expert feedback on PRs, diffs, or entire codebases
- **Find security issues** — Identify vulnerabilities, insecure patterns, and OWASP risks
- **Audit accessibility** — Check UI code against WCAG standards

## Available Subagents

### [**accessibility-tester**](accessibility-tester.md) — Audit UI code for WCAG compliance
Reviews UI components, HTML, and CSS for accessibility violations and WCAG 2.1/2.2 compliance. Identifies missing ARIA attributes, colour contrast failures, keyboard navigation issues, and screen reader compatibility problems.

**Use when:** Before shipping UI changes, during accessibility audits, or when you need to understand your a11y posture.

### [**code-reviewer**](code-reviewer.md) — Review PRs and diffs for quality
Provides comprehensive code review feedback covering correctness, style, maintainability, naming conventions, design patterns, and potential bugs. Mimics a senior engineer's PR review.

**Use when:** You want a thorough code review before merging a PR, or need feedback on a code change without a human reviewer available.

### [**dependency-auditor**](dependency-auditor.md) — Audit dependencies for security and supply-chain risk
Scans project dependencies for known CVEs, deprecated packages, and supply-chain risks. Produces a prioritised list of issues with remediation recommendations.

**Use when:** Before a release, after a `npm audit` / `pip-audit` alert, or as part of regular security hygiene.

### [**license-auditor**](license-auditor.md) — Audit licence compliance by distribution model
Works out what the project's distribution model (SaaS, shipped binary, container image, mobile app, published package, firmware) obliges it to do under every licence it contains, including vendored code, copied snippets and assets, then checks the repository and its build outputs against it. Returns an obligation matrix with evidence per row, and flags questions such as fair use for legal review without deciding them.

**Use when:** Before a first release or a change in how the software ships, when adding vendored or copied code, or when preparing third-party notices or an SBOM.

### [**security-auditor**](security-auditor.md) — Identify security vulnerabilities
Reviews code for security vulnerabilities including OWASP Top 10, injection attacks, authentication issues, secrets in code, and insecure cryptography. Produces findings with severity ratings and remediation guidance.

**Use when:** Before shipping security-sensitive features, during security reviews, or as part of a shift-left security practice.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Pre-merge code review | **code-reviewer** | Covers correctness, style, patterns, and maintainability |
| Find security vulnerabilities | **security-auditor** | OWASP Top 10, injection, auth issues |
| Check package CVEs | **dependency-auditor** | Supply-chain risk, deprecated deps |
| Check licence compliance | **license-auditor** | Obligations by distribution model, NOTICE, copyleft, SBOM |
| Audit WCAG/a11y compliance | **accessibility-tester** | WCAG 2.1/2.2, ARIA, colour contrast |

## Getting Started

1. **Pick your focus area** — Security, code quality, dependencies, licences, or accessibility; use the Quick Selection Guide to find your agent.
2. **Provide the right context** — Share the relevant code files, PR diffs, or package manifest as applicable.
3. **Combine for completeness** — Run multiple review agents in parallel for a thorough pre-release check.
4. **Act on findings** — Route issues to the appropriate Tier 2 agents (such as debugger) for remediation.
5. **Track over time** — Re-run regularly to measure improvement in code health and security posture.
