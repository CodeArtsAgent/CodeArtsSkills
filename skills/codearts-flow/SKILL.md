---
name: codearts-flow
description: "Orchestrate the complete development workflow. [What it does] Orchestrates requirement development / Bug fix / quick iteration / emergency fix / frontend development workflows according to the workflow template [When to use] When the user performs a development task [Key features] Template-driven phase sequence + dispatch_mode awareness + anti-hallucination + mandatory verification of artifact file existence"
metadata:
  version: 2.1.0
  last_updated: 2026-07-03
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

# Codearts Flow - Development Workflow

```mermaid
graph LR
    A[Step 0: Trigger identification] --> B[Step 1: Initialization]
    B --> C[Step 2: Read template]
    C --> D[Step 3: Phase execution]
    D -->|completed| E{dispatch_mode?}
    E -->|inline| F[Execute phase skill inline]
    E -->|subagent| G[Execute phase skill in isolated Agent]
    F -->|completed| H[Step 5: Phase post-processing]
    G -->|completed| H
    G -->|pending_human| G
    F -->|blocked| F
    G -->|blocked| G
    H -->|completed| I{Any next phase?}
    H -->|blocked| H
    I -->|yes| D
    I -->|no| J[Step 7: Done]
```

## ⚠️ Execution checklist (BLOCKING — confirm every step)

> When executing, the Agent MUST confirm step by step according to this checklist; do not continue until confirmed. Violating any item is BLOCKING.

| # | Check item | How to confirm |
|---|--------|----------|
| C1 | Step 2 has been executed: merged_phase_sequence has been written to state.yaml | Read state.yaml to verify |
| C2 | Each phase executes the phase skill (dispatch_mode-aware: inline / subagent isolation) | Phase skill returns a result |
| C3 | After a phase completes, return to Step 6 to decide the loop | Take the next phase from merged_phase_sequence |
| C4 | Step 6 outputs information about the next phase (including skill_type) | Output confirmed |
| C5 | When skill_type=subagent, call it with Agent() | Must not use skill()/task() |
| C6 | Must not advance directly from inside a phase to the next phase | inline follow-up question ≠ main-flow advancement |

## The 5+2 iron rules

1. **RULE-1**: YOU MUST perform the Welink pre-check; it cannot be skipped. YOU MUST Read `references/constraint-enforcement.md` to obtain the complete constraint definitions
2. **RULE-2**: YOU MUST validate the Gate Schema before executing a phase, and only mark it complete after verifying artifacts. On Fail you must roll back and re-execute
3. **RULE-3**: Phase execution — each phase executes according to dispatch_mode: inline=skill() inline, subagent=Agent() isolated. The main skill only reads schema top-level fields to make decisions, and does not directly manipulate state.yaml/.codespec.yaml/telemetry files. **⚠️ BLOCKING: After a phase completes you must return to Step 6 to decide the loop; never advance directly from inside a phase to the next phase (even in inline mode)**
4. **RULE-4**: The state file must contain: flowId, flowType, change_name, currentPhase, currentPhaseName, notification_enabled, workflow_type, history
5. **RULE-5**: When an active session is detected, you must first ask the user (continue/new)
6. **RULE-6**: YOU MUST comply with the anti-hallucination rules in `references/anti-hallucination.md`. For each skill's dedicated hallucination checklist, see the end of each skill's SKILL.md
7. **RULE-7**: YOU MUST comply with the in-phase interaction principles — skills with dispatch_mode=inline are called via skill(); skills with dispatch_mode=subagent are isolated via Agent(). YOU MUST Read `references/constraint-enforcement.md` to obtain the complete constraint definitions
8. **RULE-7.5**: YOU MUST preload skill_calls before dispatch — when there is a bound skill, first load SKILL.md into context via `skill(name="$skill_name")`, then dispatch the phase skill. Do not pass only text without preloading, and do not swallow skill_calls
9. **RULE-9**: YOU MUST detect phases with skill_type=subagent and call them with Agent(); do not skip or execute them inline. Phase advancement must take phases in order from merged_phase_sequence; do not skip any phase. **⚠️ BLOCKING: After any phase completes, MUST execute the Step 6 loop decision so that merged_phase_sequence determines the next phase; never advance directly from inside a phase (including the inline-mode follow-up question)**

## Trigger conditions

- Explicit: `/codearts-flow [ticket_no]`, `/codearts-flow --dts [dts_no]`, `/codearts-flow --resume`
- Implicit: bug fix, requirement development, new feature, emergency fix, quick iteration

## Execution steps

### Step -1: Session recovery detection (BLOCKING)

1. Execute: `git rev-parse --show-toplevel` to obtain the absolute path of the project root directory; all subsequent `{runtimeDir}/` paths are based on this directory
2. **Execution instruction**: YOU MUST Read `references/session-recovery.md` and execute according to its steps

**Compaction recovery detection**: If compaction of the context is detected (the conversation history has been significantly shortened), YOU MUST:
1. Read the latest compaction recovery snapshot
2. Restore the key information in context_recovery.key_context
3. Restore pending tasks from checkpoint.tasks
4. Continue executing the unfinished tasks

**Gate conditions** (must be satisfied to enter Step 0):
- [ ] Checked whether an unfinished flow exists (Memory MCP or file detection)
- [ ] If an unfinished flow exists, AskUserQuestion has been used to ask the user (continue/new)

**Prohibited actions**:
- ❌ Must not skip session detection and initialize directly
- ❌ Must not skip asking the user when an unfinished flow is found

---

### Step 0: workflow type identification (5-level priority)

**Execution instruction**: YOU MUST Read `references/orchestrator-logic.md` and execute workflow type identification according to its Step-1.1 to Step-1.3 steps

1. Execute: identify by priority — explicit trigger > value already configured in `{runtimeDir}/config.yaml` > implicit trigger > `{runtimeDir}-workflow.yaml` > interactive inquiry > global default
2. Execute: **prefer reading `{runtimeDir}/config.yaml`** (the project configuration generated by compose); if the `workflow_type` field exists and is non-empty → use it directly, no further inference
3. Execute: Read `templates/workflow-keywords.yaml` to match implicit trigger keywords (only when config.yaml has no workflow_type)
4. Execute: Read `{runtimeDir}-workflow.yaml` to obtain the project configuration (only when none of the above produced a result)
5. Execute: write the identification result into the workflow_type field of state.yaml

**workflow_type has only 5 allowed values**:

| Value | Applicable scenario |
|-----|----------|
| `requirement_dev` | Requirement development (default) |
| `bug_fix` | Bug fix |
| `emergency_fix` | Emergency fix |
| `quick_iteration` | Quick iteration |
| `frontend_dev` | Frontend development |

**Gate conditions** (must be satisfied to enter Step 1):
- [ ] workflow_type has been written to state.yaml
- [ ] workflow_type is one of the 5 allowed values

**Prohibited actions**:
- ❌ Must not use non-standard workflow_type values

---

### Step 1: Initialization

**Execution instruction**: YOU MUST Read `references/init-logic.md` and execute Step -1.1 to Step 7.5 one by one

**Gate conditions** (all must be satisfied to enter Step 2):
- [ ] The state.yaml file has been created under `{runtimeDir}/state/{YYYY-MM-DD}/`
- [ ] state.yaml contains all RULE-4 required fields: flowId, flowType, change_name, currentPhase, currentPhaseName, notification_enabled, workflow_type, history
- [ ] The cli_installed field in state.yaml is not null (must be filled from a bash command detection result)
- [ ] The auth_valid field in state.yaml is not null (must be filled from a bash command detection result)
- [ ] The config_exists field in state.yaml is not null (must be filled from a bash command detection result)
- [ ] The telemetry root YAML has been created at `telemetry/root-{identifier}.yaml` (the file actually exists)
- [ ] The telemetry index in state.yaml has been initialized (trace_id, root_span_id, phase_index)
- [ ] The .codespec.yaml file has been created at `codespec/.codespec.yaml` (the file actually exists)
- [ ] state.yaml contains schema_version: "4.0"
- [ ] state.yaml contains the initial checkpoint section (current_decision, decision_history)
- [ ] state.yaml contains the initial context_recovery section (key_context, product_index)
- [ ] state.yaml contains the core_memory section

**Prohibited actions**:
- ❌ [Commercial edition] notification_enabled is always written as false and notification_disabled_reason is always written as `disabled in commercial edition` (the notification capability is blocked entirely; there is no pre-check flow)
- ❌ Must not skip the creation of the telemetry root YAML
- ❌ Must not skip the creation of .codespec.yaml
- ❌ Must not mark initialization complete when the telemetry root YAML file does not exist

---

### Step 2: Read the workflow template and build the phase sequence (BLOCKING — template loading must check config.yaml first)

**Execution instruction**: YOU MUST Read Section 6.1 of `references/subagent-logic.md` (runtime discovery) and execute according to its steps

1. Execute: check whether `{runtimeDir}/config.yaml` exists and contains the `template_ref` field
2. Decide: config.yaml exists and template_ref is non-empty → Read the custom template pointed to by `template_ref` (a template generated by the user via compose takes priority)
3. Decide: config.yaml does not exist or template_ref is empty → Read `templates/workflow-templates/{workflow_type}.yaml` (built-in template)
4. Execute: verify that skill_ref exists in `components/phase-components.yaml` (if missing, report an error and exit)
5. Execute: **Subagent dynamic merging** (see details below)
6. Execute: build the phase execution plan (including the dynamic phase index phase_index_map, to ensure that inserted subagent phases are not skipped)

**Subagent dynamic merging** (must be executed; constrained by RULE-9):

> **Key design**: a workflow template (such as my-dev-flow.yaml) may already contain subagent phase definitions (Phase 1.1, etc.). During dynamic merging you must check whether the template already has a phase with the same phase_id, to avoid duplicate insertion.

1. Execute: read the `subagent_registry` field in `{runtimeDir}/config.yaml`
2. Decide: the field is an empty string or does not exist → no subagent; use the template's original phase sequence and skip merging
3. Decide: the field is non-empty → read `{runtimeDir}/subagent-registry.yaml`
4. Execute: filter entries with `status=valid`
5. Execute: iterate over each valid entry and read the manifest.yaml pointed to by `manifest_path`
6. Execute: parse the `phase_bindings` list of the manifest
7. For each binding with `mode=insert`:
   a. Check whether the template phase_sequence already has a phase with the same phase_id
   b. Already present → **merge and enhance**: keep the phase definition in the template, and supplement fields such as definition_path, isolation, and model from the manifest
   c. Not present → **insert a new phase**: insert it after the target phase, with `skill_type="subagent"` and `skill_ref`=entry.skill_name
8. Execute: handle numbering conflicts (automatic increment; only in subagent insert scenarios)
9. Execute: assign a `sequence_index` (incrementing from 0) to each merged phase, and build `phase_index_map: {phase_id: sequence_index}`
10. Execute: write the complete merged phase sequence (including sequence_index) into the `merged_phase_sequence` field of state.yaml

**merged_phase_sequence data structure example**:
```yaml
merged_phase_sequence:
  - {phase_id: "requirement", skill_ref: "codearts-flow-requirement", skill_type: "builtin", sequence_index: 0}
  - {phase_id: "requirement.1", skill_ref: "requirement-breakdown", skill_type: "subagent", dispatch_mode: "subagent", sequence_index: 1}
  - {phase_id: "design", skill_ref: "codearts-flow-design", skill_type: "builtin", sequence_index: 2}
phase_index_map: {"requirement": 0, "requirement.1": 1, "design": 2}
```

**Gate conditions** (must be satisfied to enter Step 3):
- [ ] The workflow template file has been read successfully (custom template or built-in template)
- [ ] All skill_ref have been verified to exist in phase-components.yaml
- [ ] phase_index_map has been built
- [ ] merged_phase_sequence has been written to state.yaml (including the complete sequence with subagent insertions)

**Prohibited actions**:
- ❌ Must not continue execution when skill_ref is missing
- ❌ Must not ignore template_ref in config.yaml and use the built-in template directly (user templates take priority)
- ❌ Must not skip subagent dynamic merging (explicitly check even if subagent_registry in config.yaml is empty)

---

### Step 3: Phase execution (dispatch_mode-aware)

> **Template-driven**: the phase sequence is read from the merged_phase_sequence built in Step 2; phase names or counts are not hard-coded.

1. Execute: read `merged_phase_sequence` and `phase_index_map` from state.yaml
2. Execute: obtain the current phase configuration (phase_id, skill_ref, skill_type, dispatch_mode) according to the current `sequence_index`
3. Decide: `skill_type="subagent"` → Step 3A (Agent-isolated execution)
4. Decide: `skill_type="builtin"` → Step 3B (skill inline or Agent execution, determined by dispatch_mode)

**Step 3A: Subagent execution (skill_type=subagent)**

> **⚠️ YOU MUST use the Agent() tool. Must not use skill() or inline execution.**

1. Execute: read the SKILL.md of the skill corresponding to the phase (via skill(name="$skill_ref"))
2. Execute: call with Agent(), passing the phase execution prompt
3. Execute: verify that the phase artifacts exist and are non-empty
4. Decide: artifact verification passes → go to Step 4
5. Decide: artifact verification fails → tell the user the reason for the failure and wait for a fix before retrying

**Step 3B: Inline execution (skill_type=builtin, dispatch_mode=inline)**

1. Execute: read the SKILL.md of the skill corresponding to the phase (via skill(name="$skill_ref"))
2. Execute: execute the phase logic in the main agent context
3. Execute: verify that the phase artifacts exist and are non-empty
4. Decide: artifact verification passes → go to Step 4

**Step 3C: Agent execution (skill_type=builtin, dispatch_mode=subagent)**

1. Execute: read the SKILL.md of the skill corresponding to the phase (via skill(name="$skill_ref"))
2. Execute: call the phase skill with Agent()
3. Execute: verify that the phase artifacts exist and are non-empty
4. Decide: artifact verification passes → go to Step 4

**Gate conditions** (must be satisfied to enter Step 4):
- [ ] The phase skill has been executed and returned a result
- [ ] The phase artifacts have been verified to exist and be non-empty

**Prohibited actions**:
- ❌ Must not skip the current phase and execute the next phase directly
- ❌ Must not continue advancing when artifact verification fails
- ❌ When skill_type=subagent, must not use skill() or inline execution

---

### Step 4: Phase post-processing

> Update state and telemetry after each phase completes.

1. Execute: update state.yaml — append the current phase record to history, and update currentPhase/currentPhaseName
2. Execute: trigger telemetry — `skill(name='codearts-flow-telemetry', args='phase_complete')`
3. Execute: update .codespec.yaml — mark the current phase as completed
4. [Commercial edition] Notifications are blocked: skip sending notifications (notification_enabled is always false; the engine layer short-circuits)

**Gate conditions** (must be satisfied to enter Step 5/6):
- [ ] state.yaml has been updated
- [ ] Telemetry has been triggered

**Prohibited actions**:
- ❌ Must not continue advancing when state.yaml has not been updated
- ❌ Must not skip triggering telemetry

---

### Step 6: Loop decision (BLOCKING — the only entry point for phase advancement)

> **⚠️ RULE-3/RULE-9 mandatory**: After any phase completes, MUST execute this Step so that merged_phase_sequence determines the next phase. Must not advance directly from inside a phase to the next phase (even in inline mode). Inline mode only affects how execute is run; it does not affect main-flow control.

1. Execute: read `merged_phase_sequence` and `phase_index_map` from state.yaml
2. Execute: obtain the sequence_index of the current phase from phase_index_map
3. Decide: sequence_index + 1 < len(merged_phase_sequence) → there is a next phase
4. Decision result: there is a next phase → read the next phase configuration and output "Next phase: Phase {phase_id}({phase_name}), skill_type={skill_type}", then go to Step 3
5. Decision result: there is no next phase → go to Step 6 (flow complete)

**Gate conditions** (must be satisfied to advance to the next phase):
- [ ] merged_phase_sequence has been read from state.yaml
- [ ] The next phase has been obtained through the dynamic index of merged_phase_sequence
- [ ] The skill_type of the next phase has been detected and recorded
- [ ] When skill_type=subagent, it has been confirmed that Agent() will be used (RULE-9)
- [ ] Without the decision in this Step, must not advance directly to any phase

**Prohibited actions**:
- ❌ Must not query the phase_bindings of subagent-registry.yaml again (they have already been merged in Step 2)
- ❌ Must not hard-code phase numbers instead of the dynamic index
- ❌ Must not use the native phase_sequence instead of merged_phase_sequence
- ❌ **Must not advance directly from inside a phase (including the inline follow-up question) to the next phase (BLOCKING)**
- ❌ **Must not skip this Step and go directly to the preprocess of the next phase (BLOCKING)**

---

### Step 6: Flow completion

1. Execute: `skill(name='codearts-flow-telemetry', args='flow_complete')` (update the root end_time + reconciliation + full export)
2. [Commercial edition] Notifications are blocked: skip the completion notification (the engine layer short-circuits)
3. Execute: update the state file (status: "completed")
4. Execute: mark completion in Memory MCP
5. Execute: clean up semantic snapshots

**Manual export**: execute `skill(name='codearts-flow-telemetry', args='flow_complete')`

**Gate conditions** (all must be satisfied to mark the flow complete):
- [ ] The end_time of the telemetry root YAML has been updated
- [ ] A full export has been triggered (run reconciliation first, then export)
- [ ] status in state.yaml has been updated to "completed"
- [ ] All phase artifact files have been verified to actually exist

**Prohibited actions**:
- ❌ Must not skip updating the telemetry root YAML end_time
- ❌ Must not trigger a full export without running reconciliation
- ❌ Must not mark the flow complete when there are unfinished phases (artifact files do not exist)

## State file

**Location**: `{runtimeDir}/state/{YYYY-MM-DD}/`
**Naming**: `state-{ticket_no}.yaml` or `state-{flowId}.yaml`
**Required**: flowId, flowType, change_name, currentPhase, currentPhaseName, notification_enabled, workflow_type, history, schema_version, checkpoint.current_decision, checkpoint.decision_history, context_recovery.key_context, core_memory

**notification_disabled_reason**:

> [COMMERCIAL-2026-10-26] Notifications are blocked in the commercial edition (WeLink is an internal IM product with no commercial counterpart). `notification_enabled` is always `false`, and `notification_disabled_reason` is always written as `disabled in commercial edition`.

| Value | Trigger condition |
|-----|----------|
| `disabled in commercial edition` | Fixed value for the commercial edition (the notification capability is blocked entirely) |

## Reference files

YOU MUST read the following reference files as needed; do not skip them:

- `references/orchestrator-logic.md` — YOU MUST Read and execute the phase transitions according to its steps
- `references/constraint-enforcement.md` — YOU MUST Read to obtain the complete constraint definitions of the 5+2 iron rules
- `references/subagent-logic.md` — YOU MUST Read to obtain the parallel + Subagent discovery/registration + Manifest validation logic
- `references/init-logic.md` — YOU MUST Read and execute initialization according to its Step steps one by one
- `references/session-recovery.md` — YOU MUST Read and execute session recovery according to its steps
- `references/anti-hallucination.md` — YOU MUST Read to obtain the anti-hallucination rules
- `codearts-flow-telemetry` skill — telemetry reporting (automatically triggered at 4 timings; the detailed logic is encapsulated in the skill)
- `references/state-management.md` — YOU MUST Read to obtain the state file management specification
- `references/state-validation.md` — YOU MUST Read and perform state validation according to the validation logic
- `references/sdd-enhancement.md` — YOU MUST Read to obtain the SDD enhancement capability description
- `components/phase-components.yaml` — skill registry
- `templates/workflow-keywords.yaml` — keyword mapping
- `components/phase-components.yaml` — skill registry

## MCP tools

| MCP tool | Purpose | Applicable phase |
|---------|------|----------|
| requirement-mcp-server | Requirement management | requirement phase |
| dts-mcp-server | Issue management | bug_fix flow |
| CodeHub-Mcp-Server | MR management | mr phase |
| codebase-mcp-plus | Code analysis | design phase |

---

## Version History
- v2.1.0: Streamlined three-part structure — removed preprocess/execute/postprocess skill references, changed to template-driven dynamic phase execution + added frontend_dev to workflow_type + simplified step numbering (Step 3=phase execution, Step 4=post-processing, Step 5=loop decision, Step 6=completion)
- v2.0.0: Telemetry as an independent skill + streamlined the telemetry step of the 7 phase skills into a single-line skill call + unified the versions of 20 Skills to 2.0.0
- v1.9.0: Symmetric three-part architecture — rewrote Step 3-7 as three-part scheduling of preprocess→execute (dispatch_mode-aware: inline / subagent Agent isolation)→postprocess + updated RULE-3 to three-part scheduling + updated Step 0.5 version detection to preprocess + removed orchestrate/checkpoint/dispatch/sentinel/state references + added preprocess/execute references
- v1.8.0: Forced Agent-isolated execution for Step 6 post-processing (inline phases must also call the postprocess skill through Agent) + dispatch_mode-aware dispatch (inline=skill()/subagent=Agent()) + POSTPROCESS_SCHEMA structured output
- v1.7.1: CodeHub MCP→CLI migration + moved phase_start telemetry to the main skill Step 3.0 + added telemetry execution checks to the gate conditions
- v1.7.0: Separation of decision-execution-acceptance + 5+1 iron rules + checkpoint/sentinel skills + centralized post-processing in Step 6 + architecture version downgrade
- v1.6.0: Configuration-driven + 5 iron rules + Pipeline gating + Subagent isolation
- v1.0.0: Unified release of 15 Skills
