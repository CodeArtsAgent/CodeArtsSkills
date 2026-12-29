# DSL v1.1 Field Cheat-Sheet

The minimal usable field set of codearts Orchestration DSL v1.1, for reference when generating QWP packages. The complete specification is in `2026-07-13-orchestration-dsl-spec.md` and `Package definition.md`.

## Top-level structure

```yaml
apiVersion: codearts-flow/v1.1
kind: Orchestration
metadata: {name, version, description?}
variables: [{name, type, required?, default?, source, compute?}]
skills: [{name, type?, description?}]        # codearts-flow-* built-in; declare only custom ones
agents: [{name, agent_ref?, model, role?, isolation, skills, halo?, outputs?}]
phases: [...]                                 # * top-level, not workflow.phases
governance: [{rule, type, holder}]
```

## Phase fields (phases[])

A Phase is a business timing container that carries only business semantics. Technical fields (gate/verify/agent/timeout) sink down to the Step.

| Field | Required | Description |
|------|------|------|
| `id` | Yes | Unique identifier |
| `description` | No | Description |
| `flow_type` | No | `ask_confirm` / `auto_continue` |
| `condition` | No | Skip the entire Phase when false |
| `parallel_group` | No | Parallel group name |
| `wait_for` | No | `[group-name]` |
| `depends_on` | No | `[phase_id]` |
| `products` | No | `{name: file}` |
| `loop` | No | Phase-level GVR retry |
| `allowed_mcp_servers` | No | MCP whitelist |
| `steps` | Yes | Step list (at least one) |

### condition expressions
- `variables.xxx == 'value'`
- `exists('relative-path')`
- `&&` / `||` / `!=`

### parallel_group + wait_for
```yaml
phases:
  - id: code-check
    parallel_group: quality_gates
  - id: review
    parallel_group: quality_gates
  - id: testing
    wait_for: [quality_gates]
```

### loop fields
| Field | Required | Description |
|------|------|------|
| `max_iterations` | Yes | Maximum retries |
| `break_on` | No | `[{type, path?, contains?, cmd?, expect_exit?}]` |
| `backoff` | No | `{type: fixed|exponential|linear, base_ms, max_ms}` |

## Step fields (phases[].steps[])

A Step is the atomic unit of orchestration; gate/verify are both at the Step layer.

| Field | Required | Description |
|------|------|------|
| `id` | Yes | Unique within the Phase |
| `type` | Yes | `agent` / `code` / `http` / `template` / `aggregator` |
| `agent` | No | Single Agent name when type=agent |
| `agents` | No | Multiple Agent list when type=agent |
| `mode` | No | `sequential`/`concurrent`/`handoff`/`group_chat`/`magentic` |
| `skill_ref` | No | The bound skill |
| `inputs` | No | `{{step_id.output.var}}` / `{{variables.xxx}}` |
| `outputs` | No | Output declaration |
| `gate` | No | Gate check before the Step starts |
| `verify` | No | Product validation after the Step ends |
| `condition` | No | Step-level condition |
| `timeout_ms` | No | Timeout |
| `max_retries` | No | Retries |
| `handoff_rules` | No | mode=handoff |
| `group_chat` | No | mode=group_chat |
| `magentic` | No | mode=magentic |

### gate/verify subfields (all at the Step layer)
| Field | Description |
|------|------|
| `type` | `product_exists` / `content_rule` / `command` / `file_exists` |
| `path` | Check path |
| `contains` | Content contains check |
| `cmd` | Execution command (command type) |
| `expect_exit` | Expected exit code (default 0) |
| `severity` | `error` (retry on failure) / `warning` (warning only), default error |

### Variable references
- Within a Phase: `{{step_id.output.var}}`
- Across Phases: `{{phase_id.step_id.output.var}}`
- Global: `{{variables.xxx}}`
- Aggregation: `{{step_id.output.*.var}}`

## agents fields

| Field | Required | Description |
|------|------|------|
| `name` | Yes | Unique |
| `agent_ref` | No | References a `./agent/<name>/AGENTS` file |
| `model` | Yes | `deep`/`main`/`small` |
| `isolation` | Yes | `worktree`/`readonly`/`inline` |
| `skills` | Yes | `[full-skill-name]` |
| `halo` | No | `[spawn_subagent, read_blackboard, report_result]` |
| `outputs` | No | `[{name, type, path}]` |

## QWP package structure (orchestration output)

The orchestration output is a complete, reusable QWP package:
```
{orchestration-name}/
├── codeagent-extension.json   # manifest (read by both platform and engine)
├── workflow.yaml              # main workflow (DSL v1.1)
├── README.md                  # documentation
├── validation/                # optional — command scripts for gate/verify
├── skills/                    # optional — custom skills
├── agent/                     # optional — custom agent (directory name is agent/, not agents/)
├── subagents/                 # optional — subagent registry
├── commands/                  # optional — custom commands
└── templates/                 # optional — prompt templates
```

### codeagent-extension.json required fields
```json
{
  "name": "orchestration-name",
  "version": "1.0.0",
  "workflow": "workflow.yaml"
}
```
Optional: `triggers`, `capabilities`, `conflicts`, `skills`, `commands`, `agent`, `hooks`, `mcp`.

## Core rules of relational validation
- `phases[].steps[].skill_ref` should match `skills[].name` or a built-in `codearts-flow-*`
- `phases[].steps[].agent` / `agents` should match `agents[].name`
- `parallel_group` and `wait_for` are paired
- `governance[].holder` should match `agents[].name`
- phase ids are unique, and step ids are unique within a phase
