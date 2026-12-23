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

Audits web and native mobile UI code against WCAG 2.2 AA. Runs axe, pa11y or Lighthouse where installed, then reads the code for what scanners can't decide: ARIA misuse, keyboard and focus handling, contrast computed from the CSS, forms, dialogs and live regions. Each failure is tied to a success criterion and a `file:line`, and checks that need a screen reader are returned as manual test steps.

**Use when:** Before shipping UI changes, during accessibility audits, or when you need to understand your a11y posture.

### [**code-reviewer**](code-reviewer.md) — Review PRs and diffs for quality

Reviews a diff, PR or set of files from a fresh context, reading around the change and tracing its callers. Covers correctness and failure modes, missing or hollow tests, API and compatibility breaks, performance with a stated mechanism, and, for changes that cross module boundaries, design: dependency direction, data ownership and reversibility. It proposes fixes but edits nothing.

**Use when:** You want a thorough review before merging a PR, or feedback on a change without a human reviewer available.

### [**dependency-auditor**](dependency-auditor.md) — Audit dependencies for security and supply-chain risk

Runs the ecosystem's vulnerability scanner against the lockfiles, then checks whether each advisory is reachable and exploited, which packages are deprecated, yanked or abandoned, and where supply-chain risk sits: typosquatting, dependency confusion, lockfile integrity, install scripts. Also reports unused and duplicate packages, and returns an ordered upgrade plan for `dependency-upgrader` or the caller.

**Use when:** Before a release, after a `npm audit` / `pip-audit` alert, or as part of regular security hygiene.

### [**license-auditor**](license-auditor.md) — Audit licence compliance by distribution model

Works out what the project's distribution model (SaaS, shipped binary, container image, mobile app, published package, firmware) obliges it to do under every licence it contains, including vendored code, copied snippets and assets, then checks the repository and its build outputs against it. Returns an obligation matrix with evidence per row, and flags questions such as fair use for legal review without deciding them.

**Use when:** Before a first release or a change in how the software ships, when adding vendored or copied code, or when preparing third-party notices or an SBOM.

### [**research-analyst**](research-analyst.md) — Conduct structured research

Conducts systematic research, from targeted fact-finding to deep investigations: plans the search, goes to primary sources, triangulates findings, and produces reports with citations and recommendations. Also evaluates candidate technologies and frameworks against your requirements in a weighted matrix with a sensitivity check.

**Use when:** You need a deep investigation into a specific topic with well-organised findings and clear recommendations.

### [**security-auditor**](security-auditor.md) — Identify security vulnerabilities

Traces attacker-controlled input to its sinks and reviews authentication and authorisation per endpoint, then secrets, infrastructure as code, CI workflows, IAM and RBAC policies for escalation paths, and Active Directory exports. Runs semgrep, gitleaks and checkov where installed and, when a framework is named, maps controls to evidence. Findings carry severity, confidence and a fix; it runs no active tests.

**Use when:** Before shipping security-sensitive features, during security reviews, or as part of a shift-left security practice.

## Quick Selection Guide

| Task | Subagent | Notes |
| ---- | -------- | ----- |
| Pre-merge code review | **code-reviewer** | Correctness, tests, compatibility, performance, design |
| Find security vulnerabilities | **security-auditor** | Injection, authz, secrets, IaC, CI, IAM, Active Directory |
| Check package CVEs | **dependency-auditor** | Reachable advisories, deprecated deps, supply-chain risk |
| Check licence compliance | **license-auditor** | Obligations by distribution model, NOTICE, copyleft, SBOM |
| Audit WCAG/a11y compliance | **accessibility-tester** | WCAG 2.2 AA, ARIA, keyboard, colour contrast |
| Understand a new codebase before integrating or refactoring | built-in **Explore** | Ships with Claude Code; not part of this plugin |
| Map competitors and market positioning | **research-analyst** | Competitor set including substitutes, feature and pricing benchmarks |
| Find suitable datasets for a data project | **research-analyst** | Provenance, licence and fitness-for-use; it does not run the analysis itself |
| Understand market size and opportunity | **research-analyst** | TAM/SAM/SOM sized top-down and bottom-up, segmentation |
| Find specific facts, documents or sources | **research-analyst** | Targeted search with sources cited; for code search use built-in Explore |
| Choose between frameworks, libraries or tools | **research-analyst** | Weighted matrix against your requirements, sensitivity check, cited evidence |
| Track emerging technologies or market shifts | **research-analyst** | Separates signals from trends; scenarios with leading indicators |

## Getting Started

1. **Pick your focus area** — Security, code quality, dependencies, licences, accessibility, or an external research question; use the Quick Selection Guide to find your agent.
2. **Provide the right context** — Share the relevant code files, PR diffs, package manifest, or the constraints behind a research question.
3. **Combine for completeness** — Run several review agents in parallel for a thorough pre-release check.
4. **Act on findings** — Fix issues yourself or hand them to an agent that changes code, such as **debugger** in the test-and-debug plugin.
