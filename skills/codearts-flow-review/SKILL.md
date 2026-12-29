---
name: codearts-flow-review
description: "[What it does] Execute code review and submit comments to CodeArts Repo [When to use] After the mr-create phase or when invoking code review independently [Key features] hcloud CodeArtsRepo integration + mandatory code-reviewer skill invocation + review result branch decision + comment reasonableness verification + document sync check + flowType adaptation + SDD enhancement [Commercial edition 2026-10-26] codehub-cli/codecheck have been replaced by the hcloud public cloud API"
version: 3.0.0-commercial
---

# codearts-flow-review - Review phase

**Trigger conditions**:
- Explicit: `/codearts-flow:review`, `/codearts-flow` (after the mr-create phase)
- Implicit: review, code review, MR review, code inspection

---

## Constraint rules

- REV-01: Prohibited to skip Pre-Check (RULE-2 pre-verification)
- REV-02: Prohibited to mark complete without verifying review comments (RULE-2 artifact verification)
- REV-03: Prohibited to read MR details directly (must go through the hcloud CodeArtsRepo API)
- REV-04: Prohibited to skip the code-reviewer skill invocation and execute the review inline directly
- REV-05: Prohibited to skip the document sync check
- REV-06: Prohibited to skip the Step 4 review result branch handling (even with no blocking issues, the 4.1 classification confirmation must be executed)
- REV-07: Prohibited to confirm continuing to the next phase before Step 4 is complete (the ask_confirm confirmation timing is after Step 4 completes)

**severity has only 4 allowed values**:
| Value | Description |
|-----|------|
| fatal | Critical issue; must be fixed |
| major | Major issue; recommended to fix |
| minor | Minor issue; optionally fixed |
| suggestion | Suggestion; for reference only |

**flowType allowed values**:
| Value | Validation artifact | Pre-artifact |
|-----|----------|----------|
| requirement_dev | review_comments | delta-design.md |
| bug_fix | fix_review_comments | bug-analysis.md |
| frontend_dev | review_comments | delta-design.md, ui-description.md |

**workflow_type allowed values**:
| Value | Description |
|-----|------|
| requirement_dev | Requirement development flow (default) |
| bug_fix | Bug fix flow |
| frontend_dev | Frontend development flow |
| quick_iteration | Quick iteration flow |
| emergency_fix | Emergency fix flow |

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Verification items**: state.yaml validation, currentPhaseName is 'review' (read from state.yaml, do not hard-code a number), pre-artifact verification (mr-summary.md, ensuring the MR has been created)

**flowType determination**: Bug Fix verifies bug-analysis.md; Requirement Dev/frontend_dev verify delta-design.md

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Execution**:
1. Read state.yaml and verify that currentPhaseName is 'review'
2. Read workflow_type to determine flowType (default requirement_dev when missing)
3. Execute Gate Schema validation: check the existence of required_artifacts files
4. Verify that the pre-artifact mr-summary.md exists (the MR has been created; mr_iid can be read from state.yaml)
5. Verify the design artifacts by flowType (requirement_dev/frontend_dev→delta-design.md, bug_fix→bug-analysis.md)
6. **Cloud alert detection (mode B)**: read the cloud_check_status field in state.yaml:
   - `passed` or absent → skip and continue the review
    - `pending` → the MR pipeline has probably finished by now (there is a time gap from mr-create to review); execute cloud alert detection:
      - Execute `hcloud CodeArtsCheck ListTaskDefects --cli-profile=default --cli-region=<region> --task_id=<task_id>` (CodeArts Check check task defect query; task_id obtained via the CodeArts console or pipeline; timeout=600000ms)
      - 0 alerts → update cloud_check_status="passed" in state.yaml and continue the review
      - Alerts exist → execute the cloud alert fixing flow (pre-ai-fix→ai-fix→post-ai-fix); after fixing, git commit + push (requires user confirmation) and update cloud_check_status="fixed"
      - The pipeline is still not complete → ask the user to wait or skip (if skipped, cloud_check_status="skipped" and record a warning)
   - `fixed` → record "cloud alerts fixed" and continue the review
   - `skipped` → record a warning and continue the review

**Output**: `📍 Entering review phase (Phase 7)` + cloud alert detection result

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml validation passed
- [ ] currentPhaseName is 'review'
- [ ] mr-summary.md exists (the MR has been created; mr_iid can be read from state.yaml)
- [ ] The pre-artifact exists (the bug-analysis.md or delta-design.md file actually exists)
- [ ] Gate Schema required_artifacts verification passed
- [ ] flowType identified (requirement_dev/bug_fix/frontend_dev)
- [ ] Cloud alert detection executed (cloud_check_status is one of passed/fixed/skipped)

**Prohibited actions**:
- Prohibited to skip state.yaml validation and enter the review directly
- Prohibited to continue executing when the pre-artifact is missing
- Prohibited to ignore the Gate Schema validation result
- Prohibited to skip the flowType determination

---

### Step 2: Execute (review execution, YOU MUST)

**2.1 MR information retrieval (via hcloud CodeArtsRepo, YOU MUST)**

1. Execute: `hcloud CodeArtsRepo ListMergeRequest --cli-profile=default --cli-region=<region> --repository_id=<repo_id>` to locate the target MR (filter by branch/title)
2. Execute: `hcloud CodeArtsRepo ListMergeRequestChanges --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` to obtain the list of changed files
3. Decision result: MR exists → continue; MR does not exist → record a warning and continue (non-blocking)

**2.2 Code change analysis**

1. Execute: filter the review candidate files from the MR changed file list (excluding configuration files and test files)
2. Decision result: review candidate files exist → continue; no candidate files → record a warning

**2.3 Review comment generation (via the code-reviewer skill, REV-04 mandatory execution)**

1. Execute: `skill(name='code-reviewer', files=review_candidates)` to generate review comments
2. Decision result: skill invocation succeeds → extract comments and severity_stats → continue; fails → record a warning and degrade to inline review
3. Execute: extract the review comments: comments, severity_stats

**2.4 Review comment submission (via hcloud CodeArtsRepo, YOU MUST)**

1. Execute: for each review comment, invoke `hcloud CodeArtsRepo CreateMergeRequestDiscussion/v4 --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid> --content="<review comment body>"` (line-level comments pass complex parameters such as file_path/line_number via --cli-jsonInput)
2. Execute: mark the severity in the review comment body with the `[severity:fatal]` prefix (CodeArtsRepo Discussion has no native severity field; the prefix convention is used for subsequent statistics)
3. Execute: when the comment body is long or contains special characters, pass the parameters via `--cli-jsonInput` from a file
4. Decision result: submission succeeds → continue; submission fails → try degraded submission without line numbers; still fails → record a warning
5. Execute: tally the review results: counts of fatal, major, minor, suggestion

**2.5 Document sync check (REV-05 mandatory execution)**

1. Execute: check design document sync (consistency of delta-design.md with the code changes)
2. Execute: check specification document sync (consistency of delta-spec.md with the code changes)
3. Decision result: documents in sync → continue; documents not in sync → record to review_comments

**2.6 SDD enhancement — automatic review comment fixing (optional, non-blocking)**

1. Execute: detect whether the `skills/codehub-mr-refiner` directory exists
2. Decision result: exists → execute Phase 5.5: `skill(name="codehub-mr-refiner")` to automatically fix review comments
3. Decision result: does not exist → skip
4. Decision result: fixing fails → record a warning and continue (non-blocking principle)

> ⚠️ **Review comment reasonableness verification**: before automatic fixing, the reasonableness of each review comment must be evaluated item by item; do not blindly accept all comments and modify the code directly. Verification criteria:
> - **Accept**: the comment points to a real code defect (such as null pointer risk, resource leak, logic error, security vulnerability, etc.) and has a clear fix direction
> - **Reject**: the comment is a subjective style preference (such as naming style, amount of comments), a false positive (the rule does not apply to the current context), or the fix would introduce new risks
> - Rejected comments should be replied to on the MR explaining the rejection reason and marked as `wontfix`
> - Only perform code modifications for accepted comments

**Gate conditions** (all must be satisfied to proceed to the next step; the files and results must actually exist):
- [ ] MR information retrieved successfully (mr_iid is non-empty) — if the MR does not exist, a warning has been recorded
- [ ] The code-reviewer skill has been invoked (REV-04) — if it failed, degradation has occurred
- [ ] Review comments have been generated (at least 1 comment, or the reason for "no review comments" has been recorded)
- [ ] Review comments have been submitted to CodeArts Repo (CreateMergeRequestDiscussion/v4 returned success, or the failure reason has been recorded)
- [ ] The document sync check has been completed (REV-05)

**Prohibited actions**:
- Prohibited to bypass codehub-cli and read MR details directly (REV-03)
- Prohibited to skip the code-reviewer skill invocation and execute the review inline directly (REV-04)
- Prohibited to skip the review phase without recording when the MR does not exist
- Prohibited to mark the review complete before the review comments are submitted
- Prohibited to skip the document sync check (REV-05)

---

### Step 2.1: Skill Calls execution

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
- Prohibited to ignore the skill_calls passed by the orchestrator
- Prohibited to skip skill_calls and proceed directly to the next step
- Prohibited to block the main flow due to skill_calls execution failures

---

### Step 3: Post-verification (BLOCKING, YOU MUST execute)

**3.1 Verify review comment submission**

1. Execute: `hcloud CodeArtsRepo ListMergeRequestDiscussion/v4 --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` to verify that the review comments have been submitted
2. Decision result: review comments exist → continue; review comments do not exist → record a warning (non-blocking)

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] Review comments have been submitted successfully (queryable via ListMergeRequestDiscussion) or the submission failure reason has been recorded

**Prohibited actions**:
- Prohibited to mark the phase complete when the review comments have not been verified

---

### Step 4: Review result branch handling (BLOCKING - must execute; skipping prohibited)

> ⚠️ This step is the core closed loop of the review phase; the 4.1 classification confirmation must be executed even when the review has no blocking issues.
> **ask_confirm confirmation timing**: after the Step 4 branch handling is complete, the user confirms "continue to the next phase". If Step 4 determines that there are blocking issues and the user chooses to fix them, confirmation is only possible after the fix is complete. Prohibited to confirm continuing before Step 4 is complete.

**Execution timing**: after Step 3 post-verification completes, decide the follow-up behavior according to the severity statistics of the review results.

**4.1 Review Result Classification**

Classify according to the review statistics from Step 2.4 (counts of fatal/major/minor/suggestion):

| Review result | Condition | Follow-up behavior |
|---------|------|---------|
| ✅ No blocking issues | fatal=0 and major=0 | Normally continue to the next phase (archive); minor/suggestion are recorded on the MR for the Committer's reference |
| ⚠️ Blocking issues exist | fatal>0 or major>0 | Enter 4.2 to ask the user how to handle |

**4.2 Blocking issue handling (executed only when fatal>0 or major>0)**

Ask the user (AskUserQuestion) how to handle the blocking-level review comments:

- **Option A: Fix directly on the MR** → enter the 4.3 MR fix flow
- **Option B: Skip and continue** → record the skip reason in state.yaml and continue to the next phase (the risk is borne by the user)
- **Option C: Terminate the flow** → terminate this workflow and return to the orchestrator

**4.3 MR fix flow (executed when the user chooses "fix directly on the MR")**

> ⚠️ **Review comment reasonableness verification**: before fixing, the reasonableness of each blocking-level review comment must be evaluated item by item; do not blindly accept all comments and modify the code directly. The verification criteria are the same as the reasonableness verification in Step 2.6:
> - **Accept**: the comment points to a real code defect (such as null pointer risk, resource leak, logic error, security vulnerability, etc.) and has a clear fix direction
> - **Reject**: the comment is a subjective style preference, a false positive (the rule does not apply to the current context), or the fix would introduce new risks
> - Rejected comments should be replied to on the MR explaining the rejection reason and marked as `wontfix`
> - Only perform code modifications for accepted comments

**Fix execution**:
1. Execute: evaluate the blocking-level review comments item by item and classify them as "accepted" and "rejected"
2. Execute: for "rejected" comments, reply via `CreateMergeRequestDiscussion/v4` explaining the rejection reason (mark `[wontfix]` in the body)
3. Execute: for "accepted" comments, modify the code and verify the fix is effective
4. Execute: `git add` the modified files + `git commit` + `git push` (commit requires user confirmation; the MR updates automatically)
5. Execute: wait for the MR pipeline to rescan (optional, depending on the project configuration)
6. Execute: for fixed review comments, mark the `[resolved]` status via `CreateMergeRequestDiscussionNote` (Discussion reply)
7. Decision result: all blocking-level comments have been handled (fixed or rejected with reason explained) → continue
8. Decision result: there are still unhandled blocking-level comments → ask the user whether to continue

**Gate conditions** (all must be satisfied to mark complete):
- [ ] Step 3 post-verification has all passed
- [ ] The review results have been classified (no blocking / blocking)
- [ ] When there is blocking, the user has chosen how to handle
- [ ] When fixing is chosen: comment reasonableness has been verified, the code has been modified and pushed, and the review comments have been marked with their handling status
- [ ] executionMode identified
- [ ] The transition information has been recorded in state.yaml

**Prohibited actions**:
- Prohibited to execute the branch decision before Step 3 is complete
- Prohibited to skip the review result classification and mark complete directly
- Prohibited to continue without user confirmation when there are fatal/major blocking issues
- Prohibited to blindly accept all review comments and modify the code directly; each must be evaluated for reasonableness
- Prohibited to mark review comments as resolved without fixing the code

---

## State operations

**Read**: flowId, flowType, change_name, currentPhase, products

**Write**: currentPhase, currentPhaseName, products.review_comments, phases.review

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## CLI Tools

- **hcloud CodeArtsRepo**: MR information retrieval and review comment submission (Step 2.1, 2.4, 3.1) [commercial edition replaces codehub-cli]
- **hcloud CodeArtsCheck**: cloud alert detection (Step 1 mode B) [commercial edition replaces codecheck]
- **code-reviewer**: code risk review (Step 2.3, REV-04 mandatory invocation)

---

## Error handling

- **MR does not exist**: skip the review phase and continue the flow
- **code-reviewer skill fails**: degrade to inline review; record the degradation reason in state.yaml
- **Review comment submission fails**: ask the user whether to continue
- **Document sync check fails**: ask the user whether to continue
- **Blocking-level review comments**: ask the user to fix on the MR/skip/terminate
- **Unreasonable review comments**: refuse the modification and reply on the MR explaining the reason
- **State file update fails**: output a warning and continue the flow

---

## Anti-hallucination checklist

- "The review should have passed" → must query the MR review status via hcloud CodeArtsRepo
- "There are probably no fatal comments" → must count the unresolved major-level review comments (count by the [severity:] prefix in the comment body)
- "The MR should have been created" → must verify that the mr_iid field is non-empty
- "All review comments are correct" → must evaluate reasonableness item by item and reject false positives and subjective preferences
- "The fix is complete" → must verify that the code has been pushed and the review comments have been marked with their handling status
- "The review is complete and we can continue" → must verify that the Step 4 branch handling has been executed (the 4.1 classification result has been recorded)

## [COMMERCIAL-2026-10-26] Blocked items in the commercial edition
- ~~codecheck mr-defect (query MR defects directly via the internal check product)~~ → replaced by CodeArtsCheck check task defect queries (task_id must be obtained via the pipeline/console; the MR direct-query capability is degraded)
- ~~Committer reviewer system~~ → approximated by ListMergeRequestApprovers approver status

---

## Version History
- v2.0.0: Unified version
