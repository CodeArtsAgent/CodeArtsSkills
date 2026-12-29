#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Telemetry Export Script for dev-flow
# Usage: telemetry_export.sh <flowId> [endpoint] [mode]
#   flowId: flow identifier
#   endpoint: OTel Collector address (no default)
#   mode: phase | flow | retry (default: phase)

set -euo pipefail

# Resolve python command (python3 preferred, fallback to python)
PYTHON_CMD="python3"
if ! python3 --version &>/dev/null; then
    PYTHON_CMD="python"
fi

FLOW_ID="${1:?Usage: telemetry_export.sh <flowId> [endpoint] [mode]}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ENDPOINT="${2:-}"
MODE="${3:-phase}"

# Require an explicit endpoint to prevent exporting to a default host.
if [ -z "$ENDPOINT" ]; then
    echo "No collector specified. Export skipped."
    exit 0
fi

# Determine state directory
if [ -n "${STATE_DIR_OVERRIDE:-}" ]; then
    STATE_DIR="${STATE_DIR_OVERRIDE}"
else
    STATE_FILE=$(ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1)
    if [ -z "${STATE_FILE:-}" ]; then
        echo "ERROR: no state file found" >&2
        exit 1
    fi
    STATE_DIR=$(dirname "$STATE_FILE")
fi

STATE_FILE=$(ls -t "${STATE_DIR}"/state-*.yaml 2>/dev/null | head -1)

if [ -z "${STATE_FILE:-}" ]; then
    echo "ERROR: no state file in ${STATE_DIR}" >&2
    exit 1
fi

TELEMETRY_DIR="${STATE_DIR}/telemetry"
EXPORT_STATUS="${TELEMETRY_DIR}/export-status-${FLOW_ID}.yaml"

# --- Step 1: Reconciliation ---
reconcile() {
    local state_file=$1
    local completeness="complete"

    local completed_phases
    completed_phases=$(yq '.telemetry.phase_index[] | select(.status=="completed") | .phase' "$state_file" 2>/dev/null || true)

    for phase_num in $completed_phases; do
        local phase_file
        phase_file=$(ls "${TELEMETRY_DIR}"/phase-${phase_num}-*.yaml 2>/dev/null | head -1)
        local pf
        pf=$(ls ${phase_file} 2>/dev/null | head -1)

        if [ -z "${pf:-}" ] || [ ! -f "${pf}" ]; then
            echo "ERROR: phase ${phase_num} completed but detail file missing" >&2
            completeness="degraded"
            continue
        fi

        # Check tool_call_count
        local expected actual
        expected=$(yq ".telemetry.phase_index[] | select(.phase==\"${phase_num}\") | .tool_call_count" "$state_file" 2>/dev/null || echo "0")
        actual=$(yq '.tool_calls | length' "$pf" 2>/dev/null || echo "0")
        if [ "${expected:-0}" -ne "${actual:-0}" ]; then
            echo "WARN: phase ${phase_num} tool_call count mismatch: expected=${expected} actual=${actual}" >&2
            completeness="partial"
        fi

        # Check decision_count
        local expected_dec actual_dec
        expected_dec=$(yq ".telemetry.phase_index[] | select(.phase==\"${phase_num}\") | .decision_count" "$state_file" 2>/dev/null || echo "0")
        actual_dec=$(yq '.decisions | length' "$pf" 2>/dev/null || echo "0")
        if [ "${expected_dec:-0}" -ne "${actual_dec:-0}" ]; then
            echo "WARN: phase ${phase_num} decision count mismatch: expected=${expected_dec} actual=${actual_dec}" >&2
            completeness="partial"
        fi
    done

    echo "$completeness"
}

COMPLETENESS=$(reconcile "$STATE_FILE")
echo "Reconciliation result: ${COMPLETENESS}"

# --- Step 2: Extract trace_id from state.yaml ---
TRACE_ID=$(yq '.telemetry.trace_id' "$STATE_FILE" 2>/dev/null || echo "")
if [ -z "${TRACE_ID:-}" ]; then
    echo "ERROR: no trace_id in state file" >&2
    exit 1
fi

# --- Step 3: Collect files ---
ROOT_FILE=$(ls "${TELEMETRY_DIR}"/root-*.yaml 2>/dev/null | head -1)
PHASE_FILES=$(ls "${TELEMETRY_DIR}"/phase-*.yaml 2>/dev/null | grep -v root || true)
LOGS_JSONL="${TELEMETRY_DIR}/logs-${FLOW_ID}.jsonl"

# --- Step 4: Assemble OTLP JSON ---
if [ -z "${ROOT_FILE:-}" ]; then
    echo "ERROR: root span file not found" >&2
    exit 1
fi

OTLP_JSON=$($PYTHON_CMD scripts/assemble_otlp.py \
    --trace-id "$TRACE_ID" \
    --root-span-file "$ROOT_FILE" \
    --phase-span-files $PHASE_FILES \
    --completeness "$COMPLETENESS" \
    --resource-attrs "service.name=dev-flow,service.version=5.0.0" 2>/dev/null || echo "")

# --- Step 5: Send Traces ---
HTTP_SUCCESS=false
HTTP_CODE="000"
REJECTED_SPANS="0"
if [ -n "${OTLP_JSON:-}" ]; then
    RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "${ENDPOINT}/v1/traces" \
        -H "Content-Type: application/json" \
        -d "$OTLP_JSON" --max-time 5 2>/dev/null || echo -e "\n000")

    HTTP_CODE=$(echo "$RESPONSE" | tail -1)
    BODY=$(echo "$RESPONSE" | sed '$d')

    if [ "${HTTP_CODE}" = "200" ] || [ "${HTTP_CODE}" = "202" ]; then
        HTTP_SUCCESS=true
        REJECTED_SPANS=$(echo "$BODY" | jq -r '.partialSuccess.rejectedSpans // 0' 2>/dev/null || echo "0")
        if [ "${REJECTED_SPANS:-0}" -gt 0 ]; then
            echo "WARN: ${REJECTED_SPANS} spans rejected by collector" >&2
        fi
    else
        echo "WARN: traces export failed with HTTP ${HTTP_CODE}" >&2
    fi
fi

# --- Step 6: Send Logs ---
LOG_HTTP_SUCCESS=false
if [ -f "$LOGS_JSONL" ]; then
    LOGS_JSON=$($PYTHON_CMD scripts/assemble_otlp_logs.py \
        --logs-file "$LOGS_JSONL" \
        --resource-attrs "service.name=dev-flow,service.version=5.0.0" 2>/dev/null || echo "")

    if [ -n "${LOGS_JSON:-}" ]; then
        LOG_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "${ENDPOINT}/v1/logs" \
            -H "Content-Type: application/json" \
            -d "$LOGS_JSON" --max-time 5 2>/dev/null || echo -e "\n000")

        LOG_HTTP_CODE=$(echo "$LOG_RESPONSE" | tail -1)
        if [ "${LOG_HTTP_CODE}" = "200" ] || [ "${LOG_HTTP_CODE}" = "202" ]; then
            LOG_HTTP_SUCCESS=true
        fi
    fi
fi

# --- Step 7: Record export status ---
EXPORTED_PHASES=0
for f in ${PHASE_FILES:-}; do
    [ -f "$f" ] && EXPORTED_PHASES=$((EXPORTED_PHASES + 1))
done
TOTAL_PHASES=$(yq '.telemetry.phase_index | length' "$STATE_FILE" 2>/dev/null || echo "0")

OVERALL_STATUS="failed"
if $HTTP_SUCCESS; then
    OVERALL_STATUS="success"
fi

RETRY_COUNT=$(yq '.retry_count // 0' "$EXPORT_STATUS" 2>/dev/null || echo "0")
if [ "${OVERALL_STATUS}" = "failed" ]; then
    RETRY_COUNT=$((RETRY_COUNT + 1))
fi

mkdir -p "$(dirname "$EXPORT_STATUS")"
cat > "$EXPORT_STATUS" <<EOF
flow_id: "${FLOW_ID}"
last_export: "$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date +%Y-%m-%dT%H:%M:%S)"
last_http_code: "${HTTP_CODE}"
mode: "${MODE}"
status: "${OVERALL_STATUS}"
completeness: "${COMPLETENESS}"
exported_phase_count: ${EXPORTED_PHASES}
total_phase_count: ${TOTAL_PHASES}
rejected_spans: ${REJECTED_SPANS}
retry_count: ${RETRY_COUNT}
EOF

echo "Export status: ${OVERALL_STATUS} (completeness: ${COMPLETENESS})"
