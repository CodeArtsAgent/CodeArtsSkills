---
title: Session Recovery Mechanism
version: 1.5.0
last_updated: 2026-06-17
---

# Session Recovery Mechanism

## Iron rule reference

**RULE-5**: When an active session is detected, the user must be asked first (continue/new)
- ❌ Prohibited to continue executing directly after detecting a state file
- The user chooses "continue flow" → execute session recovery
- The user chooses "start a new flow" → execute full initialization (init-logic.md)

---

## Hook Trigger Validation

### Trigger Word List (CODEARTS_FLOW_TRIGGER_WORDS)

**Explicit trigger words**: `/codearts-flow`, `/codearts-flow:requirement`, `/codearts-flow:design`, `/codearts-flow:development`, `/codearts-flow:code-check`, `/codearts-flow:review`, `/codearts-flow:testing`, `/codearts-flow:mr`

**Implicit trigger words**:
- Bug Fix: `bug fix`, `look at the log error`, `troubleshoot the problem`, `locate the root cause`, `analyze error.log`, `check the log`, `fault troubleshooting`, `stack trace`, `exception analysis`, `null pointer exception`, `service crash`
- Emergency: `emergency`, `hotfix`, `production issue`, `online failure`
- Quick Iteration: `quick iteration`, `quick development`, `small feature`

---

## Hook Trigger Timing

**Trigger timing**: Step -1 (main SKILL.md, executed before Step 0)

**Trigger conditions**:
1. The user message contains codearts-flow keywords
2. The Memory MCP query result is non-empty (an unfinished flow exists)

### Step -1.1: Hook trigger validation

**Scripted execution (recommended)**: execute `bash scripts/hook-trigger-check.sh`

**Manual execution**:
1. Execute: check whether the user message contains any keyword in CODEARTS_FLOW_TRIGGER_WORDS
2. Decision result: does not contain→SKIP_HOOK; contains→continue to step 3
3. Execute: invoke memory-1_search_nodes(query="codearts-flow") to query unfinished flows
4. Decision result: the query result is empty→SKIP_HOOK; the query result is non-empty→execute RULE-5 to ask the user

**Gate conditions** (all must be satisfied to enter the Recovery Flow):
- [ ] The user message contains a trigger word
- [ ] Memory MCP queried an unfinished flow

**Prohibited actions**:
- ❌ Must not enter the Recovery Flow without checking the trigger words
- ❌ Must not skip the inquiry and recover directly without querying Memory MCP

---

## Recovery Flow

### Step 1: Memory MCP Quick Query

**Scripted execution (recommended)**: execute `bash scripts/session-recovery-query.sh`

**Manual execution**:
1. Execute: invoke memory-1_search_nodes(query="codearts-flow")
2. Decision result: the return is empty→no unfinished flow; exit recovery; the return is non-empty→continue to step 3
3. Execute: extract flowId from the returned result, in the format "codearts-flow-{id}"

**Gate conditions**:
- [ ] The Memory MCP query has been executed
- [ ] flowId has been successfully extracted

---

### Step 1.5: context_recovery recovery (added in v3.0)

1. Execute: read the context_recovery field of state.yaml
2. Decision result: context_recovery exists → extract key_context and product_index
3. Decision result: context_recovery does not exist → take the original recovery flow
4. Recovery content:
   - key_context → restore the understanding of the current flow state
   - product_index → restore the artifact location index

---

### Step 2: State File Detailed Read

**Scripted execution (recommended)**: execute `bash scripts/session-recovery-read-state.sh`

**Manual execution**:
1. Execute: find the latest state file: `ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1`
2. Decision result: no file→enter Fallback Logic (State File Not Found); file exists→continue to step 3
3. Execute: use python to read the yaml and extract the following fields:
   - workflow_type = yaml.safe_load(open(stateFile))['workflow_type']
   - currentPhase = yaml.safe_load(open(stateFile))['currentPhase']
   - currentPhaseName = yaml.safe_load(open(stateFile))['currentPhaseName']
   - ticket_no = yaml.safe_load(open(stateFile)).get('ticket_no', '')
   - change_name = yaml.safe_load(open(stateFile)).get('change_name', '')

**Gate conditions**:
- [ ] The state file path has been determined
- [ ] workflow_type and currentPhase have been read successfully

---

### Step 3: core_memory recovery

**Manual execution**:
1. Execute: read the core_memory field of state.yaml
2. Decision result: core_memory exists → extract the concise summary and inject it into the recovery context
3. Decision result: core_memory does not exist → skip this step and continue with the data from Step 2

**Gate conditions**:
- [ ] core_memory has been checked (regardless of whether it exists)
- [ ] workflow_type has been confirmed from the state file

---

### Step 4: Q&A File Recovery

**Manual execution**:
1. Execute: read .codearts-flow/Q&A-{flowId}.md
2. Decision result: the file does not exist→mark Q&A as empty and continue; the file exists→continue to step 3
3. Execute: parse the Q&A content and user decision records

**Gate conditions**:
- [ ] The Q&A file has been checked (regardless of whether it exists)

---

### Step 5: Phase Artifact Recovery

**Manual execution**:
1. Execute: locate the artifact file paths of each phase based on currentPhaseName
2. Execute: read phase artifacts such as acceptance criteria, design documents, and test reports
3. Decision result: the artifact file does not exist→mark the corresponding artifact as missing and continue recovery; exists→continue to step 4

**Gate conditions**:
- [ ] The artifacts of each phase have been scanned

**core_memory injection (added in v3.0)**:
- Read the state.yaml core_memory section
- Inject it into the recovery prompt, ensuring the Agent can quickly understand the current state after recovery

---

### Step 6: AskUserQuestion (RULE-5)

**YOU MUST** use AskUserQuestion to ask the user to choose

1. Execute: invoke AskUserQuestion with the following parameters:
   - header = "Session recovery"
   - question = "An unfinished flow was found. Do you want to continue?"
   - options = ["Continue flow: continue from the current phase (workflow_type: {workflow_type}, Phase {currentPhase})", "Start new flow: clear the semantic snapshot and reinitialize"]
2. Decide the user's choice:
   - Chooses "continue flow"→recover to the corresponding phase according to workflow_type and currentPhase
   - Chooses "start new flow"→execute full initialization (init-logic.md Step 0-7)

**Gate conditions**:
- [ ] The user has made a choice
- [ ] The choice result has been recorded

**Prohibited actions**:
- ❌ Must not skip the inquiry and recover the session directly
- ❌ Must not assume to continue the flow when the user has not chosen

**workflow_type transition logic**:

1. Decide: workflow_type == "requirement_dev" and currentPhase == 0 → recover to codearts-flow-requirement (Phase 1)
2. Decide: workflow_type == "requirement_dev" and currentPhase == 1 → recover to codearts-flow-design (Phase 2)
3. Decide: workflow_type == "bug_fix" and currentPhase == 0 → recover to stack-trace-extractor (Phase B1)
4. Decide: workflow_type == "emergency_fix" and currentPhase == 0 → recover to stack-trace-extractor (Phase E1)
5. Decide: workflow_type == "quick_iteration" and currentPhase == 0 → recover to codearts-flow-design (Phase Q1)
6. Decide: none of the above match → ask the user to manually specify the recovery phase

---

## Memory MCP Storage Timing

### Storage timing 1: At flow start

1. Execute: write to Memory MCP in init-logic.md Step 7.5
2. Write content: flowId, workflow_type, currentPhase=0

### Storage timing 2: At phase transition

1. Execute: update Memory MCP in orchestrator-logic.md Step 4.5
2. Write content: currentPhase, currentPhaseName

### Storage timing 3: At flow completion

1. Execute: mark the flow complete in orchestrator-logic.md Step 6.5
2. Write content: the flow completion status

---

## Fallback Logic

### Fallback A: Memory MCP Unavailable

1. Decide: the Memory MCP query fails or times out
2. Execute: degrade to file detection and find the latest state file: `ls -t .codearts-flow/state/*/state-*.yaml 2>/dev/null | head -1`
3. Decision result: state file found→continue recovery from Step 2; not found→enter Fallback B

**Prohibited actions**:
- ❌ Must not give up recovery directly when Memory MCP is unavailable; you must degrade to file detection

### Fallback B: State File Not Found

1. Decide: Step 2 found no state file
2. Execute: use AskUserQuestion to ask the user:
   - option 1: Restart the flow (execute init-logic.md)
   - option 2: Manually specify the state file path
3. Decide the user's choice:
   - Chooses "restart"→execute the full init-logic.md initialization
   - Chooses "manually specify"→read the path provided by the user and return to Step 2 to continue

**Prohibited actions**:
- ❌ Must not exit silently when the state file is lost; you must ask the user

---

## Version History

| Version | Changes |
|------|------|
| v1.5.0 | v3.0: compaction recovery detection (Step 1.5) + core_memory injection (Step 5) |
| v1.4.0 | Compliant with AGENTS.md Skill specification: numbered instruction checklists replacing tables/code snippets + scripted execution paths + gate conditions + prohibited actions |
| v1.3.0 | RULE-5 replaces HARD-GATE + AskUserQuestion replaces question() + python replaces jq + 4 workflow_type transitions + deduplicated semantic-snapshot content |
| v1.2.8 | Hook trigger restriction + Memory MCP storage timing + 6-step recovery flow + degradation logic |
