---
name: codearts-flow-write-plan
description: "[What it does] Generate the bite-sized task plan tasks.md [When to use] Automatically invoked at development phase Step 2.1 [Key features] Task granularity verification + CodeSpec specification + Gate Schema"
metadata:
  version: 2.0.0
  last_updated: 2026-06-29
  category: core
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

# Codearts Flow Write Plan - Plan authoring

## Overview

Responsible for converting the requirement analysis artifacts and design documents into a bite-sized task plan and generating tasks.md (CodeSpec specification), following the change_name bridging mechanism.

**Can be invoked independently**: ❌ No (invoked by codearts-flow-development Step 2.1)
**Can be invoked by codearts-flow**: ✅ Yes (automatically triggered at development phase Step 2.1)

## Trigger conditions

**Explicit triggers**: `/codearts-flow-write-plan`

**Implicit triggers**: plan authoring, implementation plan, task breakdown

**Parent skill invocation**: codearts-flow-development Step 2.1 (MANDATORY)

---

## Constraint rules (referencing the centralized library)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/constraint-enforcement.md` and execute according to its PHASE-03-PLAN steps

**Key constraints**:
- PLAN-01: ❌ Prohibited to skip Pre-Check (RULE-2 pre-verification)
- PLAN-02: ❌ Prohibited to create tasks.md when change_name is not defined (naming convention)
- PLAN-03: ❌ Prohibited to skip tasks.md format verification (RULE-2 artifact verification)
- PLAN-04: ❌ Prohibited to omit state file updates (change_name must be written)
- PLAN-05: ❌ Prohibited to execute before the requirement phase artifacts are ready (must wait for the parent skill invocation)

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its Checkpoint-1 steps

**Verification items**: state.yaml validation, phase validation (development), pre-artifact verification (requirement phase artifacts, delta-design.md)

**Pre-artifacts (requirement phase outputs)**:
- Q&A-{flowId}.md (brainstorming output)
- proposal.md (requirement proposal)
- delta-spec.md (acceptance criteria)
- stories.md (Story list)
- api-spec.yaml (API specification; conditional artifact, present when the requirement involves APIs)
- delta-design.md (design document; design phase output)

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Execution**:
1. Execute: read state.yaml and verify that currentPhaseName is 'development'
2. Execute: verify that the requirement phase artifacts exist (Q&A-{flowId}.md, proposal.md, delta-spec.md, stories.md; conditional verification of api-spec.yaml)
3. Execute: verify that the delta-design.md file exists
4. Execute: Gate Schema validation — check the existence of required_artifacts files

**Output**: Pre-Check complete, change_name verification succeeded, pre-artifact verification succeeded

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml validation passed
- [ ] The phase is development
- [ ] change_name verification succeeded
- [ ] Requirement phase artifacts exist (Q&A-{flowId}.md, proposal.md, delta-spec.md, stories.md; conditional verification of api-spec.yaml)
- [ ] delta-design.md verification succeeded
- [ ] All Gate Schema required_artifacts exist

**Prohibited actions**:
- ❌ Must not skip Pre-Check and execute Step 2 directly
- ❌ Must not create tasks.md when change_name is not defined
- ❌ Must not execute when requirement phase artifacts are missing
- ❌ Must not skip the parent Skill invocation verification
- ❌ Must not fabricate or hard-code Gate Schema validation results

---

### Step 2: Execute (plan authoring flow)

**2.1 Read the requirement analysis artifacts and design documents**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its Dual-Track-Positioning steps

**Files to read**: Q&A-{flowId}.md + proposal.md + delta-spec.md + stories.md + api-spec.yaml (conditional, when the requirement involves APIs) + delta-design.md (design phase artifact)

**2.2 Break down tasks into bite-sized steps**

**Task breakdown logic**: extract modules from delta-design.md and break them down into bite-sized tasks (each task ≤30 minutes)

**Task granularity verification**: output a warning for tasks exceeding 30 minutes and suggest further breakdown

**2.3 Generate tasks.md (CodeSpec specification)**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/code-spec-sync.md` and execute according to its tasks-md-template steps

**tasks.md format**: change information + task list (module, estimated time, dependencies, acceptance criteria)

**tasks.md path**: `codespec/changes/{change_name}/tasks.md`

**2.4 Verify the tasks.md format**

**Verification items**: the tasks.md file exists + required field verification (change information, task list)

**Execution**:
1. Execute: read the requirement phase artifacts (Q&A-{flowId}.md, proposal.md, delta-spec.md, stories.md; conditional read of api-spec.yaml) and delta-design.md
2. Execute: extract modules from delta-design.md and break them down into bite-sized tasks
3. Execute: generate tasks.md according to the CodeSpec specification
4. Execute: verify the tasks.md format (change information, task list field completeness)

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] Requirement phase artifacts read (Q&A-{flowId}.md, proposal.md, delta-spec.md, stories.md; conditional read of api-spec.yaml)
- [ ] delta-design.md read
- [ ] Tasks broken down into bite-sized steps (each ≤30 minutes)
- [ ] tasks.md generated (CodeSpec specification)
- [ ] tasks.md format verification passed

**Prohibited actions**:
- ❌ Must not break down tasks without reading the requirement phase artifacts
- ❌ Must not skip tasks.md format verification
- ❌ Must not create tasks.md when change_name is not defined
- ❌ Must not omit task granularity verification
- ❌ Must not generate empty or placeholder files to pass off as artifacts

---

### Step 3: Post-verification (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its PHASE-03 steps

**3.1 Verify artifact completeness**

**Verification items**: tasks.md exists + task count verification (not 0, no more than 50)

**3.2 Update the state file**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Update fields**: products.tasks.md (state.yaml + .codespec.yaml synced)

**3.3 Output the completion marker**

**Output**: tasks.md path + task count + state generated

**Gate conditions** (all must be satisfied to complete):
- [ ] tasks.md exists and is non-empty
- [ ] Task count verification passed (between 1 and 50)
- [ ] The state file has been updated (products.tasks.md)
- [ ] .codespec.yaml synchronized
- [ ] history appended (RULE-4)

**Prohibited actions**:
- ❌ Must not skip the Post-Verify verification step
- ❌ Must not mark verification as passed when tasks.md is missing
- ❌ Must not omit state file updates (change_name must be written)
- ❌ Must not skip .codespec.yaml synchronization
- ❌ Must not mark complete when the task count is 0 or exceeds 50

---

## State operations

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Read**: flowId, flowType, change_name, currentPhase, products.delta-design.md, products.proposal.md, products.delta-spec.md, products.stories.md

**Write**: products.tasks.md (state.yaml + .codespec.yaml synced)

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## Output artifacts (CodeSpec specification)

- **tasks.md**: `codespec/changes/{change_name}/tasks.md` - task list (bite-sized breakdown)

---

## Error handling

- **tasks.md generation failure**: ask the user whether to continue; YOU MUST Read `../../codearts-flow/references/state-validation.md` for the detailed handling logic
- **State file update failure**: output a warning and continue the flow; YOU MUST Read `../../codearts-flow/references/state-management.md` for the detailed handling logic
- **Abnormal task count**: ask the user whether to re-break down

---

## Integration points

- **Parent Skill invocation**: codearts-flow-development Step 2.1
- **Pre-dependencies**: codearts-flow-requirement (Q&A-{flowId}.md, proposal.md, delta-spec.md, stories.md, api-spec.yaml conditional artifacts) + codearts-flow-design (delta-design.md)
- **Artifact consumer**: codearts-flow-exec-plan (reads tasks.md)

---

## Version History
- v2.0.0: Unified version
- v1.7.0: Centralized post-processing adaptation
- v1.6.0: Gate Schema + workflow_type + history
- v1.0.0: Initial version — load-on-demand optimization (347→99)
