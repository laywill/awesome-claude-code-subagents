# Review Subagents

**Plugin:** `laywill-review`

```bash
claude plugin marketplace add laywill/awesome-claude-code-subagents
claude plugin install laywill-review@laywill-subagents
```

Review subagents examine code, dependencies, user interfaces and external sources, and hand back findings with the evidence behind each one. Their deliverable is a report, not a change: they catch security vulnerabilities, risky dependencies, licence obligations, accessibility violations and quality gaps before they reach production, and research questions that need primary sources and citations.

## When to Use Review Agents

Use these subagents when you need to:

- **Review code quality** — Get a fresh-eyes review of a PR, a diff, or a whole codebase
- **Find security issues** — Identify vulnerabilities, insecure patterns, and OWASP risks
- **Audit dependencies and licences** — Known CVEs, supply-chain risk, and what your distribution model obliges you to do
- **Audit accessibility** — Check UI code against WCAG
- **Research outside the codebase** — Markets, competitors, trends and datasets, with sources cited

Searching and mapping a codebase is not on this list. Claude Code's built-in `Explore` agent does that, is always available, and runs lean: it skips CLAUDE.md and the git status snapshot, and no custom agent can skip the latter. Ask Claude to explore the code, or name `Explore` directly.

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

### [**research-analyst**](research-analyst.md) — Conduct structured research

Conducts systematic research, from targeted fact-finding to deep investigations: plans the search, goes to primary sources, triangulates findings, and produces reports with citations and recommendations.

**Use when:** You need a deep investigation into a specific topic with well-organised findings and clear recommendations.

### [**security-auditor**](security-auditor.md) — Identify security vulnerabilities

Reviews code for security vulnerabilities including OWASP Top 10, injection attacks, authentication issues, secrets in code, and insecure cryptography. Produces findings with severity ratings and remediation guidance.

**Use when:** Before shipping security-sensitive features, during security reviews, or as part of a shift-left security practice.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Pre-merge code review | **code-reviewer** | Covers correctness, style, patterns, and maintainability |
| Find security vulnerabilities | **security-auditor** | OWASP Top 10, injection, auth issues |
| Check package CVEs | **dependency-auditor** | Supply-chain risk, deprecated deps |
| Check licence compliance | **license-auditor** | Obligations by distribution model, NOTICE, copyleft, SBOM |
| Audit WCAG/a11y compliance | **accessibility-tester** | WCAG 2.1/2.2, ARIA, colour contrast |
| Understand a new codebase before integrating or refactoring | built-in **Explore** | Ships with Claude Code; not part of this plugin |
| Map competitors and market positioning | **research-analyst** | Competitor set including substitutes, feature and pricing benchmarks |
| Find suitable datasets for a data project | **research-analyst** | Provenance, licence and fitness-for-use; it does not run the analysis itself |
| Understand market size and opportunity | **research-analyst** | TAM/SAM/SOM sized top-down and bottom-up, segmentation |
| Find specific facts, documents or sources | **research-analyst** | Targeted search with sources cited; for code search use built-in Explore |
| Track emerging technologies or market shifts | **research-analyst** | Separates signals from trends; scenarios with leading indicators |

## Getting Started

1. **Pick your focus area** — Security, code quality, dependencies, licences, accessibility, or an external research question; use the Quick Selection Guide to find your agent.
2. **Provide the right context** — Share the relevant code files, PR diffs, package manifest, or the constraints behind a research question.
3. **Combine for completeness** — Run several review agents in parallel for a thorough pre-release check.
4. **Act on findings** — Fix issues yourself or hand them to an agent that changes code, such as **debugger** in the test-and-debug plugin.
