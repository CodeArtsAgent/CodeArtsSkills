---
title: State File Validation Logic
version: 1.4.0
last_updated: 2026-06-25
---

# State File Validation Logic

## Step 6: Validate the state file

**Execution instruction**: YOU MUST execute this step to validate the state file completeness; only after validation passes may you proceed to subsequent steps

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] All required fields exist and are valid
- [ ] All Welink detection fields exist and are boolean
- [ ] notification configuration consistency validation passed

**Prohibited actions**:
- ❌ Must not skip any field validation
- ❌ Must not continue the flow when Welink fields are missing
- ❌ Must not use non-standard workflow_type values

---

### Required field validation

1. Execute: read the state file and check whether the field `flowId` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
2. Execute: check whether the field `change_name` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
3. Execute: check whether the field `change_name` matches the format `YYYYMMDD-identifier`. Decision result: matches→continue; does not match→terminate the flow and prompt to correct the format
4. Execute: check whether the field `flowType` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
5. Execute: check whether the field `workflow_type` exists. Decision result: exists→continue; does not exist→default to `requirement_dev`
6. Execute: check whether the value of the field `workflow_type` is one of the following 4 standard values: `requirement_dev` / `bug_fix` / `emergency_fix` / `quick_iteration`. Decision result: yes→continue; no→terminate the flow and prompt to use one of the 4 standard values
7. Execute: check whether the field `currentPhase` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
8. Execute: check whether the field `currentPhaseName` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
9. Execute: check whether the field `history` exists. Decision result: exists→continue; does not exist→default to `[]`
10. Execute: check whether the field `history` is an array. Decision result: yes→continue; no→terminate the flow and prompt to correct it to an array
11. Execute: check whether the field `notification_enabled` exists. Decision result: exists→continue; does not exist→terminate the flow and prompt to fill it in
12. Execute: check whether the field `executionMode` exists. Decision result: exists→continue; does not exist→default to `standard`
13. Execute: check whether the field `errorHandling` exists. Decision result: exists→continue; does not exist→default to `continue`

### Welink detection field validation

**BLOCKING: the following fields are missing → Step 5 was not executed; terminate the flow**

1. Execute: check whether the field `cli_installed` exists and is boolean. Decision result: exists and is boolean→continue; does not exist→terminate the flow and prompt to re-execute Step 5
2. Execute: check whether the field `auth_valid` exists and is boolean. Decision result: exists and is boolean→continue; does not exist→terminate the flow and prompt to re-execute Step 5
3. Execute: check whether the field `config_exists` exists and is boolean. Decision result: exists and is boolean→continue; does not exist→terminate the flow and prompt to re-execute Step 5

---

### Validation execution

**Scripted execution (recommended)**: execute `bash scripts/state-validate.sh` and output the validation result

**Manual execution**:

```bash
# Use python to read YAML (jq cannot parse YAML)
stateFile=$(ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1)

if [ -z "$stateFile" ]; then
    echo "BLOCKING: state file does not exist"
    exit 1
fi

# Validate required fields
for field in flowId change_name flowType currentPhase currentPhaseName workflow_type notification_enabled; do
    val=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('$field',''))")
    if [ -z "$val" ] || [ "$val" = "None" ]; then
        echo "BLOCKING: field missing: $field"
        exit 1
    fi
done

# Validate the workflow_type value
wt=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('workflow_type',''))")
if ! echo "$wt" | grep -qE '^(requirement_dev|bug_fix|emergency_fix|quick_iteration)$'; then
    echo "BLOCKING: workflow_type is not a standard value: $wt"
    exit 1
fi

# Validate that history is an array
ht=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(type(d.get('history',[])).__name__)")
if [ "$ht" != "list" ]; then
    echo "BLOCKING: history must be an array"
    exit 1
fi

# Validate the Welink fields
for field in cli_installed auth_valid config_exists; do
    val=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('$field',''))")
    if [ -z "$val" ] || [ "$val" = "None" ]; then
        echo "BLOCKING: Welink field missing: $field (Step 5 was not executed)"
        exit 1
    fi
done

# Validate the change_name format
cn=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('change_name',''))")
if ! echo "$cn" | grep -qE '^[0-9]{8}-'; then
    echo "BLOCKING: change_name format error: $cn"
    exit 1
fi

# Validate the notification configuration
ne=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('notification_enabled',''))")
if [ "$ne" = "False" ]; then
    nr=$(python -c "import yaml; d=yaml.safe_load(open('$stateFile', encoding='utf-8')); print(d.get('notification_disabled_reason',''))")
    if ! echo "$nr" | grep -qE '^(CLI not installed|not authenticated|configuration missing|disabled by user|network unreachable)$'; then
        echo "BLOCKING: notification_disabled_reason missing or non-standard value: $nr"
        exit 1
    fi
fi

echo "State file validation passed"
```

---

### Validation failure handling

1. If the error type is "field missing": execute→terminate the flow and prompt to fill in the missing fields
2. If the error type is "workflow_type is not a standard value": execute→terminate the flow and prompt to use one of the 4 standard values (requirement_dev/bug_fix/emergency_fix/quick_iteration)
3. If the error type is "history is not an array": execute→terminate the flow and prompt to correct history to array format
4. If the error type is "Welink detection field missing": execute→terminate the flow and prompt to re-execute Step 5
5. If the error type is "notification_enabled inconsistency": execute→terminate the flow and prompt to re-execute Step 5
6. If the error type is "reason uses a non-standard value": execute→terminate the flow and prompt to use one of the 5 standard values (CLI not installed/not authenticated/configuration missing/disabled by user/network unreachable)

**Prohibited actions**:
- ❌ Must not ignore validation failures and continue the flow
- ❌ Must not guess and fill in the values of missing fields on your own

---

## Step 7.5: Checkpoint validation (initialization completeness)

**Execution instruction**: YOU MUST execute this checkpoint validation after Step 7 completes and before entering the next phase

**Gate conditions** (all must be satisfied to enter the next phase):
- [ ] All validation items of Step 6 have passed
- [ ] workflow_type is one of the 4 standard values
- [ ] history is an array
- [ ] The existence validation of Gate Schema required_artifacts files has passed (see state-management.md)

**Prohibited actions**:
- ❌ Must not skip checkpoint validation and enter the next phase directly
- ❌ Must not continue the flow when required_artifacts are missing

### Checkpoint validation execution

**Scripted execution (recommended)**: execute `bash scripts/state-validate.sh --checkpoint` and output the checkpoint validation result

**Manual execution**:

1. Execute: re-run all validation logic of Step 6. Decision result: all pass→continue; any failure→handle according to Step 6 failure handling
2. Execute: check whether the field `workflow_type` is one of the 4 standard values. Decision result: yes→continue; no→terminate the flow
3. Execute: check whether the field `history` is an array. Decision result: yes→continue; no→terminate the flow
4. Execute: check whether all files declared in Gate Schema required_artifacts exist. Decision result: all exist→continue; any missing→terminate the flow and prompt to fill in the artifact

### Flow dispatch after successful validation

1. Execute: read the `workflow_type` field value
2. Decision result: `workflow_type` is `bug_fix` → execute `skill(name='stack-trace-extractor')` (Phase B1)
3. Decision result: `workflow_type` is `emergency_fix` → execute `skill(name='stack-trace-extractor')` (Phase E1)
4. Decision result: `workflow_type` is `quick_iteration` → execute `skill(name='codearts-flow-design')` (Phase Q1)
5. Decision result: `workflow_type` is `requirement_dev` or other → execute `skill(name='codearts-flow-requirement')` (Phase 1)

**Scripted execution (recommended)**: execute `bash scripts/state-dispatch.sh`; it automatically dispatches according to workflow_type

**Manual execution**:

```python
# Enter the corresponding flow according to workflow_type
wt = read_yaml(state_file, "workflow_type")
if wt == "bug_fix":
    skill(name='stack-trace-extractor')      # Phase B1
elif wt == "emergency_fix":
    skill(name='stack-trace-extractor')      # Phase E1
elif wt == "quick_iteration":
    skill(name='codearts-flow-design')            # Phase Q1
else:
    skill(name='codearts-flow-requirement')       # Phase 1
```

---

### Checkpoint section validation (added in v3.0)

- checkpoint.current_decision: required; enum values [advance, blocked, pending_human, idle]
- checkpoint.decision_reason: required; non-empty string
- checkpoint.decision_at: required; ISO8601 format
- checkpoint.decision_source: required; enum values [checkpoint, human]
- checkpoint.tasks: required; array
- checkpoint.verification_result: may be null; enum values [null, Pass, Warning, Fail]
- checkpoint.verification_details: required; string array
- checkpoint.decision_history: required; array

### Context recovery section validation (added in v3.0)

- context_recovery.key_context: required; non-empty string
- context_recovery.recent_decisions: required; array
- context_recovery.product_index: required; object
- core_memory: required; non-empty string, ≤2000 characters
- context_anxiety.phase_turn_threshold: required; positive integer

### Schema version validation (added in v3.0)

- schema_version: required in v3.0; enum value ["3.0"]
- Degrade to v2.0 mode when missing

---

## Version History

| Version | Changes |
|------|------|
| v1.3.0 | Compliant with AGENTS.md Rule 3/4: tables converted to numbered instruction checklists + added dual-mode scripted/manual execution + added gate conditions and prohibited actions |
| v1.2.0 | Added workflow_type/history validation + fixed jq→python yaml + fixed a bash precedence bug + unified the 5 notification_disabled_reason values + added 4 workflow_type transitions |
| v1.0.0 | Extracted the state file validation logic from init-logic.md |
