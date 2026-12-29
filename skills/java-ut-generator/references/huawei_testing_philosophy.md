<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei Testing Philosophy and Methodology

## Overview

Huawei's software testing philosophy is a unique methodology developed over many years of large-scale software development practice, and it differs significantly from common industry methods. This document describes the core points of Huawei's testing philosophy in detail.

---

## 1. Test Shift-Left

### 1.1 Industry Method

The common industry testing process:
```
Requirement analysis → Design → Coding → Testing → Release
                                   ↑
                            Testing entry point
```

Testing starts after coding is complete, following a "post-hoc verification" model.

### 1.2 Huawei Practice

Huawei's test shift-left philosophy:
```
Requirement analysis → Design → Coding → Testing → Release
    ↑                    ↑        ↑
    └────────────────────┴────────┘
       Testing participates throughout
```

**Core Principles**:
- Test design starts in the requirement analysis stage
- Test cases are written in parallel with design documents
- Unit tests are written synchronously during the coding stage
- Test-driven development (TDD) is mandatory for key modules

### 1.3 Specific Measures of Huawei Test Shift-Left

| Stage | Huawei Testing Activity | Industry Comparison |
|------|-------------|---------|
| Requirement analysis | Testing participates in requirement review and identifies testability risks | Testing does not participate in the requirement stage |
| Design stage | Test design review to ensure the design is testable | Testing does not participate in design review |
| Coding stage | Unit tests are committed synchronously with the code | Tests are written after coding is complete |
| Code review | Test coverage is a mandatory review check item | Test coverage is not a mandatory check |
| Code commit | Automatically check incremental test coverage | No mandatory check |

### 1.4 Value of Huawei Test Shift-Left

- **Early problem detection**: The earlier a problem is found, the lower the fix cost
- **Higher code quality**: Test-driven development makes the code more robust
- **Lower regression cost**: A complete test suite reduces regression risk
- **Improved development efficiency**: Avoids a large number of late-stage defect fixes

---

## 2. Defensive Testing

### 2.1 Industry Method

The industry typically adopts a "Happy Path first" testing strategy:
```
Test priority:
1. Normal business flow (Happy Path)
2. Main exception scenarios
3. Boundary conditions (optional)
```

### 2.2 Huawei Practice

Huawei adopts the "defensive testing" philosophy, prioritizing exceptions and boundaries:
```
Huawei test priority:
1. Exception scenario tests (highest priority)
2. Boundary condition tests
3. Normal business flows
4. Performance/stress tests
```

### 2.3 Core Ideas of Huawei Defensive Testing

**Philosophy**: A system's behavior under exceptional conditions reflects its quality more than its behavior under normal conditions.

**Huawei Defensive Testing Principles**:

1. **Exception-First Principle**
   - Test exception paths first to ensure the system does not crash
   - Then test boundary conditions to ensure correct system behavior
   - Finally test normal flows

2. **Comprehensive Boundary Principle**
   - Systematically identify all boundary conditions
   - Every boundary condition must have a corresponding test
   - Boundary test coverage reaches 100%

3. **Fault Injection Principle**
   - Actively inject faults to verify system robustness
   - Simulate various exception scenarios
   - Verify the system's fault-tolerance capabilities

### 2.4 Huawei Boundary Condition Checklist

```
[Input Boundaries]
□ null parameters
□ Empty collections/empty arrays
□ Empty strings/blank strings
□ Numeric boundaries (0, -1, MAX_VALUE, MIN_VALUE)
□ Date boundaries (earliest date, latest date)
□ Collection boundaries (single element, maximum capacity)

[State Boundaries]
□ Initial state
□ Intermediate state
□ Terminal state
□ Illegal state transitions

[Resource Boundaries]
□ Insufficient memory
□ Insufficient disk space
□ Network timeout
□ Connection pool exhaustion

[Concurrency Boundaries]
□ Single-threaded access
□ Multi-threaded concurrent access
□ High concurrency stress

[Business Boundaries]
□ Permission boundaries
□ State machine boundaries
□ Business rule boundaries
```

### 2.5 Huawei Defensive Testing Example

```java
// Industry method: test normal flows first
@Test
void shouldCreateUser_whenValidInput() {
    User user = new User("test");
    User result = userService.create(user);
    assertNotNull(result);
}

// Huawei method: test exception scenarios first
@Test
@DisplayName("US001-create user-user is null-throw IllegalArgumentException")
void testCreate_nullUser_throwException() {
    assertThrows(IllegalArgumentException.class, () -> {
        userService.create(null);
    });
}

@Test
@DisplayName("US001-create user-username is empty-throw IllegalArgumentException")
void testCreate_emptyName_throwException() {
    User user = new User("");
    assertThrows(IllegalArgumentException.class, () -> {
        userService.create(user);
    });
}

@Test
@DisplayName("US001-create user-username is too long-throw IllegalArgumentException")
void testCreate_nameTooLong_throwException() {
    User user = new User("a".repeat(256));
    assertThrows(IllegalArgumentException.class, () -> {
        userService.create(user);
    });
}

// Test normal flows only at the end
@Test
@DisplayName("US001-create user-normal case-return the created user")
void testCreate_normalCase_returnCreatedUser() {
    User user = new User("test");
    User result = userService.create(user);
    assertNotNull(result);
    assertEquals("test", result.getName());
}
```

---

## 3. Multi-Dimensional Coverage Requirements

### 3.1 Industry Method

The industry typically uses line coverage as the primary metric:
- Target: 70-80%
- Tools: JaCoCo, Cobertura, etc.
- Focus: whether lines of code are executed

### 3.2 Huawei Practice

Huawei uses multi-dimensional coverage requirements, each with an explicit target:

| Coverage Type | Industry Target | Huawei Target | Huawei Requirement |
|-----------|---------|---------|---------|
| Line coverage | 70-80% | ≥85% | Each line of code is executed at least once |
| Branch coverage | 60-70% | ≥80% | Both true/false of each branch must be covered |
| Method coverage | 80-90% | ≥95% | Each public method must be tested |
| MC/DC coverage | Not required | ≥70% | Condition combination coverage (safety-critical code) |

### 3.3 Huawei Coverage Calculation Methods

**Line coverage**:
```
Line coverage = executed lines / total executable lines x 100%
```

**Branch coverage**:
```
Branch coverage = executed branches / total branches x 100%
```
Note: Each if statement has 2 branches (true/false), and each switch case has multiple branches.

**Method coverage**:
```
Method coverage = tested methods / total public methods x 100%
```

**MC/DC coverage** (Modified Condition/Decision Coverage):
```
MC/DC coverage = number of independence pairs / total number of conditions x 100%
```
Note: Every situation in which each condition independently affects the decision outcome must be covered.

### 3.4 Huawei Coverage Check Configuration

**Maven JaCoCo Configuration (Huawei Standard)**:
```xml
<plugin>
    <groupId>org.jacoco</groupId>
    <artifactId>jacoco-maven-plugin</artifactId>
    <version>0.8.8</version>
    <configuration>
        <rules>
            <rule>
                <element>BUNDLE</element>
                <limits>
                    <!-- Huawei line coverage requirement: ≥85% -->
                    <limit>
                        <counter>LINE</counter>
                        <value>COVEREDRATIO</value>
                        <minimum>0.85</minimum>
                    </limit>
                    <!-- Huawei branch coverage requirement: ≥80% -->
                    <limit>
                        <counter>BRANCH</counter>
                        <value>COVEREDRATIO</value>
                        <minimum>0.80</minimum>
                    </limit>
                    <!-- Huawei method coverage requirement: ≥95% -->
                    <limit>
                        <counter>METHOD</counter>
                        <value>COVEREDRATIO</value>
                        <minimum>0.95</minimum>
                    </limit>
                </limits>
            </rule>
        </rules>
    </configuration>
</plugin>
```

### 3.5 Huawei Handling of Coverage Below Target

When coverage does not meet the target, Huawei requires:

1. **Analyze the reasons for non-coverage**
   - Is there unreachable code?
   - Is there code that is hard to test?
   - Are test cases missing?

2. **Formulate improvement measures**
   - Add test cases
   - Refactor hard-to-test code
   - Remove unreachable code

3. **Exception application**
   - For code that genuinely cannot be covered, an exception application must be submitted
   - The exception application must explain the reason and provide a risk assessment
   - The exception application must be approved

---

## 4. Design for Testability

### 4.1 Industry Method

The industry typically considers how to test only after feature development is complete:
```
Design → Coding → Testing
                     ↑
              Consider testing
```

### 4.2 Huawei Practice

Huawei considers test requirements during the design stage:
```
Design ←→ Test design
  ↓
Coding ←→ Unit tests
```

### 4.3 Huawei Testability Design Principles

**Principle 1: Dependency Injection Principle**

```java
// Industry method: create objects with new inside methods
public class UserService {
    public User createUser(String name) {
        UserRepository repo = new UserRepository(); // hard to test
        return repo.save(new User(name));
    }
}

// Huawei method: dependency injection
public class UserService {
    private final UserRepository userRepository;

    // Constructor injection, easy to Mock during testing
    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    public User createUser(String name) {
        return userRepository.save(new User(name));
    }
}
```

**Principle 2: Single Responsibility Principle**

```java
// Industry method: one method does many things
public void processOrder(Order order) {
    validateOrder(order);      // validation
    calculatePrice(order);     // calculate price
    saveOrder(order);          // save
    sendNotification(order);   // send notification
}

// Huawei method: one method does only one thing
public void processOrder(Order order) {
    validateOrder(order);
    Order processedOrder = calculateAndSave(order);
    sendNotification(processedOrder);
}

// Split into independent methods for easier individual testing
private Order calculateAndSave(Order order) {
    calculatePrice(order);
    return saveOrder(order);
}
```

**Principle 3: State Observability Principle**

```java
// Industry method: state is not observable
public class OrderProcessor {
    private boolean processing;

    public void process(Order order) {
        processing = true;
        // processing logic
        processing = false;
    }
}

// Huawei method: provide state query methods
public class OrderProcessor {
    private boolean processing;

    public void process(Order order) {
        processing = true;
        // processing logic
        processing = false;
    }

    // Huawei specification: provide state query methods, easy for test verification
    public boolean isProcessing() {
        return processing;
    }
}
```

**Principle 4: Interface Segregation Principle**

```java
// Industry method: depend on concrete implementations
public class UserService {
    private UserRepositoryImpl userRepository; // depend on concrete implementation

    public User findUser(Long id) {
        return userRepository.findById(id);
    }
}

// Huawei method: depend on interfaces
public class UserService {
    private UserRepository userRepository; // depend on interface

    public User findUser(Long id) {
        return userRepository.findById(id);
    }
}

// Interface definition
public interface UserRepository {
    User findById(Long id);
    User save(User user);
}
```

### 4.4 Huawei Testability Design Checklist

```
[Dependency Management]
□ Are there objects created with new inside methods?
□ Are there static methods that are hard to Mock?
□ Are there final classes that are hard to Mock?
□ Are dependencies injected through interfaces?

[Method Design]
□ Does the method length exceed 50 lines?
□ Does the method do only one thing?
□ Does the method have clear inputs and outputs?
□ Does the method have side effects?

[State Management]
□ Is key state observable?
□ Are state changes traceable?
□ Are state query methods provided?

[Interface Design]
□ Do you depend on interfaces rather than implementations?
□ Is the interface sufficiently small?
□ Is the interface stable?
```

---

## 5. Layered Mock Strategy

### 5.1 Industry Method

The industry typically uses a unified Mock strategy, Mocking all external dependencies.

### 5.2 Huawei Practice

Huawei adopts differentiated Mock strategies by architectural layer:

| Layer | Mock Strategy | Reason |
|-----|---------|------|
| Controller layer | Mock the Service layer | Isolate business logic, focus on testing request handling |
| Service layer | Mock Repository/external services | Isolate data access, focus on testing business logic |
| Repository layer | Use an in-memory database or Mock | Isolate the real database, improve test speed |
| Util layer | No Mock, test directly | Utility methods usually have no dependencies |
| Integration tests | Minimize Mocking | Verify inter-layer collaboration |

### 5.3 Huawei Mock Usage Specifications

**Specification 1: Explicitly indicate the reason for Mocking**

```java
@Mock
@DisplayName("Mock user repository - isolate database dependency, focus on testing business logic")
private UserRepository userRepository;

@Mock
@DisplayName("Mock email service - isolate external service, avoid sending real emails")
private EmailService emailService;
```

**Specification 2: Verify Mock calls**

```java
@Test
void testCreateUser_shouldCallRepositoryInCorrectOrder() {
    // Given
    User user = new User("test");

    // When
    userService.createUser(user);

    // Then - Huawei specification: verify call count and order
    verify(userRepository, times(1)).save(user);
    verify(emailService, times(1)).sendWelcomeEmail(user);

    // Huawei specification: verify call order
    InOrder inOrder = inOrder(userRepository, emailService);
    inOrder.verify(userRepository).save(user);
    inOrder.verify(emailService).sendWelcomeEmail(user);
}
```

**Specification 3: Use ArgumentCaptor to capture arguments**

```java
@Test
void testCreateUser_shouldSaveCorrectUser() {
    // Given
    User user = new User("test");

    // When
    userService.createUser(user);

    // Then - Huawei specification: capture and verify arguments
    ArgumentCaptor<User> userCaptor = ArgumentCaptor.forClass(User.class);
    verify(userRepository).save(userCaptor.capture());

    User savedUser = userCaptor.getValue();
    assertEquals("test", savedUser.getName());
    assertNotNull(savedUser.getCreatedAt());
}
```

---

## 6. Summary

Core differences between Huawei's testing philosophy and industry methods:

| Dimension | Industry Method | Huawei Practice |
|------|---------|---------|
| Test timing | Test after coding | Test shift-left, participation throughout |
| Test focus | Happy Path first | Defensive testing, exceptions first |
| Coverage | Single line coverage | Multi-dimensional coverage |
| Design philosophy | Design first, test later | Design for testability |
| Mock strategy | Unified Mock | Layered differentiated Mock |
| Naming convention | Semantic naming | Huawei unified naming convention |
| Change analysis | Git diff | Change impact analysis |

These differences reflect Huawei's ultimate pursuit of software quality and the valuable experience accumulated over many years of large-scale software development practice.
