# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.8] - 2026-10-26

Commercial edition cleanup release: removed internal leftovers and redundant copies; package size 83M→53M (files 2953→1465).

### Removed

- Removed the nested directories of all 16 skills (skills/*/*/, a historical copy error containing non-commercialized legacy content) and the redundant skills/external/ copy (18M, 100% duplicated with the top-level skills)
- Removed the notification skill codearts-flow-notification (blocked entirely in the commercial edition) and related files such as welink-check.sh / welink-setup.md / notification-logic.md
- Removed internal platform dead files: edevops_*.py, review/story processing scripts, code-wiki-sync.md, internal R&D history documents (docs/plans, docs/superpowers, docs/design, etc., 110 files), codespec runtime data
- Removed the test chain (engine/tests, skills tests) and the deprecated integration/notification.js
- Removed the internal installer install.py (the whole chain uses the internal npm registry, unavailable in the commercial edition)

### Fixed

- [P0] Two effective telemetry templates (codearts-flow/templates, codearts-flow-telemetry/templates) enabled: true → false (fixing an omission from the 1.0.7 commercialization work)

### Changed

- Comprehensive cleanup of AGENTS.md / SKILL.md / references: notification pre-checks changed to fixed commercial values (notification_enabled=false), the MCP section changed to the hcloud CodeArts tool table, and the README installation section changed to the plugin package method
- dependencies.yaml: MCP dependencies emptied (changed to hcloud); CLI dependencies changed to hcloud + codespec (optional)
- Version number 1.0.7 → 1.0.8 (plugin.json / codeagent-extension.json)

## [2.0.0] - 2026-06-29

The versions of 20 Skills were unified to 2.0.0; the three-part symmetric pipeline architecture is stable, and an independent Telemetry Skill went live.

### Added

- Independent Telemetry Skill: `codearts-flow-telemetry` (4 command entry points + AOP automatic triggering + non-blocking)
- telemetry-write.py: write phase YAML + update index + immediate export
- telemetry-compensation.py: failure retry + orphan merging
- Bash wrappers (telemetry-write.sh / telemetry-compensation.sh)
- references/telemetry.md v1.1.0 (Python path)
- Telemetry completeness fixes: phase_start/tool_call/decision commands + automatic env metadata collection + product metrics + phase duration calculation
- Script path fix: `{skill_base_dir}/scripts/` absolute path invocation

### Changed

- **The versions of 20 Skills were unified to 2.0.0**, and each Skill's version history was aligned with the project CHANGELOG
- The telemetry step of the 7 phase Skills was streamlined into a single-line `skill(name='codearts-flow-telemetry')` call
- install.py added the telemetry Skill entry

## [1.9.0] - 2026-06-26

### Added

- Three-part symmetric pipeline: preprocess (gate+enter) → execute (dispatch+verify) → postprocess (exit+notify)
- `codearts-flow-preprocess` lifecycle Skill (Gate Schema verification + state enter + telemetry phase_start + semantic snapshot)
- `codearts-flow-execute` lifecycle Skill (dispatch dispatch + sentinel acceptance + GVR loop)
- The `dispatch_mode` field is supported in workflow templates (inline/subagent), with runtime-aware dispatch
- `lastCompletedPhaseName` state field, fixing the misreported phase name in notifications
- The workflow template `verification` field: configuration-driven verification via content_rules + state_fields + platform_checks
- PREPROCESS_SCHEMA / EXECUTE_SCHEMA / POSTPROCESS_SCHEMA structured output
- Agent() name format specification: `{phase_id}-{phase name}-{lifecycle}`

### Changed

- The main SKILL.md was streamlined from ~187 lines to ~130 lines, separating orchestration logic from execution logic
- state write separation: preprocess writes enter (currentPhase), postprocess writes exit (history + products)
- RULE-3 updated to three-part symmetric scheduling; the main Skill does not directly manipulate state/telemetry
- RULE-7 added dispatch_mode interaction principles: use skill() for inline, Agent() for subagent
- constraint-enforcement.md RULE-2/RULE-3 updated to the three-part pipeline semantics
- phase-components.yaml removed the skill_path field in favor of skill_ref
- postprocess always executes in Agent() isolation (including inline phases)

### Removed

- `codearts-flow-orchestrate` Skill (replaced by the preprocess/execute/postprocess three-part)
- `codearts-flow-checkpoint` Skill (integrated into preprocess)
- `codearts-flow-dispatch` Skill (integrated into execute)
- `codearts-flow-sentinel` Skill (integrated into execute)
- `codearts-flow-state` Skill (integrated into preprocess/postprocess)

## [1.8.0] - 2026-06-23

### Added

- In-phase interaction principles (RULE-7): 5 mandatory inquiry scenarios + executionMode behavior mapping + dispatch_mode dispatch constraints
- dispatch_mode-aware dispatch: inline=skill() interactive / subagent=Agent() isolated context
- A dispatch_mode field was added to workflow templates
- An interaction_answers field was added to state.yaml (format: `{phase_id}.{interaction_id}: value`)
- POSTPROCESS_SCHEMA structured output

### Changed

- Step 6 post-processing is forced to execute in Agent isolation (inline phases must also call the postprocess Skill via Agent)

## [1.7.1] - 2026-06-19

### Changed

- CodeHub MCP→CLI migration: 9 MCP calls replaced with codehub-cli commands
- MR label capability: `codearts-flow:{ticket_no}`, automatically created by `mr update --labels`
- `--body-file` support for review comments
- severity fatal→major mapping (CLI critical is rejected by the API)
- Target branch changed to user input (default master)
- codehub_project_id deprecated
- install.py MCP→CLI update
- mcp-integration.md rewritten
- mr/review Skill updates

## [1.7.0] - 2026-06-18

### Added

- Three-layer separation of decision-execution-acceptance: checkpoint (decision) / dispatch (execution) / sentinel (acceptance)
- 5+1 iron rules (RULE-6 anti-hallucination: prohibit claiming completion without verifying artifact existence)
- Sprint Contract acceptance contract (dynamic derivation of must_produce/must_contain/quality_gates)
- Verification Intensity (three verification intensities: light/standard/adversarial)
- GVR loop (sentinel Fail → dispatch injects revision_directives → re-execute, maximum 3 times)
- Rollback phase backtracking (sentinel fails 3 or more times consecutively, or on user request)
- Context compaction recovery (compaction_recovery + core_memory + context_anxiety detection)
- Dynamic task decomposition (triggered by the allow_decomposition flag, maximum depth of 2 levels)
- Centralized post-processing (Step 6): telemetry/notification/state updates are all completed in the main Skill
- Streamlined the 8 stage Skills (removed 5 types of cross-cutting steps, ~140 lines→~90 lines)
- The versions of 20 Skills were unified to 1.7.0

### Changed

- Main SKILL.md Step 2-6 refactored into the checkpoint→dispatch→sentinel loop
- orchestrator-logic.md v2.0.0→v2.1.0 (added context recovery/rollback/core_memory)
- constraint-enforcement.md added RULE-6 anti-hallucination rules
- AGENTS.md Section 1/2/3/7.4/7.5/9 updated

## [1.6.0] - 2026-06-12

### Added

- Three-layer architecture refactor (bootstrap layer→orchestration layer→configuration layer)
- workflow template configuration-driven (4 flow templates)
- 5 iron rules (RULE-1~5)
- Gate Schema pre-artifact verification
- Parallel group execution (parallel_group)
- Subagent isolated execution
- emergency_fix / quick_iteration flows
- workflow_type / history state fields
- codearts-flow-compose bootstrap Skill

## [1.4.2] - 2026-06-09

### Added

- Bug Fix flow support extension (flowType detection for phases B4/B5/B7)
- eDevOps MCP tool integration (8 tool designs + authentication mechanism + scripts implementation)
- Design document platform sync (Step 2.5: automatic HLD/LLD upload to eDevOps/CloudDevOps)
- CodeWiki sync integration (pre-authentication detection)
- Archive Phase (Phase 8: automatic archive transition after MR completion)

### Changed

- Flow order fix: archive first after testing (Phase 7), then MR (Phase 8)
- State file format unified to YAML (42 md files changed from JSON to YAML)
- Global constraint rules (GLOBAL-01~05 prohibition rules + GLOBAL-MUST-01~05 must-execute rules)

## [1.4.1] - 2026-06-08

### Added

- Dual-track parallel positioning (state.yaml + .codespec.yaml)
- change_name bridging mechanism
- Hook trigger restriction (context verification, avoiding impact on non-codearts-flow sessions)

## [1.0.0] - 2026-06-09

### Added

- One-click installer install.py (5 Agent types + Skill copy + CLI detection)
- Main SKILL.md streamlined (≤150 lines of orchestration logic)
- Detailed logic externalized to references/*.md
- 15 sub-Skills uniformly upgraded
- CodeSpec SDD-v1.0 compliance
- HARD-GATE constraint rule library
- Centralized reference mechanism

---

## Versions before v1.0.0

See [CHANGELOG-archive.md](CHANGELOG-archive.md) for details.

Key milestones:
- **v2.0.0**: Telemetry as an independent Skill + versions of 20 Skills unified
- **v1.9.0**: Three-part symmetric pipeline + removed 5 Skills + dispatch_mode-aware dispatch
- **v1.7.0**: Decision-execution-acceptance separation + 5+1 iron rules + GVR loop
- **v1.6.0**: Three-layer architecture + workflow templates + Gate Schema
- **v1.4.2**: Bug Fix flow + eDevOps MCP integration
- **v1.0.0**: Unified release of 15 Skills
