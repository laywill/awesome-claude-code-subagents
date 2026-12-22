---
name: list
description: "List all categories and agents in the subagent catalog. Use when user wants to see everything available or browse the full catalog."
---

# Subagent Catalog - List

Browse all available categories and agents from the awesome-claude-code-subagents catalog.

## Input: $ARGUMENTS

No arguments required.

## Instructions

### Step 1: Ensure cache is fresh

```bash
source ~/.claude/commands/subagent-catalog/config.sh
subagent_catalog_ensure_cache
```

### Step 2: Extract and display categories

Parse the catalog and display all categories with their agents:

```bash
# extract category headers and agent entries
grep -E "^### \[|^\- \[\*\*" "$SUBAGENT_CATALOG_CACHE_FILE"
```

### Step 3: Format output

Display as a scannable list:

```
## Subagent Catalog

### Review
accessibility-tester, code-reviewer, dependency-auditor, license-auditor, research-analyst, security-auditor

### Test and Debug
coverage-gap-filler, debugger, log-analyzer, regression-hunter, snapshot-updater

### Infrastructure
kubernetes-specialist, secret-rotator, terraform-engineer, windows-infra-admin

[...continue for every plugin...]
```

### Tips

- use `/subagent-catalog:search <query>` to filter by keyword
- use `/subagent-catalog:fetch <name>` to get full definition
