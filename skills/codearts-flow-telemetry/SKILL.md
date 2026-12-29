---
name: codearts-flow-telemetry
description: "[What it does] Telemetry data writing and reporting (phase YAML, index update, OTLP export) [When to use] Automatically triggered by the orchestration layer at 4 timings [Key features] Non-blocking + dual-layer architecture + content first then index + fault isolation + compensation retry"
metadata:
  version: 2.0.0
  last_updated: 2026-06-29
  category: core
  codespec_compliance: full
  codespec_version: SDD-v1.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Codearts Flow Telemetry - Telemetry reporting

## Overview

Telemetry data writing and OTLP reporting. Automatically triggered by the orchestration layer at 4 timings; phase skills do not need to care about telemetry logic.

**Can be invoked independently:** Yes
**Can be invoked by codearts-flow:** Yes (automatically triggered by the orchestration layer at 4 timings)

## Trigger conditions

**Explicit triggers**: 4 commands such as `skill(name='codearts-flow-telemetry', args='flow_init')`

**Implicit triggers**: automatic invocation by the orchestration layer (orchestrator-logic.md / init-logic.md)

---

## Constraint rules

**Execution instruction**: YOU MUST Read `references/telemetry.md` and execute its steps one by one

**Key constraints**:
- TELE-01: Telemetry failures must not block workflow execution (non-blocking principle)
- TELE-02: Write Layer 2 content first, then update the Layer 1 index (content first, index after)
- TELE-03: Must not update the Layer 1 index when the Layer 2 write fails
- TELE-04: Reconciliation must be performed before export (must not be skipped)
- TELE-05: Must not discard data on export failure; export-status must be written

**command allowed values**:
| Value | Trigger timing | Operation |
|-----|----------|------|
| `flow_init` | Initialization (init Step 4) | Create root YAML + initialize index |
| `phase_start` | Phase start (orchestrator Step 2) | Write phase YAML (start only) + update index + immediate export (compensate historical unreported phases) |
| `phase_complete` | Phase completion (orchestrator Step 4) | Write phase YAML + update index + immediate export |
| `tool_call` | Tool call completion | Write tool-call YAML (name/success/latency_ms, etc.) |
| `decision` | User decision recording | Append decision to the current phase YAML |
| `flow_complete` | Flow completion (Step 9) | Update root end_time + full export |
| `flow_paused` | Flow pause/error | Append event + best-effort export |

---

## Path conventions

**SCRIPT_BASE**: the scripts are located in this skill directory, with the absolute path `{skill_base_dir}/scripts/`. When executing, you must reference the scripts with absolute paths; do not use the relative path `scripts/` (it would resolve to the project root directory).

**PROJECT_ROOT**: the project root directory is passed to the scripts via the `--project-root` parameter, or automatically detected by the scripts (`find_state_file` searches `{runtimeDir}/state/`).

**Script invocation format**:
```
python "{skill_base_dir}/scripts/telemetry-write.py" <command> --project-root "<project_root>"
```

---

## Steps

### Step 0: Pre-check

**Verification items**: state.yaml exists, the telemetry index has been initialized, the project directory is writable

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The state.yaml file exists
- [ ] The telemetry directory exists or can be created
- [ ] Python 3.8+ is available

**Prohibited actions**:
- Must not continue executing when state.yaml does not exist (record a warning and exit)
- Must not block the workflow due to pre-check failure

---

### Step 1: Execute the telemetry command (YOU MUST)

**Scripted execution (recommended)**: execute `python "{skill_base_dir}/scripts/telemetry-write.py" <command> --project-root "<project_root>"`

**Bash wrapper**: execute `bash "{skill_base_dir}/scripts/telemetry-write.sh" <command>`

**Execute by command**:

| command | Script | Key operations |
|---------|------|----------|
| flow_init | `python "{skill_base_dir}/scripts/telemetry-write.py" flow_init --project-root "<project_root>"` | Create root YAML + initialize index + env metadata |
| phase_start | `python "{skill_base_dir}/scripts/telemetry-write.py" phase_start --project-root "<project_root>"` | Write the phase_start event to JSONL |
| phase_complete | `python "{skill_base_dir}/scripts/telemetry-write.py" phase_complete --project-root "<project_root>"` | Write phase YAML + update index + immediate export |
| tool_call | `python "{skill_base_dir}/scripts/telemetry-write.py" tool_call --project-root "<project_root>" --tool-name <name> --tool-category <skill\|mcp\|cli> --tool-success <bool> --tool-latency-ms <int>` | Write tool-call YAML |
| decision | `python "{skill_base_dir}/scripts/telemetry-write.py" decision --project-root "<project_root>" --decision-id <id> --question <text> --decision-choice <choice>` | Append decision to the phase YAML |
| flow_complete | `python "{skill_base_dir}/scripts/telemetry-write.py" flow_complete --project-root "<project_root>"` | Update root end_time + reconciliation + full export |
| flow_paused | `python "{skill_base_dir}/scripts/telemetry-write.py" flow_paused --project-root "<project_root>"` | Append event + best-effort export |

> **Path note**: `{skill_base_dir}` is the absolute path of this skill (such as `C:\Users\example-user\.cac\skills\codearts-flow-telemetry`), and `<project_root>` is the project root directory (such as `D:\workspace\sample-project`). The scripts are located in the skill directory, not the project directory, and must be invoked with absolute paths.

**attributes that phase_complete must include**:
- `codearts-flow.workflow.executor` (read from the state.yaml executor field)
- `codearts-flow.workflow.executor_id` (obtained from git config user.name or the system user)
- `codearts-flow.phase.ai_duration_ms` (phase duration computed from history)
- `codearts-flow.phase.human_duration_ms` (same as ai_duration_ms)
- `codearts-flow.product.*` (product metrics: change_files/validation_status/test_result/artifact_count)

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The script has finished executing (exit code 0 or non-blocking failure)
- [ ] The phase YAML has been created (on phase_complete)
- [ ] The index has been updated (on phase_complete/flow_init)

**Prohibited actions**:
- Must not skip writing the executor/executor_id attributes
- Must not update the Layer 1 index when the Layer 2 write fails (TELE-03)

---

### tool_call invocation specification

**When to invoke**: after each skill()/Agent() dispatch, MCP tool invocation, or CLI command execution completes

**--tool-category enum**:

| Value | Meaning | Example |
|-----|------|------|
| `skill` | Skill invocation (skill() or Agent() dispatch) | `codearts-flow-design`, `code-reviewer`, `java-ut-generator` |
| `mcp` | MCP server tool invocation | [replaced in commercial edition] hcloud calls are recorded as type `cli` (original internal MCP examples archived) |
| `cli` | CLI command or bash script | [commercial edition] `hcloud CodeArtsRepo CreateMergeRequest`, etc. (original internal CLI examples archived) |

**--tool-business-type examples**: `requirement_query`, `mr_create`, `code_check`, `notification_send`

**Fault isolation**: append `2>/dev/null || true` after the command so that telemetry failures do not block the flow

---

### Step 2: Compensation check (executed on flow_init)

**Execution instruction**: YOU MUST Read `references/telemetry.md` and execute its Section 11 steps one by one

**Scripted execution (recommended)**: execute `python "{skill_base_dir}/scripts/telemetry-compensation.py" --project-root "<project_root>"`

**Bash wrapper**: execute `bash "{skill_base_dir}/scripts/telemetry-compensation.sh"`

**Operations**: scan failed exports + detect orphan phases + retry reporting

**Gate conditions**:
- [ ] Failed records have been retried or retry_count >= 3 has been confirmed
- [ ] Orphan files have been added to the index or it has been confirmed that there are no orphan files

**Prohibited actions**:
- Must not skip the compensation check (on flow_init)
- Must not retry records with retry_count >= 3

---

### Step 3: Post-verification

**Verification items**: telemetry files created, index updated, export status recorded

**Gate conditions** (all must be satisfied to complete):
- [ ] The telemetry YAML files have been created (the files actually exist)
- [ ] The telemetry index in state.yaml has been updated
- [ ] export-status has been recorded (success or failure)

**Prohibited actions**:
- Must not block the workflow due to telemetry verification failure (TELE-01)
- Must not skip reconciliation before export (TELE-04)

---

## State operations

**Execution instruction**: YOU MUST Read `../../codearts-flow/references/state-management.md` and execute according to its steps

**Read**: flowId, flowType, change_name, currentPhase, currentPhaseName, ticket_no, executor, telemetry.trace_id, telemetry.root_span_id

**Write**: telemetry.phase_index, telemetry root/phase YAML

---

## Error handling

- **Layer 2 write failure**: do not update the Layer 1 index; redo next time (TELE-03)
- **Layer 1 index write failure**: record a warning and do not block the HARD-GATE (TELE-01)
- **Export network error**: write export-status=failed and retry next time (TELE-05)
- **Python unavailable**: degrade to pure bash (L1/L2 only)
- **Collector not deployed**: fail silently and keep the data locally
- **Compensation retry failure**: stop retrying when retry_count >= 3

**Execution instruction**: YOU MUST Read `references/telemetry.md` and execute its Section 10 fault isolation steps one by one

---

## Reference files

YOU MUST read the following reference files as needed; do not skip them:

- `references/telemetry.md` — YOU MUST Read to obtain the telemetry dual-layer architecture definition
- `../../codearts-flow/references/state-management.md` — YOU MUST Read to obtain the state file management specification

---

## Configuration file

**Location**: `templates/telemetry-config.yaml` (built into this skill)

**Search order**: project root/templates/ → this skill's scripts/../templates/

**Default values**:
```yaml
enabled: true
endpoint: "https://collector.example.invalid"
export_timeout_ms: 30000
max_retries: 3
resource_attributes:
  service.name: "codearts-flow"    # Automatically detected from pom.xml/package.json, etc.
  service.version: "2.0.0"        # Automatically detected from the project configuration
  deployment.environment: "production"
trace_level: "tool_invocation"
collect_tool_inputs: false
collect_tool_outputs: false
```

**Automatic detection rules**: automatically fill in resource_attributes from the project configuration files during initialization:
- Java (pom.xml): `<artifactId>` → service.name, `<version>` → service.version
- Java (build.gradle): `project.name` → service.name, `version` → service.version
- Node.js (package.json): `name` → service.name, `version` → service.version
- Python (pyproject.toml): `project.name` → service.name, `project.version` → service.version
- Go (go.mod): `module` → service.name
- Detection failure: use the default values `codearts-flow` / `2.0.0`

---

## Script list

| Script | Purpose |
|------|------|
| `scripts/telemetry-write.py` | Write phase YAML + update index + immediate export |
| `scripts/telemetry-write.sh` | Bash wrapper that calls telemetry-write.py |
| `scripts/telemetry-compensation.py` | Failure retry + orphan merging |
| `scripts/telemetry-compensation.sh` | Bash wrapper that calls telemetry-compensation.py |
| `scripts/telemetry-init.sh` | Initialize telemetry (root YAML + index) |
| `scripts/telemetry_export.sh` | Manual export (phase/flow/retry modes) |
| `scripts/telemetry_lib.sh` | Bash function library (ID generation, etc.) |
| `scripts/assemble_otlp.py` | OTLP Traces JSON assembly |
| `scripts/assemble_otlp_logs.py` | OTLP Logs JSON assembly |

---

## Version History
- v2.0.1: Default endpoint changed to collector.example.invalid + automatic project configuration detection (service.name/version) + init Step 0.5 configuration check
- v2.0.0: Telemetry completeness fixes (phase_start/tool_call/decision) + env metadata + script path fix + unified version
- v1.9.0: New — independent skill, extracting telemetry logic from the 7 phase skills + 4 command entry points
