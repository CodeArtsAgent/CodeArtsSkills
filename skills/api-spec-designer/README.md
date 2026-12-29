<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: API Spec Designer

[TOC]

## Overview
This skill automatically generates Swagger YAML files that conform to the Huawei API Designer specification based on user requirements. Use it when the user needs to create REST API definitions, including (1) generating YAML files from natural-language API requirement descriptions, (2) generating specification-conformant API definitions by referencing existing examples, and (3) ensuring the generated YAML contains all required Huawei extension fields and SLA metrics.

## Features
* **YAML generation from natural language**: Generates YAML files from scratch based on natural-language API requirement descriptions
* **API generation from example references**: Quickly generates Huawei-specification-conformant API definitions by referencing existing API examples
* **RESTful design**: Supports RESTful API design and Swagger YAML format output
* **Consistency check**: After generating the YAML, supports deciding whether to perform a consistency check on the YAML based on the user's choice

## Prerequisites and Setup
Before testing or deploying this skill, ensure the following requirements are met:
* **Python environment (optional):** Requires Python 3.8+ (run the command `pip install -r requirements.txt`)
* **Swagger/OpenAPI knowledge:** Basic understanding of REST API design and the Swagger specification
* **Model Context Protocol (MCP) (optional):** Ensure the host agent environment supports MCP for tool execution and context sharing
* **Huawei Cloud documentation:** Access to the Huawei Cloud API Designer documentation and specification

## Trigger Prompts and Usage Scenarios

*The following are examples of human prompts that should trigger the agent to invoke this skill. This helps maintainers understand the expected user experience.*

- **Scenario 1: Create a basic user API**
  - *User prompt*: "I want to create a RESTful API for user management, including user registration, login, and query functions"
  - *Expected agent behavior*: The Agent extracts the API requirement description and invokes this skill to generate a Swagger YAML file conforming to the Huawei specification
- **Scenario 2: E-commerce order API design**
  - *User prompt*: "Help me design an order management API for an e-commerce platform that supports order creation, payment, cancellation, and query"
  - *Expected agent behavior*: The Agent triggers this skill to use complex API parameters and Huawei SLA metrics
- **Scenario 3: Example-based API modification**
  - *User prompt*: "Refer to this user API example and help us design a product management API that requires similar CRUD operations"
  - *Expected agent behavior*: The Agent reads the example file and invokes this skill to generate a product management API with a similar structure

## Input and Output Specification

**Input (parameters provided by the agent)**

*Parameters are requested by the skill and passed by the agent.*

**Output (payload returned to the agent)**

*The agent returns a standardized, OpenAPI-specification-conformant YAML file to the context*

## Limitations and Known Issues

*Key context developers need to understand why the agent may fail or hallucinate.*

- **Limitation 1: Compute limits**: This skill cannot handle overly large API collections at once and requires batch processing
- **Limitation 2: Context limits**: The skill must complete API design within a limited number of tokens, so complex business logic may not be fully expressed
- **Edge cases**: Ambiguous requirement descriptions may cause the generated API design to differ from the user's expectations

## Non-Functional Metrics

*Add non-functional requirements such as performance and reliability here.*

- **Average latency**: ~15-25 seconds per API design, highly dependent on API complexity
- **Token consumption**: High. Each standard execution is expected to use about 20000 prompt tokens and 25000 completion tokens
- **Reliability**: 90% successful API design generation rate

## Packaging Instructions

*To bind this skill to an agent (which automatically ignores documentation and focuses only on code and schemas), run:*

Bash

```bash
[Insert your build script command here, e.g., make build-agent-package]
```

## Contributing

*Provides guidelines for generating OpenAPI-specification-conformant YAML interface documentation.*

## Acknowledgements and References

*This skill was built by adapting and packaging the following open-source projects:*

- [Huawei API Designer Specification](https://developer.huaweicloud.com/): The official specification and best practices for Huawei Cloud API design
- [Swagger/OpenAPI](https://swagger.io/): The open-source standard for API documentation and specifications

## License

This project is licensed; see the [LICENSE](LICENSE.md) file for details.
