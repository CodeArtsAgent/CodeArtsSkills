<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: test-edge-case-analyzer

[TOC]

## Overview

**test-edge-case-analyzer** is a professional boundary test scenario identification and generation skill. It is used to deeply scan the branch paths of business code, automatically identify and recommend extreme boundary test scenarios that developers easily overlook, and generate a structured, executable JSON test report, helping developers build more robust and comprehensive test cases.

## Features

- **Improve test coverage**: Automatically discover extreme boundary scenarios that are difficult to cover with traditional tests
- **Reduce production bugs**: Improve system stability by discovering and fixing boundary condition problems in advance
- **Improve development efficiency**: Automatically generate test cases and reduce the time cost of manually writing boundary tests
- **Unify testing standards**: Provide a structured boundary test analysis method and report format
- **Enhance code quality**: Improve code robustness through comprehensive boundary test validation

## Prerequisites & Setup

This skill is based on white-box testing principles and covers nine key test dimensions:

| Test Dimension | Specific Scenario | Test Method | Typical Example |
| :--- | :--- | :--- | :--- |
| **Data boundary** | Extreme values, null values, type errors | Parameter mutation + assert exceptions | When testing `transfer(amount)`, input `0`, `-1`, `MAX_VALUE`, `null`, or a non-numeric string |
| **Time boundary** | Leap years, daylight saving time, clock rollback | Stub Clock / ZonedDateTime | Verify the accuracy of date calculation logic when crossing a leap year or a daylight saving time switch point |
| **Configuration boundary** | Switches, environment variables, system properties | System.setProperty + cleanup | Dynamically set feature switches and verify the feature degradation logic |
| **Serialization boundary** | Missing fields, illegal values, recursive nesting | Deserialization + exception catching | Construct JSON with missing fields to verify exception handling during deserialization |
| **Logic combinations** | Uncovered multi-condition branches | Decision table + coverage tools | Ensure all combinations in multi-condition logic are tested |
| **Event mechanism** | Event emission and listening | Mock Listener + CountDownLatch | Verify whether asynchronous events are correctly triggered and consumed |
| **Dependency management** | Prototype/Singleton state | Bean retrieval comparison + isolation validation | Ensure Bean instantiation conforms to the expected singleton or prototype pattern |
| **Concurrency safety** | Shared variables, lock contention | Multi-thread simulation + volatile/Atomic | Simulate concurrent operations to verify thread safety |
| **Resource release** | Stream closing, connection leaks | try-with-resources + verify close | Ensure resources such as files and network connections are correctly released without leaks |

## Trigger Prompts & User Scenarios

### Triggering mode
Directly upload a code snippet in the conversation, or paste the specific class/method code with an additional instruction:
> "Please use the extreme boundary test scenario generator to analyze the following code."
> "Boundary test analysis: please deeply scan the branch paths of the following code."
> "Please generate a structured JSON test report for the following code and identify extreme boundary test scenarios."
> "Please analyze the following code and identify potential boundary test scenarios."

### Input
- **Code language**: Supports mainstream languages such as Java, Python, JavaScript, and Go
- **Code scope**: It is recommended to provide a single complete class or method body for precise contextual analysis
- **Context information**: If the code depends on complex Mock objects, briefly describe the dependency behavior

### Output Specification
The skill outputs the analysis results in a structured JSON format, containing a fully valid JSON format:

```json
### [Method Name] Boundary Test Analysis Report
{
  "skill_id": "boundary-scan-v1.0",
  "timestamp": "2025-04-05T10:30:00Z",
  "target_function": "method_signature",
  "source_file": "file_path:line_number",
  "issues_found": [
    {
      "dimension": "data_boundary|logic|_boundaryexception_boundary|performance_edge|system_error",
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

### Data Processing Rules
- **Confidence**: The value range must be 0.0-1.0, with two decimal places
- **Severity**: Can only be one of "high", "medium", "low"
- **Numeric values**: Must be valid JSON numbers and must not contain constant names
- **Code examples**: Must be valid strings, with special characters correctly escaped
- **Input value array**: All values should be simple data types (numbers, strings, booleans)

## Actual application scenario

### Scenario 1: API parameter validation
Analyze the parameter handling logic of service layer methods and identify extreme parameter values that may cause system exceptions.

**Example output**:
```json
### UserService#processUserRegistration Boundary Test Analysis Report
{
  "skill_id": "boundary-scan-v1.0",
  "timestamp": "2026-03-19T12:00:00Z",
  "target_function": "processUserRegistration(String username, int age, String email)",
  "source_file": "com.example.service.UserService.java:45",
  "issues_found": [
    {
      "dimension": "data_boundary",
      "category": "parameter_validation",
      "scenario": "username is an empty string and age is negative",
      "input_values": ["", -5, "test@example.com"],
      "expected_behavior": "Throw IllegalArgumentException containing the specific parameter error information",
      "recommended_test": {
        "method": "testProcessWithInvalidParameters",
        "code_snippet": "assertThrows(IllegalArgumentException.class, () -> userService.processUserRegistration(\"\", -5, \"test@example.com\"));",
        "test_strategy": "parameterized"
      },
      "confidence": 0.95,
      "severity": "high"
    }
  ],
  "summary": {
    "total_issues": 1,
    "high_severity": 1,
    "medium_severity": 0,
    "low_severity": 0,
    "recommendations": [
      "Add parameter-level validation annotations",
      "Implement a unified parameter validation framework"
    ]
  }
}
```

### Scenario 2: Data processing algorithm boundaries
Analyze the data processing logic, especially the boundary problems in scenarios such as numerical computation and string processing.

### Scenario 3: Financial system precision testing
Identify potential boundary problems such as precision loss and overflow for financial computation scenarios.

### Scenario 4: High-concurrency scenario testing
Identify boundary cases such as race conditions and deadlocks when concurrently accessing resources.

## Best Practice

### 1. Best practices for data boundary checks
- **Scenario**: Test the handling when parameters are extreme values such as null, empty string, or negative numbers
- **Risk point**: No appropriate validation in the code, which may cause NullPointerException or business logic errors
- **Recommended test cases**:
  ```java
  // Test with null parameter
  assertThrows(IllegalArgumentException.class, () -> userService.process(null));

  // Test with negative parameter
  assertThrows(IllegalArgumentException.class, () -> transferService.transfer(-100));

  // Test with empty string parameter
  assertFalse(validationService.isValid(""));
  ```

### 2. Best practices for logic combination testing
- **Scenario**: Test all combinations of complex conditional branches
- **Risk point**: Some combinations in multi-condition logic are not covered by tests
- **Test method**: Use the decision table method to ensure all combinations are tested
  ```java
  // Test all combinations of (A && B)
  assertTrue(validator.check(true, true));  // both conditions satisfied
  assertFalse(validator.check(true, false)); // condition B not satisfied
  assertFalse(validator.check(false, true));  // condition A not satisfied
  assertFalse(validator.check(false, false)); // neither condition satisfied
  ```

### 3. Best practices for performance boundary testing
- **Scenario**: Test the performance under large data volumes and high-frequency calls
- **Risk point**: Large data volumes or high-frequency calls may cause performance degradation or memory problems
- **Test tools**: Use JMH for benchmarking and monitor memory usage

### 4. Best practices for concurrency safety testing
- **Scenario**: Simulate resource contention and state synchronization in a multi-threaded environment
- **Risk point**: Data inconsistency caused by modifying shared variables
- **Test method**:
  ```java
  // Test shared variables with multiple threads
  ExecutorService executor = Executors.newFixedThreadPool(10);
  CountDownLatch latch = new CountDownLatch(100);
  AtomicInteger count = new AtomicInteger(0);

  for (int i = 0; i < 100; i++) {
      executor.execute(() -> {
          count.incrementAndGet();
          latch.countDown();
      });
  }
  latch.await();
  assertEquals(100, count.get());
  ```

## Core advantages

1. **Comprehensive coverage**: Systematically cover nine major categories of boundary scenarios, leaving no blind spots
2. **Automated analysis**: Deeply analyze the code logic structure and automatically identify potential boundary problems
3. **Structured output**: Generate standardized JSON test reports, easy to integrate into CI/CD processes
4. **Practicality-oriented**: The provided test cases can be used directly in the project
5. **Confidence evaluation**: Provide a confidence evaluation for each boundary problem, prioritizing high-risk scenarios

## Practical value in application

### For development teams
- **Improve product quality**: Reduce production environment problems through comprehensive boundary testing
- **Accelerate the development process**: Automatically generate test cases to reduce manual testing work
- **Lower maintenance costs**: Find problems early and reduce later fix costs

### For test teams
- **Expand test coverage**: Discover boundary scenarios that are easily overlooked in traditional tests
- **Improve testing efficiency**: Provide a structured test case generation framework
- **Unify testing standards**: Establish best practices and methodology for boundary testing

### For business systems
- **Enhance system stability**: Improve system robustness through comprehensive boundary testing
- **Ensure data accuracy**: Especially suitable for high-precision scenarios such as finance and data processing
- **Improve user experience**: Reduce system errors caused by extreme conditions

## Version

- **Skill ID**: test-edge-case-analyzer
- **Version**: 1.0.1
- **Tags**: [testing, code-analysis, unit-test, boundary-value]
- **License**: Huawei Internal Source License (HISL V2.0)

## License

This skill is licensed under the Huawei Internal Source License (HISL V2.0), which encourages use, attribution, and contribution of modifications. For detailed license terms, please refer to the LICENSE.md file.

---

Using this skill will help you build more robust and reliable software systems, effectively preventing and solving various problems caused by boundary conditions.
