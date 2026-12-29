---
name: codearts-flow-dry-run
description: L3e model validation — read-only Agent reasoning (walkthrough simulation) for workflow consistency, edge cases, and error handling paths
version: 2.0.0
---

# codearts-flow-dry-run

## Trigger
- `dry-run deep` CLI command
- `skill(name='codearts-flow-dry-run')` explicit invocation
- User asks to validate workflow consistency or dry-run a flow

## Overview
Read-only reasoning engine that validates workflow logic without executing any code. The Agent reads contracts, workflow templates, and skill definitions, then walks through phase transitions mentally to find inconsistencies, missing error handling, and edge cases.

**NOT simulated execution** — no code runs, no files are written, no MCP calls are made. This is structured review by reasoning.

## Steps

### Step 1: Determine scope
Read `args` parameter to determine validation scope:
- `scope=all` — validate all 4 workflow types
- `scope=requirement-dev` — validate specific workflow type
- `scope=bug-fix` — validate bug-fix workflow
- `scope=emergency-fix` — validate emergency-fix workflow
- `scope=quick-iteration` — validate quick-iteration workflow
- Default: `scope=all`

### Step 2: Load workflow templates
For each workflow type in scope:
1. Read `templates/workflow-templates/{type}.yaml`
2. Read all phase contracts from `tests/dry-run/l2_contract/contracts/{type}/`
3. Read relevant skill SKILL.md files referenced in the template

### Step 3: Validate phase transition consistency
For each workflow, verify:
1. **Chain integrity**: the output state of the current phase matches the input state of the next phase
   - `output_contract.state.currentPhase` of the current phase == `input_contract.state.currentPhase` of the next phase
   - `currentPhase` numeric values are consistent; also verify `currentPhaseName` if present
2. **Product handoff**: the output files of the current phase satisfy the input file requirements of the next phase
   - Every `input_contract.files[].path` in phase N+1 is produced by `output_contract.files[].path` in some prior phase
3. **Flow type consistency**: `auto_continue` chains are unbroken (no `ask_confirm` in the middle of an auto chain)
4. **Terminal phase**: Last phase has `next_phase: null` in transition_contract

### Step 4: Validate MCP call coverage
For each phase that declares `mcp_calls`:
1. Verify the MCP tool name matches a known tool (check against mock_registry.yaml)
2. Verify `required: true` calls have corresponding mock responses
3. Check that phases referencing MCP tools in their SKILL.md also declare them in contracts

### Step 5: Validate error handling paths
For each workflow, reason about:
1. **Skip-allowed phases**: If `skip_allowed: true`, what happens to downstream phases that depend on its products?
2. **MCP failure**: If a required MCP call fails, does the workflow have a recovery path?
3. **State corruption**: If state.yaml is manually edited, can the workflow recover?
4. **Missing products**: If a phase fails to generate a required product, does the next phase's gate catch it?

### Step 6: Validate cross-workflow consistency
1. **Shared skills**: Skills used in multiple workflows (e.g., codearts-flow-mr) should have consistent contracts
2. **State field naming**: `currentPhaseName` values should follow a consistent pattern within each workflow
3. **Product naming**: Same product type (e.g., test-report.md) should have consistent naming across workflows

### Step 7: Report findings
Output a structured report with:
- **PASS**: Validation checks that succeeded
- **WARN**: Potential issues that aren't blocking
- **FAIL**: Blocking inconsistencies that must be fixed

Format:
```
## Dry-Run Validation Report

### Workflow: {type}
| Check | Result | Detail |
|-------|--------|--------|
| Phase chain integrity | PASS | All 8 phases chain correctly |
| Product handoff | WARN | B2 source_code_changes not verifiable as file |
| ... | ... | ... |

### Summary
- PASS: X checks
- WARN: Y checks
- FAIL: Z checks
```

## State Operations
- **Read**: workflow templates, phase contracts, skill SKILL.md files, mock_registry.yaml
- **Write**: None (read-only)
- **Modify**: None

## Error Handling
- If a workflow template is missing, report FAIL and skip that workflow
- If a phase contract is missing, report FAIL for chain integrity
- If a skill SKILL.md is missing, report WARN (skill may not be installed)
- Never abort — always complete the full validation and report all findings

## Version History

- v2.0.0: Unified version
- v1.7.0: Initial version
