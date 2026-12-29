# Changelog Archive

> This file stores the historical version records before v2.0.0. The main [CHANGELOG.md](CHANGELOG.md) only keeps v2.0.0+ versions.

---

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
- Design document platform sync (automatic HLD/LLD upload to eDevOps/CloudDevOps)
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

## [1.3.9] - 2026-06-07

### Added

- full_auto mode implementation (Agent automatic decision option)
- Hook trigger restriction (context verification)
- State file field completion (executionMode / errorHandling)

## [1.3.8] - 2026-06-06

### Added

- Skill invocation and Welink notification forced execution (BLOCKING)
- Artifact verification

## [1.3.2] - 2026-06-05

### Changed

- Welink initialization flow simplified (core principle: cannot be skipped + the user can choose to disable upon confirmation)

## [1.3.1] - 2026-06-04

### Changed

- init-logic.md Step 6 validation script simplified
- SKILL.md Step 0 forced execution warning

## [1.2.6] - 2026-06-03

### Changed

- File path standardization (grouped by date)

## [1.2.5] - 2026-06-02

### Changed

- Execution behavior constraints strengthened
- Welink pre-check forced execution

## [1.2.4] - 2026-06-01

### Fixed

- Auto-Continue rule fix

## [1.2.0] - 2026-05-30

### Changed

- Unified version upgrade to v2.0

## [1.0.0] - 2026-06-09

### Added

- One-click installer install.py (5 Agent types + Skill copy + CLI detection)
- Main SKILL.md streamlined (≤150 lines of orchestration logic)
- Detailed logic externalized to references/*.md
- 15 sub-Skills uniformly upgraded
- CodeSpec SDD-v1.0 compliance
- HARD-GATE constraint rule library
- Centralized reference mechanism
