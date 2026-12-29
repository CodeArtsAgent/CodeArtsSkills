---
title: Constraint Enforcement Library
version: 6.2.0
last_updated: 2026-06-30
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Constraint Enforcement Library

## 5 iron rules (v1.6.0)

> Based on AGENTIF research: constraints grouped by phase, positive instructions first, key instructions placed at the top
> These 5 iron rules are the core constraints the Agent must follow, replacing the original GLOBAL-01~07 rule set.

---

### RULE-1: Notification state initialization (commercial edition)

> [COMMERCIAL-2026-10-26] The notification capability is blocked entirely (WeLink is an internal IM product with no commercial counterpart product, and the welink-check.sh pre-check script was removed in 1.0.8).

**Fixed-value writes** (no detection flow whatsoever):

1. Execute: set `notification_enabled = false`
2. Execute: set `notification_disabled_reason = "disabled in commercial edition"`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] notification_enabled has been fixed to false
- [ ] notification_disabled_reason has been fixed to `disabled in commercial edition`

**Prohibited actions**:
- ❌ Must not attempt any notification CLI detection (the related scripts have been removed)
- ❌ Must not write notification_enabled as true

---

### RULE-2: YOU MUST validate the Gate Schema before executing a phase, and only mark complete after verifying artifacts (v4.0 three-part)
- Pre-verification: preprocess gate check (Step 2, Agent-isolated execution)
- Phase execution: execute dispatch + sentinel acceptance (Step 3, dispatch_mode-aware)
- Post-verification: postprocess artifact verification + state write (Step 4, Agent-isolated execution)
- When sentinel acceptance returns Fail, the GVR loop inside execute rolls back (up to 3 times)
- When gate_result=blocked, the main skill layer handles it via AskUserQuestion

---

### RULE-3: Phase Validation phase validation (v4.0 three-part division of labor)

**YOU MUST only mark a phase complete after it passes the three-part validation**

**v4.0 division of validation responsibilities**:

| Part | Skill | Validation responsibility | Execution method |
|----|-------|----------|----------|
| Preprocess | codearts-flow-preprocess | Gate Schema validation (pre-artifacts + state fields) | Agent isolation |
| Execute | codearts-flow-execute | sentinel artifact acceptance (content_rules+state_fields) | dispatch_mode-aware |
| Postprocess | codearts-flow-postprocess | Artifact completeness + platform check + state write | Agent isolation |

**Scripted execution (recommended)**: execute `bash scripts/phase-validate.sh <change_name> <workflow_type> <phase_id> [state_file]`

**Manual execution (degradation path)**:

1. Execute: read state.yaml to obtain the current workflow type and phase
2. Decision result: state exists→continue to step 3; does not exist→output BLOCKING and terminate
3. Execute: look up the artifact requirements of the corresponding phase based on workflow_type and phase_id
4. Execute: check whether the artifact files exist and are non-empty
5. Decision result: all exist→continue to step 6; some missing→output WARNING and record
6. Execute: check whether git diff has changes (except brainstorming)
7. Decision result: has changes→continue to step 8; no changes→output WARNING
8. Execute: check the codespec.yaml completeness (if applicable)
9. Execute: check mr_merge_status (release phase only)
10. Execute: write the validation result into the phase_validation field of state.yaml

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] gate_result ≠ blocked (preprocess gate passed)
- [ ] sentinel validation result ≠ Fail (execute acceptance passed)
- [ ] All artifact files exist and are non-empty (confirmed by postprocess)
- [ ] git diff has changes (or the brainstorming phase is in progress)
- [ ] The phase_validation field has been updated

**Prohibited actions**:
- ❌ Must not skip phase validation and proceed directly to the next phase
- ❌ Must not mark a phase complete when artifacts are missing
- ❌ Must not omit the git diff change check
- ❌ Must not continue executing the phase when gate_result=blocked

**Workflow type to phase ID mapping**:

1. requirement_dev: P1~P8 (8 phases)
2. bug_fix: B1~B7 (7 phases)
3. emergency_fix: E1~E3 (3 phases)
4. quick_iteration: Q1~Q4 (4 phases)

---

### RULE-4: change_name naming convention

**YOU MUST ensure change_name follows the naming convention; free text must not be used**

**Scripted execution (recommended)**: execute `bash scripts/change-name-validate.sh [state_file]`

**Manual execution**:

1. Execute: read the change_name field from state.yaml
2. Decision result: the field exists→continue to step 3; does not exist→output BLOCKING and terminate
3. Execute: validate that the change_name format is `YYYYMMDD-FE number` or `YYYYMMDD-BUG number`
4. Decision result: correct format→continue to step 5; incorrect format→output BLOCKING and terminate
5. Execute: validate whether the date prefix is today's or a recent date
6. Execute: write the validation result into the change_name_valid field of state.yaml

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The change_name field exists and is non-empty
- [ ] The change_name format conforms to the convention
- [ ] The change_name_valid field has been filled in

**Prohibited actions**:
- ❌ Must not use free text as change_name
- ❌ Must not omit the date prefix
- ❌ Must not use a change_name with an old date

**change_name format rules**:

1. Standard format: `YYYYMMDD-FE number` or `YYYYMMDD-BUG number`
2. Examples: `20260617-FE2000010100001`, `20260617-BUG2000010100001`
3. The date must be in 8-digit YYYYMMDD format

---

### RULE-5: Prohibited behaviors list

**YOU MUST comply with the following prohibitions throughout the flow; any violation is BLOCKING**

1. ❌ Must not skip any pre-check step
2. ❌ Must not continue executing when gate conditions are not satisfied
3. ❌ Must not hard-code state field default values (must be backfilled via detection)
4. ❌ Must not omit artifact verification and mark the phase complete directly
5. ❌ Must not use free text as the value of enum-type fields
6. ❌ Must not skip session recovery detection and start the flow directly
7. ❌ Must not proceed to the next phase without executing verify-checkpoint

**Scripted execution (recommended)**: execute `bash scripts/verify-checkpoint.sh <state_file> <checkpoint_type>`

- checkpoint_type=pre-check: verify the existence of the state file and required fields
- checkpoint_type=post-verify: verify whether the artifact files have been generated

**Manual execution**:

1. Execute: check whether state.yaml exists
2. Decision result: exists→continue to step 3; does not exist→output BLOCKING and terminate
3. Execute: check whether the flowId, flowType, and currentPhase fields exist
4. Decision result: all exist→CHECKPOINT PASSED; some missing→BLOCKING

---

### RULE-6: Anti-hallucination rules (added in v3.0)
- YOU MUST comply with the anti-hallucination rules in `references/anti-hallucination.md`
- For each skill's dedicated hallucination checklist, see the end of each skill's SKILL.md
- Prohibited to use wording such as "should", "probably", or "roughly" to describe validation results

---

### RULE-7: In-phase interaction principles (added in v3.2)

When executing phase tasks, the Agent must use AskUserQuestion to ask the user in the following situations,
and must not decide on its own:

1. Ambiguous requirement scope — must confirm when there are multiple interpretations
2. Multiple technical options — must let the user choose when 2 or more feasible options exist
3. Acceptance criteria ambiguity — must confirm when the understanding of the acceptance criteria may deviate
4. Artifact content may not match expectations — must confirm when the generated content may deviate from the user's intent
5. Key decision points — decisions that affect 3 or more subsequent phases must be confirmed

executionMode interaction behavior mapping:

| executionMode | Interaction steps defined by the Skill | RULE-7 trigger points |
|---------------|---------------------|-------------|
| full_auto | Use default values, do not ask | Decide on its own, record to user_decisions |
| standard | Must ask the user | Must ask the user |
| interactive | Must ask the user | Must ask the user |

dispatch_mode dispatch constraints:
- `inline`: skill() call, occupies the main session context, AskUserQuestion available
- `subagent`: Agent() call, independent context, AskUserQuestion unavailable
- Skills containing interactions must be configured with dispatch_mode: inline; otherwise the interaction steps cannot be executed

---

### RULE-7.5: skill_calls preloading enforcement (upgraded to RULE-7.6)

> **⚠️ Deprecated**: RULE-7.5 only requires preloading (preload), but does not force execution (execute) and verification (verify). It has been upgraded to the RULE-7.6 three-step closed loop.

**Compatibility retained**: the orchestrator still needs to perform the preloading step of RULE-7.5 (RULE-7.6 Step 1), but must continue to perform the complete three steps of RULE-7.6.

---

### RULE-7.6: skill_calls preload + execute + verify three-step closed loop (v6.2.0)

**YOU MUST perform the preload→execute→verify three-step closed loop for each bound skill_call; none can be omitted**

**Problem background**: RULE-7.5 only requires preloading skill_calls into the context, but the LLM Agent may ignore the execution. RULE-7.6 upgrades skill_calls from a "context hint" to a "first-class citizen execution step", with mandatory tracking via a state machine.

> **⚠️ Scope**: RULE-7.6 applies only to `skill_calls` bindings of phases with `skill_type: builtin`. **It does not apply to phases with `skill_type: subagent`**. Subagent phases are invoked via the `Agent()` tool and do not take the `skill()` path. See `references/subagent-logic.md` Section 4 for details.

#### Step 1: Preload — inherits RULE-7.5

1. Execute: before dispatch in Step 4 (execute), the main skill extracts the skill_calls list of all steps of the current phase
2. Decision result: no skill_calls → skip preloading and dispatch directly
3. Decision result: has skill_calls → for each bound skill_name, execute `skill(name="$skill_name")` to preload its SKILL.md content
4. Execute: after preloading, dispatch the phase skill and pass the skill_calls list as context information
5. Execute: if the sub-skill orchestrates a sub-flow, YOU MUST pass the relevant skill_calls to the sub-flow
6. Decision result: skill invocation fails → record a warning and continue non-blocking

**Context passing format** (consistent with RULE-7.5):

When the orchestrator invokes a sub-skill, YOU MUST explicitly list the skill_calls of the current phase in the invocation instruction:
```
Context information:
- The current phase Phase {N} contains skill_calls:
  - Step {X} after → {skill_name}
- ⚠️ RULE-7.6: the sub-skill must invoke the above skills in sequence after Step {X} has finished executing
- ⚠️ Preloaded skills: {skill_names} (SKILL.md content is already in context)
- ⚠️ The sub-skill must report the skill_calls_details execution status in the EXECUTE_SCHEMA output
```

#### Step 2: Execute — newly added

> **Core change**: skill_calls are not an optional "extra hint", but a step that must be explicitly executed.

1. Execute: after dispatch completes, read state.yaml skill_calls_status
2. Decide: all status≠pending → skip (already executed by the sub-skill)
3. Decide: some status=pending → **the main skill must explicitly execute**:
   a. For each pending skill_call, execute `skill(name="$skill_name")` in position order
   b. Update state.yaml: status = "in_progress" → "completed"/"failed"
4. Decide: dispatch_mode=subagent and the execute Agent returns skill_calls_details → the main skill updates state.yaml based on the returned result
5. Decide: execution fails → status="failed", error=error message (**non-blocking**, warning level)
6. Decide: explicitly skipped by the user → status="skipped" (requires AskUserQuestion confirmation)

**Sub-skill execution logic** (consistent with RULE-7.5, with new state reporting):

1. Execute: when executing the corresponding step, the sub-skill checks whether that step has skill_calls
2. Decision result: no skill_calls → skip and continue to the next step
3. Decision result: has skill_calls → execute in position order:
   - `before`: invoke the bound skill before the step executes
   - `after`: invoke the bound skill after the step executes
   - `replace_step`: replace the default behavior of the target step with the bound skill
4. Decision result: skill invocation succeeds → continue
5. Decision result: skill invocation fails → record a warning and continue non-blocking
6. **New**: the sub-skill must include the skill_calls_details array in the EXECUTE_SCHEMA output, reporting the execution status of each skill_call

**Sub-flow propagation rules** (consistent with RULE-7.5):
- skill_calls matching a sub-flow step → pass to that sub-flow
- skill_calls already passed to a sub-flow → do not execute again in the current step
- Must not swallow them (neither pass nor execute = omission)

#### Step 3: Verify — newly added

> **Core change**: postprocess must verify that skill_calls have finished executing; pending status blocks phase transition.

1. Execute: step postprocess 6.1.8 reads state.yaml skill_calls_status
2. Decide: the list is empty → skip verification
3. Decide: all status ∈ {completed, failed, skipped} → verification passed
4. Decide: some status=pending → **BLOCKING**, blocks phase transition
5. Decide: some status=failed → record a warning (non-blocking) and output a warning message

**skill_calls state machine**:

| State | Meaning | Blocks phase transition | Initialization timing |
|------|------|-------------|-----------|
| pending | Not executed | **Yes** | Step 3.1.7 (orchestrator-logic.md) |
| in_progress | Executing | No (transient) | During Step 3.9 execution |
| completed | Executed successfully | No | On successful Step 3.9 execution |
| failed | Execution failed | No (warning) | On failed Step 3.9 execution |
| skipped | Explicitly skipped | No | When the user confirms skipping |

**gate_schema extension** (optional):

A workflow template phase can configure `gate_schema.skill_calls_completed: true` to force all skill_calls to finish executing before the next phase is allowed:
```yaml
gate_schema:
  required_artifacts: ["delta-design.md"]
  skill_calls_completed: true    # optional, default false
```

**Gate conditions** (all three steps of the closed loop must be satisfied):
- [ ] Step 1: all bound skills in the current phase's skill_calls have been preloaded via `skill(name="$skill_name")`
- [ ] Step 1: the skill_calls list has been passed to the sub-skill (including the preloaded marker)
- [ ] Step 2: all skill_calls have been explicitly executed (status ∈ {completed, failed, skipped})
- [ ] Step 2: skill_calls_details has been included in the EXECUTE_SCHEMA output
- [ ] Step 3: postprocess 6.1.8 has verified that no skill_call is in pending status

**Prohibited actions**:
- ❌ Must not skip preloading and invoke the phase skill directly (inherits RULE-7.5)
- ❌ Must not pass only the skill_calls text without preloading the skill content (inherits RULE-7.5)
- ❌ Must not swallow skill_calls (not passed to a sub-flow and not executed in this step is an omission)
- ❌ Must not conflate skill_calls execution with dispatch (they are two independent steps)
- ❌ Must not mark the phase complete while any skill_call is in pending status
- ❌ Must not treat failed status as blocking (failed is only a warning and does not block phase transition)
- ❌ Must not omit skill_calls_details in the EXECUTE_SCHEMA output

---

### RULE-8: Three-state validation logic

**YOU MUST perform three-state validation (Pass/Warning/Fail) through independent sentinel acceptance when the flow completes, to determine the overall status**

---

### RULE-9: Subagent scheduling constraints (added in v7.3.0)

**YOU MUST detect phases with skill_type=subagent and call them with Agent(); do not skip or execute them inline**

**⚠️ Control-flow guard (added in v7.4.0)**:
- After any phase completes, MUST execute the main skill Step 6 loop decision
- Must not advance directly from inside a phase (including the inline-mode follow-up question) to the next phase
- Inline mode only affects how execute is run; it does not affect main-flow control
- A follow-up question inside a phase only means "this phase is complete"; it is not a main-flow advancement signal

**Core constraints**:
1. ⚠️ BLOCKING: phase advancement must take phases from `merged_phase_sequence` in `sequence_index` order; do not skip any phase
2. ⚠️ BLOCKING: when `skill_type="subagent"`, MUST read subagent-registry.yaml to find the matching entry, read manifest.yaml and definition.md, and call it with the Agent() tool
3. ⚠️ BLOCKING: do not use skill() or inline execution for phases with skill_type=subagent
4. ⚠️ BLOCKING: do not skip phases on intuition (e.g., jumping from Phase 1 directly to Phase 2, skipping Phase 1.1)
5. ⚠️ BLOCKING: do not advance directly from inside a phase to the next phase (even in inline mode); you must return to Step 6

**Execution steps**:

1. Execute: read `merged_phase_sequence` and `phase_index_map` from state.yaml
2. Execute: obtain the `sequence_index` corresponding to the current phase's `phase_id`
3. Execute: obtain the next phase = `merged_phase_sequence[sequence_index + 1]`
4. Decide: the next phase has `skill_type="subagent"` → enter the Subagent execution path (main SKILL.md Step 4A)
5. Decide: the next phase has `skill_type="builtin"` → enter the normal execution path (main SKILL.md Step 4B)

**Gate conditions** (all must be satisfied to continue):
- [ ] The next phase of the current phase has been correctly obtained from merged_phase_sequence
- [ ] skill_type has been detected and recorded
- [ ] When skill_type=subagent, the manifest and definition.md have been read

**Prohibited actions**:
- ❌ Must not skip any phase in merged_phase_sequence
- ❌ Must not use skill() for skill_type=subagent
- ❌ Must not skip reading the manifest and hard-code the execution steps directly
- ❌ Must not advance phases on intuition (must take from the merged_phase_sequence dynamic index)
- ❌ **Must not advance directly from inside a phase to the next phase (BLOCKING) — must return to Step 6**
- ❌ **Must not interpret a follow-up question inside a phase as a main-flow advancement signal**

---

### RULE-10: skip_allowed constraints (added in v7.3.0)

**YOU MUST ask the user via AskUserQuestion whether to skip when skip_allowed=true; the Agent must not skip any phase on its own**

**Core constraints**:
1. When skip_allowed=true, YOU MUST ask the user via AskUserQuestion whether to skip
2. The Agent must not decide on its own to skip any phase (including phases with skip_allowed=true)
3. After skipping, skip_reason and user_confirmed=true must be recorded in history

**Execution steps**:

1. Execute: obtain the next phase configuration from merged_phase_sequence
2. Decide: the next phase has skip_allowed=true → AskUserQuestion asks the user (skip/execute)
3. Decide: the user chooses to skip → record history: `{phase: "1.1", status: "skipped", skip_reason: "user confirmed skip", user_confirmed: true}`
4. Decide: the user chooses to execute → normally enter Step 4 execution
5. Decide: the next phase has skip_allowed=false → enter Step 4 execution directly; do not ask

**Gate conditions**:
- [ ] Phases with skip_allowed=true have been confirmed via AskUserQuestion
- [ ] Skipped phases have skip_reason and user_confirmed records in history

**Prohibited actions**:
- ❌ Must not skip any phase on its own (even if skip_allowed=true)
- ❌ Must not omit records of skipped phases in history

**Scripted execution (recommended)**: execute the Python script `python scripts/validation_utils.py`, passing the test/defect/performance/security results

**Manual execution**:

1. Execute: the sentinel collects test results (total_cases, passed, warnings, failed)
2. Execute: the sentinel collects defect results (critical, major, minor, resolved, open)
3. Execute: the sentinel collects performance results (response_time_avg, throughput, resource_utilization)
4. Execute: the sentinel collects security results (vulnerabilities_found, high/medium/low_severity)
5. Execute: the sentinel determines whether blocking issues exist (critical defects > 0 or high_severity > 0)
6. Decision result: blocking issues exist→sentinel outputs Fail; none→continue to step 7
7. Execute: the sentinel determines whether warning issues exist (major defects > 0 or pass_rate < 80% or performance below target or medium_severity > 0)
8. Decision result: warning issues exist→sentinel outputs Warning; none→sentinel outputs Pass
9. Execute: the sentinel generates the validation artifact file (by phase: dev-validation.yaml / code-check-validation.yaml / test-validation.yaml)
10. Execute: write the sentinel validation result into the validation_status field of state.yaml

**Three-state status determination rules** (sentinel output):

1. Fail: the sentinel determines critical defects > 0 or high_severity > 0 or security non-compliance
2. Warning: the sentinel determines major defects > 0 or pass_rate < 80% or performance below target or medium_severity > 0
3. Pass: the sentinel determines that there are no blocking issues and no warning issues

**Gate conditions** (all must be satisfied to mark the flow complete):
- [ ] sentinel acceptance has been executed and the validation artifacts have been generated (by phase: dev-validation.yaml / code-check-validation.yaml / test-validation.yaml)
- [ ] The overall status output by the sentinel is not Fail (when Fail, the next phase must not be entered; you must roll back and re-execute)
- [ ] The validation_status field has been written to state.yaml

**Prohibited actions**:
- ❌ Must not enter the next phase when the sentinel outputs Fail status
- ❌ Must not skip sentinel independent acceptance and mark the flow complete directly
- ❌ Must not fabricate test/defect/performance/security results

---

## Standard value constraints

### Workflow type enum

**workflow_type has only 4 allowed values**:

1. requirement_dev —— Full requirement development flow (P1~P8)
2. bug_fix —— Issue fix flow (B1~B7)
3. emergency_fix —— Emergency fix flow (E1~E3)
4. quick_iteration —— Quick iteration flow (Q1~Q4)

### Phase ID enum

1. requirement_dev: P1, P2, P3, P4, P5, P6, P7, P8
2. bug_fix: B1, B2, B3, B4, B5, B6, B7
3. emergency_fix: E1, E2, E3
4. quick_iteration: Q1, Q2, Q3, Q4

**Subagent insert phase ID format** (used by `skill_type: subagent` phases registered by compose):

1. Format: `{parent_phase}.{sequence}`, such as `"1.1"`, `"2.1"`, `"4.1"`
2. parent_phase: the number of the base phase into which it is inserted (e.g. Phase 1 → `"1"`)
3. sequence: an incrementing number under the same parent (the first subagent is 1, the second is 2, and so on)
4. Example: the first subagent inserted after Phase 1 → `"1.1"`; the second subagent inserted after Phase 1 → `"1.2"`
5. **Orchestrator compatibility**: phase_id is of type string, and `currentPhase` is stored as a string in state.yaml, so it is naturally compatible with decimal numbers such as `"1.1"`
6. **Gate Schema compatibility**: gate_schema.required_artifacts of a subagent phase maps to the `codespec/changes/{change_name}/` path, consistent with built-in phases

### Validation status enum

**validation_status has only 3 allowed values**:

1. Pass —— No blocking issues and no warning issues
2. Warning —— Warnings exist but no blocking issues
3. Fail —— Blocking issues exist; must not continue

### Gate validation mode enum

**gate_mode has only 2 allowed values**:

1. pre —— Pre-verification (before phase entry)
2. post —— Post-verification (before phase exit)

---

## Version history

| Version | Date | Changes |
|------|------|----------|
| 6.2.0 | 2026-06-30 | RULE-7.5 upgraded to RULE-7.6: skill_calls preload + execute + verify three-step closed loop; added skill_calls state machine (pending/in_progress/completed/failed/skipped); postprocess 6.1.8 verifies skill_calls_completed; gate_schema extended with the skill_calls_completed field |
| 6.1.1 | 2026-06-30 | RULE-7.5 added ⚠️ Scope (applies only to phases with skill_type:builtin; subagent phases use Agent() and do not apply) + removed the duplicate RULE-7 paragraph |
| 6.1.0 | 2026-06-28 | Added RULE-7.5 skill_calls preloading enforcement (orchestrator preloading + context passing format + sub-skill execution logic + prohibition of swallowing), adapted to the three-part architecture |
| 6.0.0 | 2026-06-26 | v4.0 three-part: RULE-2 updated to the preprocess/execute/postprocess three-part validation division of labor; RULE-3 updated to three-part gate conditions; added the gate_result=blocked prohibition |
| 5.0.0 | 2026-06-25 | v3.0 refactor: RULE-2 updated to sentinel validation (replacing direct validation by the main skill); added RULE-6 anti-hallucination rules; the original RULE-6 three-state validation was renumbered to RULE-7 and updated to sentinel independent acceptance |
| 4.0.0 | 2026-06-17 | Fully converted to a numbered instruction checklist style; added scripted execution hints; added RULE-6 three-state validation |
| 3.0.0 | 2026-06-15 | Merged global rules into the 5 iron rules system |
| 2.0.0 | 2026-06-10 | Initial constraint enforcement library |
