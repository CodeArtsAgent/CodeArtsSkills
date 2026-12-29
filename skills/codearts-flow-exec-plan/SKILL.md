---
name: codearts-flow-exec-plan
description: "[What it does] Execute the TDD development loop defined in tasks.md [When to use] Automatically invoked at development phase Step 2.3 [Key features] TDD loop + Subagent concurrency + Gate Schema"
metadata:
  version: 2.0.0
  last_updated: 2026-06-29
  category: core
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

# TDD execution phase

## Overview

Responsible for executing the tasks defined in tasks.md, completing the TDD development loop (test→write→verify), and generating dev-validation.yaml, complying with the CodeSpec (SDD-v1.0) specification.

**Can be invoked independently**: ❌ No (invoked by codearts-flow-development Step 2.3)
**Can be invoked by codearts-flow**: ✅ Yes (automatically triggered at development phase Step 2.3)

## Trigger conditions

**Orchestration trigger**: invoked by codearts-flow-development Step 2.3 (MANDATORY)

**Implicit triggers**: TDD development, execute plan, batch execution, development tasks

---

## Constraint rules (referencing the centralized library)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/constraint-enforcement.md` and execute according to its PHASE-03 steps

**Key constraints**:
- EXEC-01: ❌ Prohibited to skip Pre-Check (RULE-2 pre-verification)
- EXEC-02: ❌ Prohibited to mark a task complete without verifying the code (RULE-2 artifact verification)
- EXEC-03: ❌ Prohibited to skip the TDD loop (test→write→verify must be executed)

**validation result has only the following allowed values**:
| Value | Meaning | Follow-up action |
|-----|------|----------|
| Pass | All tasks verified | Continue to the next phase |
| Warning | Non-blocking warnings exist | Record a warning and continue |
| Fail | Blocking failures exist | Stop execution and ask the user |

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its Checkpoint-1 steps

**Verification items**: state.yaml validation, tasks.md exists (pre-artifact), delta-design.md (optional)

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Execution**:
1. Execute: read state.yaml and verify that currentPhase is 3 (or currentPhaseName is 'development')
2. Execute: verify that the tasks.md file exists
3. Execute: Gate Schema validation — check the existence of required_artifacts files
4. Execute: read workflow_type (default requirement_dev when missing)

**Output**: Pre-Check complete, tasks.md read successfully

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml validation passed
- [ ] tasks.md exists and is readable
- [ ] All Gate Schema required_artifacts exist
- [ ] workflow_type confirmed

**Prohibited actions**:
- ❌ Must not skip Pre-Check and execute Step 2 directly
- ❌ Must not continue executing when tasks.md is missing
- ❌ Must not fabricate or hard-code Gate Schema validation results

---

### Step 2: Execute (TDD development loop)

**2.1 Parse tasks.md**

**Task extraction**: extract the task list, dependencies, and acceptance criteria from tasks.md

**Task classification**: classify by type (feature development, test authoring, document update)

**2.2 TDD loop execution**

**Loop steps**:
1. **Test authoring**: write test cases according to the acceptance criteria
2. **Feature implementation**: implement the minimal viable code
3. **Verification**: run the tests to verify the feature
4. **Refactoring**: optimize code quality

**Superpower invocation**: `superpower:test-driven-development`

**Task verification**: verify the acceptance criteria after each task completes

**2.3 Concurrency decision (optional)**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/subagent-logic.md` and execute according to its steps

**Decision conditions**: task count >= 3, no dependencies, executionMode supported

**Execution**:
1. Execute: extract the task list and dependencies from tasks.md
2. Decide: task count >= 3 and no dependencies → consider concurrency; otherwise execute sequentially
3. Execute: execute each task according to the TDD loop (test→write→verify→refactor)
4. Execute: verify the acceptance criteria after each task completes

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] tasks.md parsed (task list, dependencies, acceptance criteria)
- [ ] TDD loop executed (test→write→verify→refactor)
- [ ] Acceptance criteria of each task verified
- [ ] Concurrency decision completed (even if the conclusion is no concurrency)

**Prohibited actions**:
- ❌ Must not skip the TDD loop and write code directly
- ❌ Must not mark a task complete without verifying the code
- ❌ Must not skip the concurrency decision step
- ❌ Must not continue to the next task when the TDD loop fails

---

### Step 3: Post-verification (BLOCKING)

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-validation.md` and execute according to its PHASE-03 steps

**3.1 Generate dev-validation.yaml**

**Path**: `codespec/changes/{change_name}/dev-validation.yaml`

**Content**: validation_type, overall_status, result, timestamp, details

> Field format unified: `overall_status` values are Pass/Warning/Fail (consistent with code-check-validation.yaml and test-validation.yaml); the `result` field is retained for compatibility with legacy logic.

**3.2 Update the state file**

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Update fields**: products.dev-validation.yaml

**3.3 Output the completion marker**

**Output**: TDD execution complete, task count, dev-validation status

**Gate conditions** (all must be satisfied to complete):
- [ ] dev-validation.yaml generated and non-empty
- [ ] overall_status is Pass or Warning (not Fail)
- [ ] The state file has been updated (products.dev-validation.yaml)
- [ ] history appended (RULE-4)

**Prohibited actions**:
- ❌ Must not skip the Post-Verify verification step
- ❌ Must not update the state to enter the next phase when validation-result is Fail
- ❌ Must not omit state file updates
- ❌ Must not generate empty or placeholder files to pass off as validation artifacts

---

## State operations

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Read**: flowId, flowType, change_name, currentPhase

**Write**: products.dev-validation.yaml

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## Reused skills

- **superpower:test-driven-development**: TDD development loop (Step 2.2)
- **superpower:subagent-driven-development**: concurrent execution (conditionally triggered at Step 2.3)

---

## Output artifacts

- **dev-validation.yaml**: `codespec/changes/{change_name}/dev-validation.yaml` - TDD development validation result

---

## Error handling

- **tasks.md missing**: stop execution; YOU MUST Read `../../codearts-flow/references/state-validation.md` for the detailed handling logic
- **TDD loop failure**: ask the user whether to continue; YOU MUST Read `../../codearts-flow/references/state-validation.md` for the detailed handling logic
- **dev-validation=Fail**: ask the user whether to continue; YOU MUST Read `../../codearts-flow/references/state-validation.md` for the detailed handling logic
- **State update failure**: retry 3 times; YOU MUST Read `../../codearts-flow/references/state-management.md` for the detailed handling logic

---

## Version History
- v2.0.0: Unified version
- v1.7.0: Centralized post-processing adaptation
- v1.6.0: Gate Schema + workflow_type + history
- v1.0.0: Initial version — load-on-demand optimization + TDD loop simplification + line count optimization (427→126)
