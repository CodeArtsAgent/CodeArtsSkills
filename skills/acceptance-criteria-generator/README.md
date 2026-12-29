# Skill Name: acceptance-criteria-generator

[TOC]

## Overview
This skill plays the role of **Criteria Architect**, applying the **Feature Mapping** and **Example Mapping** methodologies to turn high-level requirements (user tasks, PRDs, feature backbones) into strict, executable **Gherkin** (Given/When/Then) acceptance criteria. Before generating production-grade specifications, it proactively performs a **Discovery Phase** to clarify business rules, edge cases, and constraints, ensuring that the generated scenarios cover the happy path, the sad path, and permission tests.

## Features
* **Intelligent discovery workflow**: Automatically scans the input for logical gaps (such as permissions, boundaries, error states), and pauses before generation to ask high-value clarifying questions or state explicit assumptions.
* **Rule-first generation**: Identifies business rules and constraints (blue cards) before generating concrete examples/scenarios (green cards), ensuring logical completeness.
* **Comprehensive scenario coverage**: Generates Gherkin scenarios covering **happy paths**, **sad paths** (error handling), **edge cases**, **boundary conditions**, and **negative permission** tests.
* **Implementation-agnostic output**: Enforces strict behavioral descriptions, filtering out UI implementation details (such as "click button") and internal code structure (such as class names).
* **Concrete data enforcement**: Replaces abstract terms with concrete data values (such as "user 'Alice'", "$50.00"), making scenarios clear and testable.

## Prerequisites & Setup
Before testing or deploying this skill, make sure the following requirements are met:
* **Environment variables**: Strictly no logical configuration is required.
* **Local tools**: No external binaries are required. Depends on the large language model reasoning capability of the host agent framework.
* **Dependencies**: None.
* **Model Context Protocol (MCP)**: Make sure the host agent supports multi-turn conversation state management so that the **Discovery Phase** (stop and wait for user input) is handled correctly.
* **Input format**: The input is best as structured Markdown (user tasks, feature backbones, or PRD snippets) for the best parsing results.

## Local Testing & Usage
*Explain how a human developer can run and test this skill locally without starting the full agent framework.*

Since this is a large-language-model-based skill, local testing involves simulating an agent prompt with specific inputs.

**Manual test case:**
1. Provide the raw user story: "As a user, I want to reset my password."
2. Verify that the skill pauses and asks questions about token expiry, email format validation, and old password reuse rules.
3. Provide the answers.
4. Verify that the output follows strict Gherkin syntax and covers the sad path of "invalid token."

## Trigger Prompts & User Scenarios

*Human prompt examples that may trigger the agent to invoke this skill. This helps maintainers understand the expected user experience.*
- **Scenario 1: Refining a feature backbone (Targeted Refactoring)**
  - *User prompt*:
    "We want to refine the feature backbone for the 'new user registration' feature. The current draft has settled the basic flow, but the QA team reports a lack of specific test scenarios for the password complexity policy, email uniqueness validation, and account lockout mechanism.
    Adopt a rule-first (Rule-First) approach and first lay out all implicit validation constraints and permission rules.
    If there is any ambiguity about the details of the password strength algorithm or the retry lockout threshold, first list the discovery questions for me to confirm.
    After confirmation, please generate detailed Gherkin scenarios, which must include specific negative test cases (such as weak passwords, existing emails, SQL injection attempts) and boundary value tests.
    Current backbone snippet: 'User enters email and password -> system validates -> account is created.'"
  - *Expected agent behavior*: The agent uses this skill to generate detailed negative scenarios and boundary tests.
- **Scenario 2: Clarifying vague requirements**
  - *User prompt*:
    "In our PRD for the 'checkout payment' feature, the definition of 'payment failure' is very vague; it only says 'handle the error.' This causes development and testing to handle timeouts, insufficient balance, gateway declines, and similar cases inconsistently.
    Goal: I need you, as the Criteria Architect, to help me formalize these vague business rules into executable acceptance criteria.
    Step requirements:
    Start the discovery phase: list all possible payment failure modes (such as third-party gateway timeout, credit card declined, risk control interception), and ask what state the system should maintain in each case (keep the order or cancel it?) and what prompt message the user sees.
    Generate the criteria: after I clarify, produce Gherkin scenarios covering all sad paths (Sad Paths). Focus on describing the state transitions (for example, the order changes from 'pending payment' to 'payment failed' rather than 'cancelled').
    Please make sure the scenarios are implementation-agnostic; do not mention specific API names or button clicks, and describe only the business behavior."
  - *Expected agent behavior*: The agent runs the discovery phase, lists the specific failure modes (timeout, insufficient funds, gateway error) for the user to confirm, and then generates the "sad path" Gherkin.

## Limitations & Known Issues

*Key background that developers need in order to understand why the agent may fail or hallucinate when using this tool.*

- **Limitation 1: Context dependency**: The quality of the generated rules depends heavily on the clarity of the input. Vague input leads to more discovery questions or broader assumptions.
- **Limitation 2: No execution capability**: This skill generates *specifications* (text), not executable code. It does not run tests against a real system.
- **Limitation 3: Token limits**: Extremely large PRDs may require the agent to chunk them before processing, because the skill analyzes each task individually for in-depth discovery.
- **Edge cases**: If the user explicitly says "skip the questions" without providing details, the skill must generate scenarios based on general industry standards, which may not match specific business nuances.

## Non-Functional Metrics

*Add non-functional requirements such as performance and reliability here.*

- **Average latency**: About 10-20 seconds per task (longer due to the reasoning required for discovery and rule mapping).
- **Token consumption**: High. Expect ~2000+ prompt tokens per comprehensive user task (for the reasoning chain) and ~1500+ completion tokens.
- **Reliability**: 98% Gherkin syntax compliance rate; 90% success rate in identifying at least one key edge case per task.


## Contributing

*Provide guidelines on pull requests, code checks, testing standards, and adding new languages or refactoring patterns to the internal logic.*

- **Gherkin standards**: All new scenarios must comply with Gherkin syntax.
- **Discovery logic**: When adding new question templates, make sure they map to specific *structural* gaps (such as missing concurrency rules) rather than cosmetic preferences.
- **Testing**: When adding test cases, cover various types of ambiguity (missing permissions, undefined boundaries).
- **Language support**: Currently optimized for English Gherkin. Contributions of localized Gherkin keywords (for example, Chinese: Given/When/Then) should be added to the formatting layer.

## Acknowledgments & References

*This skill is built by adapting and encapsulating the following methodologies and open-source concepts:*

- **Example Mapping**: A concept proposed by Matt Wynne (Cucumber Ltd) for breaking stories down into rules and examples.
- **Feature Mapping**: Adapted from domain-driven design (DDD) practices, used to align technical specifications with the business domain.
- **Skills-4-SE**: The overall architecture is inspired by the systematic approach to software engineering skills in the [Skills-4-SE repository](https://github.com/ArabelaTso/Skills-4-SE).
- **Gherkin language**: The specification is based on the official [Cucumber Gherkin reference](https://cucumber.io/docs/gherkin/reference/).

## License

This project is licensed; for details, see the [LICENSE](LICENSE.md) file.
