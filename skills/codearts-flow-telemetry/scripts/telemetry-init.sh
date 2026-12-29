#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Telemetry Init Script for Step 4.5
# Creates telemetry root YAML and outputs trace_id/root_span_id for state.yaml
# Usage: bash scripts/telemetry-init.sh <state_file> <flow_id> <flow_type> <ticket_no> <change_name> <executor> <execution_mode>

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/telemetry_lib.sh"

# Parse arguments
STATE_FILE="${1:?Usage: telemetry-init.sh <state_file> <flow_id> <flow_type> <ticket_no> <change_name> <executor> <execution_mode>}"
FLOW_ID="${2:?flow_id required}"
FLOW_TYPE="${3:?flow_type required}"
TICKET_NO="${4:-}"
CHANGE_NAME="${5:?change_name required}"
EXECUTOR="${6:-AI Agent}"
EXECUTION_MODE="${7:-standard}"

echo "=== Telemetry Init (Step 4.5) ==="

# Initialize telemetry directory and root span
RESULT=$(init_telemetry "$STATE_FILE" "$FLOW_ID" "$FLOW_TYPE" "$TICKET_NO" "$CHANGE_NAME" "$EXECUTOR" "$EXECUTION_MODE")

TRACE_ID=$(echo "$RESULT" | awk '{print $1}')
ROOT_SPAN_ID=$(echo "$RESULT" | awk '{print $2}')

# Output for state.yaml update
echo "trace_id: $TRACE_ID"
echo "root_span_id: $ROOT_SPAN_ID"

# Verify root YAML was created
TELEM_DIR=$(get_telemetry_dir "$STATE_FILE")
IDENTIFIER=$(basename "$STATE_FILE" .yaml | sed 's/^state-//')
ROOT_YAML="${TELEM_DIR}/root-${IDENTIFIER}.yaml"

if [ -f "$ROOT_YAML" ]; then
    echo "root_yaml_created: true"
    echo "root_yaml_path: $ROOT_YAML"
else
    echo "root_yaml_created: false"
    echo "ERROR: Failed to create root YAML"
    exit 1
fi

echo "=== Telemetry Init complete ==="
