<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: java-ut-generator

[TOC]

## Overview
This SKILL provides Java code incremental analysis and unit test auto-generation capabilities based on Huawei's core testing practices. Compared with common industry methods, this SKILL incorporates Huawei's unique testing philosophy and methodology to help developers quickly complete test code according to Huawei specifications.

## Features

| Dimension | Common Industry Method | Huawei Core Practice |
|------|-------------|-------------|
| **Test Timing** | Write tests after coding is complete | **Test shift-left**: design tests synchronously during the coding stage |
| **Test Focus** | Happy Path first | **Defensive testing**: exception paths and boundary conditions first |
| **Coverage Target** | Line coverage 70-80% | **Multi-dimensional coverage**: line coverage ≥85% + branch coverage ≥80% + method coverage ≥95% |
| **Test Design** | Design tests based on functionality | **Design for testability**: consider test requirements during the design stage |
| **Mock Strategy** | Mock external dependencies as needed | **Layered Mock**: differentiated Mock strategies by architectural layer |
| **Test Naming** | Semantic naming | **Huawei naming convention**: unified format for traceability |
| **Incremental Analysis** | Based on Git diff | **Change impact analysis**: analyze the transitive impact of changes |

### 1. Test Shift-Left Practice
- Identify test requirements synchronously during the coding stage
- Automatically check test coverage before code is committed
- Test design is a mandatory check item for code review

### 2. Defensive Testing Philosophy
- Exception scenario tests have the highest priority
- Systematically identify all boundary conditions
- Actively inject faults and attempt systematic repair

### 3. Multi-Dimensional Coverage Requirements
- Line coverage: ≥85%
- Branch coverage: ≥80%
- Method coverage: ≥95%

### 4. Testability Design Check
- Check dependency injection compliance
- Check method length (≤50 lines)

### 5. Layered Mock Strategy
- Controller layer: Mock the Service layer
- Service layer: Mock Repository/external services
- Repository layer: use an in-memory database or Mock
- Util layer: no Mock, test directly

### 6. Huawei Naming Convention
- Test method: `test<method name>_<scenario>_<expected result>`
- DisplayName: `<requirement id>-<feature description>-<scenario>-<expected result>`

### 7. Change Impact Analysis
- Identify direct changes
- Analyze dependency chain impact
- Identify affected test cases

## Directory Structure

```
java-ut-generator/
├── SKILL.md                                    # SKILL core definition file
├── README.md                                   # This document
└── references/                                 # Reference documents
    ├── huawei_testing_philosophy.md            # Huawei testing philosophy and methodology
    └── huawei_testing_standards.md             # Huawei testing standards
    └── huawei_coverage_requirements.md         # Huawei coverage requirements
    └── huawei_testability_design.md            # Huawei testability design guide
```

## Trigger Prompts & User Scenarios

*These are example human prompts that should trigger the Agent to invoke this skill. This helps maintainers understand the expected user experience.*

### Scenario 1: Huawei-style Test Coverage Analysis

**Inputs**
```
Analyze the test coverage of UserService.java based on Huawei test shift-left practice
```

**Execution Flow**:
1. Locate the UserService.java file
2. Analyze the class structure and method list according to Huawei specifications
3. Check testability design compliance
4. Generate the report according to Huawei multi-dimensional coverage requirements
5. Output the coverage report in Huawei format

**Outputs**
```
=== Huawei Test Coverage Report ===
File: src/main/java/com/example/service/UserService.java
Class name: UserService

[Coverage Statistics]
- Line coverage: 60.0% (target: ≥85%) ❌
- Branch coverage: 50.0% (target: ≥80%) ❌
- Method coverage: 66.7% (target: ≥95%) ❌

[Uncovered Methods]
- createUser(User) -> User
- validateUser(User) -> boolean

[Huawei Check Items]
□ Exception path tests: not covered ❌
□ Boundary condition tests: not covered ❌
□ Testability check: passed ✓

[Recommended Actions]
1. Generate exception scenario tests for the createUser method
2. Generate boundary condition tests for the createUser method
3. Generate test cases for the validateUser method
```

### Scenario 2: Huawei-style Test Generation

**Inputs**
```
Use the Huawei defensive testing philosophy to generate tests for the createUser method of UserService
```

**Execution Flow**:
1. Read UserService.java
2. Extract the createUser method signature and logic
3. Generate tests by Huawei priority:
   - Generate exception scenario tests first
   - Then generate boundary condition tests
   - Finally generate normal flow tests
4. Use the Huawei naming convention and DisplayName format
5. Create or update the test file

**Outputs**
```java
@ExtendWith(MockitoExtension.class)
@DisplayName("UserService unit tests")
class UserServiceTest {

    @InjectMocks
    private UserService userService;

    @Mock
    @DisplayName("Mock user repository - isolate database dependency")
    private UserRepository userRepository;

    // ==================== Exception scenario tests (Huawei highest priority) ====================

    @Test
    @DisplayName("US001-create user-user is null-throw IllegalArgumentException")
    void testCreateUser_nullUser_throwIllegalArgumentException() {
        // Given
        User user = null;

        // When & Then
        assertThrows(IllegalArgumentException.class, () -> {
            userService.createUser(user);
        });
    }

    @Test
    @DisplayName("US001-create user-username is null-throw IllegalArgumentException")
    void testCreateUser_nullName_throwIllegalArgumentException() {
        // Given
        User user = new User();
        user.setName(null);

        // When & Then
        assertThrows(IllegalArgumentException.class, () -> {
            userService.createUser(user);
        });
    }

    // ==================== Boundary condition tests ====================

    @Test
    @DisplayName("US001-create user-username is empty-throw IllegalArgumentException")
    void testCreateUser_emptyName_throwIllegalArgumentException() {
        // Given
        User user = new User();
        user.setName("");

        // When & Then
        assertThrows(IllegalArgumentException.class, () -> {
            userService.createUser(user);
        });
    }

    @Test
    @DisplayName("US001-create user-username is too long-throw IllegalArgumentException")
    void testCreateUser_nameTooLong_throwIllegalArgumentException() {
        // Given
        User user = new User();
        user.setName("a".repeat(256));

        // When & Then
        assertThrows(IllegalArgumentException.class, () -> {
            userService.createUser(user);
        });
    }

    // ==================== Normal business flow tests ====================

    @Test
    @DisplayName("US001-create user-normal case-return the created user")
    void testCreateUser_normalCase_returnCreatedUser() {
        // Given
        User user = new User();
        user.setName("test");
        user.setEmail("test@example.com");

        when(userRepository.save(any())).thenAnswer(invocation -> {
            User savedUser = invocation.getArgument(0);
            savedUser.setId(1L);
            return savedUser;
        });

        // When
        User result = userService.createUser(user);

        // Then
        assertAll("verify the created user",
            () -> assertNotNull(result),
            () -> assertEquals(1L, result.getId()),
            () -> assertEquals("test", result.getName()),
            () -> assertEquals("test@example.com", result.getEmail())
        );

        verify(userRepository, times(1)).save(user);
    }
}
```

### Scenario 3: Huawei-style Change Impact Analysis

**Inputs**
```
Analyze the Java code modified by Git changes according to Huawei practice and generate tests for the changed methods according to the specification
```

**Execution Flow**:
1. Run Git diff to obtain the changed files
2. Filter out .java files
3. Apply the Huawei change impact analysis method:
   - Identify direct changes
   - Analyze dependency chain impact
   - Identify affected tests
4. Generate tests for the changed methods according to Huawei specifications
5. Output the impact analysis report in Huawei format

**Outputs**
```
=== Huawei Change Impact Analysis Report ===

[Direct Changes]
- UserService.createUser() - new method
- UserService.validateUser() - modified method body

[Affected Tests]
- UserServiceTest.testCreateUser_* (needs to be added)
- OrderServiceTest.testProcessOrder_* (needs regression)
- NotificationServiceTest.testNotifyUser_* (needs regression)

[Recommended Actions]
1. Generate test cases for the new method createUser() according to Huawei specifications
   - Exception scenario tests (highest priority)
   - Boundary condition tests
   - Normal flow tests
2. Update the boundary tests for validateUser()
3. Run regression on OrderServiceTest and NotificationServiceTest
```

## Huawei Best Practice Checklist

### Pre-Commit Checklist

```
□ Does every new method have a corresponding test?
□ Have tests been updated for modified methods?
□ Are exception paths covered?
□ Are boundary conditions covered?
□ Does the test naming follow Huawei specifications?
□ Does the DisplayName include the requirement id?
□ Does line coverage reach 85%?
□ Does branch coverage reach 80%?
□ Does method coverage reach 95%?
```

### Test Review Checklist

```
□ Are the tests independent (no dependency on other tests)?
□ Can the tests be run repeatedly?
□ Is the Huawei naming convention used?
□ Are all exception scenarios covered?
□ Are all boundary conditions covered?
□ Is Mocking reasonable (not over-Mocking)?
□ Are assertions sufficient?
□ Are Mock calls verified?
```

## Contributing

- **Test standard**: When generating incremental unit tests for Java code, a minimal example project (WorkSpace) containing typical entry points and directory structure must be provided to verify whether the skill can correctly generate unit tests.
- **Documentation update**: If the template structure of the summary report is modified, please update the example output in `Overview` accordingly.
-
## Acknowledgments & References

- `references/huawei_testing_philosophy.md` - Huawei testing philosophy and methodology
- `references/huawei_testing_standards.md` - Huawei testing standards
- `references/huawei_coverage_requirements.md` - Huawei coverage requirements
- `references/huawei_testability_design.md` - Huawei testability design guide


## License

This project is licensed; for details, please refer to the [LICENSE](LICENSE.md) file.
