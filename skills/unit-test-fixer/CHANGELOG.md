# Changelog

This file records all important changes to this skill.

## [Unreleased]

N/A

## [1.0.0] - 2026-03-23

### Added

- Unit test fixer skill initial release
- Support for multiple test frameworks: GTest (C++), JUnit, JUnit5, TestNG (Java)
- 11 common failure pattern detection and fixing
- Pattern matching system with error_patterns.json
- Fix templates for common issues:
  - Null pointer fixes
  - Assertion failure fixes
  - Mock function fixes
  - Dependency injection fixes
  - Memory leak fixes
  - Async test race condition fixes
  - Permission denied/file not found fixes
  - JUnit @Before/@After failure fixes
- Automated diagnosis workflow: Collect Data → Pattern Match → Root Cause Analysis → Fix Generation → Verification

### Fixed

N/A
