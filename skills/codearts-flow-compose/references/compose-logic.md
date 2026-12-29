---
title: Compose Logic
version: 1.4.0
last_updated: 2026-06-25
---

# Compose execution logic detailed steps

> Used by the `codearts-flow-compose` skill; defines the complete execution logic of Phase A/B/C.

---

## Phase A: Basic initialization

### A0: Determine the project root directory (BLOCKING)

1. Execute: `git rev-parse --show-toplevel` to obtain the absolute path of the project root directory
2. Record the result as `{PROJECT_ROOT}`; all subsequent `.codearts-flow/` paths are based on this directory
3. ❌ **Prohibited**: using `pwd` or a relative `.codearts-flow/` path to write files (when the skill executes, the CWD may not be the project directory)

### A1: Directory initialization

1. Execute: confirm that the `{PROJECT_ROOT}/.codearts-flow/subagents/` directory exists (`mkdir -p` if it does not)
2. Execute: confirm that the `{PROJECT_ROOT}/.codearts-flow/workflows/` directory exists (`mkdir -p` if it does not)

### A2: Welink pre-check (simplified)

> compose is a configuration-type skill and does not send notifications. The Welink check only determines the `notification_enabled` status written to config.yaml.

1. Execute: check whether welink-cli is installed (`welink-cli --version`)
2. Decision result: installed successfully → continue to A2.3
3. Decision result: installation failed → notification_enabled=false, disabled_reason="CLI not installed", jump to A3
4. Execute: check the authentication status (`welink-cli auth status`)
5. Decision result: authentication valid → continue to A2.6
6. Decision result: authentication expired/invalid → notification_enabled=false, disabled_reason="not authenticated", jump to A3
7. Execute: check whether notification-config.json exists
8. Decision result: configuration exists → notification_enabled=true
9. Decision result: configuration does not exist → notification_enabled=false, disabled_reason="configuration missing"

**notification_disabled_reason has only 5 allowed values**:

| Value | Trigger condition |
|-----|----------|
| `CLI not installed` | welink-cli --version fails |
| `not authenticated` | auth status returns EXPIRED/invalid |
| `configuration missing` | notification-config.json does not exist |
| `disabled by user` | The user chooses not to enable |
| `network unreachable` | Network connection fails |

### A3: Project type detection → workflow_type inference

**Execution instruction**: YOU MUST Read `references/workflow-inference-guide.md` and execute the project type detection and inference logic therein

1. Execute: use the Glob tool to detect the project type (check package.json/pom.xml/go.mod/requirements.txt)
2. Decision result: project type detected → record project_type
3. Decision result: not detected → default to generic
4. Execute: analyze the user input to infer workflow_type (check the ticket prefix/keywords)
5. Decision result: clear features → use the inference result
6. Decision result: no clear features → default to requirement_dev

**Automatic inference + confirmation mode**: use AskUserQuestion to let the user confirm the project_type and workflow_type inference results together, rather than asking step by step. Complete within 1-2 rounds of interaction.

### A4: execution_mode selection

1. Decision result: the user has specified execution_mode → use the user-specified value
2. Decision result: the user has not specified → default to `standard`, do not ask

**execution_mode has only the following 3 allowed values**:

| Value | Description | Degree of automation |
|-----|------|------------|
| `full_auto` | Fully automatic mode | Phases transition automatically without confirmation |
| `standard` | Standard mode (default) | Confirmation at key nodes, automatic otherwise |
| `interactive` | Interactive mode | Each phase requires user confirmation |

---

## Phase B: Subagent discovery + registration (loop mode)

### B1: Scan existing Subagents

1. Execute: scan `.codearts-flow/subagents/*/manifest.yaml` files
2. For each discovered manifest:
   - Execute: validate schema legality (see the B3 validation rules)
   - Execute: check whether definition.md exists (definition.md in the directory where the manifest resides)
   - Decision result: definition.md does not exist → mark status=definition_missing
   - Execute: extract the metadata and phase_bindings information
3. Decision result: valid subagents discovered → show the list to the user; AskUserQuestion provides options:
   - Option A: "Register a new subagent" → continue to B2
   - Option B: "Modify an existing subagent" → re-execute the B2 registration flow for that subagent (overwrite the old manifest.yaml and definition.md)
   - Option C: "Delete an existing subagent" → delete that subagent directory and rescan
   - Option D: "Skip" → continue to Phase C
4. Decision result: no subagent discovered → go directly to B2 to register a new subagent

### B2: Subagent registration loop (file import)

When the user needs to register a new subagent, execute according to the following loop. After each subagent is registered, ask whether to continue registering the next one, until the user chooses not to continue.

> **Design principle**: a subagent must have a definition.md definition file (a Markdown file describing the role, execution steps, and output format, with frontmatter at the beginning). The user must provide this file; compose automatically extracts the metadata and generates the configuration.

**B2.1: Import definition.md**

1. Execute: AskUserQuestion asks about the subagent definition file path:
   - Prompt: "Please provide the subagent definition file path (a .md file containing frontmatter and execution instructions)"
   - Both absolute and relative paths are supported
2. Execute: read the .md file provided by the user
3. Execute: validate the frontmatter format (must contain name, description)
4. Execute: extract fields such as name, description, and model from the frontmatter
5. Execute: copy the file to `.codearts-flow/subagents/{name}/definition.md`
6. Execute: AskUserQuestion asks about `insert_after_phase` (providing the complete flow and numbering hints), and automatically derives phase_name and mode

❌ **Prohibited**: skipping the file import and creating interactively directly (a subagent must have a definition.md definition file)

**B2.2: Generate manifest.yaml + validate + confirm**

1. Execute: extract name and description from the definition.md frontmatter; if there is a model field, extract it; otherwise do not write it to the manifest
2. Execute: obtain the phase_bindings from the information collected in B2.1
3. Execute: read the template file `templates/subagent-manifest-template.yaml` (COMPOSE-06 path resolution)
4. Execute: automatically calculate assigned_phase (e.g. after_phase=1 and Phase 1.1 already exists → increment to 1.2, **including subagents registered this round but not yet written to the registry**)
5. Execute: automatically derive input_contract and output_contract:
   - input_contract.requires: automatically derived from the products of the previous phase
   - output_contract.artifacts: automatically generate the default artifact name based on the subagent name (e.g. "{name}-report.md")
6. Execute: fill in the variables based on the template to generate manifest.yaml (including `definition_path: "definition.md"`)
   - The definition.md frontmatter has model → the manifest writes the model field
   - The definition.md frontmatter has no model → the manifest does not write the model field (inherit the orchestrator model at runtime)
7. **Execute: spec hierarchy validation (BLOCKING)**: confirm that the following fields in the generated manifest.yaml are under the `spec` level (❌ must not be at the top level):
   - `spec.skill_type` (❌ not top-level `skill_type`)
   - `spec.definition_path` (❌ not top-level `definition_path`)
   - `spec.isolation` (❌ not top-level `isolation`)
   - `spec.model` (if any, ❌ not top-level `model`)
   - `spec.skill_ref` (❌ not top-level `skill_ref`)
8. Execute: validate the manifest schema (see B3)
9. Execute: conflict detection (see B4, **perform conflict detection against all registered subagents, including those registered this round**)
10. **Execute: preview confirmation**: AskUserQuestion shows a summary of the subagent information (name, phase_name, insert_after_phase, artifact list); write after the user confirms

**B2.3: Decide whether to continue registering**

1. Execute: AskUserQuestion asks: "Do you want to continue registering the next subagent?"
2. Decision result: **Yes** → return to B2.1 to import the next definition file
3. Decision result: **No** → summarize all subagents registered this round and continue to B5 to generate subagent-registry.yaml

### B3: Manifest validation rules

| Validation item | Expected value | Validation failure handling |
|--------|--------|-------------|
| `apiVersion` | `"codearts-flow.dev/v1"` | Mark status=invalid |
| `kind` | `"SubagentManifest"` | Mark status=invalid |
| `metadata.name` | Non-empty string | Mark status=invalid |
| `metadata.version` | Non-empty string | Mark status=invalid |
| `spec.skill_type` | `"subagent"` (must be under spec, ❌ not at the top level) | Mark status=invalid |
| `spec.definition_path` | Non-empty string (must be under spec, ❌ not at the top level) | Mark status=definition_missing (does not prevent registration; degrade at runtime) |
| `spec.isolation` | `"none"` or `"worktree"` (must be under spec) | Default `"none"` |
| `spec.skill_ref` | Consistent with metadata.name (must be under spec) | Mark status=invalid |
| `phase_bindings` | At least 1 entry, mode is insert/replace | Mark status=invalid |
| `output_contract.artifacts` | At least 1 entry | Mark status=invalid |
| `definition.md file exists` | The file pointed to by definition_path in the directory where the manifest resides exists | Mark status=definition_missing |

### B4: Conflict detection rules

| Conflict type | Detection logic | Handling method |
|---------|---------|---------|
| insert numbering conflict | Two agents are inserted after the same phase | Automatically increment the number (4.1→4.2) in registration order |
| replace conflict | Two agents replace the same phase | Prompt the user to choose, or change to chained execution |
| output artifact conflict | Two agents produce files with the same name | Prompt to modify the artifact path |
| skill_ref conflict | Two agents use the same skill_ref | Reject and prompt to modify the name |

### B5: Generate subagent-registry.yaml

1. Execute: summarize all discovered/newly created subagents
2. Execute: write `.codearts-flow/subagent-registry.yaml` (project level, not global)
3. Execute: **Format validation** (COMPOSE-05 reinforcement): confirm that the generated YAML uses the following field names:
   - The top-level list key must be `entries` (❌ not `subagents`)
   - The identifier field of each entry must be `skill_name` (❌ not `name`)
   - The status value must be one of `valid`/`invalid`/`definition_missing` (❌ not `registered`)

**subagent-registry.yaml format (mandatory; the orchestrator relies on this structure for parsing)**:

```yaml
apiVersion: "codearts-flow.dev/v1"
kind: SubagentRegistry
entries:                                    # ← must be entries (❌ not subagents)
  - skill_name: "{name}"                    # ← must be skill_name (❌ not name)
    manifest_path: ".codearts-flow/subagents/{name}/manifest.yaml"
    definition_path: ".codearts-flow/subagents/{name}/definition.md"
    skill_version: "{version}"
    status: "valid"                         # valid / invalid / definition_missing (❌ not registered)
    registered_at: "{timestamp}"
```

**Key design**: subagent-registry.yaml is a project-level file and is not written to the global phase-components.yaml. The orchestrator dynamically merges builtin_skills + subagent_skills at runtime.

**status update mechanism**: each time compose executes, B1 rescans all subagents and updates their status (such as definition_missing → valid), without manual maintenance.

---

## Phase C: Generate the custom workflow template

### C1: Check for an existing template

1. Execute: check whether `.codearts-flow/workflows/my-dev-flow.yaml` already exists
2. Decision result: exists → AskUserQuestion provides options:
   - Option A: Reuse the existing template
   - Option B: Regenerate based on the current one (automatically back up the old file as `my-dev-flow.yaml.bak`)
   - Option C: Edit manually
3. Decision result: does not exist → continue to C2

### C2: Read the base workflow template

1. Execute: Read `templates/workflow-templates/{workflow_type}.yaml` (default requirement_dev; path resolution: prefer the current skill directory, then the sibling `codearts-flow/` main skill directory, COMPOSE-06)
2. Execute: parse the phase_sequence array
3. Execute: **Verify base template completeness (BLOCKING)**: check whether each built-in phase contains the `skill_ref` and `skill_type` fields. **If any built-in phase lacks skill_ref or skill_type → BLOCKING → must not continue merging**

### C3: Merge subagent phase_bindings

1. Execute: iterate over all entries in subagent-registry.yaml
2. For each entry, read the manifest.yaml pointed to by its `manifest_path`
3. For each phase_binding of each manifest:
   - **mode="insert"**: insert a new phase after the corresponding phase of the base template, setting `skill_type: "subagent"`
   - **mode="replace"**: replace the skill_ref, skill_type, and phase_name of the target phase
4. Execute: handle numbering conflicts (automatic increment; only in subagent insert scenarios)
5. **Execute: retain all fields of the base template (BLOCKING)**: during merging, all fields of existing phases in the base template (including `skill_ref`, `skill_type`, `flow_type`, `skip_allowed`, `gate_schema`, `products`, `parallel_group`) **must be retained as-is** and must not be lost. ❌ Prohibited to omit or overwrite the `skill_ref`/`skill_type` fields of built-in phases during merging

**insert merge example**:

```yaml
# Insert Phase 1.1 after Phase 1 of the base template
- phase_id: "1"
  phase_name: "Requirement analysis"
  skill_ref: "codearts-flow-requirement"   # ← must be retained!
  skill_type: "builtin"                    # ← must be retained!
  flow_type: "ask_confirm"                 # ← must be retained!
  skip_allowed: false                      # ← must be retained!
  gate_schema:                             # ← must be retained!
    required_artifacts: ["requirement-analysis.md"]
  products: ["proposal.md", "delta-spec.md"]  # ← must be retained!
- phase_id: "1.1"                       # ← newly inserted
  phase_name: "Requirement breakdown"
  skill_ref: "requirement-breakdown"
  skill_type: "subagent"
  # ... for completing the fields, see C4
- phase_id: "2"
  phase_name: "Design"
  skill_ref: "codearts-flow-design"         # ← must be retained!
  skill_type: "builtin"                    # ← must be retained!
  # ... the numbering of subsequent phases is unchanged; all fields must be retained
```

### C4: Subagent phase field completion (key step)

> For each phase with `skill_type: "subagent"`, YOU MUST automatically complete the following fields, ensuring consistency with the built-in phase format:

1. Execute: unify the `phase_id` field name (if the template uses `phase` instead of `phase_id`, change it to `phase_id`)
2. Execute: complete `flow_type` → default `ask_confirm` (subagent phases are recommended to require user confirmation)
3. Execute: complete `skip_allowed` → default `true` (subagents are enhancement features and can be skipped)
4. Execute: complete `gate_schema.required_artifacts` → derive from `input_contract.requires`:
   - Filter out the "state.yaml" item
   - Map the artifact names to paths under `codespec/changes/{change_name}/`
5. Execute: complete `products` → copy from `output_contract.artifacts`

**Complete example after completion**:

```yaml
- phase_id: "1.1"
  phase_name: "Requirement breakdown"
  skill_ref: "requirement-breakdown"
  skill_type: "subagent"
  flow_type: "ask_confirm"              # ← completed
  skip_allowed: true                    # ← completed
  gate_schema:                          # ← completed (derived from input_contract)
    required_artifacts:
      - "proposal.md"
      - "delta-spec.md"
  products:                             # ← completed (copied from output_contract.artifacts)
    - "breakdown-report.md"
  input_contract:
    requires:
      - name: "proposal.md"
        required: true
      - name: "delta-spec.md"
        required: true
  output_contract:
    artifacts:
      - "breakdown-report.md"
    state_updates:
      - field: "currentPhase"
        value: "1.1"
```

### C5: Generate my-dev-flow.yaml

1. Execute: build the complete UserWorkflowTemplate YAML
2. Execute: write `.codearts-flow/workflows/my-dev-flow.yaml`

### C6: Write config.yaml

1. Execute: generate `.codearts-flow/config.yaml`

**config.yaml format**:

```yaml
# .codearts-flow/config.yaml - project-level configuration
# Written by codearts-flow-compose; /codearts-flow only reads it

apiVersion: "codearts-flow.dev/v1"

# Workflow template reference
template_ref: ".codearts-flow/workflows/my-dev-flow.yaml"
template_version: 1

# Subagent registry reference (generated in Phase B; empty string when there is no subagent)
subagent_registry: ".codearts-flow/subagent-registry.yaml"

# Skill binding reference (generated in Step 2.S; empty string when there is no skill binding)
skill_bindings: ".codearts-flow/skill-bindings.yaml"

# Workflow configuration (written from the Phase A inference results)
workflow_type: "{workflow_type}"
execution_mode: "{execution_mode}"

# Welink configuration
notification_enabled: {true|false}
notification_disabled_reason: "{reason}"  # exists only when notification_enabled=false
```

### C7: Write .codearts-flow-workflow.yaml (runtime configuration)

1. Execute: write workflow_type + execution_mode + template reference to `{PROJECT_ROOT}/.codearts-flow-workflow.yaml`

---

## Version History

| Version | Changes |
|------|------|
| v1.5.0 | Removed frontend_dev/fe_spec integration |
| v1.4.0 | Phase B loop registration: B2 changed to loop mode; after each subagent is registered, ask whether to continue (B2.3); subagent-registry.yaml is generated uniformly after the loop ends; conflict detection and phase numbering increment include subagents registered this round |
| v1.2.0 | Phase B simplification: removed interactive creation and source selection, keeping only file import (B2.1); optimized the definition file prompt; B2.3 renumbered to B2.2 |
| v1.1.0 | Phase B refactor: moved source selection of B2 earlier (B2.0) + changed interactive creation to feature-description-driven (B2.2) + added keyword→phase recommendation rules + added spec hierarchy validation + preview confirmation to B2.3 |
| v1.0.0 | Initial version — complete Phase A/B/C execution logic + Subagent definition.md copy mechanism + field completion logic |
