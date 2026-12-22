# Research & Discovery Subagents

Research & Discovery subagents help you navigate complexity, evaluate options, and make informed decisions by gathering, analysing, and synthesising information. From market opportunities to trends, competitors and datasets, this agent excel at turning raw information into actionable insights—without making changes to your systems or code.

**Risk Tier: 🟢 Tier 1 — Low** — Read-only analysis with no system, code, or infrastructure changes; findings are advisory.

## When to Use Research & Discovery Agents

Use these subagents when you need to:
- **Research market opportunities** — Analyse trends, size opportunities, and evaluate competitive landscapes
- **Gather structured information** — Conduct deep research on datasets, data sources, and external information
- **Make informed decisions** — Synthesise findings into clear recommendations and trade-off analyses

Searching and mapping a codebase is not on this list. Claude Code's built-in `Explore` agent does that, is always available, and runs lean: it skips CLAUDE.md and the git status snapshot, and no custom agent can skip the latter. Ask Claude to explore the code, or name `Explore` directly.

## Available Subagents

### [**research-analyst**](research-analyst.md) — Conduct structured research
Conducts systematic research, from targeted fact-finding to deep investigations: plans the search, goes to primary sources, triangulates findings, and produces reports with citations and recommendations.

**Use when:** You need a deep investigation into a specific topic with well-organised findings and clear recommendations.

## Quick Selection Guide

| Task | Subagent | Notes |
|------|----------|-------|
| Understand a new codebase before integrating or refactoring | built-in **Explore** | Ships with Claude Code; not part of this plugin |
| Map competitors and market positioning | **research-analyst** | Competitor set including substitutes, feature and pricing benchmarks |
| Find suitable datasets for a data project | **research-analyst** | Provenance, licence and fitness-for-use; it does not run the analysis itself |
| Understand market size and opportunity | **research-analyst** | TAM/SAM/SOM sized top-down and bottom-up, segmentation |
| Find specific facts, documents or sources | **research-analyst** | Targeted search with sources cited; for code search use built-in Explore |
| Track emerging technologies or market shifts | **research-analyst** | Separates signals from trends; scenarios with leading indicators |

## Getting Started

1. **Identify your question** — Is it about code understanding, market opportunity, trends, or fact-finding? This guides your agent choice.
2. **Choose your agent** — Use the Quick Selection Guide to find the right fit, or combine agents for complex questions.
3. **Provide context** — Share your constraints (tech stack, timeline, budget, performance requirements) so the agent can tailor its research.
4. **Review findings** — Research & Discovery agents produce analysis and recommendations; decide how to act on them with other agent types.
5. **Follow up** — Use findings to inform decisions with product managers, architects, or engineers working on implementation.
