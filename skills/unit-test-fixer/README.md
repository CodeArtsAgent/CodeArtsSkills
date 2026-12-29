# Skill Name: Unit Test Fixer

[TOC]

## Overview
*This skill automatically diagnoses and fixes common unit test failures. It analyzes test output, logs, and source code to detect common failure patterns and suggest appropriate fixes.*

## Features
* *Automatic problem detection: analyze test output and logs to detect common error patterns*
* *Fix generation: suggest appropriate fixes based on the detected problems*
* *Multi-pattern support: handle various test failure scenarios, including null pointer issues, assertion failures, Mock errors, etc.*
* *Multi-framework support: support C++ GTest and Java JUnit/JUnit5/TestNG*
* *Integration: work together with other skills such as tdd*

## Supported Frameworks
* **C++**: Google Test (gtest)
* **Java**: JUnit 4, JUnit 5, TestNG

## Prerequisites & Setup
Before this skill can be tested or deployed, ensure the following requirements are met:
* **Environment Variables:** *No special environment variable requirements*
* **Local Tools:** *Python 3.7+*
* **Dependencies:**
  * **patterns/error_patterns.json** - Error pattern definition file containing all supported regular expression matching patterns
* **Model Context Protocol (MCP):** *No MCP requirements*

## Local Testing & Usage
*Explain how a human developer can run and test the skill locally without needing to spin up the full agent framework.*

### Usage

This skill is automatically triggered through the code framework, and no script needs to be manually invoked. When the user raises a unit test related issue, the skill will automatically analyze and fix it.

### Output Description

After execution, the following information is output:

1. **Project type**: Java Maven / C++ GTest
2. **Test output**: The path of the analyzed test output file
3. **Diagnosis results**: The list of detected problems
   - Problem pattern name
   - Category
   - Severity
   - Context
   - Test name (if applicable)
   - Expected value / actual value (for assertion failures)
4. **Fix suggestions** (when using `--generate-fix`):
   - description: A brief description of the fix
   - files_to_modify: The list of file paths suggested for modification
   - steps: The list of specific fix steps

**Example output**:
```
Project type: Java Maven
Analyzing test output: target/surefire-reports/TEST-com.example.MyTest.xml
Analyzing build log: build.log

Detected 1 unit test problem:
Project type: Java Maven
================================================================================

1. Junit Assertion Failure
   category: assertion
   severity: high
   context: expected:<100> but was:<200>...
   test: com.example.MyTest.testMethod
   expected: 100
   actual: 200

================================================================================

Suggested fix:
junit_assertion_failure:
  Fix JUnit assertion failure: expected 100, actual 200
  Files to modify: src/test/java/com/example/MyTest.java
  Steps:
    1. Verify the expected value: 100
    2. Check the parameter order of assertEquals
    3. Check the actual implementation to obtain the correct value
    4. Fix the test expectation or fix the implementation
```

## When to Use This Skill

Use this skill when encountering unit test failures, especially:

- Assertion failures: `expected: actual value == expected value` / `expected: <value> but was: <value>`
- Null pointer dereferences: program crash / `NullPointerException`
- Mock configuration errors: `Mock function called more times than expected`
- Test infrastructure issues: `dependency injection failure` / `@Before method failure`
- Java compilation errors: `cannot find symbol` / `package does not exist`

## Trigger Prompts & User Scenarios

*Examples of human prompts that should trigger the agent to invoke this skill. This helps maintainers understand the intended UX.*

### Trigger Rules

**When the user expresses any of the following intentions, this skill MUST be triggered immediately:**

1. **Directly request to fix tests**
   - "fix the unit test", "fix the test", "the test won't run", "the test crashed"
   - "help me look at the test", "what's wrong with the test"
   - "fix the unit test", "test case failed", "test assertion failed"
   - "fix the error in the test code", "the test case execution failed"
   - "assertion condition verification failed", "fix the UT", "fix the test case"

2. **Ask about test problems**
   - "why doesn't the test work", "what's wrong with the test"
   - "what to do about the test error", "how to solve the test"

3. **Mention specific error messages**
   - Anything containing "test failure/error/crash/not passing"
   - Anything containing "null pointer/NPE/NullPointer/assertion/expected but was"
   - Anything containing "junit/gtest/testng" + "failure/error"

4. **Short commands**
   - "test", "NPE", "test crash"

### Core Trigger Words (trigger when any appears)

```
test | unit test | test case | UT | unit test
test failure | test crash | test not passing | test error | test crash
fix test | help me look at the test | how to handle the test | what to do | test case
null pointer | NPE | NullPointerException | expected but was
junit | gtest | testng | assertion | mock
fix unit test | test case failed | test assertion failed | fix the error in the test code
test case execution failed | assertion condition verification failed | UT fix | fix the test case
```

### Trigger Scenario Quick Reference

| Scenario | Example user expressions |
|------|-------------|
| Null pointer | "NPE", "null pointer exception", "throws NPE" |
| Assertion failure | "expected but was", "assertion failed" |
| Framework error | "junit test failure", "gtest error" |
| Fix unit test | "fix the unit test" |
| Test case failed | "test case failed" |
| Test assertion failed | "test assertion failed", "assertion condition verification failed" |
| Fix test code | "fix the error in the test code" |

### Important Tips

- **Trigger directly, do not ask**: When any of the above keywords is detected, trigger this skill immediately
- **Better to over-trigger than miss**: Trigger even when unsure, and let the user confirm
- **Ignore the expression style**: Colloquial expressions, abbreviations, typos, etc. should all be recognized

## Input & Output Specification

**Input mode: No explicit input required**

This skill works through automatic detection and does not require the user to explicitly provide input:

- Automatically detect the project type (Java Maven / C++ GTest)
- Automatically find the test output file (Maven: `target/surefire-reports/TEST-*.xml`, GTest: `test_output.xml`)
- Automatically find the build log

**Output: Diagnosis results**

Output directly to the terminal:
- The number and details of detected problems
- The category, severity, and context of each problem
- Test names and expected/actual values (for assertion failures)
- Suggested fix steps

**Format returned to the Agent**

After the skill executes, the Agent can parse the following information from the terminal output:
- `detected_issues`: The list of problems (pattern, category, severity, test name)
- `fix_suggestions`: Fix suggestions (description, files to modify, fix steps)

## Limitations & Known Issues

*Crucial context for developers to understand why an agent might fail or hallucinate when using this tool.*

- **Limitation 1:** *Cannot fix complex test logic errors that require deep domain knowledge*
- **Limitation 2:** *Requires clear error patterns in the test output*
- **Edge Case:** *Edge cases may require manual review*

## Non-Functional Metrics

*Add non-functinal requirements here for performance, reliability etc.*

- **Average Latency:** *~2-5 seconds, depending on the test output size*
- **Token Consumption:** *Medium. Approximately 500-1000 tokens per execution*
- **Reliability:** *90% success pattern recognition rate*

## Supported Patterns

### GTest (C++) Patterns
| Pattern | Category | Severity | Description |
|---------|----------|----------|-------------|
| null_pointer | Null Pointer | High | Null pointer dereference |
| assertion_failure | Assertion | High | Assertion failure |
| mock_not_called | Mock | High | Mock function not called |
| mock_called_wrong_times | Mock | High | Incorrect Mock call count |
| segmentation_fault | Null Pointer | Critical | Program crash (memory access error) |
| test_fixture_failure | Fixture | High | Fixture setup failure |
| memory_leak | Memory | High | Memory leak detected |
| async_timeout | Async | Medium | Asynchronous operation timeout |
| permission_denied | Resource | Medium | Permission denied |

### JUnit (Java) Patterns
| Pattern | Category | Severity | Description |
|---------|----------|----------|-------------|
| junit_assertion_failure | Assertion | High | JUnit assertion failure |
| junit_null_pointer | Null Pointer | High | NullPointerException |
| junit_exception | Exception | High | Java exception |
| junit_before | Fixture | High | @Before method failure |
| junit_after | Fixture | High | @After method failure |
| junit_timeout | Async | Medium | Test timeout |
| junit_compile_error | Compilation | High | Java compilation error |

## Packaging Instructions

*To bundle this skill for the agent (which automatically ignores this documentation and focuses only on the code and schema), run:*

Bash

```bash
# Run the skill tests
python test_skill.py
```

## Contributing

*Provide guidelines for pull requests, linting, testing standards, and adding new languages or refactoring patterns to the internal logic.*

### Adding New Patterns

1. Add the pattern to `patterns/error_patterns.json`
2. Add the fix template to the `templates/` directory

## Acknowledgments & References

*This skill was built by adapting and wrapping the following open-source projects:*

- GTest documentation: Analysis of test failures in the Google Test framework
- Common unit test anti-patterns: Common errors in test code

## License

This project is licensed, please see the [LICENSE](LICENSE.md) file for details.
