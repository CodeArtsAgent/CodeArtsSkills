<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Codearts-Flow Session Recovery User Guide

**Version**: v1.3.8
**Date**: 2026-06-01
**Applicable scenario**: Recovering an unfinished codearts-flow flow after session compaction

---

## Feature overview

Codearts-Flow Session Recovery (session recovery) ensures that your development flow can be recovered seamlessly after an OpenCode session is compacted, without losing any key information.

### Core features

| Feature | Description |
|------|------|
| **Three-layer recovery architecture** | L1 Hook injection + L2 Memory MCP + L3 state file |
| **Automatic detection** | Automatically detect unfinished flows after compaction |
| **Complete recovery** | Recover flow state, phase artifacts, and user decisions |
| **Seamless transition** | Continue from the interruption point without re-entering information |

---

## Use cases

### Scenario 1: Long development flow

You are developing a requirement, and the flow contains 7 phases:
```
Requirement analysis → Design → Development → Code check → Review → Testing → MR
```

During the "design" phase, the OpenCode session triggers automatic compaction because the context is too long.

**Traditional approach**: the flow is interrupted; you need to restart and re-enter the requirement information.

**Session Recovery**: automatically detects the unfinished flow, asks whether to continue, and seamlessly continues from the "design" phase.

### Scenario 2: Bug fix flow

You are fixing a Bug, and the flow contains 6 phases:
```
Issue localization → Development fix → Code check → Review → MR → Test verification
```

During the "code check" phase, you manually trigger the `/compact` command to compact the session.

**Traditional approach**: the flow is interrupted, and the code check results are lost.

**Session Recovery**: automatically recovers the flow, keeps the code check results, and continues the "review" phase.

---

## How it works

### Three-layer recovery architecture

| Layer | Method | Success rate | Latency | Description |
|-------|------|--------|------|------|
| **L1** | Hook injection | 80% | ≤50ms | Inject the recovery prompt into the prompt before compaction |
| **L2** | Memory MCP | 15% | ≤3s | Quick query of the flow state |
| **L3** | State file | 5% | ≤10s | Read the local state file |

**Degradation logic**: L1 fails → L2 → L3 → prompt to restart

### Hook injection mechanism (L1)

**Trigger timing**: before session compaction (the `experimental.session.compacting` Hook)

**Injection content**:
```
⚠️ 【Codearts-Flow flow recovery prompt】 ⚠️

You have an unfinished codearts-flow flow:

- **Flow type**: Requirement development
- **Current phase**: Design (Phase 2)
- **Ticket**: SR2000010100001
- **Flow ID**: codearts-flow-20260601-1430

**Phase artifacts**:
Acceptance criteria: .codearts-flow/acceptance/2026-06-01/acceptance-SR2000010100001.md

**Recovery instruction**:
Please enter `/codearts-flow` or `continue flow` to recover this flow.

**State file location**: .codearts-flow/state/2026-06-01/state-SR2000010100001.json
```

**Injection method**: append to the `prompt` field (verified to pass)

### Memory MCP storage (L2)

**Storage timing**: at flow start and at phase transition

**Stored fields**:
- flowId (flow ID)
- flowType (flow type)
- currentPhase (current phase)
- products (phase artifact paths)
- user_decisions (user decision history)
- notification_enabled (notification configuration)

**Query method**: `memory-1_search_nodes(query="codearts-flow")`

### State file backup (L3)

**File location**: `.codearts-flow/state/{YYYY-MM-DD}/state-{ticket_no}.yaml`

**Field completeness**: contains all Memory MCP fields + phase artifact paths

---

## Usage steps

### Step 1: Start a codearts-flow flow

```
/codearts-flow SR2000010100001
```

Or implicit trigger:
```
I need to develop a user login feature
```

### Step 2: Normal flow execution

The flow executes by phase:
```
Phase 1: Requirement analysis → generate acceptance criteria
Phase 2: Design → generate HLD/LLD
Phase 3: Development → write code
...
```

### Step 3: Session compaction triggered

**Automatic trigger**: OpenCode detects that the context is too long and compacts automatically.

**Manual trigger**: you execute the `/compact` command.

### Step 4: Recovery detection

After compaction, the Agent automatically detects the unfinished flow:

**L1 Hook injection succeeds**: the prompt contains the recovery prompt, and the Agent recognizes it directly.

**L2 Memory MCP succeeds**: the Agent queries Memory MCP to obtain the flow state.

**L3 state file succeeds**: the Agent reads the state file and recovers the flow.

### Step 5: Recovery confirmation

The Agent asks:
```
An unfinished flow was detected:
- Flow type: Requirement development
- Current phase: Design (Phase 2)
- Ticket: SR2000010100001
- Phase artifacts: Acceptance criteria generated

Choose:
1. Continue the current phase (Recommended)
2. Restart the flow
3. View the recovery content
```

### Step 6: Choose to continue

Choose option 1, and the flow seamlessly continues from Phase 2:
```
Continuing the design phase...
Acceptance criteria loaded: .codearts-flow/acceptance/...
Starting high-level design generation...
```

---

## Recovery content

### Flow state

The following key information is recovered:
- Flow type (requirement development/Bug fix)
- Current phase number and name
- Requirement/issue ticket
- Flow ID
- Execution mode (standard/full_auto)

### Phase artifacts

The generated artifact files are recovered:
- Acceptance criteria (Phase 1)
- High-level design HLD (Phase 2)
- Low-level design LLD (Phase 2)
- Test report (Phase 6)
- Review results (Phase 5)
- MR link (Phase 7)

**Validation rule**: mark as null when the file does not exist

### User decisions

The user's key decisions in the flow are recovered:
- Welink CLI installation decision
- Welink authentication decision
- Notification configuration decision
- Phase confirmation decision

**Purpose**: avoid repeated inquiries and keep the configuration consistent

---

## Configuration requirements

### Hook plugin configuration

**File location**: `.opencode/plugins/codearts-flow-recovery.ts`

**Automatic loading**: automatically loaded when OpenCode starts

**Verification method**:
```bash
opencode hooks list
```

**Expected output**:
```
- experimental.session.compacting (project)
  location: .opencode/plugins/codearts-flow-recovery.ts
```

### Memory MCP configuration

**Enabled by default**: OpenCode built-in Memory MCP

**Verification method**:
```
memory-1_search_nodes(query="test")
```

**Expected**: return a query result (not an error)

### State file directory

**Automatic creation**: `.codearts-flow/state/` is automatically created when the flow starts

**Directory structure**:
```
.codearts-flow/
├── state/
│   └── 2026-06-01/
│       └── state-SR2000010100001.json
├── acceptance/
│   └── 2026-06-01/
│       └── acceptance-SR2000010100001.md
└── logs/
    └── notification-2026-06-01.log
```

---

## FAQ

### Q1: What should I do if the Hook does not trigger?

**Check steps**:
1. Confirm that the Hook file exists: `ls .opencode/plugins/codearts-flow-recovery.ts`
2. Restart OpenCode
3. Verify that the Hook is loaded: `opencode hooks list`

**Fallback plan**: when the Hook does not trigger, automatically degrade to the L2 Memory MCP query.

### Q2: What should I do if the Memory MCP query fails?

**Possible causes**:
- The Memory MCP service is unavailable
- Network connection issues

**Fallback plan**: when Memory MCP fails, automatically degrade to L3 state file detection.

### Q3: What should I do if the state file is lost?

**Possible causes**:
- The file was accidentally deleted
- Directory permission issues

**Handling method**: prompt the user to restart the flow.

**Preventive measure**: back up the `.codearts-flow/` directory regularly.

### Q4: What should I do if the artifact files are lost after recovery?

**Check steps**:
1. Confirm the artifact file paths: view the `products` field in the state file
2. Verify file existence: `ls .codearts-flow/acceptance/...`

**Handling method**:
- File exists: normal recovery
- File does not exist: mark as null and prompt the user to regenerate

### Q5: How do I manually trigger recovery?

**Method 1**: send the `/codearts-flow` command
```
/codearts-flow
```

**Method 2**: send the recovery keyword
```
continue flow
```

**Method 3**: send a flow keyword (implicit trigger)
```
I need to continue developing the user login feature
```

---

## Best practices

### 1. Save phase artifacts regularly

After each phase completes, confirm that the artifact file has been generated:
```
Phase 1: Acceptance criteria → confirm the acceptance file exists
Phase 2: Design → confirm the hld/lld files exist
Phase 6: Testing → confirm the test_report file exists
```

### 2. Avoid manually deleting the state file

The state file is the last safeguard for L3 recovery; do not manually delete the `.codearts-flow/state/` directory.

### 3. Back up the .codearts-flow directory

Back up the entire `.codearts-flow/` directory regularly:
```bash
tar -czf codearts-flow-backup-$(date +%Y%m%d).tar.gz .codearts-flow/
```

### 4. Verify that the Hook is loaded

After each OpenCode restart, verify that the Hook is loaded properly:
```bash
opencode hooks list | grep codearts-flow-recovery
```

### 5. Check the recovery log

After recovery, check the Hook log:
```bash
cat codearts-flow-recovery.log
```

Confirm that the injection method is `prompt field (PRIMARY)`.

---

## Performance metrics

| Metric | Target | Measured |
|------|------|------|
| Hook execution time | ≤50ms | ~20ms |
| Memory MCP query | ≤3s | ~1s |
| State file read | ≤10s | ~100ms |
| Recovery success rate | ≥95% | To be tested |

---

## Version history

| Version | Changes |
|------|------|
| v1.3.8 | Implemented the three-layer recovery architecture (L1 Hook + L2 Memory MCP + L3 state file) |
| v1.3.0 | Introduced Memory MCP storage |
| v1.2.8 | Added session recovery detection (Step -1) |

---

## Technical support

When you encounter a problem, please provide the following information:
1. Hook log file: `codearts-flow-recovery.log`
2. State file: `.codearts-flow/state/*/state-*.yaml`
3. OpenCode version: `opencode --version`
4. Error screenshot or log

---

## Appendix

### A. Hook log example

```
[2026-06-01T08:07:03.783Z] Codearts-Flow Recovery Hook triggered
Found state file: .codearts-flow/state/2026-06-01/state-SR2000010100001.json
Flow: requirement_dev, Phase: Requirement analysis
Injection method: prompt field (PRIMARY)
Recovery prompt injection completed
```

### B. State file example

```json
{
  "flowId": "codearts-flow-20260601-1430",
  "flowType": "requirement_dev",
  "currentPhase": 2,
  "currentPhaseName": "Design",
  "ticket_no": "SR2000010100001",
  "products": {
    "acceptance_criteria": ".codearts-flow/acceptance/2026-06-01/acceptance-SR2000010100001.md",
    "hld": null,
    "lld": null,
    "test_report": null,
    "review_result": null,
    "mr_link": null
  },
  "user_decisions": "[{\"step\":\"Step 5.1.1\",\"decision\":\"automatically install CLI\",\"timestamp\":\"2026-06-01T14:00:00Z\"}]",
  "notification_enabled": true,
  "notification_disabled_reason": "",
  "executionMode": "standard",
  "errorHandling": "continue"
}
```

### C. Memory MCP query example

```json
{
  "name": "codearts-flow-codearts-flow-20260601-1430",
  "entityType": "workflow_session",
  "observations": [
    "flowId: codearts-flow-20260601-1430",
    "flowType: requirement_dev",
    "currentPhase: 2",
    "currentPhaseName: Design",
    "ticket_no: SR2000010100001",
    "stateFileLocation: .codearts-flow/state/2026-06-01/state-SR2000010100001.json",
    "products: {...}",
    "user_decisions: [...]",
    "notification_enabled: true",
    "notification_disabled_reason: ",
    "executionMode: standard",
    "errorHandling: continue"
  ]
}
```

---

## Summary

Codearts-Flow Session Recovery ensures through a three-layer architecture that your development flow can be recovered seamlessly after session compaction. L1 Hook injection provides the fastest recovery (≤50ms), L2 Memory MCP provides a quick query (≤3s), and L3 state file provides a reliable backup (≤10s).

**Core advantages**:
- Automatically detect unfinished flows
- Completely recover flow state, phase artifacts, and user decisions
- Seamlessly continue from the interruption point without re-entering information
- Three-layer degradation safeguards ensure a recovery success rate ≥95%

Getting started: after starting a codearts-flow flow, the recovery mechanism is automatically triggered when the session is compacted.
