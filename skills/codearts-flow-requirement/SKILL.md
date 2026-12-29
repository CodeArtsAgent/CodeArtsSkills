---
name: codearts-flow-requirement
description: "[What it does] Generate proposal.md and acceptance criteria [When to use] Phase 1 or when invoking requirement analysis independently [Key features] MCP tool automatic selection + Gate Schema + Pipeline gating + mandatory file existence verification + skill_calls support"
version: 2.0.0
---

# Requirement analysis phase

## Trigger conditions

**Explicit trigger words:** `/codearts-flow:requirement`, `/codearts-flow` (Phase 1)

**Implicit trigger words:** `requirement analysis`, `acceptance criteria generation`, `product document update`

---

## Constraint rules (referencing the centralized library)

**Key constraints**:
- REQ-02: Prohibited to mark the phase complete when the artifact files do not exist (RULE-2 artifact verification)
- REQ-03: Prohibited to skip the brainstorming invocation (mandatory in Phase 1, QA-07)

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Verification items**:
1. Execute: read state.yaml and confirm that the currentPhase field exists
2. Execute: confirm that the change_name field exists and its format is `{YYYYMMDD}-{identifier}`
3. Execute: confirm that the ticket_no field exists (optional; no ticket_no does not block)
4. Execute: Gate Schema validation — Phase 1 has no pre-artifacts (first phase); pass directly

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing. The frontend_dev flow additionally needs to produce ui-description.md (design draft analysis artifact)

**Scripted execution**: the `pre-check.sh` script has not been implemented yet; please execute the verification items above manually one by one

**Gate conditions** (all must be satisfied to enter Step 2):
- [ ] state.yaml has been read and the currentPhase field exists
- [ ] change_name has been confirmed to exist

**Prohibited actions**:
- Must not skip state.yaml validation and enter Step 2 directly
- Must not continue executing when change_name is missing

**Output**: `Entering requirement analysis phase (Phase 1)`

---

### Step 2: Execute - generate requirement proposal (BLOCKING)

**2.0 Invoke brainstorming (requirement exploration, BLOCKING, REQ-03 mandatory execution)**

**Execution instruction**: YOU MUST Read `../codearts-flow-brainstorming/SKILL.md` and execute its steps one by one

**Artifact**: Q&A-{flowId}.md (requirement exploration Q&A records, serving as key reference input for subsequent steps)

**Note**: brainstorming deepens requirement understanding, and its output Q&A-{flowId}.md serves as key reference input for proposal.md and delta-spec.md. Phase 1 mandatorily invokes it; it must not be skipped (REQ-03).

**Gate conditions** (all must be satisfied to enter Step 2.1):
- [ ] brainstorming has been executed (the Q&A-{flowId}.md file actually exists and is non-empty)
- [ ] The user Q&A loop has been completed (at least 1 Q&A entry)

**Prohibited actions**:
- Must not skip brainstorming and enter Step 2.1 directly (REQ-03)
- Must not continue executing when the Q&A file has not been generated

**2.1 Query requirement details**

**[COMMERCIAL-2026-10-26] Work item query rules (commercial edition: internal MCP has been fully replaced by CodeArts Req)**:
| Scenario | Query method | Invocation method |
|------|---------|----------|
| Has ticket | hcloud projectman | `hcloud projectman ListIssuesV4 --cli-profile=default --cli-region=<region> --project_id=<project_id>` (paginate and match by ticket; when issue_id is known, use `ShowIssueV4` to query directly) |
| No ticket | Skip platform query | Generate based on the user description |

**2.1.1 Platform determination and persistence (must be executed in Phase 1) [commercial edition rewrite]**

**Execution instruction**: YOU MUST determine the CodeArts project to which the work item belongs when querying the requirement details, and write the result to state.yaml

1. Execute: extract `ticket_no` (the original internal ticket prefixes SR/US/RR/FE/WI/EP/TG/FS/SF/BUG/DTS serve only as type references and no longer determine the platform)
2. Execute: confirm the list of CodeArts projects you have permission for via `hcloud projectman ListProjectsV4` or `ShowRelatedProject`, and route the target work item by project + work item type (tracker_id)
3. Decision result: `ListIssuesV4` matches successfully by ticket → determine the project and work item
4. Decision result: match fails → ask the user to confirm project_id and ticket, or continue based on the user description (record a warning)
5. Execute: write the confirmed platform into the `mcp_platform` field of `state.yaml`

**`mcp_platform` allowed values (commercial edition)**: `codearts-req` (unified value; the original internal multi-platform values clouddevops-mcpserver / edevops-mcp-server / requirement-mcp-server are deprecated)

**Why determine the platform in Phase 1**: work items may exist on a non-default platform (e.g. FE exists on eDevOps rather than CloudDevOps); the actual owning platform can be determined on the first query in the requirement analysis phase, and subsequent phases (design, development, etc.) read the mcp_platform field in state.yaml directly, avoiding repeated probing or wrong routing.

**2.1.2 Legacy document baseline read (conditionally triggered; must be executed for non-new projects)**

**Trigger condition**: spec.md or design.md exists in the `codespec/specs/` directory

**Execution**:
1. Execute: check whether `codespec/specs/spec.md` exists
   - Decision result: exists → read the full specification document and extract the functional modules, interface definitions, and constraints related to the current requirement
   - Decision result: does not exist → skip the spec baseline and record to user_decisions
2. Execute: check whether `codespec/specs/design.md` exists
   - Decision result: exists → read the full design document and extract the architecture context, module dependencies, and data model related to the current requirement
   - Decision result: does not exist → skip the design baseline and record to user_decisions
3. Execute: based on the legacy document content, identify the **incremental relationship** between the current requirement and existing features:
   - New feature (no intersection) → mark proposal as `increment_type: new`
   - Feature enhancement (has intersection) → mark proposal as `increment_type: enhancement` and list the affected existing modules
   - Feature replacement (overwrites existing) → mark proposal as `increment_type: replacement` and list the replaced existing modules

**Artifact**: the incremental relationship analysis result serves as context input for Step 2.2 proposal.md generation and is written into the `## Incremental Impact Analysis` section of proposal.md

**Why read legacy documents**: incremental requirements must be analyzed based on the context of existing specifications and designs, avoiding conflicts between the proposal and the existing architecture, and at the same time providing a baseline for difference comparison for delta-spec.md and delta-design.md

**2.1.5 Legacy code analysis (conditionally triggered)**

**Trigger condition**: there is analyzable legacy code in the project (not a new project)

**Execution**: `skill(name="legacy-code-summarizer")`

**Artifact path**: `codespec/changes/{change_name}/legacy-summary.md`

**Decision result**: legacy code exists → invoke the skill, and the output serves as proposal input; new project → skip and record to user_decisions

**2.2 Generate proposal.md (requirement proposal)**

**Execution**: `skill(name="acceptance-criteria-generator")`

**Artifact path**: `codespec/changes/{change_name}/proposal.md`

**Content requirements**: requirement clarification, acceptance criteria (Gherkin), user stories, technical constraints, incremental impact analysis (from Step 2.1.2)

**2.3 Story breakdown (requirement → Story list)**

**Execution**: `skill(name="spec-story-generator")`

**Artifact path**: `codespec/changes/{change_name}/stories.md`

**Content requirements**: a Story list in Given-When-Then format; each Story can be developed and tested independently

**2.4 API specification design (conditionally triggered)**

**Trigger condition**: the requirement involves API interface design (REST/gRPC/WebSocket, etc.)

**Execution**: `skill(name="api-spec-designer")`

**Artifact path**: `codespec/changes/{change_name}/api-spec.yaml`

**Decision result**: the requirement involves APIs → invoke the skill and generate api-spec.yaml; the requirement does not involve APIs → skip and record to user_decisions

**2.5 Generate acceptance criteria (Gherkin format)**

**Artifact path**: `codespec/changes/{change_name}/delta-spec.md`

> Note: the acceptance criteria artifact file name is delta-spec.md (consistent with the products definition of the workflow template)

**Gate conditions** (all must be satisfied to enter Step 3; the files must actually exist):
- [ ] brainstorming has been executed and the Q&A-{flowId}.md file actually exists and is non-empty (REQ-03)
- [ ] Requirement details have been queried (when there is a ticket) or the user description has been obtained (when there is no ticket)
- [ ] The proposal.md file actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] The stories.md file actually exists in `codespec/changes/{change_name}/` and is non-empty
- [ ] api-spec.yaml has been determined (the file exists when APIs are involved; the skip reason has been recorded when not)
- [ ] The delta-spec.md file actually exists in `codespec/changes/{change_name}/` and is non-empty

**Prohibited actions**:
- Must not block the flow when the MCP query fails (degrade to generation based on the user description)
- Must not generate empty or placeholder files to pass off as artifacts
- Must not skip the Story breakdown step (when spec-story-generator is available)
- Must not skip the api-spec-designer invocation when the requirement involves APIs

---

### Step 2.1: Skill Calls execution (added in v5.1.0)

**Execution timing**: after Step 2 finishes executing, execute the skill_calls passed by the orchestrator

**Execution instruction**: YOU MUST check whether the orchestrator passed the skill_calls list of the current phase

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

### Step 3: Post-verification (BLOCKING)

**3.1 Verify artifact completeness**
**Verification operations**:
1. Execute: check whether the `codespec/changes/{change_name}/proposal.md` file exists
2. Execute: check whether the `codespec/changes/{change_name}/delta-spec.md` file exists
3. Execute: check whether the `codespec/changes/{change_name}/stories.md` file exists
4. Execute: verify the completeness of the proposal.md sections (Requirement Background, requirement scope, impact scope, incremental impact analysis)
5. Execute: if legacy documents exist under codespec/specs/, verify that proposal.md contains the `## Incremental Impact Analysis` section and the increment_type field has a value

**Gate conditions** (all must be satisfied to mark Phase 1 complete; the files must actually exist):
- [ ] The proposal.md file actually exists in `codespec/changes/{change_name}/`
- [ ] The delta-spec.md file actually exists in `codespec/changes/{change_name}/`
- [ ] The stories.md file actually exists in `codespec/changes/{change_name}/`
- [ ] proposal.md contains the required sections
- [ ] If legacy documents exist, proposal.md contains the incremental impact analysis section

**Prohibited actions**:
- Must not mark verification as passed when proposal.md is missing
- Must not skip the delta-spec.md existence check
- Must not skip the stories.md existence check

**Verification failure**: output the list of missing artifacts and use AskUserQuestion to ask how to handle

---

### Step 4: Transition inquiry

> **Important**: this inquiry only confirms that this phase (Phase 1) is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (usually Phase 2, but there may be inserted subagent phases such as Phase 1.1).

**Inquiry confirmation**: Phase 1 (requirement analysis) is complete; continue?

**Output**: requirement analysis phase complete, artifact list, continue?

**Gate conditions**:
- [ ] The artifact list has been output to the user
- [ ] A user confirmation or rejection response has been received

**Prohibited actions**:
- Must not advance automatically without asking the user
- Must not skip the artifact list output

---

## Error handling

| Error type | Handling method |
|----------|----------|
| Pre-Check fails | Stop execution and prompt to complete state.yaml |
| MCP tool invocation fails | Prompt to check the ticket format; degrade to generation based on the user description |
| Post-Verify fails | Output the list of missing artifacts and use AskUserQuestion to ask how to handle |

---

## Output Products

**Delta artifacts (3 + conditional artifacts)**:
- proposal.md (requirement proposal)
- delta-spec.md (acceptance criteria)
- stories.md (Story list)
- api-spec.yaml (API specification; conditional artifact, generated when the requirement involves APIs)
- Q&A-{flowId}.md (requirement exploration Q&A records; mandatory brainstorming output)

**Artifact path**: `codespec/changes/{change_name}/`

---

## Anti-hallucination checklist

- "The requirement should include XX" → must obtain the actual content from the requirement document/MCP tool
- "There are probably N acceptance criteria" → must list them one by one and verify the source
- "The number of stories should be sufficient" → must query the actual data from the MCP tool

---

## State operations

- Read: state.yaml (currentPhase, workflow_type, change_name)
- Write: none (centrally updated in state.yaml by main skill Step 6.1)
- Read: .codespec.yaml (phases.requirement)

---

## Version History
- v2.0.0: Unified version
