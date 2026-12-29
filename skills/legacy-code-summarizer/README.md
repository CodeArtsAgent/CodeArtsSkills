<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: legacy-code-summarizer

[TOC]

## Overview
This skill is designed to analyze legacy codebases and generate comprehensive summaries and actionable insights, helping developers quickly understand unfamiliar code structures, runtime logic, and main entry points. It is especially suited for new project onboarding, generating reverse-engineering documentation for undocumented systems, and identifying code improvement opportunities.

## Features
* **Architecture mapping**: Automatically identifies key components, layer relationships, and data flows, and generates a visualized architecture overview diagram.
* **Entry point detection**: For mainstream languages such as Python, Java, and JavaScript/TypeScript, intelligently locates main execution files, API routes, and CLI entry points.
* **Intelligent documentation generation**: Based on the codebase structure, automatically generates comprehensive technical documentation including an executive summary, technology stack list, key workflows, and component descriptions.
* **Improvement recommendation output**: Analyzes code quality and provides specific refactoring recommendations, security patch hints, and modernization plans prioritized by risk.

## Prerequisites & Setup
Before testing or deploying this skill, make sure the following requirements are met:
* **Environment variables**: No special external API keys are required, but if you need to integrate external static analysis tools (such as SonarQube), configure the corresponding key-value pairs in `.env`.
* **Local tools**: The environment where the target codebase resides must have basic command-line tools installed, such as `tree` (for displaying the directory structure), `grep`, and `find`.
* **Dependencies**: This skill mainly relies on the host Agent's shell execution capability. No additional Python/Node package installation is required unless you perform custom extensions.
* **Model Context Protocol (MCP)**: Make sure the host Agent environment supports MCP so that file reading, command execution tool calls, and context sharing are handled correctly.

## Local Testing & Usage
*Explain how a human developer can run and test this skill locally without starting the full Agent framework.*

Since this skill mainly works by executing shell commands and analyzing the output, local testing typically involves simulating the Agent's operations on a specific directory:


## Trigger Prompts & User Scenarios

*Human prompt examples that should trigger the Agent to invoke this skill. This helps maintainers understand the expected user experience.*

- **Scenario 1: New project onboarding / quick ramp-up**
  - *User prompt*: "Generate comprehensive summaries and insights about the legacy codebase to help understand unfamiliar code and get up to speed on the project quickly"
  - *Expected Agent behavior*: The Agent recognizes that the user needs to understand an unfamiliar codebase, invokes the `legacy-code-summarizer` skill, scans the directory structure, identifies entry points, and generates an executive summary that includes an architecture overview and key components.

- **Scenario 2: Documentation completion / system reverse engineering**
  - *User prompt*: "This legacy system has no documentation at all. Please generate technical documentation based on the code, including architecture diagrams, main data flows, and the technology stack used."
  - *Expected Agent behavior*: The Agent invokes this skill, deeply analyzes the code directories, extracts the workflow logic, and outputs detailed descriptions that follow the standard template.

## Input & Output Specification

**Inputs**
*Parameters requested by the skill and passed by the Agent.*
- Natural language specifying the root directory path of the codebase to analyze.
- Natural language specifying the list of languages to analyze (e.g., `["python", "java"]`). If empty, automatic detection is used.
- Natural language specifying the output format (`"markdown"`, `"json"`). Defaults to `"markdown"`.

**Outputs**
- A functional description of the project code.
- An architecture diagram.
- A data flow diagram.


## Limitations & Known Issues

*Key background information for developers to understand why the Agent may fail or hallucinate.*

- **Limitation 1: Codebase size**: For extremely large monorepos (>100k lines of code), a full scan may time out. It is recommended to analyze core subdirectories first, or process the code in chunks.
- **Limitation 2: Dynamic language features**: For language features that heavily rely on runtime dynamic imports, reflection, or complex macros (such as certain Python metaprogramming or Java annotation processing), static scanning may fail to accurately identify all entry points or dependencies.
- **Edge cases**: If the project lacks a standard directory structure (for example, all code sits in the root directory with no `src` layering), the generated architecture diagram may not be clear enough and may require manual adjustment.

## Non-Functional Metrics

*Add non-functional requirements such as performance and reliability here.*

- **Average latency**: ~10-20 seconds per execution, depending mainly on the codebase size and the execution time of the `tree`/`grep` commands.
- **Token consumption**: Medium to high. The input is mainly a file list and key code snippets, and the output is a lengthy Markdown report; each execution is expected to consume ~2000-4000 tokens.
- **Reliability**: 90% success rate. The main causes of failure are usually insufficient permissions or a nonexistent target path.


## Contributing

- **Testing standards**: When submitting support for a new language, you must provide a minimal example project (Fixture) that includes typical entry points and directory structures, to verify that the skill can correctly generate summaries.
- **Documentation updates**: If you modify the template structure of the summary report, please also update the example output in `Overview`.

## Acknowledgments & References

*This skill is built by drawing on and encapsulating the following open-source projects and ideas:*

- **Software Engineering Best Practices**: Draws on general industry practices for modernizing legacy applications (Modernizing Legacy Applications).
- **Codebase Survey Techniques**: Draws on the commonly used "codebase survey" command sets in the open-source community (such as combinations of `tree` and `grep`).
- **Documentation Generation Tools**: Inspired by various automatic documentation generators (such as Sphinx, Javadoc), but focused on reverse-engineering summaries of high-level architecture and business logic.

## License

This project is licensed; for details, see the [LICENSE](LICENSE.md) file.
