---
name: codearts-flow-mr
description: "[What it does] Two stages: create MR + cloud alert fixing (skill_mode=create), review + merge MR (skill_mode=merge) [When to use] mr-create phase (Phase 6)/mr-merge phase (Phase 9) [Key features] hcloud CodeArtsRepo integration + CodeArtsCheck cloud alert detection and fixing + CodeArts Req work items + mandatory MR merge state verification [Commercial edition 2026-10-26] codehub-cli/codecheck/eDevOps have been replaced by the hcloud CodeArts public cloud API"
metadata:
  version: 3.0.0-commercial
  last_updated: 2026-10-26
  category: core
  codespec_compliance: full
  codespec_version: SDD-v1.0
  commercial_note: "Commercial edition: internal CLIs (codehub-cli/codecheck) and internal platforms (eDevOps) have been replaced by the CodeArts public cloud API (hcloud CLI)"
---

# Codearts Flow MR - Merge request (create + merge) [Commercial edition]

This skill has two modes; the `skill_mode` parameter determines which part is executed:
- **create mode** (mr-create phase): create MR → cloud alert detection and fixing → generate mr-summary.md
- **merge mode** (mr-merge phase): review → work item creation → merge MR → document update → generate mr-merge-report.md

> **[COMMERCIAL-2026-10-26] Commercial edition replacement notes**
> - Code hosting/MR: `codehub-cli` → `hcloud CodeArtsRepo` (AK/SK authentication; region passed via `--cli-region`)
> - Cloud checking: `codecheck mr-defect` → `hcloud CodeArtsCheck` (check tasks + defect queries)
> - Requirement work items: eDevOps Story → `hcloud projectman CreateIssueV4` (Story type)
> - Unified invocation template: `hcloud CodeArtsRepo <Operation> --cli-profile=default --cli-region=<region> --business-param=value`

---

## create mode (create MR + cloud alert fixing)

### Steps

1. Read state.yaml to verify currentPhaseName is 'mr-create'; read workflow_type (default requirement_dev when missing)
2. Gate Schema validation: test-validation.yaml (or fix-test-validation.yaml) must exist
3. hcloud authentication check (replaces the original codehub-cli auth):
   - `hcloud CodeArtsRepo ListRepositories --cli-profile=default --cli-region=<region> --page_size=1`
   - Returns normally → authenticated (AK/SK managed internally by hcloud); errors APIGW.0301/401 → stop and prompt the user to configure `hcloud configure set`
4. Create MR (hcloud CodeArtsRepo):
   - AskUserQuestion to confirm the target branch (default master) and write it to state.yaml
   - `hcloud CodeArtsRepo CreateMergeRequest --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --source_branch=<source> --target_branch=<target> --title="{ticket_no}: {description}" --description="<description>" --labels="codearts-flow:<ticket_no>"`
   - Record mr_link (the merge_request-related fields in the return) and mr_iid in state.yaml
5. Cloud CodeArtsCheck alert detection (asynchronous mode, replaces the original codecheck):
   - After creating the MR, **do not wait for the pipeline** (the pipeline usually takes 20-30 minutes, which cannot be waited for synchronously in this phase)
   - Record `cloud_check_status="pending"` in state.yaml
   - Output a note in mr-summary.md: "The MR pipeline usually takes 20-30 minutes to complete; cloud alert detection will be automatically executed in the review phase"
   - Output the manual detection command for the user's reference: `hcloud CodeArtsCheck ShowTaskInfo --cli-profile=default --cli-region=<region> --task_id=<task_id>` (view the MR-associated check task via the CodeArts console)
   - The actual detection and fixing of cloud alerts is performed in **review phase Step 1** (leveraging the time gap from mr-create to review so the pipeline can finish)
6. MR labels (non-blocking; CreateMergeRequest's native --labels is already carried at creation):
   - If no labels were carried at creation, you can add them later: `hcloud CodeArtsRepo CreateRepositoryLabel --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --content="codearts-flow:<ticket_no>"`
   - Labeling fails → record a warning and continue
7. Generate mr-summary.md, including: MR link, mr_iid, cloud_check_status="pending" (to be detected in the review phase), MR label status
8. State update: record mr_iid, mr_link, mr_create_status="created", cloud_check_status="pending" in state.yaml
9. Execute the skill_calls passed by the orchestrator (RULE-7)

### Artifacts
- mr-summary.md: contains the MR basic information and the cloud_check_status="pending" status

### Constraints
- MR-08: Prohibited to automatically commit fix code without user confirmation (git commit + push require user confirmation)
- MR-09: Prohibited to block the flow when cloud alert fixing fails; you must degrade to recording a warning and asking the user
- MR-10: Prohibited to synchronously wait for the MR pipeline to complete in the mr-create phase (change to asynchronous mode; detect in the review phase)
- Must use the hcloud CodeArtsRepo API; must not use any internal platform CLI/MCP (codehub-cli/CodeHub MCP are internal products and do not exist in the commercial environment)

### Error handling
- MR creation fails → ask the user how to handle
- cloud_check_status not recorded → the review phase automatically skips cloud alert detection

---

## merge mode (review + merge MR)

### Steps

1. Read state.yaml to verify currentPhaseName is 'mr-merge'; read mr_iid and mr_link (already recorded in create mode)
2. Gate Schema validation: merge-log.md must exist
3. hcloud authentication check (same as create mode step 3)
4. MR review (hcloud CodeArtsRepo, replaces the original Committer review):
   - `hcloud CodeArtsRepo ShowMergeableStateOuter --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` check the mergeable state (replaces the original mr gate; CodeArtsRepo has no independent gate API, approximated by the mergeable state + protected branch rules)
   - `hcloud CodeArtsRepo ListMergeRequestChanges --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` view changes
   - `hcloud CodeArtsRepo ListMergeRequestDiscussion/v4 --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` view review comments
   - `hcloud CodeArtsRepo ListMergeRequestApprovers --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` view approver status
   - Mergeable + no unresolved critical review comments → review passed; otherwise ask the user how to handle
5. CodeArts Req work item creation (workflow_type adaptation, replaces the original eDevOps Story):
   - requirement_dev/bug_fix → execute (AskUserQuestion confirmation: create/skip/later)
   - Creation command: `hcloud projectman CreateIssueV4 --cli-profile=default --cli-region=<region> --project_id=<project_id> --tracker_id=4(Story) --subject="{ticket_no}: {title}"` (complex parameters passed via --cli-jsonInput)
   - quick_iteration/emergency_fix → skip
6. Merge MR (MR-02 mandatory: user confirmation required):
   - AskUserQuestion confirmation (merge/do not merge yet/cancel MR)
   - Pre-approval (if required by protected branch): `hcloud CodeArtsRepo ApprovalMergeRequest --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>`
   - `hcloud CodeArtsRepo MergeMergeRequest --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` merge
   - `hcloud CodeArtsRepo ShowMergeRequestDetail --cli-profile=default --cli-region=<region> --repository_id=<repo_id> --merge_request_iid=<mr_iid>` verify state="merged" (MR-04 mandatory)
7. Document update (MR-07): requirement_dev/bug_fix → update CHANGELOG.md (including change_name + mr_link)
8. State update: update mr_merge_status="merged", mr_merged_time, history in state.yaml (RULE-4)
9. Post-verification: ShowMergeRequestDetail verifies the MR is merged + state.yaml fields are complete + CHANGELOG.md contains the entry
10. Generate mr-merge-report.md, including: MR merge status, review result, work item creation result, CHANGELOG update
11. Execute the skill_calls passed by the orchestrator (RULE-7)

### Artifacts
- mr-merge-report.md: contains the MR merge result and review status

### Constraints
- MR-02: Prohibited to automatically merge the MR without user confirmation (even full_auto requires confirmation)
- MR-04: Prohibited to mark complete without verifying the MR merge state (must use ShowMergeRequestDetail to verify merged)
- MR-05: Prohibited to merge the MR before archiving is complete
- MR-06: Prohibited to update state.yaml to completed when the MR state is not merged
- MR-07: Prohibited to skip the CHANGELOG.md update (requirement_dev/bug_fix flows)
- Must use the hcloud CodeArtsRepo API; must not use any internal platform CLI/MCP

### Error handling
- MR review fails → ask the user (another approver needs to review)
- MR merge conflict → prompt the user to resolve; do not force merge
- MR merge fails → ask the user; do not mark complete
- Work item creation fails → record and continue (non-blocking)

### [COMMERCIAL-2026-10-26] Blocked items in the commercial edition
- ~~codehub-cli mr gate gate check~~: CodeArtsRepo has no independent gate API; approximated by ShowMergeableStateOuter + protected branch rules. For in-depth gate checks, please configure via the CodeArts console pipeline
- ~~Committer reviewer system~~: the internal review system has no public cloud counterpart; approximated by ListMergeRequestApprovers approver status
