---
title: Subagent Execution Logic
version: 2.1.0
last_updated: 2026-06-28
scope: codearts-flow-dispatch, codearts-flow-development, codearts-flow-compose
---

# Subagent concurrent execution logic (v3.0 generalized)

> This document defines the generic subagent concurrency decision and execution logic, jointly referenced by codearts-flow-dispatch and codearts-flow-development.
> v3.0: generalized from Phase 3-specific logic to workflow-template-based dynamic dispatch.

---

## 1. Execution mode decision

### 1.1 Decision flow

**Input**: checkpoint.tasks list + workflow template + state.yaml

1. Execute: filter tasks with status=pending
2. Execute: count the number of pending tasks, task_count
3. Execute: check dependencies between tasks (task.depends_on field)
4. Execute: read the executionMode field in state.yaml (default standard)
5. Execute: read the parallel_group field of the current phase in the workflow template

### 1.2 Mode decision table

| Condition | Execution mode | Dispatch method |
|------|----------|----------|
| task_count=0 | idle | Return idle; the main skill enters Step 7 |
| task_count=1 | Single task | Direct skill call |
| task_count≥2 + same parallel_group | Parallel group | Agent tool parallel |
| task_count≥2 + has dependencies | Serial dependency | Loop skill calls in dependency order |
| executionMode=interactive | Forced serial | AskUserQuestion confirmation at each step |

### 1.3 Decision priority

1. executionMode=interactive → forced serial (highest priority)
2. parallel_group exists and in the same group → parallel group
3. depends_on dependencies exist → serial dependency
4. task_count=1 → single task
5. task_count=0 → idle

**Gate conditions** (all must be satisfied to enter dispatch):
- [ ] The execution mode has been determined
- [ ] The decision basis has been recorded (task_count, parallel_group, depends_on, executionMode)

---

## 2. Parallel group execution logic

### 2.1 Parallel group identification

1. Execute: read the parallel_group of the current phase from the workflow template
2. Decide: no parallel_group → skip the parallel group logic
3. Decide: has parallel_group → find all phases with the same parallel_group value

### 2.2 Parallel legality verification

1. Execute: read the required_artifacts of each phase in gate_schema
2. Execute: check whether there are data dependencies between phases in the same group (whether they reference each other's artifacts)
3. Decide: mutual dependencies exist → report an error and degrade to serial execution
4. Decide: no mutual dependencies → continue parallel execution

**Prohibited actions**:
- ❌ Parallel phases must not depend on each other's artifacts
- ❌ Must not skip the dependency check and start parallel execution directly

### 2.3 Parallel execution

1. Execute: use the Agent tool `run_in_background=True` to start all tasks in the same group in parallel
2. Execute: each task uses an independent sub-Agent prompt
3. Execute: wait for all parallel Agents to complete
4. Execute: aggregate the artifacts of all parallel phases
5. Execute: update all task.status

**Gate conditions** (all must be satisfied to continue):
- [ ] All parallel phases in the same group have finished executing
- [ ] The artifacts of all parallel phases have been aggregated
- [ ] Artifact completeness verification passed

### 2.4 Parallel execution constraints

1. Parallel phases can share dependencies on upstream artifacts
2. Parallel phases cannot depend on each other's artifacts
3. After parallel phases complete, aggregate the artifacts before continuing to the next phase
4. Any parallel task fails → mark the whole group as failed and handle according to error_handling

### 2.5 Current parallel group definitions

| parallel_group | Phases included | Description |
|----------------|----------|------|
| review-group | Phase 4 (code check) + Phase 5 (review) | Both depend on Phase 3 artifacts but are independent of each other |

---

## 3. Subagent isolation

### 3.1 Isolation decision

When phase execution satisfies any of the following conditions, use the Agent tool with `isolation="worktree"`:
1. Large-scale code generation (estimated changed files ≥ 5)
2. Complex MCP call sequence (estimated calls ≥ 5)
3. Operations that may pollute the main agent context

### 3.2 Isolated execution

1. Use the Agent tool with `isolation="worktree"` to create an isolated environment
2. Execute the phase logic in the worktree
3. After execution completes, copy the artifacts from the worktree to the main working directory
4. Clean up the worktree

### 3.3 Isolation error handling

| Error | Handling |
|------|------|
| worktree creation fails | Inject the error context and retry once; if it still fails, stop and ask the user |
| Artifact copy from worktree fails | Tell the Agent the specific missing artifact files and retry the copy |
| worktree cleanup fails | Non-blocking; record a warning and do not interrupt the main flow |
| Subagent execution timeout | Degrade and re-execute the phase in the main agent context |

**Prohibited actions**:
- ❌ Must not skip the phase directly when worktree creation fails
- ❌ Must not use empty values in place of missing artifacts when the artifact copy fails
- ❌ worktree cleanup failure must not block the main flow

---

## 4. v2.0 compatible degradation

### 4.1 Degradation conditions

When the workflow template has no parallel_group field:
1. Fall back to the task_count rule: task_count ≥ 3 && no dependencies && not interactive → parallel
2. Otherwise serialize

### 4.2 Degradation mapping

| Scenario | Degradation behavior |
|------|----------|
| Parallel group legality verification fails | Degrade to serial execution |
| worktree creation fails | Degrade to main agent context execution |
| Subagent timeout | Degrade to main agent context execution |
| MCP invocation fails | Degrade to manual operation prompt |

---

## 5. Sub-Agent Prompt template

```
Execution phase: {phase_name} ({phase_id})
Skill: {skill_ref}
Change directory: {change_name}

**Artifact requirements** (sprint_contract.must_produce):
- {must_produce list}

**Quality gates** (sprint_contract.quality_gates):
- {quality_gates list}

**Anti-hallucination check**:
- Prohibited to claim "should be complete"; the actual existence of files must be verified
- Prohibited to skip artifact verification and mark complete directly

{revision_directives section, if any}
**Revision directives** (from the previous acceptance):
{revision_directives list, sorted by priority}

**Context**:
- state.yaml path: {state_file_path}
- workflow_type: {workflow_type}
```

---

## 6. Subagent discovery + registration + Manifest validation

> This section defines the runtime subagent discovery and registration logic, used by `codearts-flow-compose` and the orchestrator for runtime dynamic merging.
> For the detailed registration flow, see `references/compose-logic.md` Phase B.

### 6.1 Runtime discovery

Before each phase dispatch, the orchestrator executes the following discovery steps:

1. Execute: read the `subagent_registry` field in `.codearts-flow/config.yaml`
2. Decide: the field is an empty string → no subagent; use the pure built-in phase sequence
3. Decide: the field is non-empty → read `.codearts-flow/subagent-registry.yaml`
4. Execute: filter entries with `status=valid`
5. Execute: read the `manifest_path` of each valid entry to obtain phase_bindings
6. Execute: dynamically merge builtin_skills + subagent_skills to build the complete phase sequence

### 6.2 Manifest Schema (runtime validation)

At runtime the orchestrator performs lightweight validation of the manifest (full validation is performed in compose Phase B3):

| Validation item | Expected value | Validation failure handling |
|--------|--------|-------------|
| `apiVersion` | `"codearts-flow.dev/v1"` | Skip this subagent and degrade to built-in |
| `kind` | `"SubagentManifest"` | Skip this subagent and degrade to built-in |
| `spec.skill_type` | `"subagent"` (must be under spec) | Skip this subagent |
| `spec.definition_path` | Non-empty, file exists | Degrade to built-in skill execution |
| `phase_bindings` | At least 1 entry | Skip this subagent |

**Compatibility degradation**: when the manifest lacks the `spec` section but fields such as `execution.skill_ref` and `isolation` exist at the top level:
- At runtime, automatically map the top-level fields to the spec section (`execution.skill_ref` → `spec.skill_ref`, `isolation` → `spec.isolation`)
- Record warning: "manifest is missing the spec section; runtime automatically degrades the mapping"
- Does not block execution, but it is recommended to regenerate a compliant manifest via compose

### 6.3 Dynamic merge rules

| Mode | Merge behavior | Runtime effect |
|------|----------|------------|
| insert | Insert a new phase after the target phase | Agent() isolated execution; artifacts merged into the main flow |
| replace | Replace the skill_ref of the target phase | Use the subagent in place of the built-in skill |

**Merge priority**: user template (1) → built-in + Skill binding (2) → built-in + Subagent registration (3) → pure built-in (4)

### 6.4 Subagent isolated execution

When the orchestrator dispatches to a phase with `skill_type: "subagent"`:

1. Execute: read `spec.definition_path` in the manifest to obtain the definition.md path
2. Execute: read `spec.isolation` in the manifest to determine the isolation mode (default none)
3. Execute: read `spec.model` in the manifest to determine the model (default: inherit the orchestrator model)
4. Execute: build the sub-Agent prompt (using the Section 5 template + the execution steps in definition.md)
5. Execute: dispatch according to the isolation mode (none=Agent() normal / worktree=Agent() isolated)
6. Execute: collect artifacts and verify according to output_contract.artifacts

**Prohibited actions**:
- ❌ Must not skip reading definition.md and hard-code the execution steps directly
- ❌ Must not ignore the isolation field and uniformly use worktree
- ❌ Must not use empty values in place of artifacts when artifact verification fails

---

## Step 4: Inserted subagent phase execution logic (v4.0.0)

> Applies to phases with `skill_type: subagent` in `my-dev-flow.yaml` (such as Phase 1.1, 4.1).
> Unlike the Phase 3 concurrent execution logic in Step 1-3, this section handles inserted subagent phases registered by compose.

### Step 4.1: Read the Manifest (BLOCKING)

1. Execute: look up the entry corresponding to `skill_ref` in `.codearts-flow/subagent-registry.yaml`
2. Execute: read the manifest.yaml pointed to by `manifest_path`
3. Execute: verify that the `definition_path` field in the manifest is non-empty
4. Decision result: `definition_path` is empty or the file does not exist → degrade to a normal skill call (using skill_ref)
5. Execute: read the definition.md file and extract the frontmatter and system prompt content

**Degradation rules**: without definition.md, degrade in 4 levels:
1. L1 normal → definition.md exists and model is available → execute the subagent as defined
2. L2 default model → definition.md exists but model is unavailable → execute using the orchestrator default model
3. L3 Skill degradation → definition.md does not exist but skill_ref is in builtin_skills → invoke as a skill
4. L4 skip → definition.md does not exist and skill_ref is not in builtin_skills → ask the user whether to skip

**Gate conditions** (all must be satisfied to enter Step 4.2):
- [ ] manifest.yaml has been read successfully
- [ ] definition.md has been read successfully (or the degradation path has been chosen)
- [ ] The degradation path has been determined (if any)

**Prohibited actions**:
- ❌ Must not skip the phase directly when reading the manifest fails
- ❌ Must not still attempt an Agent() call when definition_path is empty

---

### Step 4.2: Build the context injection Prompt

> A sub-Agent created via Agent() cannot directly access the main Agent's state.yaml and prior artifacts. The context must be explicitly built and injected.

1. Execute: read state.yaml → extract flowId, change_name, currentPhase
2. Execute: parse the `input_contract.requires` list of the manifest
3. For each requires item, map it to the actual file path:
   - "state.yaml" → read the current state.yaml content and inject it into the prompt
   - Known artifact names (such as "proposal.md") → map to `codespec/changes/{change_name}/proposal.md`
   - Semantic description (such as "requirement analysis result") → obtain the corresponding artifact path from state.yaml history
   - Optional items (name contains "optional") → check whether they exist; read if so, skip if not
4. Execute: assemble the context injection prompt

**Context injection Prompt template**:

```
Your task is to execute the "{phase_name}" phase (Phase {phase_id}).

## Current flow information
- flowId: {flowId}
- change_name: {change_name}
- Artifact directory: codespec/changes/{change_name}/
- Current working directory: {cwd}

## Prior artifacts
{iterate over input_contract.requires and output for each item: "- {name}: {actual file path}"}
{for the state.yaml item, additionally output the key field values in state.yaml}

## Execution requirements
{the complete system prompt content after the frontmatter in definition.md}

## Output requirements
{iterate over output_contract.artifacts and output for each item: "- {artifact_path}"}
Output files should be written to the artifact directory: codespec/changes/{change_name}/
```

**Gate conditions** (all must be satisfied to enter Step 4.3):
- [ ] flowId and change_name have been extracted from state.yaml
- [ ] All items with required=true in input_contract.requires have been mapped to paths
- [ ] The files corresponding to required=true items actually exist
- [ ] The context injection prompt has been assembled

**Prohibited actions**:
- ❌ Must not skip the existence check of prior artifacts with required=true
- ❌ Must not omit the system prompt content of definition.md in the prompt

---

### Step 4.3: Execute the Subagent — Agent() call

> **⚠️ YOU MUST use the Agent() tool to invoke the subagent. Absolutely must not use skill() or inline execution.**

1. Execute: determine the execution method according to the manifest.spec.isolation field:
   - `isolation: "none"` → Agent() executes in the current workspace
   - `isolation: "worktree"` → Agent(isolation="worktree") isolated execution
2. Execute: invoke the **Agent tool** (not the Skill tool!):

```
Agent(
  prompt={context injection prompt (the complete content generated in Step 4.2)},
  description="{skill_ref}",
  isolation={manifest.spec.isolation.level or "none"},
  model={manifest.spec.model or inherit the main Agent model}
)
```

**Invocation example** (Phase 1.1 requirement breakdown):
```
Agent(
  prompt="Your task is to execute the \"requirement breakdown\" phase (Phase 1.1).\n\n## Current flow information\n- flowId: ...\n- change_name: ...\n- Artifact directory: codespec/changes/.../ \n\n## Prior artifacts\n- proposal.md: codespec/changes/.../proposal.md\n- delta-spec.md: codespec/changes/.../delta-spec.md\n\n## Execution requirements\n{complete content after the frontmatter in definition.md}\n\n## Output requirements\n- requirement-breakdown-report.md\nOutput files should be written to the artifact directory: codespec/changes/.../",
  description="requirement-breakdown",
  isolation="none"
)
```

3. Execute: wait for the Agent to return
4. Decision result: the Agent executes successfully → continue to Step 4.4
5. Decision result: the Agent execution fails → enter Step 4.6 error handling

**Artifact transfer back when isolation="worktree"**:
1. Execute: after the Agent returns, check the paths specified by output_contract.artifacts under the worktree directory
2. Execute: copy the artifact files to the corresponding paths in the main workspace
3. Execute: record the copy log (which files, from where to where)

**Gate conditions** (all must be satisfied to enter Step 4.4):
- [ ] The Agent() call has completed (success or failure)
- [ ] If worktree isolation, the artifacts have been transferred back to the main workspace
- [ ] The Agent return value has been obtained

**Prohibited actions**:
- ❌ Must not block contingency handling of the main flow during Agent() execution
- ❌ Must not use empty values in place of missing artifacts when the worktree artifact copy fails
- ❌ Must not skip the worktree artifact transfer-back step

---

### Step 4.4: Verify outputs (RULE-2 reinforcement)

1. Execute: parse the `output_contract.artifacts` list of the manifest
2. For each artifact:
   - Execute: check whether the file actually exists under `codespec/changes/{change_name}/`
   - Execute: check whether the file content is non-empty
3. Decision result: all artifacts exist and are non-empty → verification passed
4. Decision result: any artifact is missing → BLOCKING → enter Step 4.6 error handling

**Consistent with built-in phase artifact verification**: uses the same verification logic as step 3 of orchestrator Step 3-8.

**Gate conditions** (all must be satisfied to mark output verification as passed):
- [ ] All files in output_contract.artifacts actually exist
- [ ] All file contents are non-empty

**Prohibited actions**:
- ❌ Must not mark the phase complete when artifact files do not exist
- ❌ Must not verify artifact existence based only on state.yaml (must check the actual existence of files)
- ❌ Must not use empty values in place of artifacts when the artifact copy fails

---

### Step 4.5: State write-back

> **Key design**: the orchestrator uniformly writes back state.yaml; the subagent does not modify it directly. The subagent only declares state changes via the Agent return value.

1. Execute: update state.yaml according to the `output_contract.state_updates` whitelist
2. Execute: append a history record (including `skill_type: "subagent"`)
3. Execute: continue with the subsequent steps of Step 3-8 (telemetry, memory, notification, semantic snapshot)

**history record format** (subagent phase):

```yaml
history:
  - phase: "1.1"
    phase_name: "Requirement breakdown"
    skill_type: "subagent"          # ← marks subagent execution
    skill_ref: "requirement-breakdown"
    completed_at: "2026-06-23T10:30:00Z"
    products: ["breakdown-report.md"]
```

**Fields that must not be updated** (forbidden_state_writes):
- flowId
- workflow_type
- flowType
- change_name

**Gate conditions** (all must be satisfied to mark the state write-back as complete):
- [ ] state.yaml has been updated according to the whitelist
- [ ] The history record has been appended
- [ ] The fields that must not be updated have not been modified

**Prohibited actions**:
- ❌ Must not let the subagent directly modify state.yaml
- ❌ Must not update the fields in forbidden_state_writes
- ❌ Must not skip appending the history record

---

### Step 4.6: Error handling

**Agent execution failure**:

```
Agent execution failure
  │
  ├─ skip_allowed = true
  │   → record history.status = "skipped"
  │   → continue to the next phase
  │   → prompt the user when the gate_schema of subsequent phases detects missing artifacts
  │
  └─ skip_allowed = false
      → AskUserQuestion: [Retry] [Terminate flow]
      → Retry once:
         → Success: continue to Step 4.4
         → Still fails: BLOCKING → terminate the flow
```

**Output verification failure**:

```
Output verification failure (output_contract.artifacts files missing)
  │
  └─ AskUserQuestion: [Retry Agent] [Accept current output] [Terminate flow]
     → Retry: go back to Step 4.3
     → Accept: mark the phase complete but record products_incomplete=true
     → Terminate: BLOCKING
```

**worktree artifact copy failure**:

1. Decision result: artifact copy from the worktree fails → tell the Agent the specific missing artifact files
2. Execute: retry the copy once
3. Decision result: still fails → handle as output verification failure

**Error record**: all errors need to be recorded in the decisions field of the telemetry phase YAML.

---

## Version History

| Version | Changes |
|------|------|
| v2.1.0 | Added Section 6: Subagent discovery + registration + Manifest validation logic (runtime discovery, schema validation, dynamic merging, isolated execution) |
| v2.0.0 | v3.0 generalization: from Phase 3-specific → dynamic dispatch + removed Phase 3 coupling + parallel group template-driven + sub-Agent prompt template + v2.0 compatible degradation |
| v1.3.0 | Compliant with AGENTS.md Skill specification Rule 3/4: tables converted to numbered instruction checklists + key steps scripted |
| v1.2.0 | python replaces jq + parallel group execution logic + Subagent isolation error handling |
| v1.0.0 | Initial version |
