---
title: State Management (Dual-Track)
version: 1.6.0
last_updated: 2026-06-30
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# State Management

## Constraint rules

- ❌ Prohibited to create state.yaml when change_name is not defined
- ❌ Prohibited to skip the .codespec.yaml association check
- ❌ Prohibited to store change metadata in state.yaml (it should be in .codespec.yaml)
- ❌ Prohibited to store session runtime state in .codespec.yaml (it should be in state.yaml)
- ❌ Prohibited to omit the workflow_type and history fields (RULE-4)

---

## Dual-Track Positioning

### Track 1: state.yaml (Session Runtime State)

**Execution instruction**: YOU MUST understand the Track 1 role according to the following steps

1. Confirm the role: state.yaml is the session runtime state, recording the execution progress, artifact paths, and user decisions of the current session
2. Confirm the responsibilities: flowId, flowType, workflow_type, currentPhase, currentPhaseName, history, products, user_decisions, notification_enabled, notification_disabled_reason, executionMode, errorHandling
3. Confirm the lifecycle: created at session start → updated at phase transition → merged into .codespec.yaml on archive
4. Confirm the location: `.codearts-flow/state/` + `{YYYY-MM-DD}` + `/state-` + `{ticket_no}` + `.yaml` or `state-{flowId}.yaml`

**Gate conditions** (all must be satisfied to continue):
- [ ] It has been clarified that the role of state.yaml is session runtime state
- [ ] It is understood that the responsibility scope does not include change metadata

**Prohibited actions**:
- ❌ Must not store change metadata other than change_name in state.yaml

### Track 2: .codespec.yaml (Change Metadata)

**Execution instruction**: YOU MUST understand the Track 2 role according to the following steps

1. Confirm the role: .codespec.yaml is the change metadata, recording the change status, phase progress, and session summary
2. Confirm the responsibilities: change_name, ticket_no, status, phases, sessions_summary
3. Confirm the lifecycle: created at flow start → updated on phase completion → complete on archive
4. Confirm the location: `codespec/changes/{change-name}/.codespec.yaml`

**Gate conditions** (all must be satisfied to continue):
- [ ] It has been clarified that the role of .codespec.yaml is change metadata
- [ ] It is understood that the responsibility scope does not include session runtime state

**Prohibited actions**:
- ❌ Must not store session runtime state data in .codespec.yaml

### Bridge Mechanism: change_name

**Execution instruction**: YOU MUST understand the bridging mechanism according to the following steps

1. Confirm: state.yaml stores change_name to point to .codespec.yaml
2. Confirm: a change can have multiple sessions, and change_name is used as the unique identifier to associate the two
3. Decision result: change_name is defined → the dual-track association is normal; change_name is not defined → BLOCKING; change_name must be defined first

**Prohibited actions**:
- ❌ Must not create state.yaml when change_name is not defined

---

## Required Fields (v1.6.0)

### Step 1: Initialize the required fields of state.yaml

**Scripted execution (recommended)**: execute `bash scripts/state-init.sh {change_name} {workflow_type}`; the script automatically generates state.yaml containing all required fields

**Manual execution**:

1. Execute: create the file `.codearts-flow/state/{YYYY-MM-DD}/state-{ticket_no}.yaml`
2. Execute: write the following required fields (null placeholders to be backfilled from bash command results in subsequent steps):

```yaml
# Required fields
flowId: null                          # Unique flow identifier, backfilled in Step 2
flowType: null                        # Flow type, backfilled in Step 2
change_name: "{change_name}"          # Format: YYYYMMDD-identifier, bridges .codespec.yaml
currentPhase: 0                       # Current phase number
currentPhaseName: null                # Current phase name, backfilled in Step 2
workflow_type: null                   # Added in v6.0.0, backfilled in Step 2
history: []                           # Added in v6.0.0, phase transition history
notification_enabled: null            # Welink notification switch, backfilled in the notification check step
notification_disabled_reason: null    # Conditionally required (when enabled=false)

# Conditionally required fields (null placeholders, backfilled in the notification check step)
cli_installed: null                   # Welink CLI installation status
auth_valid: null                      # Welink authentication status
config_exists: null                   # Welink configuration file status

# Optional fields
ticket_no: null                       # Requirement/issue ticket
products: {}                          # Artifact path mapping
user_decisions: {}                    # Q&A decision records
executionMode: "standard"             # Execution mode (default standard)
errorHandling: "continue"             # Error handling strategy (default continue)
created_at: null                      # Creation time
last_updated: null                    # Update time
executor: "AI Agent"                  # Executor (default "AI Agent")

# Telemetry fields
telemetry:
  trace_id: null                      # 128-bit hex, generated in the init step
  root_span_id: null                  # 64-bit hex, generated in the init step
  phase_index: []                     # Phase index array; each entry contains phase/span_id/status/tool_call_count/decision_count

# skill_calls state tracking (RULE-7.6)
skill_calls_status: []                # Execution status of the current phase's skill_calls, initialized by Step 3.1.7
# Format of each entry:
#   - skill_name: "{skill_name}"      # Bound skill name
#     phase: "{phase}"                # Target phase number
#     step: "{step}"                  # Target step number
#     position: "{position}"          # before/after/replace_step
#     status: "pending"               # pending → in_progress → completed/failed/skipped
#     executed_at: null               # Execution completion time
#     error: null                     # Failure reason (only when failed)
```

3. Decision result: the file is created successfully and the fields are complete → continue; fields are missing → BLOCKING; fill in the missing fields and retry

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The state.yaml file has been created
- [ ] All required fields have been written (may be null placeholders)
- [ ] The workflow_type and history fields have not been omitted (RULE-4)

**Prohibited actions**:
- ❌ Must not omit the workflow_type and history fields
- ❌ Must not hard-code default values for required fields (use null placeholders and backfill in subsequent steps)

### Step 2: Write the history array structure

1. Execute: add a phase transition record to the history array, in the following format:

```yaml
history:
  - phase: "1"                        # requirement_dev uses numbers, bug_fix uses B+number, emergency_fix uses E+number, quick_iteration uses Q+number
    phase_name: "Requirement analysis"
    completed_at: "2026-06-12T08:30:00Z"
    products: ["proposal.md", "delta-spec.md"]
```

2. Decision result: the history array format is correct → continue; the phase encoding does not comply with the rules → correct it and retry

**Prohibited actions**:
- ❌ Must not omit phase_name or completed_at

### Step 3: Initialize the required fields of .codespec.yaml

**Scripted execution (recommended)**: execute `bash scripts/codespec-init.sh {change_name}`; the script automatically generates .codespec.yaml containing all required fields

**Manual execution**:

1. Execute: create the file `codespec/changes/{change-name}/.codespec.yaml`
2. Execute: write the following required fields:

```yaml
change_name: "{change_name}"          # Required
status: "not_started"                 # Required; enum: not_started | in_progress | completed | archived
phases:                               # Required
  requirement: "not_started"          # Enum: not_started | in_progress | completed | skipped
  design: "not_started"
  development: "not_started"
  code_check: "not_started"
  review: "not_started"
  testing: "not_started"
  mr: "not_started"
sessions_summary: []                  # Multi-session summary
```

3. Decision result: the file is created successfully and the fields are complete → continue; fields are missing → BLOCKING; fill in the missing fields and retry

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The .codespec.yaml file has been created
- [ ] The change_name field is consistent with that in state.yaml
- [ ] All phases sub-fields have been written

**Prohibited actions**:
- ❌ Must not store session runtime state data in .codespec.yaml

---

## Step 4: Determine file naming and paths

**Scripted execution (recommended)**: execute `bash scripts/state-path.sh {ticket_no} {flowId}`; the script outputs the complete state.yaml path and .codespec.yaml path

**Manual execution**:

1. Decide whether ticket_no exists:
   - ticket_no exists → execute step 2
   - ticket_no does not exist → execute step 3

2. Execute: name state.yaml as `state-{ticket_no}.yaml`, for example: `state-SR2000010100001.yaml`

3. Execute: name state.yaml as `state-{flowId}.yaml`, for example: `state-codearts-flow-20260603-1430.yaml`

4. Decide the .codespec.yaml path:
   - ticket_no exists → execute: the path is `codespec/changes/{YYYYMMDD}-{ticket_no}/.codespec.yaml`
   - ticket_no does not exist → execute: the path is `codespec/changes/{YYYYMMDD}-{keyword}/.codespec.yaml`

5. Decision result: the file name and path have been determined → continue; the naming cannot be determined → BLOCKING; confirm via AskUserQuestion

**Prohibited actions**:
- ❌ Must not use non-standard naming formats

---

## Step 5: Gate Schema validation (RULE-2)

**Execution instruction**: YOU MUST complete Gate Schema validation before executing a phase

**Scripted execution (recommended)**: execute `bash scripts/gate-schema-check.sh {workflow_type} {change_name}`; the script automatically checks all pre-requisite artifacts and outputs the validation result

**Manual execution**:

1. Execute: read `templates/workflow-templates/{workflow_type}.yaml` to obtain gate_schema
2. Decision result: gate_schema exists and required_artifacts is non-empty → execute step 3; gate_schema does not exist or required_artifacts is empty → no preconditions; validation passed
3. Execute: check whether each file in required_artifacts exists under `codespec/changes/{change_name}/`
4. Decision result: all files exist → validation passed, continue; some files are missing → BLOCKING → AskUserQuestion prompts the missing artifacts

**Gate conditions** (all must be satisfied to enter phase execution):
- [ ] gate_schema has been read (or it has been confirmed that there are no preconditions)
- [ ] All required_artifacts exist
- [ ] Missing artifacts have been handled via AskUserQuestion

**Prohibited actions**:
- ❌ Must not skip Gate Schema validation
- ❌ Must not continue executing the phase when required artifacts are missing

---

## Version History

| Version | Changes |
|------|------|
| v1.6.0 | Added the skill_calls_status field (RULE-7.6 three-step closed loop state tracking), including the state machine enum (pending/in_progress/completed/failed/skipped) |
| v1.5.0 | Added the required fields workflow_type/history + Gate Schema validation + removed the HARD-GATE tag in favor of iron rule references |
| v1.4.0 | Dual-track parallel positioning + change_name bridging |
