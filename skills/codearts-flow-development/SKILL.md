---
name: codearts-flow-development
description: "[What it does] Orchestrate the write-plan→exec-plan sub-flow [When to use] Phase 3/B2/E2/Q2 or when invoking development independently [Key features] Subagent concurrency + TDD loop + workflow_type adaptation + mandatory file existence verification"
version: 2.0.0
---

# Codearts Flow Development - Development phase

## Trigger conditions

**Explicit triggers**: `/codearts-flow:development`, `/codearts-flow` (Phase 3)

**Implicit triggers**: development, TDD development, coding, implementation plan

---

## Constraint rules

**Key constraints**:
- DEV-02: Prohibited to mark the phase complete when the artifact files do not exist (RULE-2 artifact verification)

---

## Steps

### Step 1: Pre-check (BLOCKING, RULE-2)

**Verification items**: state.yaml validation, delta-design.md validation (pre-artifact)

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**:

| workflow_type | Allowed value | Execution path | Description |
|---------------|--------|----------|------|
| `requirement_dev` | requirement_dev | write-plan → exec-plan | Standard two-step orchestration |
| `bug_fix` | bug_fix | write-plan → exec-plan | Same as the standard path |
| `frontend_dev` | frontend_dev | write-plan → exec-plan | Same as the standard path, injecting FeSpec skills |
| `quick_iteration` | quick_iteration | write-plan → exec-plan | Same as the standard path |
| `emergency_fix` | emergency_fix | exec-plan | Skip write-plan |

**Output**: `📍 Entering development phase (Phase 3)`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml has been read and currentPhase is the development phase or a transitionable state
- [ ] The delta-design.md file exists and its content is non-empty
- [ ] All Gate Schema required_artifacts verifications pass
- [ ] workflow_type has been confirmed and is within the allowed value range

**Prohibited actions**:
- ❌ Must not skip state.yaml validation and enter execution directly
- ❌ Must not continue the flow when Gate Schema validation fails
- ❌ Must not use a workflow_type not in the allowed value table

---

### Step 2: Execute (BLOCKING, development flow orchestration, adapted by workflow_type)

**2.1 Invoke write-plan (plan authoring)** — requirement_dev/bug_fix/quick_iteration

**skill_calls passing**: check whether the skill_calls passed by the orchestrator contain a binding corresponding to Step 2.2; if so, pass it to the write-plan sub-flow

**Artifact**: tasks.md

**2.2 Invoke exec-plan (TDD execution)** — all workflow_type values

**BLOCKING rule**: you must first determine whether subagent concurrency is suitable

**Execution mode**: Subagent concurrency (preferred) → sequential execution (degradation)

**skill_calls passing (v4.2.0 reinforced)**: ⚠️ RULE-7: YOU MUST pass the Step 2 after-type skill_calls passed by the orchestrator to the exec-plan sub-flow. exec-plan is the actual coding execution step; bound skills (such as api-interface-developer) must execute before/after coding

**Passing format**:
```
Invoke the exec-plan sub-flow
Context information:
- The current phase contains skill_calls:
  - Step 2 after → api-interface-developer
- ⚠️ RULE-7: exec-plan must invoke the above skills in sequence after the coding step has finished executing
```

**Artifact**: dev-validation.yaml

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] write-plan has been executed (only requirement_dev/bug_fix/quick_iteration) and the tasks.md file actually exists
- [ ] exec-plan has been executed and the dev-validation.yaml file actually exists
- [ ] The subagent concurrency decision has been completed (applicable/not applicable)

**Prohibited actions**:
- ❌ Must not execute write-plan when workflow_type is emergency_fix
- ❌ Must not skip the subagent concurrency decision and execute exec-plan directly
- ❌ Must not enter exec-plan before tasks.md is generated (except emergency_fix)

---

### Step 2.1: Skill Calls execution (v4.2.0 reinforced)

**Execution timing**: after Step 2 finishes executing, execute the skill_calls passed by the orchestrator

**⚠️ RULE-7 reinforced execution**: YOU MUST check whether the orchestrator passed the skill_calls list of the current phase. The orchestrator has already preloaded the SKILL.md content of the bound skills before invoking this skill, so this skill must execute them

1. Execute: check whether the context passed by the orchestrator contains skill_calls
2. Decision result: no skill_calls → skip this step and continue to the next step
3. Decision result: has skill_calls → extract the skill_calls list corresponding to the current step
4. Execute: execute grouped by position:
   - `after` group: invoke `skill(name="$skill_name")` in sequence in skill_calls list order
5. Execute: for each skill_call of type after, invoke `skill(name="$skill_name")`
6. Decision result: skill invocation succeeds → record the artifact and continue to the next one
7. Decision result: skill invocation fails → record a warning and continue non-blocking

**skill_calls sub-flow passing (added in v4.2.0)**:

For skill_calls already passed to a sub-flow (exec-plan) in Step 2, do not execute them again in this step. Passing rules:
- skill_calls corresponding to Step 2.1/2.2 → pass to the brainstorming/write-plan sub-flow (already passed when invoked in Step 2)
- skill_calls corresponding to Step 2.3 → pass to the exec-plan sub-flow (already passed when invoked in Step 2)
- skill_calls corresponding to Step 2 as a whole (no step subdivision) → execute in this step

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The skill_calls list has been checked (execute if it exists, skip if not)
- [ ] All after-type skill_calls have been invoked in order (or have been passed to a sub-flow)
- [ ] Failures in skill_calls execution have been recorded as warnings (non-blocking)
- [ ] skill_calls already passed to a sub-flow are not executed again in this step

**Prohibited actions**:
- ❌ Must not ignore the skill_calls passed by the orchestrator
- ❌ Must not skip skill_calls and proceed directly to the next step
- ❌ Must not block the main flow due to skill_calls execution failures
- ❌ Must not swallow skill_calls (skill_calls not passed to a sub-flow and not executed in this step are omissions)

---

### Step 3: Post-verification (BLOCKING, RULE-2)

**Verification items**: completeness of tasks.md and dev-validation.yaml

**3.1 Verify artifact completeness**

**Verification operations**:
1. Execute: check whether the `codespec/changes/{change_name}/tasks.md` file exists
2. Execute: check whether the `codespec/changes/{change_name}/dev-validation.yaml` file exists
3. Execute: verify that dev-validation.yaml has no BLOCKING-level failure items

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] The tasks.md file actually exists and its content is complete (all task entries are present)
- [ ] The dev-validation.yaml file actually exists and contains the validation results
- [ ] There are no BLOCKING-level failure items in the validation results

**Prohibited actions**:
- ❌ Must not skip post-verification and update the state file directly
- ❌ Must not mark the current phase as complete when the validation artifacts are missing

---

### Step 4: Transition to subsequent phases (RULE-3)

> **⚠️ Important**: this step only confirms that this phase is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (usually Phase 4, but there may be inserted subagent phases).

**Transition rules (workflow_type adaptation)**:

| workflow_type | Current phase | Usual next phase | Transition method |
|---------------|----------|-------------|----------|
| `requirement_dev` | Phase 3 | Phase 4 | Ask for confirmation |
| `bug_fix` | B2 | B3 | Automatic transition |
| `emergency_fix` | E2 | E3 | Automatic transition |
| `quick_iteration` | Q2 | Q3 | Automatic transition |

**Gate conditions** (all must be satisfied to end this step):
- [ ] The transition rule corresponding to workflow_type has been correctly matched
- [ ] For the requirement_dev type, the user has been asked for confirmation before transitioning
- [ ] The completion information of this phase has been confirmed

**Prohibited actions**:
- ❌ Must not automatically transition for the requirement_dev type (must ask for confirmation)
- ❌ Must not use a transition rule not in the allowed value table

---

## State operations

**Read**: flowId, flowType, change_name, currentPhase, workflow_type, products

**Write**: currentPhase, currentPhaseName, products, phases, history

---

## Output Products

**Delta artifacts**: tasks.md + dev-validation.yaml

---

## Anti-hallucination checklist

- ❌ "The code should have been modified" → must verify the actual changes via git diff
- ❌ "The tasks are probably done" → must check the status field of each item in tasks.md one by one
- ❌ "There should not be many changed files" → must obtain the actual list via git diff --name-only

---

## Error handling

| Exception | Handling |
|------|------|
| state.yaml does not exist | Output BLOCKING and terminate execution |
| tasks.md does not exist | Output BLOCKING and terminate execution |
| Subagent execution fails | Record the failed status and roll back to re-execute |
| Artifact file write fails | Output FAIL and roll back to re-execute |

---

## Version History
- v2.0.0: Unified version
