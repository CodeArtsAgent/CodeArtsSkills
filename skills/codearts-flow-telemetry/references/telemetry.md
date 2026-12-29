---
name: telemetry
version: 1.1.0
---

# Telemetry reference logic

> See [workflow-telemetry-design.md](../docs/design/workflow-telemetry-design.md) for the detailed design

## 1. Collection architecture

**Index-content separated dual-layer**:
- **Layer 1**: the telemetry index in state.yaml (~50 bytes/phase), written along with the HARD-GATE
- **Layer 2**: independent YAML/JSONL files under the telemetry/ directory, written in sync with the HARD-GATE

**Content first, index after**: write the Layer 2 file first, then update the Layer 1 index. If the content write fails, the index is not updated.

## 2. Directory structure

```
.codearts-flow/state/{YYYY-MM-DD}/
├── state-{identifier}.yaml          # Contains the telemetry index
└── telemetry/
    ├── root-{identifier}.yaml        # Root span details
    ├── phase-{n}-{identifier}.yaml   # Phase span + tool_calls + decisions
    ├── logs-{identifier}.jsonl       # Event log
    └── export-status-{identifier}.yaml  # Reporting status
```

**Path derivation**:
```bash
STATE_FILE=$(ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1)
TELEMETRY_DIR=$(dirname "$STATE_FILE")/telemetry
```

## 3. state.yaml Telemetry index fields

```yaml
telemetry:
  trace_id: "string"          # 128-bit hex (32 chars)
  root_span_id: "string"     # 64-bit hex (16 chars)
  phase_index:
    - phase: "1"
      span_id: "string"
      status: "completed"     # completed | in_progress
      tool_call_count: 0      # Expected tool call count (for reconciliation)
      decision_count: 0       # Expected decision count (for reconciliation)
```

## 4. ID generation

**Scripted execution (recommended, cross-platform)**: execute `python "{skill_base_dir}/scripts/telemetry-write.py"` (uses built-in `os.urandom` to generate trace_id and span_id; does not depend on openssl)

**Bash scripted execution**: execute `bash "{skill_base_dir}/scripts/telemetry_lib.sh"` (after sourcing, call the `generate_trace_id` and `generate_span_id` functions) and output trace_id and span_id

**Manual execution**:
1. Execute: `trace_id=$(openssl rand -hex 16)`
2. Decision result: the command succeeds→continue; the command fails→execute step 3
3. Execute: `trace_id=$(od -A n -t x1 -N 16 /dev/urandom | tr -d ' ')` (degrade when openssl is unavailable)
4. Execute: `span_id=$(openssl rand -hex 8)`
5. Decision result: the command succeeds→continue; the command fails→execute step 6
6. Execute: `span_id=$(od -A n -t x1 -N 8 /dev/urandom | tr -d ' ')` (degrade when openssl is unavailable)

## 5. Write timing

YOU MUST perform telemetry writes at the following timings; do not skip any timing.

**Scripted execution (recommended, cross-platform)**:
- init timing: execute `bash "{skill_base_dir}/scripts/telemetry-init.sh" <state_file> <flow_id> <flow_type> <ticket_no> <change_name> <executor> <execution_mode>`
- phase_complete timing: execute `python "{skill_base_dir}/scripts/telemetry-write.py" phase_complete` (write phase YAML + update index + immediate export)
- flow_complete timing: execute `python "{skill_base_dir}/scripts/telemetry-write.py" flow_complete` (update the root end_time + full export)
- flow_paused timing: execute `python "{skill_base_dir}/scripts/telemetry-write.py" flow_paused` (append the event + best-effort export)
- error timing: execute `python "{skill_base_dir}/scripts/telemetry-write.py" error --message "error message"` (append an error event)

**Bash wrapper**: `bash "{skill_base_dir}/scripts/telemetry-write.sh"` automatically calls the Python version

**Manual execution**:

### Timing 1: init Step 4 — initialize telemetry
1. Execute: `mkdir -p $(dirname "$STATE_FILE")/telemetry`
2. Execute: write `telemetry/root-${identifier}.yaml`, including trace_id, span_id (used for OTLP assembly), and start_time
3. Execute: update the telemetry index in `state.yaml` (Layer 1)
4. Decision result: Layer 2 file written successfully→update the index; write fails→do not update the index; record a warning

### Timing 2: orchestrator Step 4 — phase completion
1. Execute: write `telemetry/phase-${n}-${identifier}.yaml`, including span_id, tool_calls, decisions
2. Execute: update the corresponding entry status=completed in the phase_index of `state.yaml`
3. Execute: trigger the export for that phase (see section 9)

**Scripted execution**: execute `python "{skill_base_dir}/scripts/telemetry-write.py" phase_complete` (automatically completes the above 3 steps + immediate export)

### Timing 3: flow completion (Step 9)
1. Execute: update the end_time of `telemetry/root-${identifier}.yaml`
2. Execute: trigger a full export (see section 9)

**Scripted execution**: execute `python "{skill_base_dir}/scripts/telemetry-write.py" flow_complete` (automatically completes the above 2 steps)

### Timing 4: flow pause
1. Execute: append a flow_paused event to `telemetry/logs-${identifier}.jsonl`

**Scripted execution**: execute `python "{skill_base_dir}/scripts/telemetry-write.py" flow_paused`

### Timing 5: error occurrence
1. Execute: append an error event to `telemetry/logs-${identifier}.jsonl`

**Scripted execution**: execute `python "{skill_base_dir}/scripts/telemetry-write.py" error --message "error message"`

**Prohibited actions**:
- ❌ Must not update the Layer 1 index when the Layer 2 content write fails
- ❌ Must not skip any write timing
- ❌ Telemetry write failures must not block workflow execution

## 5.5. Root YAML format

```yaml
trace_id: "string"
span_id: "string"           # Used for OTLP assembly (same value as root_span_id in state.yaml, but the field name is span_id)
name: "workflow"
start_time: "ISO timestamp"
end_time: "ISO timestamp"   # Filled on flow_complete
flow_id: "string"
flow_type: "string"
change_name: "string"
ticket_no: "string"
workflow_type: "string"
status: "running|completed"
attributes: {}
```

**Field descriptions**:
- `span_id`: the field name used for OTLP span assembly; the value is the ID of the root span
- The same-valued field in the state.yaml index is named `root_span_id` (semantic distinction: state.yaml is the index, and the root YAML is the OTLP data source)

## 6. Phase YAML format

```yaml
span_id: "string"
parent_span_id: "string"
name: "string"
start_time: "ISO timestamp"
end_time: "ISO timestamp"
ai_duration_ms: 0
human_duration_ms: 0

attributes:
  dev-flow.phase.number: 0
  dev-flow.phase.name: "string"
  dev-flow.telemetry.completeness: "complete|partial|degraded"
  dev-flow.workflow.flow_id: "string"
  dev-flow.workflow.flow_type: "string"
  dev-flow.workflow.ticket_no: "string"
  dev-flow.workflow.change_name: "string"
  dev-flow.workflow.executor: "string"          # Executor name
  dev-flow.workflow.executor_id: "string"       # Executor employee ID

tool_calls:
  - name: "tool.name"            # Required — tool/skill/command name
    span_id: "string"             # Required — 16-hex
    success: true                 # Required — bool
    latency_ms: 0                 # Required — milliseconds; fill 0 when unknown
    category: "skill|mcp|cli"     # Required — call category
    phase: "1"                    # Required — phase number
    business_type: "string"       # Optional — business type (such as requirement_query, mr_create)
    input_hash: "string"          # Optional — first 8 chars of SHA256
    output_size: 0                # Optional — bytes

decisions:
  - id: "d-001"
    choice: "continue"
    reason_hash: "string"
    question_hash: "string"
    options: "continue,pause,rollback"
    timestamp: "ISO timestamp"
```

## 7. Logs JSONL format

One JSON per line:
```json
{"timeUnixNano":"...","severityNumber":9,"severityText":"INFO","body":"Phase 1 completed","attributes":{"flow_id":"...","event_type":"phase_complete","phase":"1","phase_name":"requirement","ai_duration_ms":180000,"human_duration_ms":60000},"traceId":"...","spanId":"..."}
```

**Event types**: flow_start, phase_start, phase_complete, phase_skip, flow_complete, flow_paused, flow_resumed, tool_call, decision, error, notification_sent

## 8. Reconciliation mechanism

YOU MUST perform the index vs content cross-check before export; do not skip.

**Scripted execution (recommended)**: execute `bash "{skill_base_dir}/scripts/telemetry_export.sh" <flowId> <endpoint> phase` (the reconcile function is built in; reconciliation is performed automatically before export)

**Manual execution**:
1. Execute: iterate over all phases with status=completed in `state.yaml`
2. Execute: for each phase, check whether `telemetry/phase-${n}-${identifier}.yaml` exists
3. Decision result: the file exists→continue; the file does not exist→mark that phase as partial
4. Execute: verify whether the tool_call_count / decision_count in the phase YAML are consistent with the corresponding values in the index
5. Decision result: consistent→continue; inconsistent→mark that phase as degraded
6. Execute: summarize the completeness result: complete / partial / degraded

**Gate conditions**:
- [ ] All phases with status=completed have been verified
- [ ] The completeness result has been determined

**Prohibited actions**:
- ❌ Must not trigger export without completing reconciliation
- ❌ Must not ignore partial/degraded results and export directly

## 9. Export timing

YOU MUST perform the export after reconciliation passes.

**Scripted execution (recommended, cross-platform)**:
- On phase completion: execute `python "{skill_base_dir}/scripts/telemetry-write.py" phase_complete` (built-in reconciliation + export, immediate reporting)
- On flow completion: execute `python "{skill_base_dir}/scripts/telemetry-write.py" flow_complete` (built-in reconciliation + full export)
- Manual export: execute `bash "{skill_base_dir}/scripts/telemetry_export.sh" <flowId> [endpoint] [mode]`; mode can be: `phase` | `flow` | `retry`. The endpoint is read from `templates/telemetry-config.yaml`; CLI parameters take priority.

**Manual execution**:

### Timing 1: Phase completion — mandatory export
1. Execute: perform reconciliation first (section 8)
2. Decision result: completeness=complete → continue; completeness=partial/degraded → record a warning and continue
3. Execute: export that phase's L2+L3+events

### Timing 2: Flow completion (Step 9) — mandatory export
1. Execute: perform reconciliation first (section 8)
2. Execute: export the complete Trace+Logs

### Timing 3: Flow pause — best effort
1. Execute: export the snapshot up to now
2. Decision result: export succeeds→continue; export fails→write export-status=failed and retry next time

### Timing 4: Failure fallback — compensation export
1. Execute: triggered on the next flow start (see the compensation mechanism in section 11)
2. Execute: export historical unreported data

**Prohibited actions**:
- ❌ Must not skip reconciliation and export directly
- ❌ Must not discard data on export failure; you must write export-status=failed

## 10. Fault isolation

**Core principle**: telemetry failures do not affect workflow execution.

YOU MUST handle failures in each segment according to the following rules:

1. Decision result: Layer 1 index write fails→record a warning and do not block the HARD-GATE
2. Decision result: Layer 2 content write fails→do not update the index; redo next time
3. Decision result: Exporter network error→write export-status=failed and retry next time
4. Decision result: Python unavailable→degrade to pure bash (L1/L2 only)
5. Decision result: Collector not deployed→fail silently; keep the data locally

**Prohibited actions**:
- ❌ Must not interrupt the workflow due to telemetry failures
- ❌ Must not discard unexported data due to network errors

## 11. Compensation mechanism

YOU MUST perform the compensation check at each flow start (init Step 0).

**Scripted execution (recommended, cross-platform)**: execute `python "{skill_base_dir}/scripts/telemetry-compensation.py" --project-root "<project_root>"` (scan failed exports + detect orphan phases + merge the index + retry reporting)

**Bash wrapper**: execute `bash "{skill_base_dir}/scripts/telemetry-compensation.sh"` (automatically calls the Python version)

**Bash scripted execution**: execute `bash "{skill_base_dir}/scripts/telemetry-init.sh" <state_file> <flow_id> <flow_type> <ticket_no> <change_name> <executor> <execution_mode>` (automatically detects and compensates historical unreported data during initialization)

**Manual execution**:
1. Execute: scan `telemetry/export-status-*.yaml` and filter records with status=failed and retry_count < 3
2. Decision result: no matching record→skip compensation; matching records exist→execute step 3
3. Execute: retry the export for the matching records
4. Execute: detect orphan phase YAMLs (the file exists but there is no record in the index)
5. Decision result: orphan files found→add them to the state.yaml index; none found→continue
6. Execute: update the retry_count of each export-status record

**Gate conditions**:
- [ ] Failed records have been retried or retry_count >= 3 has been confirmed
- [ ] Orphan files have been added to the index or it has been confirmed that there are no orphan files

**Prohibited actions**:
- ❌ Must not skip the compensation check and enter the flow directly
- ❌ Must not retry records with retry_count >= 3

## 12. Sensitive data

YOU MUST comply with the following data protection rules:

1. Execute: by default, do not collect the raw text of tool inputs/outputs
2. Execute: collect only input_hash (first 8 chars of SHA256) and output_size
3. Decision result: raw text needed→check whether collect_tool_inputs/outputs is enabled in `telemetry-config.yaml`

**Prohibited actions**:
- ❌ Must not collect the raw text of tool inputs/outputs without the configuration enabled
- ❌ Must not include credentials such as keys and tokens in telemetry data

## 13. Dependency check

YOU MUST ensure the following dependencies are available before the flow starts.

**Python path (recommended, cross-platform)**: when using `python "{skill_base_dir}/scripts/telemetry-write.py"` and `python "{skill_base_dir}/scripts/telemetry-compensation.py"`, it depends only on Python 3.8+ and PyYAML, not on yq/jq/curl/openssl.

**Bash path**: when using `bash "{skill_base_dir}/scripts/telemetry_lib.sh"` / `telemetry_export.sh`, the following dependencies are required.

**Scripted execution (recommended)**: execute the commands in the manual steps below one by one and check the return values

**Manual execution**:
1. Execute: `python3 --version`; decision result: >= 3.8→continue; otherwise→record a warning
2. Execute: `python3 -c "import yaml"`; decision result: success→continue; failure→report an error and prompt to install PyYAML
3. Execute: `yq --version`; decision result: mikefarah/yq v4.x→continue; other versions or not installed→record a warning (Bash path unavailable; use the Python path)
4. Execute: `curl --version`; decision result: any version→continue; not installed→record a warning (Bash path unavailable; use the Python path)

**Gate conditions (Python path)**:
- [ ] Python >= 3.8 available
- [ ] PyYAML installed

**Gate conditions (Bash path)**:
- [ ] yq v4.x available
- [ ] jq >= 1.6 available
- [ ] openssl available
- [ ] curl available

**Prohibited actions**:
- ❌ Must not force-start telemetry export when the dependency check has not passed
- ❌ Must not use the Python version of yq (it must be the Go version mikefarah/yq)

**Dependency version requirements**:

| Path | Dependency | Minimum version | Description |
|------|------|----------|------|
| Python | python3 | >= 3.8 | Cross-platform core |
| Python | PyYAML | Any | YAML read/write |
| Bash | yq | mikefarah/yq v4.x | Go version, not the Python version |
| Bash | jq | >= 1.6 | JSONL parsing |
| Bash | openssl | Any | ID generation |
| Bash | curl | Any | OTLP HTTP export |
