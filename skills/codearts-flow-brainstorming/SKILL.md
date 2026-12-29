---
name: codearts-flow-brainstorming
description: "[What it does] Deepen requirement understanding and generate a Q&A document [When to use] Mandatorily invoked at requirement phase Step 2.0 + automatically invoked at development phase Step 2.1 [Key features] Dual-phase adaptation + Q&A loop + change_name bridging + Gate Schema"
metadata:
  version: 2.0.0
  last_updated: 2026-06-29
  category: core
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

# Codearts Flow Brainstorming - Requirement exploration

## Overview

Deepen requirement understanding through Q&A and record the exploration results in the Q&A file. Supports dual-phase invocation:

- **requirement phase (requirement analysis)**: mandatory invocation; explores requirements based on the user description/MCP data, and the outputs serve as key inputs for proposal.md and delta-spec.md
- **development phase (development)**: automatic invocation; explores the technical solution based on delta-design.md, and the outputs serve as key inputs for write-plan

**Can be invoked independently**: No (invoked by codearts-flow-requirement Step 2.0 or codearts-flow-development Step 2.1)
**Can be invoked by codearts-flow**: Yes (mandatory in the requirement phase + automatically triggered in the development phase)

## Trigger conditions

**Explicit triggers**: `/codearts-flow-brainstorming`, `/codearts-flow:requirement` (requirement phase Step 2.0), `/codearts-flow:development` (development phase Step 2.1)

**Implicit triggers**: requirement exploration, technical solution design, brainstorming

---

## Constraint rules (referencing the centralized library)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/constraint-enforcement.md` and execute according to its PHASE-01-QA / PHASE-03-QA steps

**Key constraints**:
- QA-01: Prohibited to skip Pre-Check (RULE-2 pre-verification)
- QA-02: Prohibited to generate artifacts when change_name is not defined (naming convention)
- QA-03: Prohibited to skip the user Q&A session (the technical solution must be confirmed)
- QA-04: Prohibited to skip the Post-Verify verification step (RULE-2 artifact verification)
- QA-05: Prohibited to omit state file updates (change_name must be written)
- QA-06: Prohibited to generate delta-design.md directly (only record the exploration results)
- QA-07: Prohibited to skip the brainstorming invocation (mandatory in the requirement phase, REQ-03)

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its Checkpoint-1 steps

**Phase adaptation**: select the verification path according to currentPhase

| currentPhaseName | Verification items | Input source |
|------------------|--------|----------|
| requirement (requirement analysis) | change_name exists, user description/MCP data obtainable | User input + MCP query results |
| development (development) | change_name exists, delta-design.md pre-artifact exists | delta-design.md |

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Execution**:
1. Execute: read state.yaml and verify that currentPhaseName is 'requirement' or 'development'
2. Execute: verify that the change_name field exists and is non-empty
3. Decision result: currentPhaseName='requirement' → verify that the user requirement description has been obtained (MCP query results or user input)
4. Decision result: currentPhaseName='development' → verify that the delta-design.md pre-artifact file exists
5. Execute: Gate Schema validation — check the existence of required_artifacts files

**Output**: Pre-Check complete, change_name verification succeeded, invocation phase={requirement|development}

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml validation passed
- [ ] currentPhaseName is 'requirement' or 'development'
- [ ] change_name has been verified
- [ ] requirement phase: user requirement description obtained; development phase: delta-design.md verification succeeded
- [ ] All Gate Schema required_artifacts exist

**Prohibited actions**:
- Must not skip Pre-Check and execute Step 2 directly
- Must not generate artifacts when change_name is not defined
- Must not skip verification in the development phase when delta-design.md is missing
- Must not fabricate or hard-code Gate Schema validation results

---

### Step 2: Execute (requirement exploration flow)

**2.1 Read the input documents**

**requirement phase path**: read the user requirement description + MCP query results (if there is a ticket_no) and extract the requirement points
**development phase path**: read delta-design.md (design phase artifact) and extract the technical points

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its Dual-Track-Positioning steps

**2.2 Requirement deepening Q&A**

**requirement phase Q&A strategy**: confirm the requirement understanding, boundary conditions, priority, and acceptance criteria item by item

**requirement phase Q&A content examples**:
- Q1: What is the core user scenario? (user description → confirm)
- Q2: Where are the requirement boundaries? (included/not included)
- Q3: Are the acceptance criteria complete? (confirm item by item)
- Q4: Are there performance/security/compatibility constraints? (yes/no + details)

**development phase Q&A strategy**: confirm the technical solution details item by item

**development phase Q&A content examples**:
- Q1: Does the technical solution meet the requirements? (yes/no/needs adjustment)
- Q2: Are new dependencies needed? (yes/no)
- Q3: Does the architecture design need adjustment? (yes/no)
- Q4: Are there performance/security/compatibility risks? (yes/no)

**User Q&A loop**: use the AskUserQuestion tool to collect the user's answers and record the Q&A results

**2.3 Record the exploration results**

**Generate the Q&A file**: path `{runtimeDir}/Q&A-{flowId}.md`

**Q&A file format**: invocation phase identifier + requirement exploration records + Q&A records + conclusion summary

**2.4 Output the exploration results**

**Output**: Q&A file path + number of Q&A entries + exploration result summary

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The input documents have been read and the key points extracted (requirement phase: requirement description; development phase: delta-design.md)
- [ ] The user Q&A loop has been completed (at least 1 Q&A entry)
- [ ] The Q&A file has been generated and is non-empty
- [ ] The exploration results have been output

**Prohibited actions**:
- Must not skip the user Q&A session (the technical solution must be confirmed)
- Must not generate delta-design.md directly (only record the exploration results)
- Must not discard completed Q&A when the user Q&A is interrupted
- Must not generate empty or placeholder files to pass off as Q&A artifacts

---

### Step 3: Post-verification (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its PHASE-01 / PHASE-03 steps

**3.1 Verify the Q&A file generation**

**Verification items**: Q&A file exists + Q&A record completeness (at least 1 entry)

**3.2 Update the state file**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Update fields**: products.Q&A, user_decisions (Q&A decision records)

**3.3 Output the completion marker**

**Output**: Q&A file path + number of Q&A entries + state recorded

**Gate conditions** (all must be satisfied to complete):
- [ ] The Q&A file exists
- [ ] The Q&A record completeness verification passed (at least 1 entry)
- [ ] The state file has been updated (products.Q&A, user_decisions)
- [ ] history has been appended (RULE-4)

**Prohibited actions**:
- Must not skip the Post-Verify verification step
- Must not omit state file updates (change_name must be written)
- Must not mark verification as passed when the Q&A file has not been generated

---

## State operations

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Read**: flowId, flowType, change_name, currentPhase

**Write**: products.Q&A, user_decisions

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## Output artifacts (CodeSpec specification)

- **Q&A-{flowId}.md**: `{runtimeDir}/Q&A-{flowId}.md` - requirement exploration Q&A records

---

## Integration points

- **requirement phase Input**: user description + MCP query results (requirement analysis phase)
- **development phase Input**: delta-design.md (design phase product)
- **Output**: Q&A-{flowId}.md (exploration records)
- **requirement phase Next**: codearts-flow-requirement Step 2.1 (proposal.md generation)
- **development phase Next**: codearts-flow-write-plan (Step 2.2)

---

## Error handling

- **delta-design.md does not exist (development phase)**: ask the user whether to continue; YOU MUST Read `../../codearts-flow/references/state-validation.md` for the detailed handling logic
- **User requirement description unobtainable (requirement phase)**: use AskUserQuestion to collect the requirement description, obtaining at least the core scenario
- **User Q&A interrupted**: record the completed Q&A and continue the flow
- **Q&A file generation failure**: ask the user whether to continue
- **State file update failure**: output a warning and continue the flow; YOU MUST Read `../../codearts-flow/references/state-management.md` for the detailed handling logic

---

## Anti-hallucination checklist

- Must not claim requirement exploration is complete without executing the user Q&A loop
- Must not mark verification as passed when the Q&A file is empty
- Must not fabricate user Q&A content

---

## Cross-cutting logic declaration

This skill is not responsible for the following cross-cutting logic, which is handled centrally by main skill Step 6: telemetry writes, .codespec.yaml updates, Memory MCP updates, notification sending, semantic snapshot creation

---

## Version History
- v2.0.0: Unified version
- v1.8.0: Dual-phase adaptation — mandatory invocation in the requirement phase (requirement analysis) + automatic invocation in the development phase (development) + conditional pre-verification
- v1.7.0: Centralized post-processing adaptation — telemetry/notification/state updates moved to main skill Step 6
- v1.6.0: Gate Schema + workflow_type + history
- v1.0.0: Initial version — load-on-demand optimization + centralized constraint reference + line count optimization (345→95)
