---
name: codearts-flow-design
description: "[What it does] Generate delta-design.md and validation-design.md [When to use] Phase 2 or when invoking architecture design independently [Key features] Document platform sync + Gate Schema + Welink notification + mandatory file existence verification + SDD enhancement + skill_calls support + RULE-7 mandatory execution]"
version: 2.0.0
---

# Design phase

**Trigger conditions**: `/codearts-flow:design`, `/codearts-flow` (Phase 2) | Implicit: `design`, `architecture document`, `technical solution`, `delta-design.md`

---

## Constraint rules (referencing the centralized library)

**Key constraints**:
- DES-01: Prohibited to skip Pre-Check (RULE-2 pre-verification)
- DES-02: Prohibited to mark complete without verifying artifacts (RULE-2 artifact verification)
- DES-04: Prohibited to mark the phase complete when the artifact files do not exist (RULE-2 artifact verification)
- DES-05: Prohibited to skip validation-design.md verification

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Verification items**: state.yaml currentPhase=2, change_name exists, proposal.md exists (pre-artifact)

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/
**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**workflow_type has only the following allowed values**:
| Value | Description |
|-----|------|
| requirement_dev | Requirement development (default) |
| bug_fix | Bug fix |
| frontend_dev | Frontend development (injects FeSpec component selection) |
| emergency_fix | Emergency fix |
| quick_iteration | Quick iteration |

**Output**: `Entering design phase (Phase 2)`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml currentPhase=2 confirmed
- [ ] The change_name field exists and is non-empty
- [ ] The proposal.md pre-artifact file exists
- [ ] All gate_schema.required_artifacts verifications pass

**Prohibited actions**:
- Must not skip Pre-Check and execute Step 2 directly
- Must not continue executing when proposal.md is missing
- Must not fabricate or hard-code gate_schema verification results

---

### Step 2: Execute - generate design documents (BLOCKING)

**Input documents**: proposal.md (required), spec.md (optional), design.md (optional)

**Historical context application**: avoid duplicate design, maintain architecture consistency, and annotate new/modified modules

**Artifacts**: delta-design.md + validation-design.md

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] delta-design.md actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] validation-design.md actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] delta-design.md has a complete section structure (overview, architecture, interface, data model, etc.)

**Prohibited actions**:
- Must not generate design documents without reading proposal.md
- Must not skip historical context application and generate directly
- Must not generate empty or placeholder files to pass off as artifacts

---

### Step 2.5: High-fidelity frontend page design (conditional execution, BLOCKING)

**Trigger condition**: delta-design.md involves frontend pages (UI interaction, page routing, component design, etc.)

**Execution**: invoke `skill(name="frontend-design")` to generate the high-fidelity page design

**Artifact**: ui-mockup.md (high-fidelity frontend page design document, including page layout, interaction flow, and component selection)

**User confirmation**: after generation, use AskUserQuestion to show the design proposal; only continue after the user confirms

**Gate conditions** (all must be satisfied to proceed to the next step when triggered):
- [ ] The ui-mockup.md file actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] The user has confirmed the design proposal

**Skip condition**: skip this step when delta-design.md does not involve frontend pages

**Prohibited actions**:
- Must not continue subsequent steps without user confirmation
- Must not generate placeholder files to pass off as artifacts

---

### Step 2.6: Document sync to the online platform [⛔ blocked in the commercial edition]

**[COMMERCIAL-2026-10-26] This step is blocked entirely in the commercial edition.**

- **Reason for blocking**: CloudDevOps Wiki / eDevOps document sync (codespec devops getinfo/fetch/upload + edevops_upload_document) depends on the internal platform, and the CodeArts public cloud has no corresponding "Wiki mount + template section matching" product structure
- **Commercial replacement behavior** (this step is considered complete and non-blocking after the following actions):
  1. Confirm that delta-design.md exists in codespec/changes/{change_name}/ (Step 2 artifact; already available locally)
  2. Record in state.yaml: document_sync: "skipped-commercial" (blocked in the commercial edition; design documents are versioned along with the code MR)
  3. Output a one-line note: `Document sync skipped (commercial edition: design docs version-controlled in Repo via MR)`
  4. Normal continue to Step 2.7 (non-blocking)
- **Fallback for design documents**: design documents (delta-design.md / full specs documents) are submitted to CodeArts Repo for versioning via MR together with the code; if you need to link back to work items, you can upload .md attachments via hcloud projectman UploadAttachments (protocol change: template section matching → whole attachment)
- ~~The original internal platform sync chain below (codespec CLI / eDevOps MCP) is retained for archival reference and must not be executed in the commercial environment~~

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] Step 2 is complete and delta-design.md and validation-design.md have been generated
- [ ] The blocking note has been output and document_sync=skipped-commercial has been recorded in state.yaml
- [ ] Step 2.7 must be executed before Step 3 (RULE-3)

**Prohibited actions**:
- Must not invoke any internal platform command (codespec devops */edevops_* MCP tools) in the commercial environment
- Must not block the main flow due to this step being blocked (non-blocking principle)

---

### Step 2.7: Optional SDD phases (enhancement, non-blocking)

**Automatic detection logic**:
1. Execute: detect whether the `skills/sdd-design-alpha` directory exists
2. Decision result: exists -> execute Phase 2.5a: `skill(name="sdd-design-alpha")` and generate `delta-testcases.md`
3. Decision result: does not exist -> skip
4. Execute: detect whether the `skills/sdd-design-security` directory exists
5. Decision result: exists -> execute Phase 2.5b: `skill(name="sdd-design-security")` and generate `assets.md`
6. Decision result: does not exist -> skip

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] SDD skill detection is complete (execute if installed, skip if not)
- [ ] SDD enhancement phase failures do not block the main flow (non-blocking principle)

**Prohibited actions**:
- Must not invoke the enhancement phases when the SDD skills are not installed
- Must not block the main flow due to SDD enhancement phase failures

---

### Step 3: Post-verification (YOU MUST)

**Verification items**: the delta-design.md file exists, the sections are complete, and the three-state result of validation-design.md is Pass

**validation-design.md three-state result has only the following allowed values**:
| Value | Description |
|-----|------|
| Pass | Verification passed; can continue |
| Fail | Verification failed; rework required |
| Skip | Skip verification (reason must be stated) |

**3.1 Verify artifact completeness**
**Verification operations**:
1. Execute: check whether the `codespec/changes/{change_name}/delta-design.md` file exists
2. Execute: check whether the `codespec/changes/{change_name}/validation-design.md` file exists
3. Execute: verify that the three-state result of validation-design.md is Pass

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] delta-design.md actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] delta-design.md sections are complete (no key sections missing)
- [ ] validation-design.md actually exists in `codespec/changes/{change_name}/` and its three-state result is Pass

**Prohibited actions**:
- Must not mark verification as passed when delta-design.md is missing
- Must not enter Step 4 when the validation-design.md result is Fail
- Must not skip validation-design.md verification (DES-05)

---

### Step 4: Transition inquiry

> **Important**: this inquiry only confirms that this phase (Phase 2) is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (usually Phase 3, but there may be inserted subagent phases such as Phase 2.1).

**Automatic transition**: the design phase is complete; continue?

**Output**: design phase complete, artifact list, continue?

**Gate conditions** (all must be satisfied to end this phase):
- [ ] The transition information has been output to the user
- [ ] The user has confirmed to continue

**Prohibited actions**:
- Must not skip the transition inquiry and end directly

---

## Output artifacts

**Artifact path**: `codespec/changes/{change_name}/`

**Delta artifacts**: delta-design.md + validation-design.md + ui-mockup.md (conditional artifact, when frontend pages are involved)

---

## Anti-hallucination checklist

- "The design should cover XX" -> must verify coverage item by item from delta-spec.md
- "HLD/LLD are probably done" -> must verify that the files exist and are non-empty
- "The verification items should be sufficient" -> must correspond item by item with the acceptance criteria

---

## State operations

- Read: state.yaml (currentPhase, workflow_type, change_name)
- Write: none (centrally updated in state.yaml by main skill Step 6.1)
- Read: .codespec.yaml (phases.design)

---

## Error handling

| Exception | Handling |
|------|------|
| state.yaml does not exist | Output BLOCKING and terminate execution |
| Workflow template parsing fails | Degrade to the default phase sequence |
| Artifact file write fails | Output FAIL and roll back to re-execute |
| MCP tool invocation fails | Degrade to manual operation and record a warning |

---

## Version History
- v2.0.0: Unified version
