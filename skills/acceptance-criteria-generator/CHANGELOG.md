# Change Log (CHANGELOG.md)

This file records all important changes to the **Acceptance Criteria Generator** skill. The format is based on the [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) specification and follows the principles of semantic versioning.

## [1.0.0] - 2026-03-21

### Added
- **Core methodology integration**:
  - Introduced the **Feature Mapping** and **Example Mapping** methodologies to effectively bridge the gap between high-level requirements and executable test specifications.
  - Established the "rules first" principle: before generating concrete examples (scenarios), mandate identification of business rules and constraints.
- **Smart discovery workflow (Stage 0)**:
  - Added a proactive clarification mechanism: before generating criteria, automatically scan user tasks for logic gaps (such as boundary conditions, permissions, concurrency, and error states).
  - Implemented high-value question filtering: ask questions only about ambiguities that would affect Gherkin scenario generation, avoiding ineffective communication.
  - Support assumption-driven development: when the user chooses "skip" or "you decide", automatically record and explicitly state assumptions to ensure subsequent logic is traceable.
  - Generate a structured discovery summary: output a `## Discovery Context — Criteria` section to solidify the clarified business rules.
- **Production-grade Gherkin generation engine**:
  - Automatically convert business rules into standard **Given/When/Then** scenarios.
  - Mandate coverage of multi-dimensional test scenarios: including Happy Path, Sad Path, Edge Cases, boundary conditions, and concurrency rules.
  - Built-in permission test generation: where applicable, automatically generate at least one negative permission verification scenario.
- **End-to-end traceability**:
  - Mandate cross-linking of **Feature ID** and **Task ID** (such as `<!-- Feature ID: ... -->`) to ensure the bidirectional association of acceptance criteria with the feature backbone and PRD.
- **Quality guard mechanism**:
  - **Implementation independence check**: strictly prohibit UI details (such as "click the button"), code structure (class names/method names), or internal service references; focus on business behavior descriptions.
  - **Concrete data principle**: mandate the use of concrete values (such as "user Alice", "balance $50") instead of abstract terms to improve scenario readability and executability.
  - **Pre-output self-check list**: before final output, automatically verify structural completeness, syntactic correctness, and whether coverage targets are met.
- **Flexible input adaptation**:
  - Support multiple input sources: user task lists, feature backbone text, PRD fragments, raw user stories, and conversation context.
  - Optional context enhancement: able to leverage existing domain business rules, glossaries, and historical discovery records to enrich the output, without blocking the process on this content.

### Changed
- **Role positioning upgrade**:
  - Explicitly define the AI role as **"Criteria Architect"**, transforming it from a mere text generator into a business logic miner and formalization expert.
- **Workflow restructure**:
  - Restructure the original linear process into three explicit stages:
    1.  **Discovery stage**: Clarify ambiguities and confirm assumptions.
    2.  **Mapping stage**: Extract rules and generate examples.
    3.  **Generation stage**: Format the output and perform quality checks.
- **Skill boundary definition**:
  - Clearly define the division of labor with `feature-backbone-specialist`:
    - *Backbone specialist*: Focuses on early scope validation and generates only preliminary happy-path Gherkin.
    - *This skill*: Focuses on production-grade specifications, covering the full range of edge cases, error states, and complex concurrency logic.

### Documentation
- **Terminology standardization**:
  - Clearly defined how the **happy path** (ideal success flow) and **sad path** (exception/error flow) are concretely expressed in acceptance criteria.
  - Established usage specifications for **concrete data** to eliminate vague descriptions.
- **Template standardization**:
  - Established the standard question format for clarification questions.
  - Defined the structured output template for `Discovery Context`.
  - Provided a Markdown output template with a metadata header to ensure consistency of ID cross-links.

---
*Note: This version marks the formalization of the acceptance criteria generator skill, aiming to provide R&D teams with high-quality acceptance specifications that can be used directly for automated testing.*
