#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# subagent-contract-check.sh - Subagent contract validation script
# Usage: bash scripts/subagent-contract-check.sh <manifest_path> <change_name> <state_file> <mode>
# mode: input | output | both
# Return code: 0=all pass, 1=warnings exist, 2=fail exists (BLOCKING)

set -euo pipefail

# ===== Argument parsing =====
if [ $# -lt 4 ]; then
    echo "Usage: bash scripts/subagent-contract-check.sh <manifest_path> <change_name> <state_file> <mode>" >&2
    echo "  manifest_path: path to the subagent's manifest.yaml" >&2
    echo "  change_name:   change name (replaces the {change_name} placeholder)" >&2
    echo "  state_file:    path to state.yaml" >&2
    echo "  mode:          input | output | both" >&2
    exit 2
fi

MANIFEST_PATH="$1"
CHANGE_NAME="$2"
STATE_FILE="$3"
MODE="$4"

# ===== Pre-check =====
if [ ! -f "$MANIFEST_PATH" ]; then
    echo "error: \"manifest.yaml file does not exist: ${MANIFEST_PATH}\"" >&2
    exit 2
fi

if [ ! -f "$STATE_FILE" ]; then
    echo "error: \"state.yaml file does not exist: ${STATE_FILE}\"" >&2
    exit 2
fi

# ===== Core validation logic (Python3) =====
# Resolve python command (python3 preferred, fallback to python)
PYTHON_CMD="python3"
if ! python3 --version &>/dev/null; then
    PYTHON_CMD="python"
fi

$PYTHON_CMD - "$MANIFEST_PATH" "$CHANGE_NAME" "$STATE_FILE" "$MODE" << 'PYTHON_SCRIPT'
import yaml, sys, os

manifest_path = sys.argv[1]
change_name = sys.argv[2]
state_file = sys.argv[3]
mode = sys.argv[4]

def replace_change_name(path_tmpl):
    return path_tmpl.replace('{change_name}', change_name)

def read_state_field(state_data, field):
    val = state_data.get(field)
    if val is None:
        return None, 'null'
    return str(val), str(val)

def validate_exists(path):
    return os.path.isfile(path)

def validate_non_empty(path):
    return os.path.isfile(path) and os.path.getsize(path) > 0

def validate_schema_valid(path):
    if not os.path.isfile(path):
        return False, 'file does not exist'
    try:
        with open(path, encoding='utf-8') as f:
            yaml.safe_load(f)
        return True, None
    except Exception as e:
        return False, f'YAML/JSON parsing failed: {e}'

# Load files
with open(manifest_path, encoding='utf-8') as f:
    manifest = yaml.safe_load(f)
with open(state_file, encoding='utf-8') as f:
    state_data = yaml.safe_load(f) or {}

pass_count = 0
fail_count = 0
warn_count = 0

def emit_pass():
    global pass_count
    pass_count += 1

def emit_fail():
    global fail_count
    fail_count += 1

def emit_warn():
    global warn_count
    warn_count += 1

# ===== Input Contract =====
def validate_input_contract():
    input_fail = False
    input_warn = False

    print('input_contract_result:')

    # 1.1 required_artifacts
    print('  required_artifacts:')
    ic = manifest.get('input_contract', {}) or {}
    req_artifacts = ic.get('required_artifacts', []) or []
    if req_artifacts:
        for item in req_artifacts:
            raw_path = item.get('path', '')
            resolved = replace_change_name(raw_path)
            if os.path.isfile(resolved):
                print(f'    - path: "{resolved}"')
                print(f'      status: "pass"')
                emit_pass()
            else:
                print(f'    - path: "{resolved}"')
                print(f'      status: "missing"')
                emit_fail()
                input_fail = True
    else:
        print('    []  # no required_artifacts defined')

    # 1.2 required_state_fields
    print('  required_state_fields:')
    req_fields = ic.get('required_state_fields', []) or []
    if req_fields:
        for field in req_fields:
            val_str, raw = read_state_field(state_data, field)
            if val_str is not None and raw != 'null':
                print(f'    - field: "{field}"')
                print(f'      value: "{val_str}"')
                print(f'      status: "pass"')
                emit_pass()
            else:
                print(f'    - field: "{field}"')
                print(f'      value: null')
                print(f'      status: "missing"')
                emit_fail()
                input_fail = True
    else:
        print('    []  # no required_state_fields defined')

    # 1.3 optional_artifacts
    print('  optional_artifacts:')
    opt_artifacts = ic.get('optional_artifacts', []) or []
    if opt_artifacts:
        for item in opt_artifacts:
            raw_path = item.get('path', '')
            default_val = item.get('default', '')
            resolved = replace_change_name(raw_path)
            if os.path.isfile(resolved):
                print(f'    - path: "{resolved}"')
                print(f'      status: "pass"')
                emit_pass()
            else:
                print(f'    - path: "{resolved}"')
                print(f'      status: "missing"')
                print(f'      degradation: "{default_val}"')
                emit_warn()
                input_warn = True
    else:
        print('    []  # no optional_artifacts defined')

    # 1.4 Overall decision
    if input_fail:
        print('  status: "fail"')
    else:
        print('  status: "pass"')

    return input_fail, input_warn

# ===== Output Contract =====
def validate_output_contract():
    output_fail = False

    print('output_contract_result:')

    # 2.1 artifacts
    print('  artifacts:')
    oc = manifest.get('output_contract', {}) or {}
    artifacts = oc.get('artifacts', []) or []
    if artifacts:
        for item in artifacts:
            raw_path = item.get('path', '')
            validation = item.get('validation', 'exists')
            resolved = replace_change_name(raw_path)
            print(f'    - path: "{resolved}"')
            print(f'      validation: "{validation}"')

            if validation == 'exists':
                if validate_exists(resolved):
                    print(f'      status: "pass"')
                    emit_pass()
                else:
                    print(f'      status: "fail"')
                    print(f'      reason: "file does not exist"')
                    emit_fail()
                    output_fail = True

            elif validation == 'non_empty':
                if validate_non_empty(resolved):
                    print(f'      status: "pass"')
                    emit_pass()
                else:
                    print(f'      status: "fail"')
                    if os.path.isfile(resolved):
                        print(f'      reason: "file is empty"')
                    else:
                        print(f'      reason: "file does not exist"')
                    emit_fail()
                    output_fail = True

            elif validation == 'schema_valid':
                ok, err = validate_schema_valid(resolved)
                if ok:
                    print(f'      status: "pass"')
                    emit_pass()
                else:
                    print(f'      status: "fail"')
                    print(f'      reason: "{err}"')
                    emit_fail()
                    output_fail = True

            else:
                print(f'      status: "fail"')
                print(f'      reason: "unknown validation rule: {validation}"')
                emit_fail()
                output_fail = True
    else:
        print('    []  # no artifacts defined')
        emit_fail()
        output_fail = True

    # 2.2 state_updates whitelist
    print('  state_updates:')
    state_updates = oc.get('state_updates', []) or []
    if state_updates:
        for item in state_updates:
            field = item.get('field', '') if isinstance(item, dict) else str(item)
            val_str, _ = read_state_field(state_data, field)
            display_val = val_str if val_str else 'null'
            print(f'    - field: "{field}"')
            print(f'      current_value: "{display_val}"')
            print(f'      status: "whitelisted"')
            emit_pass()
    else:
        print('    []  # no state_updates defined')

    # 2.3 forbidden_state_writes blacklist
    print('  forbidden_state_writes:')
    forbidden = oc.get('forbidden_state_writes', []) or []
    if forbidden:
        has_flowid = False
        has_currentphase = False
        for field in forbidden:
            print(f'    - "{field}"')
            if field == 'flowId':
                has_flowid = True
            if field == 'currentPhase':
                has_currentphase = True
        # RULE-12: must contain flowId and currentPhase
        if not has_flowid:
            print('    # WARNING: flowId is not in forbidden_state_writes')
            emit_warn()
        if not has_currentphase:
            print('    # WARNING: currentPhase is not in forbidden_state_writes')
            emit_warn()
        emit_pass()
    else:
        print('    []  # no forbidden_state_writes defined (adding flowId and currentPhase is recommended)')
        emit_warn()

    # 2.4 Overall decision
    if output_fail:
        print('  status: "fail"')
    else:
        print('  status: "pass"')

    return output_fail

# ===== Main =====
print('---')
print(f'# Subagent Contract Check Report')
print(f'# manifest: {manifest_path}')
print(f'# change_name: {change_name}')
print(f'# state_file: {state_file}')
print(f'# mode: {mode}')
print()

if mode == 'input':
    validate_input_contract()
elif mode == 'output':
    validate_output_contract()
elif mode == 'both':
    validate_input_contract()
    print()
    validate_output_contract()
else:
    print(f'error: "invalid mode: {mode}; should be input/output/both"')
    sys.exit(2)

print()
print('summary:')
print(f'  pass: {pass_count}')
print(f'  fail: {fail_count}')
print(f'  warn: {warn_count}')

if fail_count > 0:
    sys.exit(2)
elif warn_count > 0:
    sys.exit(1)
else:
    sys.exit(0)
PYTHON_SCRIPT
