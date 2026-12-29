---
name: codearts-flow-archive
description: "[What it does] Execute delta-full merge and archive artifact generation [When to use] Phase 7/B6 or when invoking archive independently [Key features] 5-step merge forced sequential execution + bug-history merge + Gate Schema + mandatory file existence verification + skill_calls support]"
version: 2.0.0
---

# Codearts Flow Archive - Archive phase

**Trigger conditions**: `/codearts-flow-archive`, `/codearts-flow` (Phase 7/B6), archive, delta merge

---

## Constraint rules (referencing the centralized library)

**Key constraints**:
- ARC-01: Prohibited to skip Pre-Check (RULE-2 pre-verification)
- ARC-02: Prohibited to execute the merge without verifying test-validation.yaml (RULE-2 artifact verification)
- ARC-03: Prohibited to skip the Post-Verify verification step (RULE-2 artifact verification)
- ARC-04: Prohibited to mark complete before the delta→full merge is finished (RULE-2 artifact verification)
- ARC-05: Prohibited to perform document sync only and skip the delta→full merge (the core logic is irreplaceable)
- ARC-06: Prohibited to update state.yaml to completed when the merged artifact files do not exist
- ARC-07: Prohibited to skip any step of the 5-step merge (Step 2→3→4→5→6 must execute in order)

**workflow_type has only the following allowed values**:
| Value | Merge method | Validation artifact |
|-----|----------|----------|
| requirement_dev | delta→full merge (5 steps) | test-validation.yaml |
| bug_fix | bug-history merge | fix-test-validation.yaml |
| frontend_dev | delta→full merge (5 steps) | test-validation.yaml |
| quick_iteration | delta→full merge (5 steps) | test-validation.yaml |
| emergency_fix | bug-history merge | fix-test-validation.yaml |

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Verification items**: state.yaml validation, currentPhaseName is 'archive' (read from state.yaml, do not hard-code a number), pre-artifact verification (review-report.md)

**flowType determination**: read the flowType field in state.yaml; default to requirement_dev when missing

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Manual execution**:
1. Execute: read state.yaml and verify that currentPhaseName is 'archive'
2. Decide: flowType read (default requirement_dev when missing)
3. Execute: Gate Schema validation — check the existence of required_artifacts files
4. Execute: pre-artifact verification — existence of review-report.md

**Output**: Pre-Check complete, flowType identified, review-report verification succeeded

**Gate conditions** (all must be satisfied to enter Step 2):
- [ ] state.yaml validation passed
- [ ] currentPhaseName is 'archive'
- [ ] The pre-artifact review-report.md has been verified (the file actually exists)
- [ ] flowType has been identified
- [ ] All Gate Schema required_artifacts exist

**Prohibited actions**:
- Must not skip Pre-Check and execute the merge directly
- Must not execute the merge when review-report.md has not been verified
- Must not use a workflow_type outside the 4 allowed values

---

### Step 2: Read the delta documents (BLOCKING, merge step 1)

**Execution instruction**: YOU MUST Read `references/archive-merge-logic.md` and execute according to its Step-1 steps

**ARC-05/07 mandatory**: this step is step 1 of the 5-step merge and cannot be skipped

**Requirement development / quick iteration flow**:
1. Execute: read `codespec/changes/{change_name}/delta-spec.md`
2. Execute: read `codespec/changes/{change_name}/delta-design.md`
3. Decision result: files exist → continue; files do not exist → BLOCKING → ask the user whether to return to the design phase to supplement

**Bug Fix / emergency fix flow**:
1. Execute: read `codespec/changes/{change_name}/bug-analysis.md`
2. Decision result: file exists → continue; file does not exist → BLOCKING → ask the user

**Gate conditions** (all must be satisfied to enter Step 3):
- [ ] The delta documents have been read into memory
- [ ] The content of delta-spec.md or bug-analysis.md is non-empty
- [ ] The content of delta-design.md is non-empty (requirement development/frontend/quick iteration) or the content of bug-analysis.md is non-empty (Bug Fix/emergency fix)

**Prohibited actions**:
- Must not skip reading the delta documents
- Must not continue executing when the files do not exist

---

### Step 3: Read the full documents + merge (BLOCKING, merge steps 2-3)

**Execution instruction**: YOU MUST Read `references/archive-merge-logic.md` and execute according to its Step-2/Step-3 steps

**Requirement development / quick iteration flow**:

**Step 3.1 Read the full documents**:
1. Execute: read `codespec/specs/spec.md` (create an empty file if it does not exist)
2. Execute: read `codespec/specs/design.md` (create an empty file if it does not exist)

**Step 3.2 Execute the merge (Append-only + timestamp)**:
1. Execute: perform an Append-only merge on spec.md: `full_content + merge_marker(timestamp + Source) + delta_content`
2. Execute: perform an Append-only merge on design.md: same as above
3. Execute: write the merged content to `codespec/specs/spec.md` and `codespec/specs/design.md`
4. Decision result: write succeeds → continue; write fails → BLOCKING → execute rollback

**Bug Fix / emergency fix flow**:
1. Execute: read `codespec/specs/bug-history.md` (create an empty file if it does not exist)
2. Execute: append the bug fix record to bug-history.md (Append-only + timestamp)
3. Execute: write the merged content

**Gate conditions** (all must be satisfied to enter Step 4):
- [ ] The full documents have been read
- [ ] The merged content has been written to the specs/ directory
- [ ] The write operation has been confirmed successful

**Prohibited actions**:
- Must not skip reading the full documents and merge directly
- Must not continue executing when the merge fails
- Must not perform document sync only and skip the merge (ARC-05)

---

### Step 4: Verify the merge (BLOCKING, merge step 4)

**Execution instruction**: YOU MUST Read `references/archive-merge-logic.md` and execute according to its Step-4 steps

**Requirement development / quick iteration flow verification**:
1. Execute: verify that `codespec/specs/spec.md` contains the `Merge timestamp:` marker
2. Execute: verify that `codespec/specs/spec.md` contains the `Source: {change_name}` marker
3. Execute: verify that `codespec/specs/design.md` contains the `Merge timestamp:` marker
4. Execute: verify that `codespec/specs/design.md` contains the `Source: {change_name}` marker
5. Decision result: all verifications pass → continue; any verification fails → BLOCKING → execute rollback

**Bug Fix / emergency fix flow verification**:
1. Execute: verify that `codespec/specs/bug-history.md` contains the Bug Fix section
2. Execute: verify that `codespec/specs/bug-history.md` contains the Merge timestamp marker

**Gate conditions** (all must be satisfied to enter Step 5):
- [ ] The spec.md Merge timestamp marker verification passed
- [ ] The spec.md Source marker verification passed
- [ ] The design.md Merge timestamp marker verification passed
- [ ] The design.md Source marker verification passed
- [ ] (Bug Fix flow) The bug-history.md section and marker verification passed

**Prohibited actions**:
- Must not skip merge verification and enter archiving directly (ARC-07)
- Must not continue executing when verification fails
- Must not fabricate or hard-code verification results

---

### Step 2.1: Skill Calls execution (added in v4.3.0)

**Execution timing**: after Step 2 finishes executing, execute the skill_calls passed by the orchestrator

1. Execute: check whether the context passed by the orchestrator contains skill_calls
2. Decision result: no skill_calls → skip this step and continue to the next step
3. Decision result: has skill_calls → extract the skill_calls list corresponding to the current step
4. Execute: execute grouped by position:
   - `after` group: invoke `skill(name="$skill_name")` in sequence in skill_calls list order
5. Execute: for each skill_call of type after, invoke `skill(name="$skill_name")`
6. Decision result: skill invocation succeeds → record the artifact and continue to the next one
7. Decision result: skill invocation fails → record a warning and continue non-blocking

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The skill_calls list has been checked (execute if it exists, skip if not)
- [ ] All after-type skill_calls have been invoked in order
- [ ] Failures in skill_calls execution have been recorded as warnings (non-blocking)

**Prohibited actions**:
- Must not ignore the skill_calls passed by the orchestrator
- Must not skip skill_calls and proceed directly to the next step
- Must not block the main flow due to skill_calls execution failures

---

### Step 2.5: CloudDevOps document sync [⛔ blocked in the commercial edition]

**[COMMERCIAL-2026-10-26] This step is blocked entirely in the commercial edition.**

- **Reason for blocking**: the document sync chain (codespec auth devops / codespec devops getinfo/wiki/upload / edevops_auth + edevops_upload_document) depends on the internal platform Wiki product, which has no counterpart in the CodeArts public cloud
- **Pre-rule retained (ARC-05)**: the local delta→full merge (Step 2-4) is still BLOCKING and is not affected by the blocking — document sync can never replace the local merge
- **Commercial replacement behavior** (this step is considered complete and non-blocking after the following actions):
  1. Confirm that the Step 2-5 local merge is complete (gate precondition)
  2. Record in state.yaml: document_sync: "skipped-commercial" (blocked in the commercial edition; archive documents are versioned along with the code MR)
  3. Output a one-line note: `CloudDevOps document sync skipped (commercial edition: archived docs version-controlled in Repo via MR)`
  4. Normal continue to Step 7 (non-blocking)
- **Fallback for archive documents**: the codespec/archive/ archive artifacts (merge-log.md, full spec.md/design.md/bug-history.md) are submitted to CodeArts Repo for versioning via MR together with the code; if you need to link back to work items, you can upload .md attachments via hcloud projectman UploadAttachments
- ~~The original internal platform sync chain below (SR/US→eDevOps MCP, RR/FE/WI→codespec CLI) is retained for archival reference and must not be executed in the commercial environment~~

**Gate conditions** (all must be satisfied to enter Step 7):
- [ ] The Step 2-5 delta→full merge is complete (ARC-05; the local merge is not affected by the blocking)
- [ ] The blocking note has been output and document_sync=skipped-commercial has been recorded in state.yaml

**Prohibited actions**:
- Must not invoke any internal platform command (codespec devops */edevops_* MCP tools) in the commercial environment
- Must not use document sync to replace the delta→full merge (ARC-05)
- Must not block the main flow due to this step being blocked (non-blocking principle)

### Step 7: Post-verification (BLOCKING)

**Execution instruction**: YOU MUST Read `references/archive-merge-logic.md` and execute according to its Step-3 steps

**Requirement development flow verification (6 verification items; the files must actually exist)**:
1. Execute: verify that `codespec/specs/spec.md` contains the Merge timestamp marker
2. Execute: verify that `codespec/specs/design.md` contains the Merge timestamp marker
3. Execute: verify that `codespec/specs/spec.md` contains the Source marker
4. Execute: verify that the `codespec/archive/{date}-{change_name}/merge-log.md` file exists and contains the "Documents Merged" section
5. Execute: verify that the `codespec/archive/{date}-{change_name}/` directory exists and contains the change directory
6. Execute: verify that the status field of `codespec/.codespec.yaml` is "archived"

**Bug Fix flow verification (5 verification items)**: bug-history section, timestamp, fix-summary.md, archive directory, .codespec.yaml

**Gate conditions** (all must be satisfied to enter Step 8; the files must actually exist):
- [ ] Requirement development: all 6 verifications pass (files actually exist, not just state.yaml markers)
- [ ] Bug Fix: all 5 verifications pass
- [ ] The merge-log.md file actually exists and its content is complete
- [ ] The archive directory structure is correct

**Prohibited actions**:
- Must not skip Post-Merge verification
- Must not enter Phase 8 when verification fails
- Must not mark verification as passed when the merged artifact files do not exist (ARC-06)
- Must not mark verification as passed without updating .codespec.yaml

---

### Step 8: Transition to subsequent phases

> **Important**: this step only confirms that this phase is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (requirement development is usually Phase 8; Bug fix is usually B7).

**Gate conditions** (all must be satisfied to complete):
- [ ] executionMode has been determined
- [ ] The transition information has been recorded in state.yaml
- [ ] The merge-log.md file actually exists (Phase 8 Gate Schema pre-artifact)

**Prohibited actions**:
- Must not skip the executionMode determination
- Must not transition to Phase 8 when merge-log.md does not exist (RULE-2)

---

## State operations

**Read**: flowId, flowType, change_name, currentPhase, executionMode

**Write**: currentPhase, status="archived", products

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

**products field**: the requirement development flow must include `merge-log.md`

---

## Output artifacts

**Artifact path**: `codespec/changes/{change_name}/` → `codespec/archive/{date}-{change_name}/`

### Requirement development flow artifacts (the files must actually exist)
- **Merged spec.md**: `codespec/specs/spec.md` (contains the Merge timestamp and Source markers)
- **Merged design.md**: `codespec/specs/design.md` (contains the Merge timestamp and Source markers)
- **merge-log.md**: `codespec/archive/{date}-{change_name}/merge-log.md`
- **test-validation.yaml**: archived copy
- **fix-test-validation.yaml**: archived copy (Bug Fix flow)

### Bug Fix flow artifacts
- **bug-history.md**: `codespec/specs/bug-history.md`
- **fix-summary.md**: `codespec/archive/{date}-{change_name}/fix-summary.md`

**Prohibited to generate archive-summary.md in place of merge-log.md**

---

## Error handling

- **Phase mismatch**: return to orchestrator
- **Merge failure**: roll back the executed steps; YOU MUST Read `references/archive-merge-logic.md`
- **Verification failure**: rework the merge steps; YOU MUST Read `references/archive-merge-logic.md`
- **State update failure**: retry 3 times
- **Document sync failure**: record a warning and continue (non-blocking principle)

---

## Anti-hallucination checklist

- "The archive should be done" → must verify that the archive directory and files exist
- "The full documents are probably merged" → must verify that spec.md/design.md contain the delta content
- "The merge log should exist" → must verify that the merge-log.md file exists and is non-empty

---

## Version History
- v2.0.0: 5-step merge forced sequential execution + skill_calls support + telemetry step streamlined into a skill call + unified version
