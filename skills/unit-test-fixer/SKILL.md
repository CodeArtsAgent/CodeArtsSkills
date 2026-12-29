---
name: unit-test-fixer
description: "Unit test fixing skill. When the user mentions any unit test related issue, this skill MUST be triggered immediately. Includes: unit tests, test cases, test failures, tests not passing, null pointer (NPE), assertion failures (expected but was), junit/gtest/testng errors, Mock errors, test timeouts, compilation errors, fixing unit tests, help look at the tests, test case failures, test assertion failures, assertion condition verification failures. Keywords: test, unit test, ut, junit, testng, gtest, test case, assertion, NPE, null pointer, fix."
metadata:
  version: 1.0.0
  supported_frameworks:
    - gtest
    - junit
    - junit5
    - testng
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Unit Test Fixing Skill

This skill automatically diagnoses and fixes common unit test failures. It handles patterns including assertion failures, null pointer dereferences, Mock configuration errors, and test infrastructure configuration issues.

## Common Failure Patterns

### Pattern 1: Null Pointers in Test Setup

**Symptoms**:
- Test crashes, program terminates abnormally (memory access error)
- Null pointer check fails: `expected: ptr != nullptr`
- Use-after-free detected

**Root cause**: Mock or test data is not properly initialized.

**Fix pattern**:
1. Add appropriate null pointer checks in the test setup
2. Initialize Mock objects before use
3. Add appropriate cleanup in TearDown

### Pattern 2: Assertion Failures

**Symptoms**:
- `expected: actual value == expected value`
- `expected: actual value != nullptr`
- `expected: actual value >= 0`

**Root cause**: The test assertion does not match the actual behavior, or the test setup is incorrect.

**Fix pattern**:
1. Verify that the test expectation matches the actual API behavior
2. Check that the test setup provides the correct input
3. Look at the actual implementation to obtain the expected value

### Pattern 3: Mock Function Not Called

**Symptoms**:
- `Mock function called more times than expected`
- `Expected call not received`
- `Mock function was never called`

**Root cause**: The test does not trigger the expected code path.

**Fix pattern**:
1. Verify whether the method under test calls the Mock
2. Check that the Mock expectations are set correctly
3. Ensure the test triggers the callback/event

### Pattern 4: Dependency Injection Failure

**Symptoms**:
- Constructor throws an exception
- Dependency injection fails

**Root cause**: The external service or object that the test depends on cannot be created.

**Fix pattern**:
1. Create Mock objects for the dependencies
2. Use dependency injection in the test
3. Provide test-specific implementations

### Pattern 5: Lifecycle Callback Test Failure

**Symptoms**:
- Tests of component lifecycle methods fail
- Callbacks are not triggered correctly

**Root cause**: The lifecycle method behavior does not match the test expectations.

**Fix pattern**:
1. Look at the lifecycle method implementation
2. Check whether the property values are set correctly
3. Verify whether the callbacks are triggered correctly

### Pattern 6: Memory Leaks in Tests

**Symptoms**:
- `Memory leak detected`
- Valgrind/ASan reports leaks
- Test causes a use-after-free

**Root cause**: The test does not properly clean up allocated resources.

**Fix pattern**:
1. Add appropriate cleanup in TearDown
2. Use smart pointers instead of raw pointers
3. Verify the Mock cleanup

### Pattern 7: Race Conditions in Asynchronous Tests

**Symptoms**:
- The test sometimes passes and sometimes fails
- `Thread sanitizer: data race`
- Callback is never triggered

**Root cause**: The test does not wait for the asynchronous operation to complete.

**Fix pattern**:
1. Add appropriate synchronization (wait, latch)
2. Use a Mock scheduler to control timing
3. Add timeouts for asynchronous operations

### Pattern 8: Permission Denied / File Not Found

**Symptoms**:
- `Permission denied` when accessing test resources
- Test data file `not found`
- Resource loading failure

**Root cause**: Incorrect test resource paths or permission issues.

**Fix pattern**:
1. Check the resource file paths relative to the test executable
2. Verify that resource files are included in the build
3. Set the correct working directory for the test

### Pattern 9: Java JUnit Assertion Failures

**Symptoms**:
- `expected: <value> but was: <value>`
- `AssertionError`
- `java.lang.AssertionError`

**Root cause**: The JUnit test assertion does not match the actual behavior.

**Fix pattern**:
1. Check the actual parameter order of assertEquals
2. Verify the expected value and the actual return value
3. Check the test data initialization

### Pattern 10: Java Null Pointer Exceptions

**Symptoms**:
- `java.lang.NullPointerException`
- Test crashes

**Root cause**: The Java object is not properly initialized or is null.

**Fix pattern**:
1. Initialize objects in the @Before method
2. Add null checks
3. Use the Mockito @Mock annotation

### Pattern 11: JUnit @Before/@After Failures

**Symptoms**:
- `@Before method execution failed`
- `setUp() failed`
- `@After method execution failed`

**Root cause**: The test initialization or cleanup code throws an exception.

**Fix pattern**:
1. Check the code in the @Before method
2. Ensure exceptions are handled correctly
3. Verify the resource cleanup logic

## Skill Implementation

The skill performs automatic diagnosis in the following ways:

### 1. Test Output Analysis
- Parse test framework output
- Extract failure messages and stack traces
- Identify failing test names and locations

### 2. Build Log Analysis
```python
# Sample patterns from error_patterns.json
PATTERNS = {
    "null_pointer": r"expected:.*!=.*nullptr.*actual:.*nullptr",
    "assertion_failure": r"expected: (.*) actual: (.*)",
    "mock_not_called": r"Mock function.*not called",
    "segmentation_fault": r"program crash|memory access error",
}
```

### 3. Source Code Analysis
- Analyze common issues in the test code
- Check Mock setup and expectations
- Verify test initialization

### 4. Fix Generation
Based on the detected patterns:

- **Null pointer**: Add null pointer checks, initialize the Mock
- **Assertion failure**: Fix the test expectation or the implementation
- **Mock error**: Fix the Mock setup or the code path
- **Dependency injection failure**: Fix the dependency injection
- **Memory issue**: Add appropriate cleanup
- **Async issue**: Add appropriate synchronization

## Usage Instructions

Users can use this skill for unit test fixing by triggering skill keywords, and the skill will automatically analyze and match the corresponding error pattern.

## File Structure

```
skills/internal/unit-test-fixer/
├── SKILL.md                 # This file
├── README.md                # Documentation
├── templates/
│   ├── null_pointer_fix.patch
│   ├── assertion_fix.patch
│   └── mock_fix.patch
├── patterns/
│   └── error_patterns.json  # Error pattern definitions
└── tests/
    ├── __init__.py
    └── test_diagnose.py     # Unit tests
```
```

## Error Resolution Flow

1. **Collect data**: Test output, logs, source files
2. **Pattern matching**: Use error_patterns.json to identify the failure category
3. **Root cause analysis**: Determine the exact location of the problem
4. **Fix generation**: Use templates to create the appropriate patch
5. **Verification**: Verify whether the fix works by running the tests

## Common Fix Templates

### Null Pointer Fix
```cpp
// Before fix
void TestFixture::SetUp() {
    // Missing initialization
}

// After fix
void TestFixture::SetUp() {
    mockPtr_ = new MockClass();
    ASSERT_NE(mockPtr_, nullptr);
}
```

### Mock Setup Fix
```cpp
// Before fix
EXPECT_CALL(*mock_, Method(_)).Times(0);  // Wrong expectation

// After fix
EXPECT_CALL(*mock_, Method(_)).Times(1);  // Correct expectation
```

### Assertion Fix
```cpp
// Before fix
EXPECT_EQ(result, 100);  // Wrong expectation

// After fix
// Check the actual return value and adjust the expectation
EXPECT_EQ(result, 50);  // Correct expectation based on the implementation
```

### Async Test Fix
```cpp
// Before fix
TEST_F(AsyncTest, TestCallback) {
    component->SetCallback(callback);
    // Missing wait - the test may finish before the callback is triggered
}

// After fix
TEST_F(AsyncTest, TestCallback) {
    std::promise<void> promise;
    std::future<void> future = promise.get_future();

    auto callback = [&promise](...) {
        promise.set_value();
    };

    component->SetCallback(callback);

    // Wait for the callback and set a timeout
    EXPECT_EQ(std::future_status::ready, future.wait_for(std::chrono::seconds(1)));
}
```

## Best Practices

1. **Always check the test output**: Read the complete test output to understand the reason for the failure
2. **Verify the test expectations**: Ensure the test expectations match the actual implementation
3. **Set up Mocks correctly**: Set up Mocks correctly before each test
4. **Add cleanup in TearDown**: Ensure appropriate resource cleanup
5. **Test after fixing**: Always rebuild and run the tests to verify the fix works

## Supported Patterns

The skill supports the following error patterns (defined in `patterns/error_patterns.json`):

1. **null_pointer**: Detects null pointer dereference errors in tests
2. **assertion_failure**: Detects assertion failures
3. **mock_not_called**: Detects Mock functions that are not called
4. **mock_called_wrong_times**: Detects incorrect Mock call counts
5. **segmentation_fault**: Detects program crashes (memory access errors) in tests
6. **test_fixture_failure**: Detects dependency injection failures
7. **memory_leak**: Detects memory leaks in tests
8. **async_timeout**: Detects asynchronous operation timeouts
9. **permission_denied**: Detects file/resource access errors
10. **input_mode_required**: Detects situations where the user needs to enter text or add files to the chat

## Limitations

- Cannot fix complex test logic errors that require deep domain knowledge
- Requires clear error patterns in the test output
- Edge cases may require manual review
- Focuses on unit test failures (not integration tests or UI tests)

## Contributing

Add new patterns to `patterns/error_patterns.json`:

```json
{
  "pattern_name": {
    "regex": "error pattern",
    "category": "null_pointer|assertion|mock|fixture|async",
    "fix_template": "template_name",
    "severity": "high|medium|low"
  }
}
```

Update the fix templates in the `templates/` directory as needed.
