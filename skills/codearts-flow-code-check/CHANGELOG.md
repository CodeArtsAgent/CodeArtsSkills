# Changelog

All notable changes to this skill will be documented in this file.

## [2.3.0] - 2026-08-07

### Added
- **Compile verification (Step 1.5)**: add a compile gate before code check, so that code that does not compile does not enter static checking
- Prefer reading build_command from codebase-structure.md; when it does not exist, invoke the fix-build-command skill to generate it
- Multi-module Maven projects MUST use `mvn clean install` (not compile)
- The compilation result participates in the overall_status determination (Fail → judged as failed directly)
- The validation artifact adds a `compile_check` field (status/command)
- Added constraints CHK-08/09/10 (skip prohibition/install requirement/Pass marking prohibition)
- Added anti-hallucination checks (compilation must actually be executed + install vs compile)

## [2.2.0] - 2026-08-03

### Changed
- The check mode changed from full check (fullcheck) to incremental check (increcheck), adapting to the requirement development workflow scenario
- The Step 1 gate removed the Git clean requirement and changed to Git change detection to determine the incremental check scope
- The incremental check scope is determined automatically: prefer workspace changes (uncommitted); if there are no changes, take the commit id of the most recent commit
- CHK-04 constraint updated: from "prohibited to continue with uncommitted changes" to "prohibited to skip Git change detection"
- The three-stage workflow command --check-type changed from full to incre, supporting {checkArgs} parameter passing

## [2.1.0] - 2026-08-03

### Added
- **codecheck plugin integration**: detect at runtime whether the external codecheck plugin is installed; if not, ask the user and execute `codeagent plugin add codecheck@2.0.6` to install it
- **Three-stage workflow orchestration**: the L0 path orchestrates codecheck's three stages: pre-ai-fix (full check + quick fix) → ai-fix (AI intelligent fix) → post-ai-fix (re-check + render report)
- **Deterministic detection script**: `scripts/detect-codecheck-plugin.js`, returning structured JSON, not relying on the AI's free judgment
- **Deterministic result merging script**: `scripts/merge-codecheck-result.js`, reading the codecheck artifacts to generate the codecheck_engine check item of code-check-validation.yaml
- **Degradation strategy**: when codecheck is unavailable, degrade to the original built-in checks (L1/L2), retaining huawei-java-coding-standards + code-smell-detector as fallback
- **code-check-report.md artifact**: meets the workflow.yaml verify artifact requirement

### Changed
- SKILL.md frontmatter version 2.0.0 → 2.1.0, description updated
- Step 2.2 reworked into a codecheck-priority + degradation fallback architecture
- Skill Integration adds codecheck-for-cleancode as PRIMARY; the original built-in checks are downgraded to fallback
- Added constraints CHK-05/06/07 (mandatory degradation/installation confirmation/timeout setting)

### Fixed
- Completed the code-check-report.md artifact generation (the original SKILL.md did not explicitly generate it, while workflow.yaml verify requires it)

## [1.3.2] - 2026-06-01

### Fixed
- **Check report path fix**: unified to `.codearts-flow/check/{YYYY-MM-DD}/check-report-{ticket_no}.md` (driven by user feedback)
- **Path rule addition**: date grouping + ticket naming, compliant with the codearts-flow standard
- **Example updates**: Step 4, output artifact table, and state update examples

## [1.2.1] - 2025-05-30

### Added
- Initial changelog for codearts-flow-code-check
- Huawei Java coding standards check integration
- Code smell detection feature
- Document sync verification

## Categories

- `added` for new features
- `changed` for changes in existing functionality
- `deprecated` for soon-to-be removed features
- `removed` for removed features
- `fixed` for any bug fixes
- `security` in case of vulnerabilities
