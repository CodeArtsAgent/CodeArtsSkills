---

name: test-edge-case-analyzer
description: Deeply scan the branch paths of business code, identify and recommend extreme boundary test scenarios that developers easily overlook.
tags: [testing, code-analysis, unit-test, boundary-value]
metadata:
  version: 1.0.0
---

# Boundary Scanner: Extreme Boundary Test Scenario Generator

## 1. Skill Overview

This skill is used to deeply scan the branch paths of business code, automatically identify and recommend extreme boundary test scenarios that are easily overlooked, and generate a structured JSON test report. It helps developers build more robust and comprehensive test cases.

## 2. When to trigger

Scenarios for using this skill include:

- **Before code review**: Before submitting code or creating a PR, analyze the boundary test coverage of key methods
- **Test case design**: When designing comprehensive test cases for complex business logic, discover overlooked boundary scenarios
- **Refactoring risk assessment**: When refactoring code, identify the original boundary conditions and exception handling that may be affected
- **Quality assurance**: After fixing a production problem, verify whether all related boundary conditions are covered
- **Newcomer training**: Help team members understand the potential boundary problems in the code and testing best practices
- **Architecture design review**: Evaluate whether the system design fully considers various boundary conditions and exceptional situations

## 3. Core Capabilities

This skill is based on white-box testing principles and focuses on covering the following test dimensions:

| Test Dimension | Specific Scenario | Test Method | Typical Example |
| :--- | :--- | :--- | :--- |
| **Data boundary** | Extreme values, null values, type errors | Parameter mutation + assert exceptions | When testing `transfer(amount)`, input `0`, `-1`, `MAX_VALUE`, `null`, or a non-numeric string, and verify whether the system throws `IllegalArgumentException`. |
| **Time boundary** | Leap years, daylight saving time, clock rollback | Stub Clock / ZonedDateTime | Verify the accuracy of date calculation logic when crossing a leap year (February 29) or a daylight saving time switch point; simulate a system clock rollback to check whether scheduled tasks are executed repeatedly. |
| **Configuration boundary** | Switches, environment variables, system properties | System.setProperty + cleanup | Dynamically set `System.setProperty("feature.switch", "false")`, verify whether the feature degradation logic takes effect, and clean up the environment after the test. |
| **Serialization boundary** | Missing fields, illegal values, recursive nesting | Deserialization + exception catching | Construct a JSON string with missing key fields and deserialize it, verify whether `JsonParseException` is thrown or a default value is set. |
| **Logic combinations** | Uncovered multi-condition branches | Decision table + coverage tools | For `if (A && B)` logic, construct combinations of `(true, false)` and `(false, true)` to ensure the independent effect of each condition is tested. |
| **Event mechanism** | Whether events are emitted, whether listeners take effect | Mock Listener + CountDownLatch | Use `MockListener` to verify whether a specific operation triggers an `ApplicationEvent`, and use `CountDownLatch` to ensure the asynchronous event is consumed. |
| **Dependency management** | Prototype/Singleton state | Bean retrieval comparison + context isolation | Verify whether the Bean obtained from the container is a singleton (same reference) or a prototype (different references), ensuring state isolation meets expectations. |
| **Concurrency safety** | Shared variables, lock contention | Multi-thread simulation + volatile/Atomic | Start 10 threads to operate `count++` at the same time, verify whether the final result is 10; if it fails, `AtomicInteger` needs to be introduced. |
| **Resource release** | Stream closing, connection leaks | try-with-resources + verifyClosed | After performing file read/write, verify whether the `closed()` method of `FileInputStream` returns `true`, ensuring no resource leak. |

## 4. Usage Guide

### 4.1 Activation Conditions
When the model receives an instruction containing a code analysis requirement, the skill will be activated. The activation statement should contain an explicit boundary test analysis request, for example:
"Please use the extreme boundary test scenario generator to analyze the following code."
"Boundary test analysis: please deeply scan the branch paths of the following code."
"Please generate a structured JSON test report for the following code and identify extreme boundary test scenarios."
"Please analyze the following code and identify potential boundary test scenarios."

### 4.2 Input Parameter Handling
The model needs to extract the following input parameters from the user's prompt:

1. **Code content**: Get the code snippet to be analyzed from the prompt. If not provided, ask the user to add the code content.
2. **Language type**: Identify the code language type from the prompt (Java, Python, JavaScript, Go, etc.). If it cannot be identified, assume Java and provide the corresponding handling logic.
3. **Context information**: Get descriptions of dependency behavior such as Mock objects from the prompt. If not provided, perform a basic boundary analysis and note the impact of the missing context in the results.

When any necessary input parameter cannot be obtained from the prompt, the model should report the missing input items to the user and provide guidance on how to obtain them.

### 4.3 Output Format Specification
The skill will output the analysis results in the following structure and ensure a fully valid JSON format is generated:

#### 4.3.1 JSON Format Validation Requirements
- All numeric values must be complete (e.g., `0.92`, not `0., 92`)
- Special characters in strings must be properly escaped
- Ensure the format of all numeric and string values is consistent
- The format of all array members must be uniform

#### 4.3.2 Output Structure
The skill will output the analysis results in the following structure:

```json
### [Method Name] Boundary Test Analysis Report
{
  "skill_id": "boundary-scan-v1.0.0",
  "timestamp": "2025-04-05T10:30:00Z",
  "target_function": "method_signature",
  "source_file": "file_path:line_number",
  "issues_found": [
    {
      "dimension": "data_boundary|logic_boundary|exception_boundary|performance_edge|system_error",
      "category": "category_name",
      "scenario": "scenario_description",
      "input_values": ["value1", "value2"],
      "expected_behavior": "expected_behavior_description",
      "recommended_test": {
        "method": "test_method_name",
        "code_snippet": "test_code_snippet",
        "test_strategy": "test_strategy_description"
      },
      "confidence": 0.XX,
      "severity": "high|medium|low"
    }
  ],
  "summary": {
    "total_issues": number,
    "high_severity": number,
    "medium_severity": number,
    "low_severity": number,
    "recommendations": [
      "recommendation1",
      "recommendation2"
    ]
  }
}
```

#### 4.3.3 Data Processing Rules
- **Confidence**: The value range must be 0.0-1.0, with two decimal places, e.g., 0.95
- **Severity**: Can only be one of "high", "medium", "low"
- **Numeric values**: Must be valid JSON numbers and must not contain constant names or malformed numbers
- **Code examples**: Must be valid strings, with special characters escaped
- **Input value array**: All values should be simple data types (numbers, strings, booleans)

## 5. Example Output

```json
### CaseReviewService#getCaseReviewRecords Boundary Test Analysis Report
{
  "skill_id": "boundary-scan-v1.0.0",
  "timestamp": "2026-03-19T12:00:00Z",
  "target_function": "getCaseReviewRecords(String caseId, String projectId, int pageNum, int pageSize, String reviewId)",
  "source_file": "com.huawei.cloudtc.v2.review.service.CaseReviewService.java:89",
  "issues_found": [
    {
      "dimension": "data_boundary",
      "category": "null_parameter_validation",
      "scenario": "caseId and projectId are both null and reviewId is empty",
      "input_values": ["null", "null", 1, 10, ""],
      "expected_behavior": "Return ResultInfo with status FAILED and an empty result list",
      "recommended_test": {
        "method": "assertResultStatus",
        "code_snippet": "ResultInfo<CaseReviewEntity> result = caseReviewService.getCaseReviewRecords(null, null, 1, 10, \"\");\nassert CommonStatusEnum.FAILED.getValue() == result.getStatus();",
        "test_strategy": "parameterized"
      },
      "confidence": 0.98,
      "severity": "high"
    }
  ],
  "summary": {
    "total_issues": 1,
    "high_severity": 1,
    "medium_severity": 0,
    "low_severity": 0,
    "recommendations": [
      "Add input validation for negative page numbers",
      "Implement a maximum page size limit to prevent performance problems"
    ]
  }
}
```

## 6. Best Practices

- Before generating test cases, ensure a full understanding of the code logic and business requirements
- Provide a clear description and the exact expected behavior for each boundary scenario
- Prioritize high-severity (low confidence) boundary conditions
- Ensure test cases are repeatable and do not depend on external environment state
- Regularly update the test case library to cover newly discovered boundary cases

**1. Data Boundary Checks**
- **Scenario**: Handling when parameters are null or negative.
- **Risk point**: No null check in the code, which may cause `NullPointerException`.
- **Recommended test case**:
  ```java
  assertThrows(IllegalArgumentException.class, () -> userService.process(null));
