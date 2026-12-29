---
name: java-ut-generator
description: Java unit test auto-generation skill based on Huawei testing practices, used when the user mentions Huawei test shift-left practice analysis, defensive testing, Git change modifications, incremental testing, or supplementing test cases.
argument-hint: Java file path, class name, method name, or project directory path
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
compatibility:
  required_tools:
    - Bash
    - Glob
    - Grep
    - Read
    - Write
metadata:
  version: 1.0.0
  category: testing
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei-style Java Incremental Code Analysis and Unit Test Auto-Completion

## Overview

This skill provides Java code incremental analysis and unit test auto-generation capabilities based on Huawei's core testing practices. Compared with common industry methods, Huawei practices differ significantly in the following aspects:

### Core Differences Between Huawei and Industry Methods

| Dimension | Common Industry Method | Huawei Core Practice |
|------|-------------|-------------|
| **Test Timing** | Write tests after coding is complete | **Test shift-left**: design tests synchronously during the coding stage |
| **Test Focus** | Happy Path first | **Defensive testing**: exception paths and boundary conditions first |
| **Coverage Target** | Line coverage 70-80% | **Multi-dimensional coverage**: line coverage + branch coverage + MC/DC coverage |
| **Test Design** | Design tests based on functionality | **Design for testability**: consider test requirements during the design stage |
| **Mock Strategy** | Mock external dependencies as needed | **Layered Mock**: differentiated Mock strategies by architectural layer |
| **Test Naming** | Semantic naming | **Huawei naming convention**: unified format for traceability |
| **Incremental Analysis** | Based on Git diff | **Change impact analysis**: analyze the transitive impact of changes |

---

## Detailed Explanation of Huawei Core Practices

### Practice 1: Test Shift-Left

**Industry Method**: Write unit tests to verify functionality after feature development is complete.

**Huawei Practice**:
- Design test cases synchronously during the coding stage
- Test design is a mandatory check item for code review
- Incremental test coverage checks must pass before committing code

**Implementation Approach**:
```
Step 1: Identify test requirements synchronously when analyzing code changes
Step 2: Automatically generate test skeletons before code is committed
Step 3: Enforce checks on test coverage of newly added code
```

**Huawei Specification Requirements**:
- Every newly added public method must have a corresponding test method
- Modified methods must have their test cases updated or added
- Test code and business code are committed together

---

### Practice 2: Defensive Testing

**Industry Method**: Test normal business flows (Happy Path) first, and supplement exception scenarios as needed.

**Huawei Practice**:
- **Exception paths first**: test exceptions and boundaries first, then test normal flows
- **Comprehensive boundary coverage**: systematically identify all boundary conditions
- **Fault injection testing**: actively inject faults to verify system robustness

**Huawei Boundary Condition Checklist**:

```
□ null parameter test
□ Empty collection test
□ Boundary value test (0, -1, MAX_VALUE, MIN_VALUE)
□ String boundaries (empty string, blank string, overly long string)
□ Concurrency boundaries (multi-threaded access)
□ Resource boundaries (insufficient memory, connection timeout)
□ Business boundaries (state machine boundaries, permission boundaries)
```

**Test Generation Order (Huawei Specification)**:
```
1. Exception scenario tests (highest priority)
2. Boundary condition tests
3. Normal business flow tests
4. Performance/stress tests (if needed)
```

---

### Practice 3: Multi-Dimensional Coverage Requirements

**Industry Method**: Use line coverage as the primary metric, targeting 70-80%.

**Huawei Practice**: Multi-dimensional coverage requirements, each with an explicit target:

| Coverage Type | Industry Target | Huawei Target | Description |
|-----------|---------|---------|------|
| Line coverage | 70-80% | ≥85% | Each line of code is executed at least once |
| Branch coverage | 60-70% | ≥80% | Both true/false of each branch must be covered |
| Method coverage | 80-90% | ≥95% | Each public method must be tested |
| MC/DC coverage | Not required | ≥70% | Condition combination coverage (safety-critical code) |

**Huawei Coverage Check Command**:
```bash
# JaCoCo configuration example (Huawei standard configuration)
mvn jacoco:report -Djacoco.line.coverage=0.85 -Djacoco.branch.coverage=0.80
```

---

### Practice 4: Design for Testability

**Industry Method**: Complete the functional design first, then consider how to test it.

**Huawei Practice**: Consider test requirements during the design stage, following testability design principles:

**Huawei Testability Design Principles**:

1. **Dependency Injection Principle**
   - Avoid creating objects with new inside methods
   - Use constructor injection or setter injection
   - Makes it easy to replace dependencies during testing

2. **Single Responsibility Principle**
   - Each method does only one thing
   - Method length does not exceed 50 lines
   - Makes targeted testing easier

3. **State Observability Principle**
   - Provide state query methods
   - Key state changes are traceable
   - Makes it easy to verify test results

4. **Interface Segregation Principle**
   - Depend on interfaces rather than implementations
   - Makes Mocking and replacement easier
   - Reduces test coupling

**Huawei Code Review Check Items**:
```
□ Are there static method calls that are hard to Mock?
□ Are there objects created with new inside methods?
□ Does the method length exceed 50 lines?
□ Are there observable state query methods?
□ Are dependencies injected through interfaces?
```

---

### Practice 5: Layered Mock Strategy

**Industry Method**: A unified Mock strategy that Mocks all external dependencies.

**Huawei Practice**: Adopt differentiated Mock strategies by architectural layer:

| Layer | Mock Strategy | Description |
|-----|---------|------|
| **Controller layer** | Mock the Service layer | Verify request handling and response assembly |
| **Service layer** | Mock Repository/external services | Verify business logic |
| **Repository layer** | Use an in-memory database or Mock | Verify data access logic |
| **Util layer** | No Mock, test directly | Utility methods usually have no dependencies |
| **Integration tests** | Minimize Mocking | Verify inter-layer collaboration |

**Huawei Mock Usage Specification**:
```java
// Huawei specification: explicitly indicate the reason for mocking
@Mock
@DisplayName("Mock user repository - isolate database dependency")
private UserRepository userRepository;

// Huawei specification: verify Mock call count and order
@Test
void testCreateUser_shouldCallRepositoryInCorrectOrder() {
    // Given
    User user = new User("test");

    // When
    userService.createUser(user);

    // Then - Huawei specification: verify call order
    InOrder inOrder = inOrder(userRepository, auditService);
    inOrder.verify(userRepository).save(user);
    inOrder.verify(auditService).logCreation(user);
}
```

---

### Practice 6: Huawei Test Naming Convention

**Industry Method**: Semantic naming, e.g., `should_returnUser_when_idExists`.

**Huawei Practice**: A unified naming format for traceability and management:

**Huawei Test Method Naming Format**:
```
test<method-under-test>_<test scenario>_<expected result>
```

**Naming Examples**:
```java
// Huawei specification naming
@Test
@DisplayName("US001-create user-normal case-return the created user")
void testCreateUser_normalCase_returnCreatedUser() {
    // test code
}

@Test
@DisplayName("US001-create user-user is null-throw IllegalArgumentException")
void testCreateUser_nullUser_throwIllegalArgumentException() {
    // test code
}

@Test
@DisplayName("US001-create user-username already exists-throw UserExistsException")
void testCreateUser_duplicateName_throwUserExistsException() {
    // test code
}
```

**Huawei @DisplayName Specification**:
```
Format: <requirement id>-<feature description>-<test scenario>-<expected result>
Example: US001-create user-normal case-return the created user
```

---

### Practice 7: Change Impact Analysis

**Industry Method**: Identify changed files and methods based on Git diff.

**Huawei Practice**: Analyze the transitive impact of changes and identify all affected tests:

**Huawei Change Impact Analysis Process**:
```
Step 1: Identify direct changes (Git diff)
Step 2: Analyze the call chain (who calls the changed method)
Step 3: Analyze the dependency chain (what the changed method depends on)
Step 4: Identify affected test cases
Step 5: Generate an impact scope report
```

**Huawei Impact Analysis Output Format**:
```
=== Huawei Change Impact Analysis Report ===

[Direct Changes]
- UserService.createUser() - new method
- UserService.validateUser() - modified method body

[Call Chain Impact]
- OrderService.processOrder() calls createUser()
- NotificationService.notifyUser() calls createUser()

[Affected Tests]
- UserServiceTest.testCreateUser_* (needs to be added)
- OrderServiceTest.testProcessOrder_* (needs regression)
- NotificationServiceTest.testNotifyUser_* (needs regression)

[Recommended Actions]
1. Generate test cases for the new method createUser()
2. Update the boundary tests for validateUser()
3. Run regression on OrderServiceTest and NotificationServiceTest
```

---

## Workflow

### Step 1: Code Analysis

**Goal**: Analyze the Java code according to the specification and identify test requirements

**Execution Steps**:

1. Use Glob to locate Java source files:
   ```
   Glob pattern: **/*.java
   Exclude test directories: **/test/**, **/Test*.java
   ```

2. Use Grep to search for class and method definitions:
   ```
   Grep pattern: (public|private|protected)\s+\w+\s+\w+\s*\(.*\)\s*\{
   ```

3. Read the target Java file and analyze it according to the specification:
   - Class name, package name
   - Method signatures (return type, parameter list, declared exceptions)
   - Method annotations (@Override, @Transactional, etc.)
   - Dependency injection fields (check testability)
   - Business logic branches (identify test scenarios)
   - **Distinctive**: Check whether the method length exceeds 50 lines
   - **Distinctive**: Check whether there are static method calls
   - **Distinctive**: Check whether objects are created with new inside methods

### Step 2: Test Coverage Detection

**Goal**: Detect test coverage according to multi-dimensional coverage requirements

**Execution Steps**:

1. Locate test files:
   ```
   Test file naming convention: *Test.java
   Test directory: src/test/java/
   ```

2. Analyze existing test coverage:
   - Extract the names of tested methods
   - Compare against the source file method list
   - **Distinctive**: Check exception path test coverage
   - **Distinctive**: Check boundary condition test coverage
   - Generate a list of uncovered methods

3. Output the coverage report:
   ```
   === Test Coverage Report ===
   File: {{file_path}}
   Class name: {{class_name}}

   [Coverage Statistics]
   - Line coverage: {{line_coverage}}% (target: ≥85%)
   - Branch coverage: {{branch_coverage}}% (target: ≥80%)
   - Method coverage: {{method_coverage}}% (target: ≥95%)

   [Uncovered Methods]
   {{uncovered_methods}}

   [Check Items]
   □ Exception path tests: {{exception_test_status}}
   □ Boundary condition tests: {{boundary_test_status}}
   □ Testability check: {{testability_status}}
   ```

### Step 3: Test Case Generation

**Goal**: Generate test code following the defensive testing philosophy

**Generation Strategy** (ordered by priority):

1. **Exception scenario tests** (highest priority):
   ```java
   @Test
   @DisplayName("{{requirement_id}}-{{method_name}}-parameter is null-throw IllegalArgumentException")
   void test{{MethodName}}_nullParam_throwIllegalArgumentException() {
       // Given
       {{param_type}} param = null;

       // When & Then
       assertThrows(IllegalArgumentException.class, () -> {
           target.{{method_name}}(param);
       });
   }
   ```

2. **Boundary condition tests**:
   ```java
   @Test
   @DisplayName("{{requirement_id}}-{{method_name}}-boundary value {{boundary_value}}-return expected result")
   void test{{MethodName}}_boundaryValue_returnExpectedResult() {
       // Given
       {{param_type}} param = {{boundary_value}};

       // When
       {{return_type}} result = target.{{method_name}}(param);

       // Then
       assertEquals({{expected}}, result);
   }
   ```

3. **Normal business flow tests**:
   ```java
   @Test
   @DisplayName("{{requirement_id}}-{{method_name}}-normal case-return expected result")
   void test{{MethodName}}_normalCase_returnExpectedResult() {
       // Given
       {{given_code}}

       // When
       {{when_code}}

       // Then
       {{then_code}}
   }
   ```

### Step 4: Test File Creation/Update

**Goal**: Create or update test files according to the specification

**Test Class Template**:
```java
package {{package_name}};

import org.junit.jupiter.api.*;
import org.mockito.*;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

/**
 * Unit test class: {{class_name}}Test
 *
 * Test specification:
 * - Test method naming: test<method name>_<scenario>_<expected result>
 * - DisplayName format: <requirement id>-<feature description>-<scenario>-<expected result>
 * - Test order: exception tests -> boundary tests -> normal tests
 *
 * @author {{author}}
 * @date {{date}}
 * @requirement {{requirement_id}}
 */
@ExtendWith(MockitoExtension.class)
@DisplayName("{{class_name}} unit tests")
class {{class_name}}Test {

    @InjectMocks
    private {{class_name}} target;

    @Mock
    @DisplayName("Mock {{dependency_name}} - isolate external dependency")
    private {{dependency_type}} {{dependency_name}};

    @BeforeEach
    void setUp() {
        // Specification: reset Mock state before each test
        Mockito.reset({{dependency_name}});
    }

    // ==================== Exception scenario tests (highest priority) ====================

    {{exception_tests}}

    // ==================== Boundary condition tests ====================

    {{boundary_tests}}

    // ==================== Normal business flow tests ====================

    {{normal_tests}}
}
```

---

## Best Practice Checklist

### Pre-Commit Checklist

```
□ Does every new method have a corresponding test?
□ Have tests been updated for modified methods?
□ Are exception paths covered?
□ Are boundary conditions covered?
□ Does the test naming follow the specification?
□ Does the DisplayName include the requirement id?
□ Does line coverage reach 85%?
□ Does branch coverage reach 80%?
□ Does method coverage reach 95%?
□ Is there code that is hard to Mock?
```

### Test Review Checklist

```
□ Are the tests independent (no dependency on other tests)?
□ Can the tests be run repeatedly?
□ Is the naming convention used?
□ Are all exception scenarios covered?
□ Are all boundary conditions covered?
□ Is Mocking reasonable (not over-Mocking)?
□ Are assertions sufficient?
□ Are Mock calls verified?
```

---

## Usage Examples

### Example 1: Analyze a Single Java File

**User Input**: `Analyze the test coverage of UserService.java according to the specification`

**Execution Flow**:
1. Locate the UserService.java file
2. Analyze the class structure and method list according to the specification
3. Check testability design compliance
4. Find UserServiceTest.java
5. Generate the report according to multi-dimensional coverage requirements
6. Output the coverage report

### Example 2: Generate Tests

**User Input**: `Generate tests for the createUser method of UserService using the defensive testing philosophy`

**Execution Flow**:
1. Read UserService.java
2. Extract the createUser method signature and logic
3. Generate tests by priority:
   - Generate exception scenario tests first
   - Then generate boundary condition tests
   - Finally generate normal flow tests
4. Use the naming convention and DisplayName format
5. Create or update the test file

### Example 3: Change Impact Analysis

**User Input**: `Analyze the recently modified Java code according to the practice and complete the tests`

**Execution Flow**:
1. Run Git diff to obtain the changed files
2. Filter out .java files
3. Apply the change impact analysis method:
   - Identify direct changes
   - Analyze call chain impact
   - Analyze dependency chain impact
   - Identify affected tests
4. Generate tests for the changed methods according to the specification
5. Output the impact analysis report

---

## Reference Resources

Detailed Huawei testing practice reference documents:
- `references/HUAWEI_TESTING_PHILOSOPHY.md` - Huawei testing philosophy and methodology
- `references/HUAWEI_TESTING_STANDARDS.md` - Huawei testing standards
- `references/HUAWEI_COVERAGE_REQUIREMENTS.md` - Huawei coverage requirements
- `references/HUAWEI_TESTABILITY_DESIGN.md` - Huawei testability design guide

---

## Notes

1. **Follow the naming convention**: Test methods and DisplayNames must conform to the format
2. **Defensive testing first**: Exception and boundary tests take precedence over normal flow tests
3. **Multi-dimensional coverage**: Focus not only on line coverage but also on branch and method coverage
4. **Design for testability**: Check testability design compliance during code review
5. **Change impact analysis**: Analyze not only direct changes but also transitive impact
