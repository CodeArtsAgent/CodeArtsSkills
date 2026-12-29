---
name: codearts-flow-doc-init
description: "[What it does] Initialize the project's base document structure, generating delta + full artifacts [When to use] pre-init phase or when invoking document initialization independently [Key features] CodeWiki sync + CodeSpec skeleton + 9 core artifacts + SDD enhancement"
metadata:
  version: 2.0.0
  last_updated: 2026-06-29
  category: auxiliary
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

# Codearts Flow Doc Init - Document initialization

## Trigger conditions

**Explicit triggers**: `/codearts-flow-doc-init`, `/codearts-flow:doc-init`

**Implicit triggers**: document initialization, create project documents, initialize CodeSpec, generate a document skeleton

**Parameter options**: `--new`, `--existing`, `--change {change-name}`

---

## Constraint rules (referencing the centralized library)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/constraint-enforcement.md` and execute according to its PHASE-00 steps

**Key constraints**:
- INIT-01: ❌ Prohibited to skip Pre-Check (RULE-2 pre-verification)
- INIT-02: ❌ Prohibited to create directories without verifying the parent directory (naming convention)
- INIT-03: ❌ Prohibited to mark complete without verifying the 9 artifacts (RULE-2 artifact verification)
- INIT-04: ❌ Prohibited to skip the Post-Verify verification step (RULE-2 artifact verification)

**workflow_type has only the following allowed values**:
| Value | Description | Flow characteristics |
|-----|------|----------|
| requirement_dev | Requirement development | Full flow (CodeWiki sync or skeleton generation) |
| bug_fix | Bug fix | Full flow (CodeWiki sync or skeleton generation) |
| quick_iteration | Quick iteration | Simplified flow (skip CodeWiki sync; generate the skeleton directly) |
| emergency_fix | Emergency fix | Minimal flow (skip CodeWiki sync and full documents; create only the necessary delta artifacts) |

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its Checkpoint-1 steps

**Verification items**: project environment verification, parent directory permission verification, CodeSpec state detection

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Execution**:
1. Execute: read state.yaml and verify the project environment
2. Execute: verify the parent directory write permission
3. Execute: detect the CodeSpec state (whether .codespec.yaml already exists)
4. Execute: Gate Schema validation — check the existence of required_artifacts files

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] Project environment verification passed
- [ ] Parent directory permission verification passed
- [ ] CodeSpec state detected
- [ ] workflow_type confirmed (default requirement_dev when missing)
- [ ] Gate Schema required_artifacts verification complete

**Prohibited actions**:
- ❌ Must not skip Pre-Check and execute Step 2 directly
- ❌ Must not create directories when parent directory permissions have not been verified
- ❌ Must not use a workflow_type outside the 4 allowed values

---

### Step 2: CodeWiki sync or skeleton generation (YOU MUST)

**2.1 Ask the user to choose + CodeWiki sync**

**SDD enhancement**: YOU MUST Read `../../codearts-flow/references/sdd-enhancement.md` and execute according to its Section 5.1 steps

**User choice**: YOU MUST Read `references/doc-init-logic.md` and execute according to its Step-1.5 steps

**CodeWiki sync**: [blocked in commercial edition 2026-10-26] The internal Wiki product has no commercial counterpart; skip sync and generate the skeleton directly

**SDD enhancement initialization (optional)**:
1. Execute: detect whether the `codespec init` command is available
2. Decision result: available → prefer `codespec init` (supports both full and core modes), retaining the CodeWiki sync step and the dual-mode selection logic
3. Decision result: unavailable → fall back to manually creating directories (existing logic unchanged)

**2.2 Skeleton generation mode**

**Execution instruction**: YOU MUST Read `references/doc-init-logic.md` and execute according to its Step 2 steps

**Artifacts**: 3 directories + 2 full documents + 6 delta artifacts + 1 archive directory + 1 state file

**Skeleton generation logic**: skip CodeWiki sync when workflow_type is quick_iteration/emergency_fix

**Execution**:
1. Execute: ask the user to choose (CodeWiki sync or skeleton generation)
2. Decide: CodeWiki sync → execute sync; skeleton generation → read the templates
3. Execute: [SDD enhancement] detect the availability of `codespec init`; prefer it if available
4. Execute: generate 3 directories + 2 full documents + 6 delta artifacts + 1 archive directory + 1 state file

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The user's choice has been confirmed (CodeWiki sync or skeleton generation)
- [ ] CodeWiki sync has been completed (if applicable)
- [ ] Artifacts have been generated (3 directories + 2 full + 6 delta + 1 archive + 1 state)
- [ ] workflow_type adaptation has been correctly executed

**Prohibited actions**:
- ❌ Must not skip the user choice step
- ❌ Must not silently skip when CodeWiki sync fails (the user must be notified)
- ❌ Must not execute CodeWiki sync for quick_iteration/emergency_fix
- ❌ Must not omit any of the 9 core artifacts

---

### Step 3: Post-verification (BLOCKING)

**Execution instruction**: YOU MUST Read `references/doc-init-logic.md` and execute according to its Step 3 steps

**Verification items**: directory structure (3) + full documents (2) + delta artifacts (6) + archive directory (1) + state file (1) = 9

**Execution**:
1. Execute: verify that the 3 directories exist
2. Execute: verify that the 2 full documents are non-empty
3. Execute: verify that the 6 delta artifacts are non-empty
4. Execute: verify that the archive directory and state file exist
5. Decide: all 9 items pass → continue; any missing → rework Step 2

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] All 9 core artifacts exist
- [ ] Directory structure verification passed
- [ ] Full document verification passed
- [ ] Delta artifact verification passed

**Prohibited actions**:
- ❌ Must not skip the Post-Verify verification step
- ❌ Must not mark complete without verifying the 9 artifacts
- ❌ Must not enter Step 4 when verification fails

---

### Step 4: Update the state file (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Update fields**: currentPhase, currentPhaseName, products

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] Step 3 post-verification has passed
- [ ] currentPhase has been updated
- [ ] currentPhaseName has been updated
- [ ] products has been updated
- [ ] history has been appended (RULE-4)

**Prohibited actions**:
- ❌ Must not update the state file before Step 3 verification passes
- ❌ Must not omit state file updates
- ❌ Must not skip the history append
- ❌ Prohibited to enter Step 5 without updating the state file

---

### Step 5: Transition inquiry

**Output**: document initialization complete; 9 core artifacts created

**Transition rules (workflow_type adaptation)**:
- requirement_dev pre-init→requirement: ask for confirmation
- bug_fix: skip (orchestrated by the main flow)
- emergency_fix/quick_iteration: skip (orchestrated by the main flow)

**Gate conditions** (all must be satisfied to complete):
- [ ] Step 4 state file updates have been completed
- [ ] The transition logic has been executed according to workflow_type
- [ ] The output has been confirmed

**Prohibited actions**:
- ❌ Must not output phase completion information before Step 4 is complete
- ❌ Must not skip the requirement_dev confirmation inquiry

---

## State operations

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Read**: flowId, change_name, ticket_no, currentPhase, workflow_type

**Write**: currentPhase, currentPhaseName, products, phases.doc_init, history

**change_name bridging**: state.yaml → .codespec.yaml

---

## Output artifacts (9 core artifacts)

**Delta artifacts (6)**: proposal.md, delta-spec.md, delta-design.md, validation-design.md, validation-task.md, tasks.md

**Full artifacts (2)**: spec.md, design.md

**Archive artifact (1)**: archive/{YYYY-MM-DD}-{change-name}/

---

## Error handling

- **Insufficient parent directory permissions**: ask the user to change permissions or use another directory
- **CodeWiki sync failure**: degrade to skeleton generation mode
- **Artifact generation failure**: ask the user whether to continue
- **State update failure**: retry 3 times; YOU MUST Read `references/doc-init-logic.md` for the detailed handling logic

---

## Version History
- v2.0.0: Unified version
- v1.7.0: SDD enhancement (prefer codespec init for initialization) + centralized post-processing adaptation
- v1.6.0: Gate Schema + workflow_type + history
- v1.0.0: Initial version — load-on-demand optimization (388→212)
