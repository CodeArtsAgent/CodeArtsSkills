<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Codearts Flow

A full-lifecycle development orchestration system for AI Agents. It covers the complete delivery chain from requirement analysis to MR merge, and uses an orchestratable phase pipeline, strong gate verification, isolated acceptance, and full-chain telemetry to make every step of the Agent's execution trustworthy, recoverable, and observable.

**Full lifecycle** — 8-phase requirement development / 7-phase Bug fix / 3-phase emergency fix / 4-phase quick iteration, covering everything from requirement clarification to MR merge in one stop

**Orchestratable** — YAML template configuration-driven, with zero code needed to add a new flow type; compose guides the registration of Skills and Subagents, with a 4-level degradation chain for automatic adaptation

**Strong gating** — Gate Schema pre-artifact verification + Sentinel read-only isolated acceptance + GVR auto-repair loop, and 20 anti-hallucination iron rules that reject "basically passing"

```
preprocess(gate+enter) → execute(dispatch+verify) → postprocess(exit+notify)
         ↑                                                    ↓
         └────────────── next phase loop ←─────────────────────┘
```

---

## Why Codearts Flow

If you let an AI Agent write code directly, you will run into these problems:

| Problem | Consequence | Codearts Flow's solution |
|------|------|---------------------|
| The Agent says "done", but the files were not touched | Hallucinated output, untrustworthy | Sentinel read-only isolated acceptance; files are the truth |
| One phase fails and the whole flow is invalidated | No recovery; start over from scratch | Three-part pipeline + dual-track state; each phase can be recovered independently |
| The phase sequence is hard-coded in the code | New scenarios require code changes | YAML template configuration-driven; zero code for new flows |
| The main Agent context keeps growing | Instruction-following degrades | preprocess/postprocess Agent isolation; the main Skill only reads Schema to decide |
| All progress is lost after a session interruption | Repeated work | Three-layer recovery via state.yaml + Memory MCP + Q&A |
| Flow execution is a black box | Cannot audit, cannot measure | OpenTelemetry telemetry, three-layer architecture, non-blocking |
| The Agent accepts whatever "basically passes" | Vague conclusions that cannot be acted on | 20 anti-hallucination iron rules; acceptance is only Pass/Warning/Fail |

**One-sentence positioning**: Codearts Flow is not a tool that lets the Agent write code, but an orchestration system that makes the process of the Agent writing code trustworthy.

---

## Core design

### 1. Symmetric three-part pipeline — every phase has a complete lifecycle

Traditional linear orchestration cannot recover when a step fails midway. Codearts Flow gives each phase a complete enter→execute→exit lifecycle:

```
┌─────────────────────────────────────────────────────────┐
│                    Main Skill (~130 lines)               │
│                   Read-only Schema, no state manipulation│
├─────────────┬──────────────────────┬────────────────────┤
│ preprocess  │      execute         │   postprocess      │
│ ──────────  │  ──────────────────  │   ──────────────   │
│ Gate verify │  dispatch dispatch   │   artifact verify  │
│ state enter │  sentinel acceptance │   state exit       │
│ telemetry start │  GVR loop        │   notify + telemetry│
│ semantic snapshot │  dispatch_mode-aware │   history record│
├─────────────┤                      ├────────────────────┤
│ Agent() isolated │  inline / subagent │   Agent() isolated│
└─────────────┴──────────────────────┴────────────────────┘
```

**Why symmetric**: preprocess writes enter (current phase), postprocess writes exit (history + artifacts), and state writes are separated to avoid intermediate state inconsistency. The main Skill does not directly manipulate state/telemetry; it only reads Schema top-level fields to make decisions.

**Why isolated**: preprocess/postprocess always run in an Agent()-isolated context, preventing the main Skill context from swelling and causing degraded instruction-following. Only phases with `dispatch_mode=inline` share the main context (to support AskUserQuestion interaction).

### 2. Gate Schema + Sentinel — double verification, rejecting hallucination

**Gate Schema (pre-verification)**: before each phase starts, preprocess checks whether the pre-requisite artifacts exist. For example, the development phase requires `delta-design.md` to exist, and the design phase requires `proposal.md` to exist. If the Gate does not pass, the phase is not entered.

**Sentinel (post-acceptance)**: after each phase executes, a read-only isolated Agent verifies that the artifact files actually exist and that their content is non-empty. The Sentinel is isolated from the execution layer (`isolation=readonly`); it cannot call the stage skill and cannot write files — it only verifies.

**GVR loop**: when Sentinel acceptance returns Fail, `revision_directives` are automatically generated and injected into dispatch for re-execution, up to 3 times. After 3 consecutive Fails, the flow is terminated and the user is asked.

```
dispatch execute → sentinel acceptance ── Pass → done
                         │
                         Fail → generate revision_directives → re-dispatch
                         │
                         consecutive ≥3 Fails → terminate, ask the user
```

**20 anti-hallucination iron rules**: across 5 dimensions — artifact existence, tool-call results, state consistency, logical deduction, and honesty of acceptance — vague wording such as "should", "probably", and "basically passing" is prohibited, and the facts must be stated after tool verification.

### 3. Configuration-driven — zero code for new flows

The phase sequence, dispatch modes, and verification rules are all stored in YAML templates, not hard-coded in skill code:

```yaml
# templates/workflow-templates/requirement_dev.yaml
phase_sequence:
  - phase_id: "1"
    phase_name: "Requirement analysis"
    skill_ref: "codearts-flow-requirement"
    dispatch_mode: "inline"
    flow_type: "ask_confirm"
    gate_schema:
      required_artifacts: []
    products: ["proposal.md", "delta-spec.md"]
    verification:
      content_rules:
        - file: "proposal.md"
          must_contain: ["Acceptance Criteria"]
```

Adding a new flow type requires only one template file, with zero code changes. Dynamic derivation at runtime: optional SDD phases are automatically inserted, architecture versions are downgraded, and verification rules are downgraded.

### 4. Dual-track state + three-layer recovery — interruption is not the end

**Dual-track state**:
- `state.yaml` (session runtime state) — flowId, currentPhase, products, user_decisions
- `.codespec.yaml` (change metadata) — change_name, status, phases, sessions_summary

A change can have multiple sessions (initial development→test failure→second fix→success); state tracks each session independently, and .codespec aggregates the history of all sessions.

**Three-layer recovery**:
1. Hook detection (Step -1 implicit trigger keywords)
2. Memory MCP quick query of flowId + stateFileLocation
3. State file + Q&A detailed recovery

Degradation: Memory MCP unavailable → file detection; state file does not exist → prompt to restart.

### 5. dispatch_mode — the balance between interaction and isolation

| Mode | Execution method | Interaction capability | Applicable phase |
|------|----------|----------|----------|
| `inline` | Main Skill inline `skill()` call | AskUserQuestion directly available | Requirement analysis, design, MR |
| `subagent` | `Agent()` isolated execution | `pending_human` sent back to the main Skill | Development, code check, review, testing, archive |

Inline mode preserves interaction capabilities (requirement confirmation, design option selection, MR target branch), while subagent mode isolates the context to prevent swelling. When a subagent needs user interaction, it returns `pending_human`, which the main Skill layer handles via AskUserQuestion before retrying.

### 6. OpenTelemetry telemetry — non-blocking, three-layer architecture

Telemetry failures do not block the workflow (always exit 0). Three-layer architecture:

| Layer | Storage | Responsibility |
|---|------|------|
| L1 | state.yaml telemetry field | trace_id, root_span_id, phase_index |
| L2 | telemetry/ phase YAML | Per-phase execution details |
| L3 | OTLP JSON export | External observability platform |

4 command entry points: `flow_init` / `phase_start` / `phase_complete` / `flow_complete`, automatically called by the orchestration layer; phase skills do not need to care about telemetry logic.

---

## Four flows

| Flow | Phases | Execution mode | Trigger |
|------|------|----------|------|
| Requirement development | 8 | standard | `/codearts-flow SRxxx` |
| Bug fix | 7 | standard | `/codearts-flow --dts DTSxxx` |
| Emergency fix | 3 | full_auto | `/codearts-flow --emergency` |
| Quick iteration | 4 | full_auto | `/codearts-flow --quick` |

### Requirement development (8 phases)

| Phase | Name | dispatch | Artifacts | Transition |
|:-----:|------|:-------:|------|------|
| 1 | Requirement analysis | inline | proposal.md, delta-spec.md | ask_confirm |
| 2 | Design | inline | delta-design.md, validation-design.md | auto_continue |
| 3 | Development | subagent | tasks.md, dev-validation.yaml | ask_confirm |
| 4 | Code check | subagent | code-check-report.md, code-check-validation.yaml | auto_continue |
| 5 | Testing | subagent | test-report.md, test-validation.yaml | auto_continue |
| 6 | Create MR | inline | mr-summary.md | ask_confirm |
| 7 | Review | subagent | review-report.md | auto_continue |
| 8 | Archive | subagent | merge-log.md | auto_continue |
| 9 | Merge MR | inline | mr-merge-report.md | ask_confirm |

### Bug fix (7 phases)

B1 Issue localization → B2 Development fix → B3 Code check → B4 Review → B5 Test verification → B6 Archive → B7 MR

### Emergency fix (3 phases)

E1 Emergency localization → E2 Emergency fix → E3 Emergency verification (all auto_continue)

### Quick iteration (4 phases)

Q1 Quick design → Q2 Quick development → Q3 Quick verification → Q4 Quick delivery

---

## Architecture overview

### Three-layer architecture

| Layer | Name | Composition | Responsibility |
|---|------|------|------|
| **L3** | Bootstrap layer | compose + workflow templates | Project type detection, configuration generation |
| **L2** | Orchestration layer | Main SKILL.md (~130 lines) + references/ | Three-part pipeline scheduling |
| **L1** | Configuration layer | workflow templates + phase-components.yaml | Phase sequence, Skill mapping, verification rules |

### Skill system (20)

| Type | Skill | Description |
|------|-------|------|
| Main | codearts-flow | ~130 lines, three-part pipeline orchestration |
| Lifecycle | preprocess / execute / postprocess | Gate+enter / dispatch+verify+GVR / exit+notify |
| Phase | requirement / design / development / code-check / review / testing / archive / mr | 8 phase Skills |
| Bootstrap | compose | Project detection + configuration generation |
| Utility | notification / telemetry / doc-init | Notification, telemetry, initialization |
| Auxiliary | brainstorming / stack-trace-extractor | Requirement deepening, log extraction |

### Dynamic orchestration

```
User request → compose detects project type → generates .codearts-flow/config.yaml
  → main Skill reads workflow_type → loads the corresponding template
  → template defines: phase_sequence / dispatch_mode / flow_type / gate_schema / verification
  → runtime derivation: optional SDD phase insertion / architecture version downgrade / verification rule downgrade
  → [loop] preprocess → execute → postprocess → next phase
```

### 4-level degradation chain

| Level | Condition | Behavior |
|------|------|------|
| 1 | User template (my-dev-flow.yaml) exists | Use the custom template |
| 2 | skill-bindings.yaml exists | Built-in template + Skill binding merge |
| 3 | subagent-registry.yaml exists | Built-in template + Subagent registration |
| 4 | None of the above exists | Pure built-in default template |

---

## Quick start

### 1. Installation (commercial edition)

> [COMMERCIAL-2026-10-26] codearts is distributed as a plugin package (codearts-halo-engine); all skills are installed automatically with the plugin package, so this Skill does not need to be installed separately.

#### Option 1: Offline plugin package installation (recommended)

```bash
# bash environment (git-bash / Linux / macOS)
bash install.sh

# Windows PowerShell native
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

#### Option 2: Multi-client automatic installation

```bash
node install-agents.js --scan    # Scan clients installed on this machine
node install-agents.js --all     # Automatically install to all clients
```

Restart the client (or open a new session) after installation for it to take effect; skills and commands are injected automatically with the plugin.

#### Prerequisites (commercial edition)

| Dependency | Purpose | Description |
|------|------|------|
| node >= v18 | Engine/hook execution | Usually provided by the client environment |
| hcloud CLI | CodeArts public cloud API (requirement/MR/check) | AK/SK and region must be configured |

### 2. Start a flow

```
/codearts-flow SR2000010100001     # Ticket prefix SR → requirement development
/codearts-flow --dts DTSxxx         # Ticket prefix DTS → Bug fix
/codearts-flow --emergency          # Emergency fix
/codearts-flow --quick              # Quick iteration
```

Implicit trigger: when the user message contains keywords such as "check the log error" or "troubleshoot the problem", the bug_fix flow is started automatically.

### 3. Custom flows

No code changes are needed to add a flow; 3 steps:

1. Create `templates/workflow-templates/{type}.yaml` and define `phase_sequence`
2. Register `skill_ref` in `components/phase-components.yaml`
3. Add implicit trigger keywords in `templates/workflow-keywords.yaml` (optional)

Or use compose guided configuration:

```
/codearts-flow-compose
```

compose execution: project type detection → workflow_type inference → Skill binding / Subagent registration → generate `.codearts-flow/config.yaml`

### 4. Execution modes

| Mode | Behavior | Applicable scenario |
|------|------|----------|
| `standard` | Auto-transition by rules, with confirmation at key nodes | Daily development (default) |
| `full_auto` | Fully automatic transition, no confirmation points | CI/CD automation |
| `interactive` | Ask the user at each phase | New-hire training |

### 5. Phase jump

Start directly from a specified phase, skipping prerequisite phases that are already complete:

```
/codearts-flow:design              # Start from the design phase
/codearts-flow:development         # Start from the development phase
/codearts-flow:review              # Start from the review phase
/codearts-flow:mr                  # Start from the MR phase
```

---

## Key mechanisms

### The 5+2 iron rules

| ID | Rule | Problem solved |
|----|------|------------|
| RULE-1 | The Welink pre-check cannot be skipped | Silent failure when the notification capability is unavailable |
| RULE-2 | Execute only after Gate verification, and mark complete only after artifact verification | Marking complete directly after skipping verification |
| RULE-3 | Three-part symmetric scheduling; the main Skill does not directly manipulate state/telemetry | Coupling between orchestration and execution |
| RULE-4 | The state file must contain 8 required fields | Inconsistent state file format |
| RULE-5 | When an active session is detected, the user must be asked first | Multi-session conflicts |
| RULE-6 | Anti-hallucination: prohibit claiming completion without verifying artifact existence | Agent hallucinated output |
| RULE-7 | Use skill() for inline, Agent() for subagent | Inconsistent dispatch methods |

### Dual-track state management

| File | Role | Responsibility |
|------|------|------|
| state.yaml | Session runtime state | flowId, currentPhase, products, user_decisions |
| .codespec.yaml | Change metadata | change_name, status, phases, sessions_summary |

A change can have multiple sessions (initial development→test failure→second fix); state tracks them independently, and .codespec aggregates the history.

### Session recovery

1. Hook detection (Step -1 implicit trigger keywords)
2. Memory MCP quick query of flowId
3. State file + Q&A detailed recovery

> Degradation: Memory MCP unavailable → file detection; state file does not exist → prompt to restart

---

## Integration

### MCP tools

| MCP tool | Purpose | Call phase |
|---------|------|----------|
| clouddevops-mcpserver | Requirement management (RR/FE) | Phase 1 |
| CodeHub-Mcp-Server | MR / review | Phase 8 |
| edevops-mcp-server | eDevOps platform integration | Phase 1/2/5/7 |
| codehub-cli | MR management (CLI replaces MCP) | Phase 8 |

### SDD enhancement (optional)

Enhancement, not replacement — when the SDD Skills are not installed, functionality is completely unaffected.

| Phase | Name | Trigger condition | Artifact |
|-------|------|----------|------|
| 2.5a | TDD test cases | `sdd-design-alpha` exists | delta-testcases.md |
| 2.5b | Security design | `sdd-design-security` exists | assets.md |
| 4.5a | Code specification consistency | `sdd-validate-code` exists | validate-code.md |
| 5.5 | Review auto-repair | `codehub-mr-refiner` exists | Auto-repaired code |

### External skills (20)

| Category | Skill | Installation method |
|----------|------|----------|
| design | frontend-design | skill_registry |
| sdd | sdd-design-alpha, sdd-design-security, sdd-validate-code, codehub-mr-refiner | bundled + skill_registry |
| debug | stack-trace-extractor | bundled |
| code-check | huawei-java-coding-standards, code-smell-detector | bundled |
| requirement | legacy-code-summarizer, acceptance-criteria-generator, spec-story-generator, api-spec-designer | bundled |
| review | code-reviewer | bundled |
| testing | java-ut-generator, unit-test-fixer, test-edge-case-analyzer, html-report-exporter | bundled |

---

## Project structure

```
codearts-flow/
├── SKILL.md                    # Main Skill (~130 lines)
├── AGENTS.md                   # Architecture specification
├── install.py                  # One-click installer
├── references/                 # Reference logic (read as needed)
├── templates/
│   ├── workflow-templates/     # 4 flow templates
│   ├── workflow-keywords.yaml  # Implicit trigger keywords
│   └── components/             # Skill registry
├── skills/                     # 20 Skills
├── scripts/                    # Flow orchestration scripts
└── tests/
```

### Runtime directories

```
codespec/changes/{name}/        # Delta documents (proposal → design → tasks → validation)
codespec/specs/                 # Full documents
codespec/archive/               # Archive
.codearts-flow/state/            # Session state
.codearts-flow/telemetry/        # Telemetry data
.codearts-flow/config.yaml       # Project configuration (generated by compose)
.codearts-flow/workflows/        # Custom workflow templates
```

---

## Documentation links

| Document | Content |
|------|------|
| [AGENTS.md](AGENTS.md) | Complete definitions of architecture specification, state management, and MCP integration |
| [CHANGELOG.md](CHANGELOG.md) | Version change history |
| [references/orchestrator-logic.md](references/orchestrator-logic.md) | Phase transition logic |
| [references/constraint-enforcement.md](references/constraint-enforcement.md) | Complete constraints of the 5+2 iron rules |
| [references/anti-hallucination.md](references/anti-hallucination.md) | 20 anti-hallucination iron rules |
| [references/init-logic.md](references/init-logic.md) | Initialization logic |
| [references/session-recovery.md](references/session-recovery.md) | Session recovery mechanism |
| [references/mcp-integration.md](references/mcp-integration.md) | MCP tool integration |
| [references/sdd-enhancement.md](references/sdd-enhancement.md) | SDD enhancement capabilities |

---

## License

Apache-2.0
