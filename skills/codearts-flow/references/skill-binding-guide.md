# Skill Binding Guide - detailed rules for skill integration and Subagent registration

> This file defines the detailed rules for Step 2.S (skill integration) and Step 2.A (Subagent integration) of codearts-flow-compose, referenced by SKILL.md.

---

## 1. Integration method selection guide

| Decision dimension | Choose skill | Choose subagent |
|---------|----------|-------------|
| Whether a new phase number is needed | No (executes within existing steps) | Yes (such as 4.1, 4.2) |
| Whether independent isolation is needed | No | Yes (worktree/container) |
| Whether there is an input/output contract | No (shares the phase context) | Yes (input_contract / output_contract) |
| Whether it is provided by an external team | No | Usually |
| Typical example | Add mock-data-generator to Phase 6 | Insert a security scanner at Phase 4.5 |

---

## 2. Skill integration detailed rules

### 2.1 Phase → Skill file mapping

| phase | Corresponding skill name |
|-------|----------------|
| 1 | codearts-flow-requirement |
| 2 | codearts-flow-design |
| 3 | codearts-flow-development |
| 4 | codearts-flow-code-check |
| 5 | codearts-flow-review |
| 6 | codearts-flow-testing |
| 7 | codearts-flow-archive |
| 8 | codearts-flow-mr |
| B1 | (dts-mcp-server + stack-trace-extractor) |
| B2 | codearts-flow-development |
| B3 | codearts-flow-code-check |
| B4 | codearts-flow-review |
| B5 | codearts-flow-testing |
| B6 | codearts-flow-archive |
| B7 | codearts-flow-mr |
| E1 | (stack-trace-extractor) |
| E2 | codearts-flow-development |
| E3 | codearts-flow-testing |
| Q1 | codearts-flow-design |
| Q2 | codearts-flow-development |
| Q3 | codearts-flow-testing |
| Q4 | codearts-flow-mr |

### 2.2 Step mapping table construction rules

Read the target skill's SKILL.md and extract the step numbers and titles using the `### Step X.Y: <title>` or `**X.Y <title>**` patterns. After construction, use them for AskUserQuestion option display, in the format `number: title` (e.g. "2.1: Directory initialization").

**AskUserQuestion step option example**:

```yaml
question: "Please select the target step number"
options:
  - label: "2.1: Directory initialization"
    description: "Confirm that the .codearts-flow/subagents/ and workflows/ directories exist"
  - label: "2.2: Project type detection"
    description: "Use the Glob tool to detect the project type (check package.json/pom.xml, etc.)"
  - label: "2.3: workflow_type inference"
    description: "Analyze the user input to infer workflow_type"
```

### 2.3 Allowed position values

| Value | Description | Execution timing |
|-----|------|---------|
| `before` | Execute before the step | Invoke the skill before the target step executes |
| `after` | Execute after the step | Invoke the skill after the target step executes |
| `replace_step` | Replace the step | Replace the default behavior of the target step with the skill |

### 2.4 skill-bindings.yaml format

```yaml
apiVersion: "codearts-flow.dev/v1"
kind: SkillBindings
bindings:
  - skill_name: "mock-data-generator"
    phase: "6"
    step: "2.1"
    position: "before"
    enabled: true
  - skill_name: "legacy-code-summarizer"
    phase: "1"
    step: "2.1"
    position: "after"
    enabled: true
```

### 2.5 Skill binding conflict detection rules

| Conflict type | Detection logic | Handling method |
|---------|---------|---------|
| Same position conflict | The same phase+step+position already has a binding | Append automatically (execute sequentially in registration order) |
| replace_step conflict | The same step is replaced by multiple skills | Prompt the user to choose, or change to chained execution |
| skill unavailable | skill_name is not in the available list | Mark enabled=false and prompt the user |

---

## 3. Subagent integration detailed rules

### 3.1 manifest validation rules

| Validation item | Expected value | Validation failure handling |
|--------|--------|-------------|
| `apiVersion` | `"codearts-flow.dev/v1"` | Mark status=invalid |
| `kind` | `"SubagentManifest"` | Mark status=invalid |
| `phase_bindings` | At least 1 entry, mode is insert/replace | Mark status=invalid |
| `output_contract.artifacts` | At least 1 entry | Mark status=invalid |

### 3.2 Subagent conflict detection rules

| Conflict type | Detection logic | Handling method |
|---------|---------|---------|
| insert numbering conflict | Two agents are inserted after the same phase | Automatically increment the number (4.1→4.2) in registration order |
| replace conflict | Two agents replace the same phase | Prompt the user to choose, or change to chained execution |
| output artifact conflict | Two agents produce files with the same name | Prompt to modify the artifact path |
| state field privilege escalation | Requests to write to blacklisted fields | Reject automatically and prompt to modify |

---

## 4. config.yaml format

```yaml
# .codearts-flow/config.yaml - project-level configuration
# Written by codearts-flow-compose; /codearts-flow only reads it

apiVersion: "codearts-flow.dev/v1"

# Workflow template reference
template_ref: ".codearts-flow/workflows/my-dev-flow.yaml"
template_version: 1

# Subagent registry reference (generated in Step 2.A; empty string when there is no subagent)
subagent_registry: ".codearts-flow/subagent-registry.yaml"

# Skill binding reference (generated in Step 2.S; empty string when there is no skill binding)
skill_bindings: ".codearts-flow/skill-bindings.yaml"

# Workflow configuration (written from the Step 1 inference results)
workflow_type: "{workflow_type}"
execution_mode: "{execution_mode}"
```

---

## 5. Degradation chain (4 levels)

| Level | Condition | Behavior |
|------|------|------|
| 1 - User template | `.codearts-flow/workflows/my-dev-flow.yaml` exists | Use the user-defined template (including skill bindings + subagent registration) |
| 2 - Built-in + Skill bindings | User template does not exist; skill-bindings.yaml exists | Built-in template + step-level skill invocation |
| 3 - Built-in + Subagent registration | User template does not exist; subagent-registry.yaml exists | Dynamically merge the built-in template with the registry |
| 4 - Pure built-in | None of the above exists | Use the built-in default template |

---

## Version History

- v1.0.0: Initial version — Skill integration rules + Subagent integration rules + config.yaml format + degradation chain
