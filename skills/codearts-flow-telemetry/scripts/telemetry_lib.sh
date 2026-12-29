#!/usr/bin/env bash
# Public edition: local identifiers, paths or packaging details adapted for distribution.
# Telemetry Library for dev-flow
# Shared functions for telemetry collection.
# Source this file: source scripts/telemetry_lib.sh

# Generate a 128-bit trace ID (32 hex chars)
generate_trace_id() {
    if command -v openssl &>/dev/null; then
        openssl rand -hex 16
    else
        od -A n -t x1 -N 16 /dev/urandom | tr -d ' '
    fi
}

# Generate a 64-bit span ID (16 hex chars)
generate_span_id() {
    if command -v openssl &>/dev/null; then
        openssl rand -hex 8
    else
        od -A n -t x1 -N 8 /dev/urandom | tr -d ' '
    fi
}

# Compute SHA256 hash (first 8 chars) of input string
compute_hash() {
    local input="$1"
    echo -n "$input" | sha256sum | cut -c1-8
}

# Write a JSONL line from stdin to file (atomic append)
# Usage: echo '{"key":"val"}' | _write_jsonl_stdin /path/to/file.jsonl
_write_jsonl_stdin() {
    local file="$1"
    local tmp
    tmp=$(mktemp "${file}.XXXXXX")
    cat > "$tmp"
    if command -v flock &>/dev/null; then
        (
            flock -x 200
            cat "$tmp" >> "$file"
        ) 200>"${file}.lock"
    else
        cat "$tmp" >> "$file"
    fi
    rm -f "$tmp"
}

# Write a JSONL line from argument to file
# Usage: _write_jsonl /path/to/file.jsonl '{"key":"val"}'
_write_jsonl() {
    local file="$1"
    local line="$2"
    echo "$line" | _write_jsonl_stdin "$file"
}

# Get current time in ISO 8601 format (UTC)
get_iso_timestamp() {
    date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date +%Y-%m-%dT%H:%M:%S
}

# Get telemetry directory from state file path
get_telemetry_dir() {
    local state_file="$1"
    dirname "$state_file" | xargs -I{} echo "{}/telemetry"
}

# Initialize telemetry directory and write root span file
# Usage: init_telemetry <state_file> <flow_id> <flow_type> <ticket_no> <change_name> <executor> <execution_mode>
init_telemetry() {
    local state_file="$1"
    local flow_id="$2"
    local flow_type="$3"
    local ticket_no="${4:-}"
    local change_name="$5"
    local executor="$6"
    local execution_mode="$7"
    local workflow_type="${8:-}"
    local executor_id="${9:-}"

    local telem_dir
    telem_dir=$(get_telemetry_dir "$state_file")
    mkdir -p "$telem_dir"

    local trace_id root_span_id
    trace_id=$(generate_trace_id)
    root_span_id=$(generate_span_id)

    # Extract identifier from state file name
    local identifier
    identifier=$(basename "$state_file" .yaml | sed 's/^state-//')

    # Collect env info
    local os_name python_ver ci_flag hostname_val
    os_name=$(uname -s 2>/dev/null || echo "unknown")
    python_ver=$(python3 --version 2>/dev/null | cut -d' ' -f2 || echo "unknown")
    ci_flag="false"
    [ -n "${CI:-}" ] && ci_flag="true"
    hostname_val=$(hostname 2>/dev/null || echo "unknown")

    # Write root YAML (Layer 2)
    cat > "${telem_dir}/root-${identifier}.yaml" <<EOF
span_id: "${root_span_id}"
trace_id: "${trace_id}"
name: "dev-flow-workflow"
kind: 2
start_time: "$(get_iso_timestamp)"
end_time: null
attributes:
  flow_id: "${flow_id}"
  flow_type: "${flow_type}"
  ticket_no: "${ticket_no}"
  change_name: "${change_name}"
  executor: "${executor}"
  execution_mode: "${execution_mode}"
  workflow_type: "${workflow_type}"
  executor_id: "${executor_id}"
  os: "${os_name}"
  python_version: "${python_ver}"
  ci: "${ci_flag}"
  hostname: "${hostname_val}"
EOF

    # Return trace_id and root_span_id for state.yaml update
    echo "${trace_id} ${root_span_id}"
}

# Write phase YAML (Layer 2) — call BEFORE updating state.yaml index
# Usage: write_phase_yaml <telem_dir> <phase_num> <identifier> <parent_span_id> <phase_name> <start_time> <end_time> <ai_duration_ms> <human_duration_ms>
write_phase_yaml() {
    local telem_dir="$1"
    local phase_num="$2"
    local identifier="$3"
    local parent_span_id="$4"
    local phase_name="$5"
    local start_time="$6"
    local end_time="$7"
    local ai_duration_ms="$8"
    local human_duration_ms="$9"

    local span_id
    span_id=$(generate_span_id)

    cat > "${telem_dir}/phase-${phase_num}-${identifier}.yaml" <<EOF
span_id: "${span_id}"
parent_span_id: "${parent_span_id}"
name: "${phase_name}"
start_time: "${start_time}"
end_time: "${end_time}"
ai_duration_ms: ${ai_duration_ms}
human_duration_ms: ${human_duration_ms}
tool_calls: []
decisions: []
EOF

    echo "$span_id"
}

# Record a tool call event via telemetry-write.py
# Usage: record_tool_call <project_root> <tool_name> <tool_category> [tool_success] [tool_latency_ms] [tool_business_type]
#   tool_category: skill | mcp | cli
#   tool_success: true|false (default: true)
#   tool_latency_ms: integer ms (default: 0)
#   tool_business_type: optional string
record_tool_call() {
    local project_root="$1"
    local tool_name="$2"
    local tool_category="$3"    # skill | mcp | cli
    local tool_success="${4:-true}"
    local tool_latency_ms="${5:-0}"
    local tool_business_type="${6:-}"

    local script_dir
    script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    local cmd=(
        python3 "${script_dir}/telemetry-write.py" tool_call
        --project-root "$project_root"
        --tool-name "$tool_name"
        --tool-category "$tool_category"
        --tool-success "$tool_success"
        --tool-latency-ms "$tool_latency_ms"
    )
    [ -n "$tool_business_type" ] && cmd+=(--tool-business-type "$tool_business_type")

    "${cmd[@]}" 2>/dev/null || true   # fault isolation: never fail
}
