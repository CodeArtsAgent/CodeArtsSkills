---
title: MCP Tools Integration Library
version: 1.3.0
last_updated: 2026-06-26
---

# MCP Tools Integration Library

## Step 1: Ticket format identification and platform routing

**Core principle**: the platform ownership is determined in Phase 1 (requirement analysis phase) and written to the `mcp_platform` field of state.yaml; subsequent phases read it directly and no longer re-determine it.

**Execution instruction**: YOU MUST identify the ticket format and determine the target MCP platform according to the following numbered steps

**Scripted execution (recommended)**: execute `bash scripts/mcp-route.sh <ticket_no>`; the output is the platform category string

**Manual execution**:

1. Execute: read the `mcp_platform` field in `state.yaml`
2. Decision result:
   - The `mcp_platform` field exists and is non-empty → use that value as the target platform and skip steps 3-4
   - The `mcp_platform` field does not exist or is empty → execute steps 3-4 (only on the first execution of Phase 1)
3. Execute: extract the first 2-3 characters of `ticket_no` as the prefix and determine the platform according to the default mapping
4. Execute: **Platform probing** — for FE/WI/EP/TG/FS/SF prefixes, first try the default platform query; if it returns "does not exist", try the alternative platform
   - Decision result: `clouddevops-mcpserver` query succeeds → confirm the platform as `clouddevops-mcpserver`
   - Decision result: `clouddevops-mcpserver` returns not exist (such as `WORKITEM_IS_NOT_EXIST`) → try `search_requirements` of `edevops-mcp-server`
   - Decision result: `edevops-mcp-server` query succeeds → confirm the platform as `edevops-mcp-server`
   - Decision result: both platforms fail → use the default platform and record a warning
5. Execute: write the identification result into the `mcp_platform` field of `state.yaml` (only on the first execution of Phase 1)

**Prefix → default platform mapping**:

| Prefix | Default platform | Alternative platform | Probing condition |
|------|----------|----------|----------|
| SR/US | requirement-mcp-server | None | No probing needed (single platform) |
| RR/FE/WI/EP/TG/FS/SF | clouddevops-mcpserver | edevops-mcp-server | Probe when the default platform returns not exist |
| BUG | clouddevops-mcpserver | None | No probing needed |
| DTS | edevops-mcp-server | None | No probing needed |

**Allowed values of `mcp_platform`**:

| Value | Description | Corresponding platform operations |
|-----|------|-------------|
| `clouddevops-mcpserver` | CloudDevOps (Yunjie) platform | Step 6 operations |
| `edevops-mcp-server` | eDevOps platform | Step 5 operations |
| `requirement-mcp-server` | Requirement management platform | Step 2 operations |

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The ticket prefix has been correctly identified (on the first execution of Phase 1)
- [ ] The target MCP platform has been determined (read from state.yaml or probed for the first time)
- [ ] The `mcp_platform` field in `state.yaml` has been filled in (on the first execution of Phase 1)

**Prohibited actions**:
- ❌ Must not guess the platform without identifying the prefix (on the first execution of Phase 1)
- ❌ Must not skip the error and use the default platform for an unknown prefix
- ❌ Must not skip alternative platform probing when the default platform query fails (FE/WI etc. prefixes, only on the first execution of Phase 1)
- ❌ Must not probe again when `mcp_platform` already exists in state.yaml (subsequent phases read it directly)

---

## Step 2: Requirement management tool invocation (Phase 1)

**Execution instruction**: YOU MUST invoke the requirement query tool according to the following numbered steps, based on the platform identified in Step 1

**Scripted execution (recommended)**: execute `bash scripts/mcp-query-requirement.sh <ticket_no>`; it automatically routes and outputs the requirement detail JSON

**Manual execution**:

1. Execute: read the `mcp_platform` field in `state.yaml`
2. Decision result:
   - `mcp_platform` = `requirement-mcp-server` (SR/US prefix) → execute step 3
   - `mcp_platform` = `clouddevops-mcpserver` (RR/FE/WI etc. prefix) → execute step 4
3. Execute: invoke `mcp__requirement-mcp-server__query_requirement_detail(ticket_no="<SR/US number>")`
4. Decision result:
   - The prefix is `RR` → invoke `mcp__clouddevops-mcpserver__queryRawRequirementDetails(rawNumber="<RR number>")`
   - The prefix is `FE`, `WI`, `EP`, `TG`, `FS`, `SF` → invoke `mcp__clouddevops-mcpserver__queryWorkitemDetail(number="<FE/WI number>")`
5. Execute: write the requirement detail JSON into the `requirement_detail` field of `state.yaml`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The MCP tool has been correctly selected according to the platform
- [ ] The requirement details have been returned successfully
- [ ] The `requirement_detail` field in `state.yaml` has been filled in

**Prohibited actions**:
- ❌ Must not call `queryWorkitemDetail` for RR numbers
- ❌ Must not call `queryRawRequirementDetails` for FE/WI numbers
- ❌ Must not skip retries on invocation failure and proceed directly to the next step

### Related requirement query

When you need to query the upper/lower related relationships of a requirement:

1. Execute: invoke `mcp__clouddevops-mcpserver__queryRawOrWorkitemRelationship(numbers=["<number 1>", "<number 2>"])`
2. Decision result: the returned relationship information contains fields such as `breakDownWork`, `distributionRequirement`, `originRequirement`, `featureDistribute`
3. Execute: write the relationship information into the `requirement_relationship` field of `state.yaml`

---

## Step 3: Issue management tool invocation (Phase B1/E1)

**Execution instruction**: YOU MUST invoke the issue query tool according to the following numbered steps, based on the issue ticket prefix

**Scripted execution (recommended)**: execute `bash scripts/mcp-query-issue.sh <issue_no>`; it automatically routes and outputs the issue detail JSON

**Manual execution**:

1. Execute: extract the issue ticket prefix
2. Decision result:
   - The prefix is `DTS` → execute step 3
   - The prefix is `BUG` → execute step 4
3. Execute: invoke `mcp__edevops-mcp-server__query_issue_detail(issueNumber="<DTS number>", envPath="<project path>")`
4. Execute: invoke `mcp__clouddevops-mcpserver__queryIssuesDetail(issueNumber="<BUG number>")`
5. Execute: write the issue detail JSON into the `issue_detail` field of `state.yaml`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The issue ticket prefix has been identified as DTS or BUG
- [ ] The corresponding MCP tool has been correctly invoked
- [ ] The issue details have been returned successfully

**Prohibited actions**:
- ❌ Must not call `edevops-mcp-server__query_issue_detail` for BUG numbers
- ❌ Must not call `clouddevops-mcpserver__queryIssuesDetail` for DTS numbers

---

## Step 4: MR management tool invocation (Phase 8/B7/Q4)

**Execution instruction**: YOU MUST execute the MR-related operations according to the following numbered steps

**Precondition**: `codehub-cli --version` is available and `codehub-cli auth status` has authenticated

**Manual execution**:

1. Decision result (branch according to the required operation):
   - Create MR → execute step 2
   - Get MR details → execute step 3
   - Get MR changes → execute step 4
   - Merge MR → execute step 5
   - Get gate status → execute step 6
   - Get review comments → execute step 7
   - Create review comment → execute step 8
   - List MRs → execute step 9
   - MR label operation → execute step 10
2. Execute: `codehub-cli mr create --project <path> --source-branch <b> --target-branch <b> --title <t> [--description <d>] [--e2e-issues <nums>]`
3. Execute: `codehub-cli mr view --project <path> <iid>`
4. Execute: `codehub-cli mr changes --project <path> <iid>`
5. Execute: `codehub-cli mr merge --project <path> <iid>`
6. Execute: `codehub-cli mr gate --project <path> <iid>`
7. Execute: `codehub-cli mr review list --project <path> <iid>`
8. Execute: `codehub-cli mr review create --project <path> <iid> --body <b> --file-path <p> --line-number <n> [--severity <s>] [--review-category <c>] [--review-module <m>]`
   - Severity mapping: the skill's internal `fatal` → CLI `major` (`critical` in CLI v1.2.1 is rejected by the API and `fatal` is rejected by the CLI, so it degrades to `major`); `major`/`minor`/`suggestion` are unchanged
   - When body is too long: write it to a temporary file and use `--body-file /tmp/review_body.txt` instead of `--body`
9. Execute: `codehub-cli mr list --project <path> [--search <q>] [--state <s>]`
10. Execute (MR labels, non-blocking):
    1. Add a label to the MR: `codehub-cli mr update --project <path> <iid> --labels "codearts-flow:<ticket_no>"`
    2. Note: `mr update --labels` automatically creates labels that do not exist (default color #428BCA); no separate creation is needed

**Project path resolution**: `--project <path>` can be omitted; the CLI automatically detects it from the git origin. The `codehub_project_id` field in `state.yaml` is deprecated (the CLI does not need project_id)

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] codehub-cli is installed and authenticated
- [ ] The MR operation has been correctly executed and returned a result
- [ ] The operation result has been written to `state.yaml`

**Prohibited actions**:
- ❌ Must not execute any MR operation when codehub-cli is not authenticated
- ❌ Before merging an MR you must check the gate status; do not skip the gate and merge directly
- ❌ When creating a review comment you must specify `--file-path` and `--line-number`; do not submit review comments without a position
- ❌ Must not use `fatal` or `critical` as the --severity value (`fatal` is rejected by the CLI and `critical` is rejected by the API; the skill-internal fatal should be mapped to `major`)

---

## Step 5: eDevOps platform operations (Phase 1/2/5)

**Execution instruction**: YOU MUST execute eDevOps platform operations according to the following numbered steps

**Scripted execution (recommended)**: execute `bash scripts/mcp-edevops-ops.sh <operation> <ticket_no>`; operation can be: auth/fields/create/create-standalone/upload/comment/search/mr

**Manual execution**:

1. Execute: precondition authentication — invoke `mcp__edevops-mcp-server__manage_config` to confirm that the Cookie/space ID/microservice ID have been configured
2. Decision result: authentication passes → continue to step 3; authentication fails → stop and report the error
3. Decision result (branch according to the required operation):
   - Create work item → execute step 4
   - Create standalone work item → execute step 5
   - Upload document → execute step 6
   - Submit review → execute step 7
   - Query feature → execute step 8
   - Batch query MRs → execute step 9
4. Execute: invoke `mcp__edevops-mcp-server__create_issue` to create a US/Task/FE
5. Execute: invoke `mcp__edevops-mcp-server__create_issue_standalone` to create a standalone DTS/FE
6. Execute: invoke `mcp__edevops-mcp-server__upload_attachment` to upload HLD/LLD attachments
7. Execute: invoke `mcp__edevops-mcp-server__add_issue_comment` to submit review comments
8. Execute: invoke `mcp__edevops-mcp-server__search_requirements` to query SF/FE/US/DTS details
9. Execute: invoke `mcp__edevops-mcp-server__batch_query_mr_info` to batch query the MRs associated with work items

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The authentication configuration has been confirmed valid
- [ ] The fields required by the operation have been obtained via `get_issue_fields` (creation-type operations)
- [ ] The operation has been executed successfully

**Prohibited actions**:
- ❌ Must not execute any eDevOps operation without authentication
- ❌ Before creating a work item you must invoke `get_issue_fields` to obtain the required fields; do not skip
- ❌ Before uploading an attachment you must confirm the file exists; do not upload a non-existent file

---

## Step 6: CloudDevOps platform operations (Phase 1/2/B1)

**Execution instruction**: YOU MUST execute CloudDevOps platform operations according to the following numbered steps

**Scripted execution (recommended)**: execute `bash scripts/mcp-clouddevops-ops.sh <operation> <ticket_no>`; operation can be: requirement/workitem/issue/relationship/update/vulnerability/mr

**Manual execution**:

1. Execute: read the `mcp_platform` field in `state.yaml` to confirm the platform is `clouddevops-mcpserver`
2. Decision result (branch according to the required operation):
   - Query requirement details → execute step 3
   - Query work item details → execute step 4
   - Query issue details → execute step 5
   - Query related relationships → execute step 6
   - Update work item → execute step 7
   - Query vulnerabilities → execute step 8
   - Query MR associations → execute step 9
3. Execute: invoke `mcp__clouddevops-mcpserver__queryRawRequirementDetails(rawNumber="<RR number>")`
4. Execute: invoke `mcp__clouddevops-mcpserver__queryWorkitemDetail(number="<FE/WI number>")`
5. Execute: invoke `mcp__clouddevops-mcpserver__queryIssuesDetail(issueNumber="<BUG number>")`
6. Execute: invoke `mcp__clouddevops-mcpserver__queryRawOrWorkitemRelationship(numbers=["<number 1>", "<number 2>"])`
7. Execute: invoke `mcp__clouddevops-mcpserver__updateWorkitem(request={number="<number>", ...})`
8. Execute: invoke `mcp__clouddevops-mcpserver__queryVulnerabilityDetail(visionId="<vulnerability number>")`
9. Execute: invoke `mcp__clouddevops-mcpserver__query_mr_by_e2e_number(number="<E2E number>", queryType="simple")`
   - Decision result: `merge_code` is non-empty → an associated MR exists; you can switch to `queryType="complex"` to get the details
   - Decision result: `merge_code` is empty → no associated MR; record to `state.yaml`

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The target operation has been correctly identified
- [ ] The MCP tool has been correctly invoked and returned a result
- [ ] The result has been written to `state.yaml`

**Prohibited actions**:
- ❌ Must not call clouddevops-mcpserver's requirement query for SR/US numbers (should use requirement-mcp-server)
- ❌ Prefer `simple` mode for MR association queries; do not use `complex` mode directly on the first query (may time out)

---

## Step 7: Document upload platform routing (Phase 2)

**Execution instruction**: YOU MUST prefer reading the platform information from state.yaml and select the document upload platform and method according to the following numbered steps

**Scripted execution (recommended)**: execute `bash scripts/mcp-upload-route.sh <ticket_no> <file_path>`; it automatically routes and performs the upload

**Manual execution**:

1. Execute: read the `mcp_platform` field in `state.yaml`
2. Decision result:
   - `mcp_platform` = `clouddevops-mcpserver` → the platform is CloudDevOps; execute step 3
   - `mcp_platform` = `edevops-mcp-server` → the platform is eDevOps; execute step 4
   - `mcp_platform` = `requirement-mcp-server` → the platform is eDevOps; execute step 4
   - `mcp_platform` does not exist or is empty → degrade to prefix determination; execute step 2a
3. Execute: CloudDevOps upload — prefer the CodeSpec CLI: `codespec devops upload <FEID> <md_file> --workspace <path>`, or upload using `mcp__edevops-mcp-server__upload_attachment`
4. Execute: eDevOps upload — invoke `mcp__edevops-mcp-server__upload_attachment` to upload the document
5. Execute: BUG number special handling — invoke `mcp__clouddevops-mcpserver__createIssuesComments(entityNumber="<BUG number>", content="<comment content>")` to attach the document information

**Degraded prefix determination (step 2a, only when mcp_platform is missing)**:
- The prefix is `RR`, `FE`, `WI`, `EP`, `TG`, `FS`, `SF` → the platform is CloudDevOps; execute step 3
- The prefix is `SR`, `US`, `DTS` → the platform is eDevOps; execute step 4
- The prefix is `BUG` → execute step 5

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The upload platform has been correctly selected according to state.yaml or the degraded prefix determination
- [ ] The document has been uploaded successfully
- [ ] The upload result has been recorded to `state.yaml`

**Prohibited actions**:
- ❌ Must not ignore the `mcp_platform` field and re-determine by prefix when it already exists
- ❌ Must not perform file upload for BUG numbers (BUG supports only the comment attachment method)
- ❌ Before uploading you must confirm the file exists and the format is correct

---

## Step 8: CodeSpec CLI operations (Phase 1/2/2.5/5)

**Execution instruction**: YOU MUST execute CodeSpec CLI operations according to the following numbered steps

**SDD enhancement note**: YOU MUST Read [sdd-enhancement.md](sdd-enhancement.md) Section 4 to learn about the new SDD CLI commands

**Scripted execution (recommended)**: execute `bash scripts/codespec-ops.sh <operation> <feid> [changename]`; operation can be: upload/submit-review/create-story/fetch/add-tag/wiki/workflow-status

**Manual execution**:

1. Execute: confirm the CodeSpec CLI is installed — run `codespec --version`
2. Decision result: the command succeeds → continue to step 3; the command fails → stop and prompt to install the CodeSpec CLI
3. Decision result (branch according to the required operation):
   - Upload design document → execute step 4
   - Submit review comments → execute step 5
   - Create user story → execute step 6
   - Fetch the Yunjie template (SDD enhancement) → execute step 7
   - Add a label to a work item (SDD enhancement) → execute step 8
   - Fetch Wiki content (SDD enhancement) → execute step 9
   - Query workflow status (SDD enhancement) → execute step 10
4. Execute: `codespec devops upload <FEID> <md_file> --workspace <path>`
5. Execute: `codespec devops submit-review <FEID>`
6. Execute: `codespec devops create-story <FEID>`
7. Execute: `codespec devops fetch <FEID> --change <changename>` (SDD enhancement; fetch the template + existing content)
   - Decision result: the command does not exist → skip (not an SDD CLI), record a warning and continue
8. Execute: `codespec devops add-tag <FEID> --tag-title <title>` (SDD enhancement; add a label to a Yunjie work item)
   - Decision result: the command does not exist → skip (not an SDD CLI), record a warning and continue
9. Execute: `codespec devops wiki <wiki_id>` (SDD enhancement; fetch Wiki and convert to md)
   - Decision result: the command does not exist → skip (not an SDD CLI), record a warning and continue
10. Execute: `codespec workflow status --change <changename> --json` (SDD enhancement; query workflow status)
    - Decision result: the command does not exist → skip (not an SDD CLI), record a warning and continue

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The CodeSpec CLI is installed and available
- [ ] The FEID number has been confirmed
- [ ] The CLI command has been executed successfully
- [ ] A warning has been recorded when the SDD enhancement command does not exist (non-blocking)

**Prohibited actions**:
- ❌ Must not execute operations without confirming the CLI installation
- ❌ When uploading you must specify the correct changename; do not use an empty value
- ❌ Must not block the main flow because an SDD enhancement command does not exist

---

# Appendix: Tool quick reference list

The following is a complete quick reference of the method names of the MCP tools of each platform, for consultation during manual execution. All content has been converted to the numbered instruction checklist format per AGENTS.md Rule 3.

## A. Ticket prefix → platform routing

1. Execute: prefer reading the `mcp_platform` field in `state.yaml`; if it exists, use it directly
2. Decision result (degrade to prefix determination when `mcp_platform` is missing): the prefix is `SR`, `US` → the platform is `requirement-mcp-server`, and the tool category is requirement query
3. Decision result: the prefix is `RR`, `FE`, `WI`, `EP`, `TG`, `FS`, `SF` → the default platform is `clouddevops-mcpserver` (probe `edevops-mcp-server` when the query returns not exist), and the tool category is requirement/work item query
4. Decision result: the prefix is `BUG` → the platform is `clouddevops-mcpserver`, and the tool category is issue management
5. Decision result: the prefix is `DTS` → the platform is `edevops-mcp-server`, and the tool category is issue management
6. Execute: after the platform is determined for the first time in Phase 1, write the result into the `mcp_platform` field of `state.yaml`

## B. Requirement management methods

1. The ticket format is `SR/US` → execute: invoke `mcp__requirement-mcp-server__query_requirement_detail`
2. The ticket format is `RR` → execute: invoke `mcp__clouddevops-mcpserver__queryRawRequirementDetails`
3. The ticket format is `FE/WI/EP/TG/FS/SF` → execute: invoke `mcp__clouddevops-mcpserver__queryWorkitemDetail`
4. Related requirement query → execute: invoke `mcp__clouddevops-mcpserver__queryRawOrWorkitemRelationship`

## C. Issue management methods

1. The ticket format is `DTS` → execute: invoke `mcp__edevops-mcp-server__query_issue_detail`
2. The ticket format is `BUG` → execute: invoke `mcp__clouddevops-mcpserver__queryIssuesDetail`

## D. CodeHub CLI commands (MR management)

1. The operation is create MR → execute: `codehub-cli mr create --project <path> --source-branch <b> --target-branch <b> --title <t>`
2. The operation is get MR details → execute: `codehub-cli mr view --project <path> <iid>`
3. The operation is get MR changes → execute: `codehub-cli mr changes --project <path> <iid>`
4. The operation is merge MR → execute: `codehub-cli mr merge --project <path> <iid>`
5. The operation is get gate status → execute: `codehub-cli mr gate --project <path> <iid>`
6. The operation is get review comments → execute: `codehub-cli mr review list --project <path> <iid>`
7. The operation is create a review comment → execute: `codehub-cli mr review create --project <path> <iid> --body <b> --file-path <p> --line-number <n> --severity <s>`
8. The operation is list MRs → execute: `codehub-cli mr list --project <path> [--search <q>] [--state <s>]`
9. The operation is MR labels → execute: `codehub-cli project label create` + `codehub-cli mr update --labels`

## E. eDevOps tool methods

1. The purpose is authentication management → execute: invoke `mcp__edevops-mcp-server__manage_config`; the call phase is pre-check
2. The purpose is field query → execute: invoke `mcp__edevops-mcp-server__get_issue_fields`; the call phase is Phase 1
3. The purpose is work item creation → execute: invoke `mcp__edevops-mcp-server__create_issue`; the call phase is Phase 1
4. The purpose is standalone creation → execute: invoke `mcp__edevops-mcp-server__create_issue_standalone`; the call phase is Phase B1
5. The purpose is document upload → execute: invoke `mcp__edevops-mcp-server__upload_attachment`; the call phase is Phase 2
6. The purpose is review submission → execute: invoke `mcp__edevops-mcp-server__add_issue_comment`; the call phase is Phase 5
7. The purpose is feature query → execute: invoke `mcp__edevops-mcp-server__search_requirements`; the call phase is Phase 1
8. The purpose is MR query → execute: invoke `mcp__edevops-mcp-server__batch_query_mr_info`; the call phase is Phase 8

## F. CloudDevOps tool methods

1. The purpose is requirement details → execute: invoke `mcp__clouddevops-mcpserver__queryRawRequirementDetails`; the call phase is Phase 1
2. The purpose is work item details → execute: invoke `mcp__clouddevops-mcpserver__queryWorkitemDetail`; the call phase is Phase 1
3. The purpose is issue details → execute: invoke `mcp__clouddevops-mcpserver__queryIssuesDetail`; the call phase is Phase B1
4. The purpose is requirement associations → execute: invoke `mcp__clouddevops-mcpserver__queryRawOrWorkitemRelationship`; the call phase is Phase 1
5. The purpose is work item update → execute: invoke `mcp__clouddevops-mcpserver__updateWorkitem`; the call phase is Phase 1/2
6. The purpose is vulnerability query → execute: invoke `mcp__clouddevops-mcpserver__queryVulnerabilityDetail`; the call phase is Phase B1
7. The purpose is MR association query → execute: invoke `mcp__clouddevops-mcpserver__query_mr_by_e2e_number`; the call phase is Phase 8

## G. Document upload routing

1. Execute: prefer reading the `mcp_platform` field in `state.yaml` to determine the upload platform
2. Decision result: `mcp_platform` = `clouddevops-mcpserver` → execute: upload via the CodeSpec CLI `codespec devops upload` or `mcp__edevops-mcp-server__upload_attachment`
3. Decision result: `mcp_platform` = `edevops-mcp-server` or `requirement-mcp-server` → execute: upload via `mcp__edevops-mcp-server__upload_attachment`
4. Decision result: degrade to prefix determination when `mcp_platform` is missing — the prefix is `RR/FE/WI/EP/TG/FS/SF` → CloudDevOps; the prefix is `SR/US/DTS` → eDevOps
5. Decision result: the prefix is `BUG` → execute: invoke `mcp__clouddevops-mcpserver__createIssuesComments` to attach the document information

## H. CodeSpec CLI commands

1. The purpose is uploading the design document to CloudDevOps → execute: `codespec devops upload <FEID> <md_file> --workspace <path>`; the call phase is Phase 2.5
2. The purpose is submitting review comments → execute: `codespec devops submit-review FEID`; the call phase is Phase 5
3. The purpose is creating a user story → execute: `codespec devops create-story FEID`; the call phase is Phase 1
4. The purpose is fetching the Yunjie template and content (SDD enhancement) → execute: `codespec devops fetch FEID --change changename`; the call phase is Phase 2
5. The purpose is adding a label to a Yunjie work item (SDD enhancement) → execute: `codespec devops add-tag FEID --tag-title <title>`; the call phase is Phase 2
6. The purpose is fetching Wiki content and converting to md (SDD enhancement) → execute: `codespec devops wiki wiki_id`; the call phase is Phase 2
7. The purpose is querying workflow status (SDD enhancement) → execute: `codespec workflow status --change changename --json`; the call phase is state management
8. The purpose is querying workflow phase advancement suggestions (SDD enhancement) → execute: `codespec workflow next workflow --schema sdd-single-repo --json`; the call phase is orchestration logic

---

## Version History

1. v1.3.0 — CodeHub MCP→CLI migration: Step 4 replaced 9 MCP methods with codehub-cli commands + added the MR label operation (Step 10) + severity fatal→critical mapping + --body-file support + codehub_project_id deprecated + appendix D rewritten
2. v1.2.0 — Unified version upgrade to v2.0
2. v1.2.2 — Adapted to sdd-codespec v1.2.2: add_tag→add-tag + --tag-title + removed --template-only + upload syntax fix (positional parameters + --workspace) + appendix H synchronized fix
3. v1.2.1 — SDD enhancement: Step 8 added the devops fetch/add_tag/wiki/workflow commands + appendix H added SDD CLI commands + non-blocking degradation logic
4. v1.2.0 — Full-text compliance with AGENTS.md Rule 3: the appendix quick reference table was converted from a Markdown table to the numbered instruction checklist format (decision result / execute: pattern); the semantic markers YOU MUST/BLOCKING/gate conditions/prohibited actions are fully preserved
5. v1.3.0 (deprecated) — Refactored to the AGENTS.md Skill specification format, but the appendix still used tables, which does not comply with Rule 3
6. v1.2.0 (historical) — Added the BUG/DTS/EP/TG/FS/SF ticket formats + completed 8 eDevOps tools + used the actual MCP method names + added the complete CodeHub MR methods + CloudDevOps vulnerability/MR query
7. v1.1.0 — Added CloudDevOps platform integration + CodeSpec CLI capability reuse
8. v1.0.0 — Initial version
