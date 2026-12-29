#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Change Name Validation Script
# Validate the change_name naming convention: ticket_no priority + date prefix format
# Usage: change-name-validate.sh [state_file]

set -e

STATE_FILE=${1:-""}

if [ -z "$STATE_FILE" ]; then
    STATE_FILE=$(ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1)
fi

if [ -z "$STATE_FILE" ] || [ ! -f "$STATE_FILE" ]; then
    echo "BLOCKING: state file does not exist"
    exit 1
fi

echo "=== Change Name Validation ==="

# 1. Execute: read state.yaml to obtain ticket_no and change_name
TICKET_NO=$(python -c "import yaml; print(yaml.safe_load(open('${STATE_FILE}', encoding='utf-8')).get('ticket_no',''))" 2>/dev/null || echo "")
CHANGE_NAME=$(python -c "import yaml; print(yaml.safe_load(open('${STATE_FILE}', encoding='utf-8')).get('change_name',''))" 2>/dev/null || echo "")

if [ -z "$CHANGE_NAME" ] || [ "$CHANGE_NAME" = "None" ]; then
    echo "BLOCKING: the change_name field is missing or empty"
    exit 1
fi

echo "change_name: ${CHANGE_NAME}"
echo "ticket_no: ${TICKET_NO}"

# 2. Execute: validate the date prefix format (YYYYMMDD-)
if ! echo "$CHANGE_NAME" | grep -qE '^[0-9]{8}-'; then
    echo "BLOCKING: change_name is missing the date prefix"
    echo "Correct format: YYYYMMDD-identifier"
    exit 1
fi
echo "Date prefix format validation passed"

# 3. Execute: validate ticket_no priority
if [ -n "$TICKET_NO" ] && [ "$TICKET_NO" != "None" ]; then
    if ! echo "$CHANGE_NAME" | grep -q "$TICKET_NO"; then
        echo "BLOCKING: change_name must use ticket_no when a ticket_no exists"
        echo "Correct format: $(date +%Y%m%d)-${TICKET_NO}"
        exit 1
    fi
    echo "ticket_no priority validation passed"
else
    echo "No ticket_no; skip priority validation"
fi

echo "PASS: change_name naming validation passed"
echo "=== Change Name Validation complete ==="
