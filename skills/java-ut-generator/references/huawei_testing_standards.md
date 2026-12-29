<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei Testing Standards

## 1. Test Naming Convention

### 1.1 Test Class Naming

**Huawei Specification**:
```
Test class name = class under test + Test
```

**Example**:
```
Class under test: UserService
Test class: UserServiceTest

Class under test: OrderProcessor
Test class: OrderProcessorTest
```

### 1.2 Test Method Naming

**Huawei Specification**:
```
test<method-under-test>_<test scenario>_<expected result>
```

**Naming Rules**:
- Use camel case
- Capitalize the first letter of the method name
- Start the scenario and result with a lowercase letter
- Use English descriptions and avoid abbreviations

**Example**:
```java
// Correct examples
void testCreateUser_nullUser_throwIllegalArgumentException()
void testCreateUser_emptyName_throwIllegalArgumentException()
void testCreateUser_normalCase_returnCreatedUser()
void testCalculateDiscount_zeroAmount_returnZero()
void testProcessOrder_outOfStock_throwInsufficientStockException()

// Incorrect examples
void testCreateUser()  // missing scenario and result
void createUserTest()  // wrong format
void test_create_user()  // uses underscore separators
```

### 1.3 @DisplayName Specification

**Huawei Specification**:
```
<requirement id>-<feature description>-<test scenario>-<expected result>
```

**Example**:
```java
@Test
@DisplayName("US001-create user-user is null-throw IllegalArgumentException")
void testCreateUser_nullUser_throwIllegalArgumentException() {
    // test code
}

@Test
@DisplayName("US002-calculate discount-amount is 0-return 0")
void testCalculateDiscount_zeroAmount_returnZero() {
    // test code
}

@Test
@DisplayName("US003-process order-insufficient stock-throw InsufficientStockException")
void testProcessOrder_outOfStock_throwInsufficientStockException() {
    // test code
}
```

---

## 2. Test Structure Standards

### 2.1 Given-When-Then Pattern

**Huawei Specification**: Every test method must follow the Given-When-Then structure.

```java
@Test
@DisplayName("US001-create user-normal case-return the created user")
void testCreateUser_normalCase_returnCreatedUser() {
    // Given - prepare test data and Mocks
    User user = new User();
    user.setName("test");
    user.setEmail("test@example.com");

    when(userRepository.save(any())).thenReturn(user);

    // When - execute the method under test
    User result = userService.createUser(user);

    // Then - verify the result
    assertNotNull(result);
    assertEquals("test", result.getName());
    assertEquals("test@example.com", result.getEmail());
    verify(userRepository, times(1)).save(user);
}
```

### 2.2 Test Class Structure

**Huawei Specification**: Elements in a test class are organized in the following order:

```java
@ExtendWith(MockitoExtension.class)
@DisplayName("UserService unit tests")
class UserServiceTest {

    // 1. Object under test
    @InjectMocks
    private UserService userService;

    // 2. Mock objects (ordered alphabetically)
    @Mock
    @DisplayName("Mock email service - isolate external service")
    private EmailService emailService;

    @Mock
    @DisplayName("Mock user repository - isolate database dependency")
    private UserRepository userRepository;

    // 3. Test data
    private User testUser;

    // 4. setUp method
    @BeforeEach
    void setUp() {
        testUser = new User();
        testUser.setId(1L);
        testUser.setName("test");

        Mockito.reset(userRepository, emailService);
    }

    // 5. tearDown method
    @AfterEach
    void tearDown() {
        // clean up resources
    }

    // 6. Exception scenario tests (Huawei highest priority)
    @Test
    @DisplayName("US001-create user-user is null-throw IllegalArgumentException")
    void testCreateUser_nullUser_throwIllegalArgumentException() {
        // test code
    }

    // 7. Boundary condition tests
    @Test
    @DisplayName("US001-create user-username is empty-throw IllegalArgumentException")
    void testCreateUser_emptyName_throwIllegalArgumentException() {
        // test code
    }

    // 8. Normal business flow tests
    @Test
    @DisplayName("US001-create user-normal case-return the created user")
    void testCreateUser_normalCase_returnCreatedUser() {
        // test code
    }
}
```

---

## 3. Assertion Standards

### 3.1 Basic Assertions

**Huawei Specification**: Use JUnit 5 assertions and add description messages.

```java
// Huawei specification: add assertion descriptions
assertEquals(expected, actual, "user ID should match");
assertNotNull(result, "the created user should not be null");
assertTrue(condition, "the user should be active");

// Huawei specification: use a Supplier to defer message calculation
assertEquals(expected, actual, () -> "user ID should match, actual value is: " + actual);
```

### 3.2 Exception Assertions

**Huawei Specification**: Use assertThrows to verify exceptions.

```java
@Test
@DisplayName("US001-create user-user is null-throw IllegalArgumentException")
void testCreateUser_nullUser_throwIllegalArgumentException() {
    // Given
    User user = null;

    // When & Then
    IllegalArgumentException exception = assertThrows(
        IllegalArgumentException.class,
        () -> userService.createUser(user),
        "IllegalArgumentException should be thrown when the user is null"
    );

    // Huawei specification: verify the exception message
    assertEquals("user must not be null", exception.getMessage());
}
```

### 3.3 Composite Assertions

**Huawei Specification**: Use assertAll for composite assertions.

```java
@Test
@DisplayName("US001-create user-normal case-return the created user")
void testCreateUser_normalCase_returnCreatedUser() {
    // Given
    User user = new User("test", "test@example.com");

    // When
    User result = userService.createUser(user);

    // Then - Huawei specification: use assertAll for composite assertions
    assertAll("verify the created user",
        () -> assertNotNull(result, "the user should not be null"),
        () -> assertEquals("test", result.getName(), "username should match"),
        () -> assertEquals("test@example.com", result.getEmail(), "email should match"),
        () -> assertNotNull(result.getCreatedAt(), "creation time should not be null"),
        () -> assertTrue(result.isActive(), "the user should be active")
    );
}
```

---

## 4. Mock Usage Standards

### 4.1 Mock Annotation Standards

**Huawei Specification**: Use @Mock and @InjectMocks annotations and add @DisplayName to explain the reason for Mocking.

```java
@ExtendWith(MockitoExtension.class)
class UserServiceTest {

    @InjectMocks
    private UserService userService;

    @Mock
    @DisplayName("Mock user repository - isolate database dependency, focus on testing business logic")
    private UserRepository userRepository;

    @Mock
    @DisplayName("Mock email service - isolate external service, avoid sending real emails")
    private EmailService emailService;
}
```

### 4.2 Mock Method Standards

**Huawei Specification**: Mock methods should clearly express the expected behavior.

```java
// Return value
when(userRepository.findById(1L)).thenReturn(Optional.of(testUser));

// Throw exception
when(userRepository.findById(999L))
    .thenThrow(new UserNotFoundException("user does not exist"));

// Return multiple values (for iteration scenarios)
when(userRepository.findAll())
    .thenReturn(users1)
    .thenReturn(users2);

// Return different values based on arguments
when(userRepository.findById(1L)).thenReturn(Optional.of(user1));
when(userRepository.findById(2L)).thenReturn(Optional.of(user2));

// Use Answer to handle complex logic
when(userRepository.save(any())).thenAnswer(invocation -> {
    User user = invocation.getArgument(0);
    user.setId(1L);
    return user;
});
```

### 4.3 Mock Call Verification Standards

**Huawei Specification**: Verify the call count and order of Mock methods.

```java
// Verify call count
verify(userRepository, times(1)).save(any());
verify(userRepository, never()).delete(any());
verify(userRepository, atLeast(1)).findById(any());
verify(userRepository, atMost(3)).findAll();

// Verify call order
InOrder inOrder = inOrder(userRepository, emailService);
inOrder.verify(userRepository).save(user);
inOrder.verify(emailService).sendWelcomeEmail(user);

// Verify arguments
verify(userRepository).save(argThat(user ->
    user.getName().equals("test") && user.getEmail().contains("@")
));
```

### 4.4 Argument Capture Standards

**Huawei Specification**: Use ArgumentCaptor to capture and verify arguments.

```java
@Test
@DisplayName("US001-create user-normal case-save the correct user data")
void testCreateUser_normalCase_shouldSaveCorrectUserData() {
    // Given
    User user = new User();
    user.setName("test");
    user.setEmail("test@example.com");

    // When
    userService.createUser(user);

    // Then - Huawei specification: capture and verify arguments
    ArgumentCaptor<User> userCaptor = ArgumentCaptor.forClass(User.class);
    verify(userRepository).save(userCaptor.capture());

    User savedUser = userCaptor.getValue();
    assertAll("verify the saved user data",
        () -> assertEquals("test", savedUser.getName()),
        () -> assertEquals("test@example.com", savedUser.getEmail()),
        () -> assertNotNull(savedUser.getCreatedAt())
    );
}
```

---

## 5. Test Data Preparation Standards

### 5.1 Test Data Factory

**Huawei Specification**: Use a test data factory to create test data.

```java
/**
 * Huawei specification: test data factory
 * Centrally manage test data to improve test maintainability
 */
class TestDataFactory {

    static User createDefaultUser() {
        User user = new User();
        user.setId(1L);
        user.setName("test");
        user.setEmail("test@example.com");
        user.setActive(true);
        return user;
    }

    static User createUserWithName(String name) {
        User user = createDefaultUser();
        user.setName(name);
        return user;
    }

    static User createUserWithEmail(String email) {
        User user = createDefaultUser();
        user.setEmail(email);
        return user;
    }

    static User createInactiveUser() {
        User user = createDefaultUser();
        user.setActive(false);
        return user;
    }

    static List<User> createUsers(int count) {
        return IntStream.range(0, count)
            .mapToObj(i -> {
                User user = new User();
                user.setId((long) i);
                user.setName("user" + i);
                user.setEmail("user" + i + "@example.com");
                return user;
            })
            .collect(Collectors.toList());
    }
}
```

### 5.2 Use the Builder Pattern

**Huawei Specification**: For complex objects, use the Builder pattern to create test data.

```java
@Test
@DisplayName("US003-process order-normal case-order processed successfully")
void testProcessOrder_normalCase_shouldProcessSuccessfully() {
    // Given - Huawei specification: use the Builder pattern to create test data
    Order order = Order.builder()
        .id(1L)
        .customer(TestDataFactory.createDefaultUser())
        .items(Arrays.asList(
            OrderItem.builder().productId(1L).quantity(2).build(),
            OrderItem.builder().productId(2L).quantity(1).build()
        ))
        .status(OrderStatus.PENDING)
        .build();

    when(inventoryService.checkStock(any())).thenReturn(true);
    when(paymentService.processPayment(any())).thenReturn(true);

    // When
    Order result = orderService.processOrder(order);

    // Then
    assertEquals(OrderStatus.PROCESSED, result.getStatus());
}
```

---

## 6. Test Isolation Standards

### 6.1 Test Independence

**Huawei Specification**: Every test method must run independently and not depend on other tests.

```java
// Incorrect example: shared state between tests
class BadTest {
    private static User user;  // shared state

    @Test
    void test1() {
        user = new User();  // modifies shared state
    }

    @Test
    void test2() {
        assertNotNull(user);  // depends on the execution result of test1, may fail
    }
}

// Correct example: each test is independent
class GoodTest {
    @Test
    void test1() {
        User user = TestDataFactory.createDefaultUser();  // created independently
        // test code
    }

    @Test
    void test2() {
        User user = TestDataFactory.createDefaultUser();  // created independently
        // test code
    }
}
```

### 6.2 Clean Up Test Data

**Huawei Specification**: Clean up Mock state after each test.

```java
@AfterEach
void tearDown() {
    // Huawei specification: reset Mock state
    Mockito.reset(userRepository, emailService);

    // Huawei specification: clean up test data
    testUser = null;
}
```

---

## 7. Test Documentation Standards

### 7.1 Test Class Documentation

**Huawei Specification**: Test classes must have documentation comments.

```java
/**
 * Unit test class: UserServiceTest
 *
 * Test target: UserService
 * Requirement id: US001
 *
 * Huawei test standards:
 * - Test method naming: test<method name>_<scenario>_<expected result>
 * - DisplayName format: <requirement id>-<feature description>-<scenario>-<expected result>
 * - Test order: exception tests -> boundary tests -> normal tests
 *
 * @author zhangsan
 * @date 2026-03-18
 * @version 1.0.0
 */
@ExtendWith(MockitoExtension.class)
@DisplayName("UserService unit tests")
class UserServiceTest {
    // test methods
}
```

### 7.2 Test Method Documentation

**Huawei Specification**: Complex test methods should have explanatory comments.

```java
@Test
@DisplayName("US003-process order-insufficient stock-throw InsufficientStockException")
void testProcessOrder_outOfStock_throwInsufficientStockException() {
    // Given
    // Prepare order data containing 2 order items
    Order order = Order.builder()
        .id(1L)
        .items(Arrays.asList(
            OrderItem.builder().productId(1L).quantity(10).build()
        ))
        .build();

    // Mock the inventory check to return false, simulating insufficient stock
    when(inventoryService.checkStock(any())).thenReturn(false);

    // When & Then
    // Verify that an InsufficientStockException is thrown
    assertThrows(InsufficientStockException.class, () -> {
        orderService.processOrder(order);
    });

    // Verify that the payment service was not called (insufficient stock should not enter the payment step)
    verify(paymentService, never()).processPayment(any());
}
```

---

## 8. Test Review Checklist

### 8.1 Pre-Commit Check

```
[Naming Convention]
□ Does the test class naming follow the specification?
□ Does the test method naming follow the specification?
□ Does @DisplayName include the requirement id?

[Test Structure]
□ Does it follow the Given-When-Then structure?
□ Are the test methods independent?
□ Are there setUp and tearDown?

[Test Coverage]
□ Are exception scenarios covered?
□ Are boundary conditions covered?
□ Are normal flows covered?

[Mock Usage]
□ Is Mocking reasonable?
□ Are Mock calls verified?
□ Is a @DisplayName explanation added?

[Assertion Standards]
□ Are assertions sufficient?
□ Are assertion descriptions added?
□ Are composite assertions used?

[Coverage Requirements]
□ Does line coverage reach 85%?
□ Does branch coverage reach 80%?
□ Does method coverage reach 95%?
```

### 8.2 Test Review Check

```
[Test Design]
□ Are the test scenarios complete?
□ Is the test priority correct (exceptions first)?
□ Is the test data reasonable?

[Test Quality]
□ Can the tests be run repeatedly?
□ Are the tests maintainable?
□ Are the tests easy to understand?

[Test Efficiency]
□ Is the test execution time reasonable?
□ Are there unnecessary Mocks?
□ Are there duplicate tests?
```
