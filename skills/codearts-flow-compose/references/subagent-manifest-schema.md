---
name: subagent-manifest-schema
version: 1.0.0
description: Subagent Manifest YAML Schema definition, used by external teams to register agents
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Subagent Manifest Schema

Each external team places a `manifest.yaml` under `.codearts-flow/subagents/{team-name}/` declaring the complete contract.

## Directory structure

```
.codearts-flow/subagents/
├── team-security-scanner/
│   ├── manifest.yaml          ← declarative contract
│   └── SKILL.md               ← local execution logic (execution.mode=local)
├── team-perf-benchmark/
│   ├── manifest.yaml
│   └── mcp-config.yaml        ← MCP remote call configuration (execution.mode=mcp)
└── _test-dummy/               ← built-in test agent
    ├── manifest.yaml
    └── SKILL.md
```

---

## Manifest complete field definitions

### Top-level fields

| Field | Type | Required | Description |
|------|------|------|------|
| `apiVersion` | string | Yes | API version; only allowed value: `"codearts-flow.dev/v1"` |
| `kind` | string | Yes | Resource type; only allowed value: `"SubagentManifest"` |
| `metadata` | object | Yes | Metadata; see the definition below |
| `phase_bindings` | array | Yes | Phase bindings, at least 1 entry; see the definition below |
| `input_contract` | object | Yes | Input contract; see the definition below |
| `output_contract` | object | Yes | Output contract; see the definition below |
| `execution` | object | Yes | Execution configuration; see the definition below |
| `isolation` | object | No | Isolation configuration; see the definition below |
| `conditions` | object | No | Conditional triggering; see the definition below |

---

### metadata fields

| Field | Type | Required | Description |
|------|------|------|------|
| `name` | string | Yes | Unique identifier, lowercase + hyphens, e.g. `"security-scanner"` |
| `display_name` | string | Yes | Display name, e.g. `"Security scanning expert"` |
| `team` | string | Yes | Team name, e.g. `"Security team"` |
| `version` | string | Yes | Semantic version number, e.g. `"1.2.0"` |
| `description` | string | Yes | Feature description |
| `contact` | string | Yes | Contact information (email or employee ID) |

---

### phase_bindings fields

Array, at least 1 entry. Each entry defines a phase binding.

| Field | Type | Required | Description |
|------|------|------|------|
| `mode` | string | Yes | Binding mode; only allowed values: `"insert"` / `"replace"` |
| `after_phase` | number | Conditional | Required for insert: after which phase to insert, e.g. `4` |
| `target_phase` | number | Conditional | Required for replace: which phase to replace, e.g. `5` |
| `phase_name` | string | Yes | Phase name, e.g. `"Security scan"` |
| `phase_number` | string | Yes | Phase number; a decimal such as `"4.1"` for insert, the original number such as `"5"` for replace |
| `gate_position` | string | No | Gate position; only allowed values: `"pre"` / `"post"`, default `"post"` |
| `condition` | string | No | Conditional trigger identifier, e.g. `"security_related"` |

**mode allowed values**:

| Value | Description | Required fields |
|-----|------|---------|
| `insert` | Insert a new phase after an existing phase | `after_phase`, `phase_number` (decimal) |
| `replace` | Replace an existing phase | `target_phase`, `phase_number` (original number) |

---

### input_contract fields

| Field | Type | Required | Description |
|------|------|------|------|
| `required_artifacts` | array | No | List of required pre-artifact files |
| `required_state_fields` | array | No | List of required state.yaml fields |
| `optional_artifacts` | array | No | List of optional pre-artifact files |

**Each required_artifacts entry**:

| Field | Type | Required | Description |
|------|------|------|------|
| `path` | string | Yes | File path template supporting the `{change_name}` placeholder |
| `description` | string | Yes | Description of the file's purpose |

**required_state_fields**: string array, e.g. `["change_name", "ticket_no"]`

**Each optional_artifacts entry**:

| Field | Type | Required | Description |
|------|------|------|------|
| `path` | string | Yes | File path template |
| `default` | string | Yes | Degradation behavior identifier when missing, e.g. `"skip_api_scan"` |

---

### output_contract fields

| Field | Type | Required | Description |
|------|------|------|------|
| `artifacts` | array | Yes | List of output files, at least 1 entry |
| `state_updates` | array | No | Whitelist of state fields allowed to be written |
| `forbidden_state_writes` | array | No | Blacklist of state fields prohibited to be written |

**Each artifacts entry**:

| Field | Type | Required | Description |
|------|------|------|------|
| `path` | string | Yes | Output file path template |
| `validation` | string | Yes | Validation rule; only allowed values: `"exists"` / `"non_empty"` / `"schema_valid"` |

**validation allowed values**:

| Value | Description | Validation method |
|-----|------|---------|
| `exists` | File only needs to exist | `test -f {path}` |
| `non_empty` | File exists and is non-empty | `test -s {path}` |
| `schema_valid` | File exists and its YAML/JSON format is valid | `yq '.' {path}` |

**Each state_updates entry**:

| Field | Type | Required | Description |
|------|------|------|------|
| `field` | string | Yes | state.yaml field name |
| `type` | string | Yes | Field type, e.g. `"string"` / `"number"` / `"boolean"` |
| `allowed_values` | array | No | List of allowed values |

**forbidden_state_writes**: string array, e.g. `["flowId", "currentPhase"]`. During output_contract validation, the orchestrator checks whether blacklisted fields have been modified.

---

### execution fields

| Field | Type | Required | Description |
|------|------|------|------|
| `mode` | string | Yes | Execution mode; only allowed values: `"local"` / `"mcp"` |
| `skill_ref` | string | Yes | Skill reference name; local mode corresponds to SKILL.md, mcp mode corresponds to an MCP tool name |
| `timeout_minutes` | number | No | Timeout (minutes), default `30` |
| `retry_on_failure` | boolean | No | Whether to retry on failure, default `false` |
| `max_retries` | number | No | Maximum retry count, default `1` |

**mode allowed values**:

| Value | Description | Execution method |
|-----|------|---------|
| `local` | Local SKILL.md execution | `skill(name="{skill_ref}")` |
| `mcp` | MCP remote call | Read `mcp-config.yaml` and invoke via MCP tools |

---

### isolation fields

| Field | Type | Required | Description |
|------|------|------|------|
| `level` | string | Yes | Isolation level; only allowed values: `"none"` / `"worktree"` / `"container"` |
| `allow_network` | boolean | No | Whether network access is allowed, default `true` |
| `allow_file_write` | array | No | File write whitelist (glob patterns) |
| `deny_file_write` | array | No | File write blacklist (glob patterns) |

**level allowed values**:

| Value | Description | Execution environment |
|-----|------|---------|
| `none` | No isolation | Current working directory |
| `worktree` | Git worktree isolation | Create an isolated copy; only the whitelist is writable |
| `container` | Containerized isolation | Future extension; currently unavailable |

---

### conditions fields

| Field | Type | Required | Description |
|------|------|------|------|
| `trigger_on` | string | No | Trigger condition; only allowed values: `"always"` / `"file_pattern"` / `"state_field"`, default `"always"` |
| `file_patterns` | array | No | Required when trigger_on=file_pattern; list of file glob patterns |
| `state_field_check` | object | No | Required when trigger_on=state_field; see the definition below |

**trigger_on allowed values**:

| Value | Description |
|-----|------|
| `always` | Always trigger (default) |
| `file_pattern` | Trigger only when changed files match the specified pattern |
| `state_field` | Trigger only when the specified field in state.yaml matches the specified value |

**state_field_check**:

| Field | Type | Required | Description |
|------|------|------|------|
| `field` | string | Yes | state.yaml field name |
| `values` | array | Yes | List of matching values |

---

## Validation rules

### Must validate

1. Execute: `apiVersion` must be `"codearts-flow.dev/v1"`
2. Execute: `kind` must be `"SubagentManifest"`
3. Execute: `phase_bindings` has at least 1 entry
4. Execute: `phase_bindings.mode` is only `"insert"` / `"replace"`
5. Execute: `after_phase` is required when `phase_bindings.mode="insert"`
6. Execute: `target_phase` is required when `phase_bindings.mode="replace"`
7. Execute: `output_contract.artifacts` has at least 1 entry
8. Execute: `output_contract.artifacts.validation` is only `"exists"` / `"non_empty"` / `"schema_valid"`
9. Execute: `execution.mode` is only `"local"` / `"mcp"`
10. Execute: `isolation.level` is only `"none"` / `"worktree"` / `"container"`
11. Execute: `conditions.trigger_on` is only `"always"` / `"file_pattern"` / `"state_field"`
12. Execute: `forbidden_state_writes` must contain `"flowId"` and `"currentPhase"` (core field protection)

### Conflict detection

1. Execute: check whether `phase_bindings.phase_number` conflicts with an existing registration
2. Decision result: conflict → automatically increment the number (e.g. 4.1→4.2) in registration order
3. Execute: check whether `output_contract.artifacts.path` conflicts with an existing registration
4. Decision result: conflict → prompt to modify the artifact path
5. Execute: check whether the `state_updates` fields are in `forbidden_state_writes`
6. Decision result: privilege escalation → reject automatically and prompt to modify

---

## Complete example

```yaml
apiVersion: "codearts-flow.dev/v1"
kind: SubagentManifest

metadata:
  name: "security-scanner"
  display_name: "Security scanning expert"
  team: "Security team"
  version: "1.2.0"
  description: "Code security vulnerability scanning and compliance checking"
  contact: "security-team@example.invalid"

phase_bindings:
  - mode: "insert"
    after_phase: 4
    phase_name: "Security scan"
    phase_number: "4.1"
    gate_position: "post"

  - mode: "replace"
    target_phase: 5
    phase_name: "Security review"
    condition: "security_related"

input_contract:
  required_artifacts:
    - path: "codespec/changes/{change_name}/delta-design.md"
      description: "Design document"
  required_state_fields:
    - "change_name"
    - "ticket_no"
  optional_artifacts:
    - path: "codespec/changes/{change_name}/api-spec.yaml"
      default: "skip_api_scan"

output_contract:
  artifacts:
    - path: "codespec/changes/{change_name}/security-report.md"
      validation: "non_empty"
    - path: "codespec/changes/{change_name}/test-validation.yaml"
      validation: "schema_valid"
  state_updates:
    - field: "security_scan_result"
      type: "string"
      allowed_values: ["pass", "warning", "fail"]
  forbidden_state_writes:
    - "flowId"
    - "currentPhase"

execution:
  mode: "local"
  skill_ref: "security-scanner"
  timeout_minutes: 30
  retry_on_failure: true
  max_retries: 1

isolation:
  level: "worktree"
  allow_network: true
  allow_file_write:
    - "codespec/changes/{change_name}/security-*"
  deny_file_write:
    - ".codearts-flow/state/**"
    - "telemetry/**"

conditions:
  trigger_on: "always"
  file_patterns:
    - "**/*.java"
  state_field_check:
    field: "workflow_type"
    values: ["requirement_dev"]
```
