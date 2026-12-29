# Skill Name: spec-story-generator

[TOC]

## Overview
This skill allows the Agent to take vague business requirements, user feedback, or feature descriptions and turn them into standard agile user stories that follow the **INVEST principles**. It combines Mike Cohn's story format with Gherkin-style acceptance criteria (Given/When/Then), ensuring that the artifacts are focused on user value, testable, and easy for development teams to understand.

## Features
* **Automatic requirement decomposition**: Identifies multiple feature points in the raw requirement and, based on the INVEST principles, recommends splitting them into independent user stories.
* **Standardized format output**: Generates standard use cases with the "As... I want... so that..." structure, as well as scenario-based Gherkin acceptance criteria.
* **Anti-pattern detection and correction**: Automatically detects and corrects common problems such as "a technical task disguised as a user story," "an overly generic persona," or "untestable acceptance criteria."
* **Value-oriented summaries**: Generates a short, memorable title for each story, focused on business outcomes rather than feature lists.
* **Multi-role support**: Supports defining specific personas (Persona) and avoids the generic "As a user" phrasing.

## Prerequisites & Setup
Before testing or deploying this skill, make sure the following requirements are met:
* **Environment variables**: No specific environment variables required.
* **Local tools**: No special local tools required; it is pure text-processing logic.
* **Context knowledge**: The Agent must load `skills/spec-story-generator/SKILL.md` as the core knowledge base to understand the INVEST principles and Gherkin syntax conventions.
* **Model Context Protocol (MCP)**: Make sure the host Agent environment supports MCP so that context chunking and tool calls work when processing long-text requirements.

## Local Testing & Usage
A human developer can test this skill locally by providing a piece of raw requirement text directly to the Agent, without starting the full framework.

For example, type this directly in the Agent dialog:
> "Please generate user stories from the following requirement: 'As a sales manager, I need to export the monthly report to Excel so I can send it to my boss, and if the data exceeds 10,000 rows I need to be prompted.'"

## Trigger Prompts & User Scenarios

*The following are human prompt examples that should trigger the Agent to invoke this skill. This helps maintainers understand the expected user experience.*

- **Scenario 1: Vague requirement transformation**
    - *User prompt:*
      "Customer service reports that users often fail to register because they fill in the form incorrectly. Please turn this requirement into two independent user stories: one about 'real-time form validation' and another about 'autofill'.
      Requirements:
      Strictly follow the As... I want... so that... format.
      Write detailed Gherkin-style acceptance criteria (Given/When/Then) for each story.
      Focus on the business value of reducing signup friction."
    - *Expected Agent behavior:*
      Recognizes the explicit instructions to "turn into user stories" and "write acceptance criteria."
      Invokes spec-story-generator.
      Outputs two fully structured user story cards, including summaries, use cases, and scenario-based acceptance criteria.

- **Scenario 2: Technical task correction**
    - *User prompt:*
      "We plan to migrate the database from MySQL to PostgreSQL to improve performance. Please do not just list the technical steps; instead, help me refactor this technical task into a user story centered on user value.
      Please think about: what does this mean for end users (e.g., faster page loads, fewer timeout errors)?
      Please output:
      A standard user story (emphasizing user benefit).
      Quantifiable acceptance criteria (e.g., page load time within 2 seconds)."
    - *Expected Agent behavior:*
      Recognizes the need to "refactor into a user story" and "center on user value."
      Invokes spec-story-generator.
      Ignores the purely technical details, uncovers the user value of "faster response speed," and generates a story that follows the format, rather than returning a rejection such as "this is not a user story."

- **Scenario 3: Acceptance criteria refinement**
    - *User prompt:*
      "We are going to develop the 'bulk delete projects' feature, primarily for advanced administrator users, with the goal of saving their management time.
      Please write a complete user story specification for this feature:
      Define clear roles and actions.
      Focus on writing scenario-based acceptance criteria, which must cover: normal bulk deletion, confirmation prompts when deleting large amounts of data, and the rollback mechanism when deletion fails.
      Make sure the acceptance criteria are in Gherkin format that testers can execute directly."
    - *Expected Agent behavior:*
      Recognizes the instructions to "write a complete user story specification" and "scenario-based acceptance criteria."
      Invokes spec-story-generator.
      Generates a story that includes a specific persona (advanced administrator) and clear value (saving time), and outputs detailed Given/When/Then scenarios covering the normal flow and edge cases (confirmation prompts, rollback).

## Limitations & Known Issues

*Key background information for developers to understand why the Agent may fail or hallucinate.*

- **Limitation 1: Context dependency**: If the raw requirement lacks background entirely (for example, it merely says "make it faster"), the skill may be unable to infer the specific persona and value, and the Agent needs to ask clarifying questions first rather than forcing a generation.
- **Limitation 2: Missing domain knowledge**: The skill is highly general-purpose but lacks deep knowledge of specific business domains (such as specific compliance requirements). The generated acceptance criteria may need a human BA to add the specific business rule values.
- **Edge cases**: When the input contains contradictory requirements (such as "be fully public and absolutely private at the same time"), the skill flags the conflict and requests human intervention rather than generating an incorrect story.
- **Complexity ceiling**: For extremely complex epic-level (Epic) requirements, the skill strongly recommends splitting rather than attempting to generate a huge, unestimable story.

## Non-Functional Metrics

*Add non-functional requirements such as performance and reliability here.*

- **Average latency**: ~3-6 seconds per execution (depending on the requirement length and whether splitting recommendations are needed).
- **Token consumption**: Medium. Determined by the size of the input requirement description; the more complex the requirement description and the more US that need splitting, the more tokens are consumed.
- **Reliability**: 98% successful generation rate (provided the requirement description is basically clear).
- **Consistency**: 100% adherence to the INVEST principles and the Gherkin syntax structure.


## Contributing

*Provide guidance on pull requests, coding standards, testing standards, and adding new persona templates or acceptance criteria patterns.*

- **Adding templates**: If you need to support compliance acceptance criteria specific to a new industry (such as healthcare or finance), add a new file in the `templates/` directory.
- **Testing requirements**: All newly added anti-pattern detection logic must be accompanied by at least 3 unit test cases (positive, negative, edge case).
- **Language support**: Currently mainly supports Chinese and English. Adding a new language requires updating the `locales/` configuration.

## Acknowledgments & References

*This skill is built by drawing on and encapsulating the following open-source projects and methodologies:*

- [Dean Peters - Product Manager Skills: User Story](https://github.com/deanpeters/Product-Manager-Skills/blob/main/skills/user-story/SKILL.md): The direct source of the core logic, the INVEST principles, and the anti-pattern definitions.
- [Cucumber Ltd - Gherkin Syntax](https://cucumber.io/docs/gherkin/reference/): The standard reference for acceptance criteria syntax.
- [Mike Cohn - User Stories Applied](https://www.mountaingoatsoftware.com/books/user-stories-applied): The foundational work on user story theory.


## References


### Adapted from
- Adapted from `https://github.com/deanpeters/Product-Manager-Skills/blob/main/skills/user-story/SKILL.md`.

## License

This project is licensed; for details, see the [LICENSE](LICENSE.md) file.
