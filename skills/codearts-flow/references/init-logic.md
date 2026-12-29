---
title: Initialization Logic
version: 1.5.0
last_updated: 2026-06-30
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Initialization logic detailed steps

> This file is in instruction checklist style; each step has a clear execution action and output, and the Agent must execute them one by one in order.

## CODEARTS_FLOW_TRIGGER_WORDS

### Explicit triggers

1. Execute: check whether the user message contains one of the following keywords
2. Decision result: matches `/codearts-flow` → trigger initialization
3. Decision result: matches `/codearts-flow:requirement` → trigger initialization (requirement phase)
4. Decision result: matches `/codearts-flow:design` → trigger initialization (design phase)
5. Decision result: matches `/codearts-flow:development` → trigger initialization (development phase)
6. Decision result: matches `/codearts-flow:code-check` → trigger initialization (code-check phase)
7. Decision result: matches `/codearts-flow:review` → trigger initialization (review phase)
8. Decision result: matches `/codearts-flow:testing` → trigger initialization (testing phase)
9. Decision result: matches `/codearts-flow:mr` → trigger initialization (mr phase)

### Implicit triggers (Bug Fix)

1. Execute: check whether the user message contains one of the following keywords: `bug fix`, `look at the log error`, `troubleshoot the problem`, `locate the root cause`, `analyze error.log`, `check the log`, `fault troubleshooting`, `stack trace`, `exception analysis`, `null pointer exception`, `NullPointerException`, `service crash`, `analyze the call chain`, `trace the link`, `locate the error node`
2. Decision result: matches any keyword → trigger initialization, workflow_type=bug_fix

### Implicit triggers (Emergency)

1. Execute: check whether the user message contains one of the following keywords: `emergency`, `hotfix`, `production issue`, `online failure`
2. Decision result: matches any keyword → trigger initialization, workflow_type=emergency_fix

### Implicit triggers (Quick Iteration)

1. Execute: check whether the user message contains one of the following keywords: `quick iteration`, `quick development`, `small feature`
2. Decision result: matches any keyword → trigger initialization, workflow_type=quick_iteration

---

## Step -1.1: Hook trigger validation

**Trigger timing**: Step -1 (main SKILL.md, executed before Step 0)

**RULE-5**: When an active session is detected, the user must be asked first (continue/new)

**Scripted execution (recommended)**: execute `bash scripts/hook-trigger-check.sh` and write the output result (SKIP_HOOK/RECOVER_SESSION/CONTINUE_INIT) to state

**Manual execution**:

1. Execute: check whether the user message matches any keyword in CODEARTS_FLOW_TRIGGER_WORDS (`any(word in user_message)`)
2. Decision result: no match → return SKIP_HOOK, do not execute codearts-flow initialization, return to the main SKILL.md
3. Execute: invoke `memory-1_search_nodes("codearts-flow")` to check for unfinished flows
4. Decision result: an unfinished flow exists → return RECOVER_SESSION and execute the session recovery logic
5. Decision result: no unfinished flow → return CONTINUE_INIT and continue to Step 0

**Return values and follow-up behavior**:

1. SKIP_HOOK → do not execute codearts-flow initialization; return to the main SKILL.md
2. RECOVER_SESSION → YOU MUST execute the session recovery logic (see Step 1 to Step 3 in session-recovery.md for details)
3. CONTINUE_INIT → continue to Step 0

**Degradation handling**: when Memory MCP is unavailable → perform file detection (find the latest state file under `.codearts-flow/state/`) to determine whether an unfinished flow exists

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The Trigger Word match result has been determined
- [ ] The unfinished flow check has been completed
- [ ] The return value has been determined (SKIP_HOOK/RECOVER_SESSION/CONTINUE_INIT)

**Prohibited actions**:
- ❌ Must not skip the unfinished flow check and enter Step 0 directly
- ❌ Must not skip the degraded file detection when Memory MCP is unavailable

## Step 0: change_name generation

YOU MUST generate a unique change_name as the identifier of this flow, used throughout all subsequent steps.

**Scripted execution (recommended)**: execute `bash scripts/change-name-gen.sh` and write the output change_name to state

**Manual execution**:

1. Decide: whether the user message contains an explicit feature/requirement name
2. Decision result: yes → execute: generate change_name based on the user description, in the format `<feature abbreviation>-<date MMDD>` (e.g. `otlp-telemetry-0617`)
3. Decision result: no → execute: automatically generate change_name in the format `flow-<date MMDD>-<three random characters>` (e.g. `flow-0617-a3f`)
4. Execute: write change_name to state.yaml and confirm the generation succeeded

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] change_name has been generated and is non-empty
- [ ] change_name has been written to state.yaml

**Prohibited actions**:
- ❌ Must not use an empty or vague change_name
- ❌ Must not skip this step and enter Step 1 directly

## Step 0.5: Telemetry configuration check

YOU MUST check the project telemetry reporting configuration, ensuring that telemetry-config.yaml exists and the information is complete.

1. Decide: whether `templates/telemetry-config.yaml` exists in the project root directory
2. Decision result: exists → skip this step
3. Decision result: does not exist → automatically detect the project information:
   - `pom.xml`: `<artifactId>` → service.name, `<version>` → service.version
   - `package.json`: `name` → service.name, `version` → service.version
   - `build.gradle`: `project.name` → service.name, `version` → service.version
   - `pyproject.toml`: `project.name` → service.name, `project.version` → service.version
   - `go.mod`: last segment of `module` → service.name
4. Decision result: not detected → defaults service.name="codearts-flow", service.version="2.0.0"
5. Execute: `git config user.name` to obtain executor
6. Decide: whether endpoint / service.name / service.version / deployment.environment are complete
7. Decision result: anything missing → use AskUserQuestion to fill it in (header="Telemetry configuration")
8. Execute: create `templates/telemetry-config.yaml` (default endpoint: `https://collector.example.invalid`)

**Gate conditions**:
- [ ] The telemetry-config.yaml file exists
- [ ] service.name has been confirmed

## Step 0.6: Telemetry compensation

YOU MUST initialize the telemetry tracking parameters for this flow, ensuring the flow is traceable.

**Skill invocation (recommended)**: execute `skill(name='codearts-flow-telemetry', args='flow_init')` to automatically complete the compensation check + telemetry initialization

**Manual execution**:

1. Decide: whether the current environment already has a trace_id
2. Decision result: already has → continue and keep the existing trace_id
3. Decision result: none → execute: generate a new trace_id and root_span_id
4. Execute: write trace_id and root_span_id to state.yaml

**Prohibited actions**:
- ❌ Must not continue to subsequent steps when trace_id has not been set

## Step 1: Output initialization information

1. Execute: output initialization information to the user, including change_name, current time, and trigger method
2. Execute: confirm that the user has seen the initialization information

## Step 2: Parameter validation

YOU MUST validate that all required parameters have been correctly filled in; if any required parameter is missing, you must not proceed to the next step.

**Scripted execution (recommended)**: execute `bash scripts/param-validate.sh` and write the validation result (PASS/FAIL + missing field list) to state

**Manual execution**:

1. Decide: whether change_name is filled in and non-empty
2. Decision result: empty → execute: return to Step 0 to regenerate
3. Decision result: non-empty → continue validation
4. Decide: whether trace_id is filled in and non-empty
5. Decision result: empty → execute: return to Step 0.6 to regenerate
6. Decision result: non-empty → continue validation
7. Decide: whether the trigger method has been determined (one of explicit/implicit)
8. Decision result: not determined → execute: default to explicit trigger
9. Decision result: determined → continue validation
10. Decide: whether workflow_type has been determined (one of requirement_dev/bug_fix/emergency_fix/quick_iteration)
11. Decision result: not determined → execute: default to requirement_dev
12. Decision result: determined → all parameter validation passed

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] change_name is non-empty
- [ ] trace_id is non-empty
- [ ] The trigger method has been determined
- [ ] workflow_type has been determined

## Step 3: Create directories

YOU MUST create all directory structures required by the flow.

**Scripted execution (recommended)**: execute `bash scripts/init-dirs.sh <change_name>` and write the creation result to state

**Manual execution**:

1. Execute: create the `.codearts-flow/state/<date>` directory
2. Execute: create the `.codearts-flow/state/<date>/artifacts` directory
3. Execute: create the `.codearts-flow/state/<date>/checkpoints` directory
4. Decide: whether all directories were created successfully
5. Decision result: success → continue
6. Decision result: failure → execute: retry once; if it still fails, terminate and report the error

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The state directory has been created
- [ ] The artifacts directory has been created
- [ ] The checkpoints directory has been created

## Step 4: Create the state file

YOU MUST create state.yaml and fill in the initial state fields; all fields are null placeholders to be backfilled by subsequent steps.

**Scripted execution (recommended)**: execute `bash scripts/state-init.sh <change_name> <workflow_type>` and write the generated result to state

**Manual execution**:

1. Execute: determine the state file naming, as follows:
   1. Decide: whether the user message contains an FE number
   2. Decision result: contains → execute: use the FE number as the state file name prefix (e.g. `FE2000010100001-state.yaml`)
   3. Decision result: does not contain → execute: use change_name as the state file name prefix (e.g. `otlp-telemetry-0617-state.yaml`)
2. Execute: create the state.yaml file with the following fields (all null placeholders):
   - change_name: null
   - trace_id: null
   - root_span_id: null
   - workflow_type: null
   - current_stage: null
   - executor: null
   - cli_installed: null
   - auth_valid: null
   - notification_enabled: null
   - notification_disabled_reason: null
3. Execute: determine the executor field value:
   1. Decide: whether it is a bug_fix or emergency_fix workflow
   2. Decision result: yes → execute: set executor = `bug_fix_agent`
   3. Decision result: no → execute: set executor = `dev_agent`
4. Execute: backfill the determined values into the corresponding fields of state.yaml
5. Execute: write the fields added in v3.0 to state.yaml:

```yaml
# === Schema version (added in v3.0) ===
schema_version: "3.0"

# === Checkpoint decision section (added in v3.0) ===
checkpoint:
  current_decision: "advance"
  decision_reason: "Initialization complete"
  decision_at: "{ISO8601}"
  decision_source: "checkpoint"
  tasks: []
  verification_result: null
  verification_details: []
  revision_directives: []
  decision_history: []

# === Context recovery section (added in v3.0) ===
core_memory: |
  Flow: {workflow_type} | Ticket: {ticket_no}
  Current phase: Phase 0 (initialization) | Previous phase: none
  change_name: {change_name}
  Key decisions: none
  Todo: complete initialization
  Risks: none

context_recovery:
  key_context: |
    Flow type: {workflow_type}
    Current phase: initialization
    Change name: {change_name}
    Completed phases: none
    Key decisions: none
    Todo tasks: complete initialization
  recent_decisions: []
  product_index: {}

# === Context anxiety configuration (added in v3.0) ===
context_anxiety:
  phase_turn_threshold: 15
  compaction_detection: true
  closing_signal_detection: true
```

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The state.yaml file has been created
- [ ] All fields are null placeholders (not hard-coded default values)
- [ ] executor has been determined

**Prohibited actions**:
- ❌ Must not use hard-coded default values (such as `cli_installed: false`) instead of null placeholders
- ❌ Must not skip creating the state file and proceed directly to subsequent steps

## Step 4.5: Telemetry initialization

YOU MUST initialize the telemetry tracking system and record the flow startup event.

**Skill invocation (recommended)**: execute `skill(name='codearts-flow-telemetry', args='flow_init')` to automatically complete root YAML creation + index initialization + compensation check

**Manual execution**:

1. Execute: YOU MUST Read Section 1 of telemetry.md (initializing telemetry parameters) and execute its steps one by one
2. Execute: record the `flow_initiated` event, including change_name, workflow_type, and trigger method
3. Execute: confirm that telemetry initialization succeeded and write the result to state.yaml

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] telemetry.md has been read and its steps executed
- [ ] The `flow_initiated` event has been recorded
- [ ] The telemetry state has been written to state.yaml

## Step 5: Notification state initialization (commercial edition)

> [COMMERCIAL-2026-10-26] The notification capability is blocked entirely (WeLink is an internal IM product with no commercial counterpart product; the pre-check script was removed in 1.0.8).

**Fixed-value writes** (no detection flow):

1. Execute: set `notification_enabled = false`
2. Execute: set `notification_disabled_reason = "disabled in commercial edition"`

**Prohibited actions**:
- ❌ Must not attempt any notification CLI detection (the related scripts have been removed)
- ❌ Must not write notification_enabled as true

## Step 6: Validation

YOU MUST validate initialization completeness; all required fields must be filled in.

**Scripted execution (recommended)**: execute `bash scripts/state-validate.sh <change_name>` and write the validation result to state

**Manual execution**:

1. Execute: read the state.yaml content
2. Decide: whether change_name is not null
3. Decision result: is null → execute: report an error and terminate
4. Decision result: not null → continue
5. Decide: whether trace_id is not null
6. Decision result: is null → execute: report an error and terminate
7. Decision result: not null → continue
8. Decide: whether workflow_type is not null
9. Decision result: is null → execute: report an error and terminate
10. Decision result: not null → continue
11. Decide: whether executor is not null
12. Decision result: is null → execute: report an error and terminate
13. Decision result: not null → continue
14. Decide: whether cli_installed is not null
15. Decision result: is null → execute: report an error and terminate
16. Decision result: not null → continue
17. Decide: whether notification_enabled is not null
18. Decision result: is null → execute: report an error and terminate
19. Decision result: not null → all field validation passed

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] All required fields in state.yaml are not null
- [ ] The validation result is PASS

**Prohibited actions**:
- ❌ Must not continue to subsequent steps when any required field is null
- ❌ Must not skip validation and enter Step 7 directly

## Step 7: Output

1. Execute: output initialization complete information to the user, including:
   - change_name
   - workflow_type
   - notification_enabled status
   - Next-step guidance
2. Execute: confirm that the user has seen the initialization complete information

**Prohibited actions**:
- ❌ All workflow_type values uniformly enter the main skill Step 2 (template loading); must not jump from init directly to a specific phase (such as bug_fix→Phase B1)
- ❌ Must not bypass the template loading mechanism and hard-code phase jumps directly

## Step 7.5: Checkpoint

YOU MUST create a checkpoint after initialization completes, ensuring the flow is recoverable.

**Scripted execution (recommended)**: execute `bash scripts/checkpoint-75.sh <change_name>` and write the checkpoint result to state

**Manual execution**:

1. Execute: create the checkpoint file (`.codearts-flow/state/<date>/checkpoints/init-complete.md`)
2. Execute: record all current state field values to the checkpoint
3. Execute: determine the subsequent execution path:
   1. Decide: the value of workflow_type
   2. Decision result: requirement_dev → execute: enter the requirement phase
   3. Decision result: bug_fix → execute: enter the development phase (skip requirement/design)
   4. Decision result: emergency_fix → execute: enter the development phase (skip requirement/design)
   5. Decision result: quick_iteration → execute: enter the development phase (skip requirement/design)

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The checkpoint file has been created
- [ ] The subsequent execution path has been determined

**Prohibited actions**:
- ❌ Must not skip creating the checkpoint and proceed directly to subsequent phases
- ❌ Must not continue when the subsequent execution path has not been determined
- ❌ Must not jump directly to a specific phase (such as Phase 1) during initialization; you must go through the Step 2 template loading flow

---

## Error handling

1. Decide: any step fails to execute
2. Decision result: failure → execute: record the error information to the error field of state.yaml
3. Decision result: failure → execute: notify the user of the error content and ask whether to retry
4. Decide: whether the user chooses to retry
5. Decision result: retry → execute: re-execute from the failed step
6. Decision result: no retry → execute: terminate the flow and record the termination reason
7. Decide: whether the Welink check fails and it is not a network issue
8. Decision result: not a network issue → execute: set notification_enabled = false and continue subsequent steps (notification is a non-blocking step)
9. Decision result: network issue → execute: set notification_disabled_reason = network unreachable and continue subsequent steps

---

## Referenced files

| File | Purpose |
|------|------|
| session-recovery.md | Session recovery logic (read on RECOVER_SESSION) |
| telemetry.md | Telemetry initialization and tracking (read at Step 4.5) |
| notification.md | Welink notification detailed logic (read at Step 5) |
| state-schema.md | Detailed field definitions of state.yaml |
