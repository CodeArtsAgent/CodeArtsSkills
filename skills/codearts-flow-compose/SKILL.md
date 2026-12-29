---
name: codearts-flow-compose
description: "[What it does] Project type detection, workflow_type inference, Skill integration + Subagent registration dual channel, custom workflow template generation [When to use] Triggered by /codearts-flow-compose or when the development flow needs to be configured [Key features] Configuration-driven + dual-channel registration + workflow inference + Subagent Agent() integration"
metadata:
  version: 2.6.0
  last_updated: 2026-06-25
  skill_type: user_skill
  supersedes: codearts-flow-workflow-init
---

# Codearts Flow Compose - Extension registration and workflow template generation

```mermaid
graph LR
    A[Step 0: Pre-check] --> B[Step 1: Phase A basic initialization]
    B --> C{Step 2.0: Choose integration method}
    C -->|Skill| D[Step 2.S: Skill binding]
    C -->|Subagent| E[Step 2.A: Subagent registration]
    D --> F[Step 3: Phase C generate workflow template]
    E --> F
    F --> G[Step 4: Post-verification]
    G --> H[Step 5: Summary output]
```

## Constraint rules

1. **COMPOSE-01**: Prohibited to trigger compose-related issues in the development flow (/codearts-flow FE...)
2. **COMPOSE-02**: Prohibited to overwrite an existing my-dev-flow.yaml without asking the user
3. **COMPOSE-03**: Prohibited to register a subagent that has not passed manifest schema validation
4. **COMPOSE-04**: Prohibited to automatically overwrite on phase conflict (must ask the user)
5. **COMPOSE-05**: All configuration files must be written to the **project root directory** (`{PROJECT_ROOT}/{runtimeDir}/`); must not be written to the skill installation directory
6. **COMPOSE-06**: Shared resource path resolution — prefer the current skill directory, falling back to the sibling `codearts-flow/` main skill directory

## Trigger conditions

- Explicit: `/codearts-flow-compose`, `/codearts-flow-workflow-init` (legacy trigger word, for compatibility)
- Implicit: subagent configuration, external team registration, workflow template generation, initialize workflow, configure workflow

## Execution steps

### Step 0: Pre-check (BLOCKING)

1. Execute: `git rev-parse --show-toplevel` to obtain the absolute path of the **project root directory**, recorded as `{PROJECT_ROOT}`
2. Execute: check whether the current directory is a Git repository
3. Decision result: not a Git repository → BLOCKING → prompt the user to execute in a Git repository
4. Execute: check whether the `{PROJECT_ROOT}/{runtimeDir}/` directory exists; create it if it does not
5. Execute: check whether there is an active flow under `{PROJECT_ROOT}/{runtimeDir}/state/`
6. Decision result: an active flow exists → AskUserQuestion to confirm continue/abort

**Gate**: Git repository ✓ | project root directory determined ✓ | directory created ✓ | no active-flow conflict ✓ | Prohibited: ❌ execute in non-Git repository ❌ write files using pwd/relative paths ❌ skip active-flow detection ❌ overwrite without confirmation

---

### Step 1: Phase A - Basic initialization + Workflow inference

**Execution instruction**: YOU MUST Read the Phase A section of `references/compose-logic.md` and execute its steps one by one

**1.1 Directory initialization**: confirm that the `{runtimeDir}/subagents/` and `workflows/` directories exist; execute the Welink pre-check (non-blocking; record the notification_enabled status)

**1.2 Project type detection**

**Execution instruction**: YOU MUST Read Section 1 of `references/workflow-inference-guide.md` and execute its steps

Detect package.json/pom.xml/go.mod/requirements.txt → infer project_type (frontend/java_backend/go_backend/python_backend/generic)

**1.3 workflow_type inference**

**Execution instruction**: YOU MUST Read Section 2 of `references/workflow-inference-guide.md` and execute its steps

Analyze the ticket prefix (SR/US/FE→requirement_dev, DTS/BUG→bug_fix) and keywords (emergency→emergency_fix, quick→quick_iteration) → infer workflow_type (only 4 allowed values)

**1.4 execution_mode selection**: AskUserQuestion (full_auto/standard/interactive; default standard)

**Gate**: directory ✓ | Welink check ✓ | project_type ✓ | workflow_type is one of the 4 allowed values ✓ | execution_mode is one of the 3 allowed values ✓ | Prohibited: ❌ skip directory initialization ❌ hard-code notification_enabled ❌ use a workflow_type or execution_mode outside the allowed values

---

### Step 2: Phase B - Extension registration

**Execution instruction**: YOU MUST Read the Phase B section of `references/compose-logic.md` and execute its steps one by one

#### Step 2.0: Choose the integration method

AskUserQuestion: `skill` (lightweight; does not change phase numbering) or `subagent` (heavyweight; inserts/replaces a phase)

**Execution instruction**: YOU MUST Read Section 1 of `references/skill-binding-guide.md` and execute according to its selection guidance

#### Step 2.S: Skill integration branch

**Execution instruction**: YOU MUST Read Section 2 of `references/skill-binding-guide.md` and execute its steps one by one

**Flow**: scan existing bindings → guided binding (read the target skill's step mapping → ask skill_name/phase/step/position → verify availability → conflict detection → confirm) → write skill-bindings.yaml

**Gate**: skill-bindings.yaml generated ✓ | skill availability verified ✓ | conflict detection complete ✓ | user confirmed ✓ | Prohibited: ❌ bind an unavailable skill ❌ automatically overwrite on replace_step conflict ❌ skip availability verification

#### Step 2.A: Subagent integration branch (loop registration)

**Execution instruction**: YOU MUST Read the Phase B section of `references/compose-logic.md` and execute its steps one by one

**Flow**: loop "import definition file → generate manifest → validate → confirm"; after each round, ask whether to continue registering the next subagent, until the user chooses not to continue.

**Step 2.A.1: Import the subagent definition file**

> **What is a definition file?** A Markdown file describing the subagent's role, execution steps, and output format. The file begins with frontmatter (a YAML block wrapped in `---`) containing metadata such as name and description. compose automatically generates the manifest and registration configuration based on this file.

1. **AskUserQuestion plain-text input** (do not use an option list):
   - Prompt: "Please provide the subagent definition file path (a .md file containing frontmatter and execution instructions); enter the path directly and press Enter"
   - Supports absolute paths (such as `D:\Project\AI\xxx\subagent.md`) and relative paths (such as `./subagent.md`)
   - ❌ Prohibited: do not provide an option list for the user to choose; provide a plain-text input box
2. Read the file → validate the frontmatter format (must contain name, description) → extract metadata (name/description/model/temperature)
3. Copy the file to `{runtimeDir}/subagents/{name}/definition.md`
4. AskUserQuestion about `insert_after_phase` (providing the complete flow phase numbering hints, such as "requirement: Requirement analysis → design: Design → ...")

❌ **Prohibited**: skip the file import and create interactively directly (a subagent must have a definition.md definition file)

---

**Step 2.A.2: Generate manifest.yaml + validate + confirm**

1. Extract name and description from the definition.md frontmatter; if there is a model field, extract it; otherwise do not write it to the manifest
2. Read the template file `templates/subagent-manifest-template.yaml` (COMPOSE-06 path resolution)
3. Fill in the variables based on the template to generate manifest.yaml (including `definition_path: "definition.md"`)
   - **YOU MUST generate strictly according to the `spec` hierarchy of the template; `skill_type`/`definition_path`/`isolation`/`model`/`skill_ref` must be under the `spec` level (❌ must not be flattened to the top level)**
4. Execute manifest schema validation (compose-logic.md B3 rules)
5. Execute conflict detection (compose-logic.md B4 rules, **perform conflict detection against all registered subagents**)
6. **AskUserQuestion preview confirmation**: show a summary of the subagent information (name, phase_name, insert_after_phase, artifact list); write after the user confirms

---

**Step 2.A.3: Decide whether to continue registration**

1. AskUserQuestion: "Do you want to continue registering the next subagent?"
   - **Yes** → return to Step 2.A.1 to continue importing
   - **No** → generate subagent-registry.yaml (summarizing all subagents registered this round) → continue to Step 3

**subagent-registry.yaml format (mandatory)**: YOU MUST use the following field names and structure; the orchestrator relies on this format for parsing:

```yaml
apiVersion: "codearts-flow.dev/v1"
kind: SubagentRegistry
entries:                                    # ← must be entries, not subagents
  - skill_name: "{name}"                    # ← must be skill_name, not name
    manifest_path: "{runtimeDir}/subagents/{name}/manifest.yaml"
    definition_path: "{runtimeDir}/subagents/{name}/definition.md"
    skill_version: "{version}"
    status: "valid"                         # ← valid / invalid / definition_missing (not registered)
    registered_at: "{timestamp}"
```

**Gate**: subagents scanned ✓ | definition.md imported ✓ | manifest validated ✓ (including definition_path and correct spec hierarchy) | conflicts resolved ✓ | user preview confirmed ✓ | subagent-registry.yaml generated ✓ | Prohibited: ❌ register an invalid subagent (COMPOSE-03) ❌ continue while conflicts are unresolved ❌ automatically overwrite on phase conflict (COMPOSE-04) ❌ register a project-level subagent into the global phase-components.yaml ❌ flatten manifest spec fields to the top level

---

### Step 3: Phase C - Generate the custom workflow template

**Execution instruction**: YOU MUST Read the Phase C section of `references/compose-logic.md` and execute its steps one by one

**Flow**: check for an existing template → read the base template → merge subagent registration (insert/replace) → **retain built-in phase fields (BLOCKING)** → **complete subagent phase fields** (added in v2.2.0) → merge skill bindings (append skill_calls) → handle numbering conflicts → write my-dev-flow.yaml + config.yaml

**Retain built-in phase fields (BLOCKING, new)**:

When merging subagents, all fields of existing phases in the base template **must be retained as-is** and must not be lost. The following fields must not be omitted or overwritten during merging:
- `skill_ref` (such as `"codearts-flow-requirement"`) — orchestrator Step 3-8 relies on this field to invoke the skill
- `skill_type` (such as `"builtin"`) — orchestrator Step 3-8 relies on this field to determine the invocation method (builtin→skill(), subagent→Agent())
- `flow_type`, `skip_allowed`, `gate_schema`, `products`, `parallel_group` — the orchestrator relies on these fields for Gate Schema and transition decisions

❌ **Prohibited**: omitting the `skill_ref`/`skill_type` fields of built-in phases during merging (which would prevent the orchestrator from recognizing the phase type)

**Complete subagent phase fields** (added in v2.2.0, key step):

For each phase with `skill_type: "subagent"`, automatically complete the following fields (ensuring consistency with the built-in phase format):
- `phase_id`: uniformly use phase_id (if the template uses `phase`, change it to `phase_id`)
- `skill_ref`: copy from manifest.spec.skill_ref (if missing, use manifest.metadata.name)
- `skill_type`: `"subagent"` (already set by the C3 insert)
- `flow_type`: default `ask_confirm` (subagent phases are recommended to require user confirmation)
- `skip_allowed`: default `true` (subagents are enhancement features and can be skipped)
- `gate_schema.required_artifacts`: derive from `input_contract.requires` (filter out the "state.yaml" item)
- `products`: copy from `output_contract.artifacts`

**config.yaml key fields**: template_ref, template_version, subagent_registry, skill_bindings, workflow_type, execution_mode

**Gate**: my-dev-flow.yaml exists ✓ | config.yaml exists ✓ | the file pointed to by template_ref exists ✓ | **every built-in phase in my-dev-flow.yaml has skill_ref and skill_type** ✓ | Prohibited: ❌ overwrite an existing template without asking (COMPOSE-02) ❌ omit config.yaml ❌ mark complete when the template does not exist ❌ **lose the skill_ref/skill_type of built-in phases during merging**

---

### Step 4: Post-verification (BLOCKING)

1. Verify that subagent-registry.yaml exists and is valid (Step 2.A branch)
2. Verify that skill-bindings.yaml exists and is valid (Step 2.S branch)
3. Verify that my-dev-flow.yaml exists and is valid
4. Verify that config.yaml exists and that the files pointed to by template_ref/skill_bindings actually exist

**Gate**: all core files exist and are valid ✓ | the file pointed to by template_ref exists ✓ | Prohibited: ❌ skip when core files are missing ❌ mark as passed when YAML parsing fails ❌ mark as passed based only on file existence

---

### Step 5: Summary output

1. List the registered extensions (Skill bindings / Subagent registrations)
2. Show the workflow template path
3. Show the degradation chain (see Section 5 of `references/skill-binding-guide.md`): user template (1) → built-in + Skill bindings (2) → built-in + Subagent registration (3) → pure built-in (4)
4. Prompt for subsequent actions: `/codearts-flow FE...` to start development | `/codearts-flow-compose` to modify the configuration

**Prohibited**: ❌ start the development flow in the summary (COMPOSE-01) ❌ omit the degradation chain description

## Reference files

- `references/compose-logic.md` — Phase A/B/C detailed execution logic
- `references/workflow-inference-guide.md` — project type detection + workflow_type inference + execution_mode selection
- `references/skill-binding-guide.md` — Skill integration + Subagent integration detailed rules + config.yaml format + degradation chain

## State files

compose does not create state.yaml; it writes the following configuration files:

| File | Path | Write phase |
|------|------|----------|
| skill-bindings.yaml | `{runtimeDir}/skill-bindings.yaml` | Step 2.S |
| subagent-registry.yaml | `{runtimeDir}/subagent-registry.yaml` | Step 2.A |
| Custom workflow template | `{runtimeDir}/workflows/my-dev-flow.yaml` | Step 3 |
| Project configuration | `{runtimeDir}/config.yaml` | Step 3 |

## Version History

| Version | Changes |
|------|------|
| v2.6.0 | Subagent loop registration — Step 2.A changed to loop mode: ask whether to continue after each registration; added Step 2.A.3 continue-registration decision; subagent-registry.yaml generated uniformly after the loop ends |
| v2.5.0 | Subagent definition-file driven — automatically generate the manifest from definition.md; removed interactive creation |
| v2.4.0 | Subagent simplification — retain file import only; optimized the definition file prompt |
| v2.2.0 | Subagent Agent() integration — definition.md copy mechanism + added definition_path to the manifest + project-level subagent-registry |
| v2.0.0 | Unified version |
| v1.8.0 | Removed frontend_dev workflow_type + Phase→Skill mapping |
| v1.7.0 | Step 2.S.2 optimization — step inquiry shows number + title |
| v1.6.0 | Skill/Subagent dual channel + merged workflow-init |
| v1.0.0 | Initial version |
