# Change Log

All important changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/),
and this project follows [Semantic Versioning](https://semver.org/lang/zh-CN/).

## [Unreleased] - 2026-03-19

### Added
- **New skill component: user story (`skills/spec-story-generator/SKILL.md`)**
  - Added a comprehensive guide for creating clear, concise user stories, combining Mike Cohn's format with Gherkin-style acceptance criteria.
  - **Core features:**
    - Defined the standard structure: **As** (persona), **I want** (action), **So that** (outcome).
    - Integrated **Gherkin acceptance criteria** (Given/When/Then) to ensure testability and consensus between product, engineering, and testing teams.
    - Introduced the **INVEST principles** (Independent, Negotiable, Valuable, Estimable, Small, Testable) for evaluating story quality.
    - Provided a step-by-step application guide:
      1. Context gathering (persona, problem, outcome).
      2. Use case writing and quality checking.
      3. Acceptance criteria formulation and specific constraints (single "When"/"Then").
      4. Value-focused summary writing.
      5. Validation and refinement process.
    - Added detailed **examples**:
      - Comparison of good and bad user stories.
      - Scenarios that require splitting a story (multiple "When"/"Then" pairs).
    - Documented **common pitfalls** and how to avoid them:
      - Technical tasks disguised as user stories.
      - Overly generic personas ("As a user").
      - Circular "So that" sections that restate the action.
      - Untestable acceptance criteria.
  - **Reference resources:** Linked to external resources, including Dean Peters' product manager skills repository.
  - **Purpose:** Transform user requirements into actionable, development-ready work, focusing on outcomes rather than just features.

### Changed
- None

### Deprecated
- None

### Removed
- None

### Fixed
- None

### Security
- None
```
