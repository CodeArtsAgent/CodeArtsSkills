<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Huawei Testability Design Guide

## 1. Overview

Design for Testability is one of Huawei's core software engineering practices. Unlike the industry approach of "design first, test later", Huawei requires test requirements to be considered during the design stage, ensuring code testability from the source.

---

## 2. Comparison of Huawei and Industry Methods

| Dimension | Industry Method | Huawei Practice |
|------|---------|---------|
| Design philosophy | Complete the functional design first, then consider testing | Consider test requirements synchronously during the design stage |
| Timing of test involvement | After coding is complete | Requirement analysis stage |
| Testability check | Optional check item | Mandatory check item for code review |
| Handling of hard-to-test code | Refactor later | Avoid during the design stage |
| Dependency management | Introduce as needed | Mandatory dependency injection |

---

## 3. Huawei Testability Design Principles

### Principle 1: Dependency Injection

**Core Idea**: Avoid creating objects inside methods; inject dependencies from outside so they can be easily replaced during testing.

#### 3.1.1 Industry Method vs Huawei Method

```java
// Industry method: create objects with new inside methods (hard to test)
public class UserService {
    public User createUser(String name) {
        UserRepository repo = new UserRepository();  // Problem: hard to Mock
        EmailService email = new EmailService();      // Problem: hard to Mock
        User user = new User(name);
        repo.save(user);
        email.sendWelcome(user);
        return user;
    }
}

// Huawei method: dependency injection (easy to test)
public class UserService {
    private final UserRepository userRepository;
    private final EmailService emailService;

    // Constructor injection
    public UserService(UserRepository userRepository,
                       EmailService emailService) {
        this.userRepository = userRepository;
        this.emailService = emailService;
    }

    public User createUser(String name) {
        User user = new User(name);
        userRepository.save(user);
        emailService.sendWelcome(user);
        return user;
    }
}
```

#### 3.1.2 Huawei Dependency Injection Standards

**Recommended approach**: Constructor injection (Huawei preferred)

```java
public class OrderService {
    private final OrderRepository orderRepository;
    private final PaymentService paymentService;
    private final NotificationService notificationService;

    // Huawei specification: use final fields + constructor injection
    public OrderService(OrderRepository orderRepository,
                        PaymentService paymentService,
                        NotificationService notificationService) {
        this.orderRepository = orderRepository;
        this.paymentService = paymentService;
        this.notificationService = notificationService;
    }
}
```

**Alternative approach**: Setter injection (for optional dependencies)

```java
public class ReportService {
    private ReportRepository reportRepository;
    private EmailService emailService;  // optional dependency

    // Required dependency: constructor injection
    public ReportService(ReportRepository reportRepository) {
        this.reportRepository = reportRepository;
    }

    // Optional dependency: setter injection
    public void setEmailService(EmailService emailService) {
        this.emailService = emailService;
    }
}
```

**Spring framework annotation approach**:

```java
@Service
public class UserService {
    private final UserRepository userRepository;
    private final EmailService emailService;

    // Huawei specification: use constructor injection together with @Autowired
    @Autowired
    public UserService(UserRepository userRepository,
                       EmailService emailService) {
        this.userRepository = userRepository;
        this.emailService = emailService;
    }
}
```

#### 3.1.3 Practices Prohibited by Huawei

```java
// Prohibited: create objects with new inside methods
public void process() {
    UserRepository repo = new UserRepository();  // ❌ prohibited by Huawei
}

// Prohibited: use static factory methods to create dependencies
public void process() {
    UserRepository repo = UserRepository.getInstance();  // ❌ prohibited by Huawei
}

// Prohibited: use the Service Locator pattern
public void process() {
    UserRepository repo = ServiceLocator.get(UserRepository.class);  // ❌ prohibited by Huawei
}
```

---

### Principle 2: Single Responsibility

**Core Idea**: Each method does only one thing, and the method length does not exceed 50 lines, which makes targeted testing easier.

#### 3.2.1 Industry Method vs Huawei Method

```java
// Industry method: one method does many things (hard to test)
public void processOrder(Order order) {
    // Validate the order
    if (order.getItems() == null || order.getItems().isEmpty()) {
        throw new IllegalArgumentException("order items must not be empty");
    }
    for (OrderItem item : order.getItems()) {
        if (item.getQuantity() <= 0) {
            throw new IllegalArgumentException("quantity must be greater than 0");
        }
    }

    // Calculate the price
    BigDecimal total = BigDecimal.ZERO;
    for (OrderItem item : order.getItems()) {
        BigDecimal itemTotal = item.getPrice()
            .multiply(BigDecimal.valueOf(item.getQuantity()));
        total = total.add(itemTotal);
    }
    order.setTotalAmount(total);

    // Save the order
    orderRepository.save(order);

    // Send notifications
    emailService.sendOrderConfirmation(order);
    smsService.sendOrderNotification(order);
}

// Huawei method: split into independent methods (easy to test)
public void processOrder(Order order) {
    validateOrder(order);
    Order processedOrder = calculateAndSave(order);
    sendNotifications(processedOrder);
}

// Validate the order (independent method, easy to test)
private void validateOrder(Order order) {
    validateOrderItems(order);
    validateQuantities(order);
}

private void validateOrderItems(Order order) {
    if (order.getItems() == null || order.getItems().isEmpty()) {
        throw new IllegalArgumentException("order items must not be empty");
    }
}

private void validateQuantities(Order order) {
    for (OrderItem item : order.getItems()) {
        if (item.getQuantity() <= 0) {
            throw new IllegalArgumentException("quantity must be greater than 0");
        }
    }
}

// Calculate and save (independent method, easy to test)
private Order calculateAndSave(Order order) {
    BigDecimal total = calculateTotal(order);
    order.setTotalAmount(total);
    return orderRepository.save(order);
}

private BigDecimal calculateTotal(Order order) {
    return order.getItems().stream()
        .map(item -> item.getPrice()
            .multiply(BigDecimal.valueOf(item.getQuantity())))
        .reduce(BigDecimal.ZERO, BigDecimal::add);
}

// Send notifications (independent method, easy to test)
private void sendNotifications(Order order) {
    emailService.sendOrderConfirmation(order);
    smsService.sendOrderNotification(order);
}
```

#### 3.2.2 Huawei Method Length Standards

| Method Type | Maximum Lines | Description |
|---------|---------|------|
| public method | ≤50 lines | Business methods |
| private method | ≤30 lines | Helper methods |
| test method | ≤30 lines | Test code |

**Huawei Code Review Check**:
```
□ Does the method length exceed 50 lines?
□ Does the method do only one thing?
□ Does the method have clear inputs and outputs?
□ Does the method have multiple return points? (at most 2 recommended)
```

---

### Principle 3: State Observability

**Core Idea**: Provide state query methods so that key state changes are traceable, making it easy to verify test results.

#### 3.3.1 Industry Method vs Huawei Method

```java
// Industry method: state is not observable (hard to test)
public class OrderProcessor {
    private boolean processing;
    private Order currentOrder;

    public void process(Order order) {
        processing = true;
        currentOrder = order;
        // processing logic
        processing = false;
        currentOrder = null;
    }

    // Problem: external callers cannot learn the processing state
}

// Huawei method: provide state query methods (easy to test)
public class OrderProcessor {
    private volatile boolean processing;
    private volatile Order currentOrder;

    public void process(Order order) {
        processing = true;
        currentOrder = order;
        try {
            // processing logic
            doProcess(order);
        } finally {
            processing = false;
            currentOrder = null;
        }
    }

    // Huawei specification: provide state query methods
    public boolean isProcessing() {
        return processing;
    }

    public Optional<Order> getCurrentOrder() {
        return Optional.ofNullable(currentOrder);
    }

    private void doProcess(Order order) {
        // actual processing logic
    }
}
```

#### 3.3.2 Huawei State Observability Standards

```java
public class StateMachine {
    private State currentState;
    private final List<StateTransition> transitions = new ArrayList<>();

    public void transition(State newState) {
        StateTransition transition = new StateTransition(
            currentState, newState, Instant.now()
        );
        transitions.add(transition);
        currentState = newState;
    }

    // Huawei specification: provide a current state query
    public State getCurrentState() {
        return currentState;
    }

    // Huawei specification: provide a state history query
    public List<StateTransition> getTransitionHistory() {
        return Collections.unmodifiableList(transitions);
    }

    // Huawei specification: provide a state check method
    public boolean isInState(State state) {
        return currentState == state;
    }

    // Huawei specification: provide a state statistics method
    public long getStateVisitCount(State state) {
        return transitions.stream()
            .filter(t -> t.getTo() == state)
            .count();
    }
}
```

---

### Principle 4: Interface Segregation

**Core Idea**: Depend on interfaces rather than implementations, and keep interfaces small and stable, which makes Mocking and replacement easier.

#### 3.4.1 Industry Method vs Huawei Method

```java
// Industry method: depend on concrete implementations (hard to Mock)
public class UserService {
    private UserRepositoryImpl userRepository;  // Problem: depends on the concrete implementation

    public User findUser(Long id) {
        return userRepository.findById(id);
    }
}

// Huawei method: depend on interfaces (easy to Mock)
public class UserService {
    private final UserRepository userRepository;  // depend on the interface

    public User findUser(Long id) {
        return userRepository.findById(id);
    }
}

// Huawei specification: define small interfaces
public interface UserRepository {
    // Contains only user storage related methods
    Optional<User> findById(Long id);
    User save(User user);
    void delete(Long id);
    List<User> findAll();
}

// Huawei specification: separate query interfaces
public interface UserQueryRepository {
    Optional<User> findById(Long id);
    List<User> findAll();
    List<User> findByStatus(UserStatus status);
}

// Huawei specification: separate command interfaces
public interface UserCommandRepository {
    User save(User user);
    void delete(Long id);
    void updateStatus(Long id, UserStatus status);
}
```

#### 3.4.2 Huawei Interface Design Standards

```java
// Huawei specification: clear interface naming
public interface OrderProcessor {
    Order process(Order order);
}

// Huawei specification: control the number of interface methods (≤5 recommended)
public interface PaymentService {
    PaymentResult pay(PaymentRequest request);
    PaymentResult refund(String transactionId);
    PaymentStatus queryStatus(String transactionId);
}

// Huawei specification: complete interface documentation
/**
 * Payment service interface
 *
 * Provides core payment capabilities such as payment, refund, and query.
 * All implementations must guarantee idempotency.
 *
 * @since 1.0.0
 */
public interface PaymentService {
    /**
     * Execute payment
     *
     * @param request payment request, must not be null
     * @return payment result, never null
     * @throws PaymentException thrown when payment fails
     */
    PaymentResult pay(PaymentRequest request);
}
```

---

### Principle 5: Avoid Static Dependencies

**Core Idea**: Avoid static methods and static variables, as they are hard to Mock and test.

#### 3.5.1 Industry Method vs Huawei Method

```java
// Industry method: use static methods (hard to Mock)
public class UserService {
    public User createUser(String name) {
        String id = IdGenerator.generate();  // Problem: static methods are hard to Mock
        User user = new User(id, name);
        user.setCreatedAt(LocalDateTime.now());  // Problem: system time is hard to control
        return user;
    }
}

// Huawei method: inject dependencies (easy to Mock)
public class UserService {
    private final IdGenerator idGenerator;
    private final Clock clock;  // Java 8 Clock, time can be controlled

    public UserService(IdGenerator idGenerator, Clock clock) {
        this.idGenerator = idGenerator;
        this.clock = clock;
    }

    public User createUser(String name) {
        String id = idGenerator.generate();
        User user = new User(id, name);
        user.setCreatedAt(LocalDateTime.now(clock));
        return user;
    }
}

// Can be Mocked during testing
@Test
void testCreateUser() {
    IdGenerator mockIdGenerator = mock(IdGenerator.class);
    Clock fixedClock = Clock.fixed(Instant.parse("2026-01-01T00:00:00Z"), ZoneId.systemDefault());

    when(mockIdGenerator.generate()).thenReturn("test-id");

    UserService service = new UserService(mockIdGenerator, fixedClock);
    User user = service.createUser("test");

    assertEquals("test-id", user.getId());
    assertEquals(LocalDateTime.parse("2026-01-01T00:00:00"), user.getCreatedAt());
}
```

#### 3.5.2 Huawei Static Method Usage Standards

**Scenarios where static methods are allowed**:
- Pure function utility methods (no side effects)
- Constant definitions
- Factory methods (return new instances)

```java
// Allowed: pure function utility methods
public final class StringUtils {
    public static boolean isEmpty(String str) {
        return str == null || str.isEmpty();
    }

    public static String trim(String str) {
        return str == null ? null : str.trim();
    }
}

// Allowed: constant definitions
public final class Constants {
    public static final String DEFAULT_CHARSET = "UTF-8";
    public static final int MAX_RETRY_COUNT = 3;
}

// Allowed: factory methods
public final class UserFactory {
    public static User createDefault() {
        return new User();
    }
}
```

**Scenarios where static methods are prohibited**:
- Methods that depend on external resources
- Stateful methods
- Methods that need to be Mocked

---

## 4. Huawei Testability Design Checklist

### 4.1 Design Stage Check

```
[Dependency Management]
□ Is dependency injection used?
□ Do you depend on interfaces rather than implementations?
□ Are objects created with new inside methods avoided?
□ Are static dependencies avoided?

[Method Design]
□ Is the method length ≤50 lines?
□ Does the method do only one thing?
□ Does the method have clear inputs and outputs?
□ Is the number of method parameters ≤5?

[State Management]
□ Is key state observable?
□ Are state query methods provided?
□ Are state changes traceable?

[Interface Design]
□ Is the number of interface methods ≤5?
□ Is the interface sufficiently stable?
□ Is the interface documentation complete?
```

### 4.2 Coding Stage Check

```
[Code Structure]
□ Does it follow the single responsibility principle?
□ Is deep nesting avoided?
□ Is the early return pattern used?
□ Are magic numbers avoided?

[Exception Handling]
□ Are checked exceptions used?
□ Is the exception message clear?
□ Is there an exception recovery mechanism?

[Resource Management]
□ Are resources properly closed?
□ Is try-with-resources used?
□ Are resource leaks avoided?
```

### 4.3 Code Review Check

```
[Testability Check]
□ Is there code that is hard to Mock?
□ Is there code that cannot be tested?
□ Is there global state?
□ Are there implicit dependencies?

[Test Coverage Check]
□ Do new methods have tests?
□ Are exception scenarios covered?
□ Are boundary conditions covered?
```

---

## 5. Huawei Testability Refactoring Guide

### 5.1 Common Untestable Code Patterns and Their Refactoring

#### Pattern 1: Creating Dependencies Inside Methods

```java
// Problematic code
public class OrderService {
    public Order createOrder() {
        OrderRepository repo = new OrderRepository();  // hard to test
        Order order = new Order();
        return repo.save(order);
    }
}

// After refactoring
public class OrderService {
    private final OrderRepository orderRepository;

    public OrderService(OrderRepository orderRepository) {
        this.orderRepository = orderRepository;
    }

    public Order createOrder() {
        Order order = new Order();
        return orderRepository.save(order);
    }
}
```

#### Pattern 2: Static Method Calls

```java
// Problematic code
public class UserService {
    public User createUser(String name) {
        String id = UUID.randomUUID().toString();  // hard to control
        return new User(id, name);
    }
}

// After refactoring
public class UserService {
    private final IdGenerator idGenerator;

    public UserService(IdGenerator idGenerator) {
        this.idGenerator = idGenerator;
    }

    public User createUser(String name) {
        String id = idGenerator.generate();
        return new User(id, name);
    }
}

// IdGenerator interface
public interface IdGenerator {
    String generate();
}

// Production implementation
public class UuidGenerator implements IdGenerator {
    @Override
    public String generate() {
        return UUID.randomUUID().toString();
    }
}

// Test implementation
public class FixedIdGenerator implements IdGenerator {
    private final String fixedId;

    public FixedIdGenerator(String fixedId) {
        this.fixedId = fixedId;
    }

    @Override
    public String generate() {
        return fixedId;
    }
}
```

#### Pattern 3: Global State

```java
// Problematic code
public class ConfigService {
    private static Config config;  // global state

    public static void setConfig(Config config) {
        ConfigService.config = config;
    }

    public static Config getConfig() {
        return config;
    }
}

// After refactoring
public class ConfigService {
    private Config config;

    public ConfigService(Config config) {
        this.config = config;
    }

    public Config getConfig() {
        return config;
    }
}
```

#### Pattern 4: Deep Nesting

```java
// Problematic code
public void process(Order order) {
    if (order != null) {
        if (order.getItems() != null) {
            if (!order.getItems().isEmpty()) {
                for (Item item : order.getItems()) {
                    if (item.isValid()) {
                        // processing logic
                    }
                }
            }
        }
    }
}

// After refactoring: use early return and the Guard pattern
public void process(Order order) {
    if (order == null) {
        return;
    }

    List<Item> items = order.getItems();
    if (items == null || items.isEmpty()) {
        return;
    }

    items.stream()
        .filter(Item::isValid)
        .forEach(this::processItem);
}

private void processItem(Item item) {
    // processing logic
}
```

---

## 6. Huawei Testability Design Examples

### 6.1 Complete Example: Order Service

```java
/**
 * Order service
 *
 * Huawei testability design example:
 * - Use dependency injection
 * - Follow the single responsibility principle
 * - Provide state query methods
 * - Depend on interfaces rather than implementations
 */
public class OrderService {

    // Dependency injection: inject through the constructor
    private final OrderRepository orderRepository;
    private final PaymentService paymentService;
    private final InventoryService inventoryService;
    private final NotificationService notificationService;
    private final Clock clock;

    // State observability: processing state
    private volatile boolean processing = false;

    public OrderService(OrderRepository orderRepository,
                        PaymentService paymentService,
                        InventoryService inventoryService,
                        NotificationService notificationService,
                        Clock clock) {
        this.orderRepository = orderRepository;
        this.paymentService = paymentService;
        this.inventoryService = inventoryService;
        this.notificationService = notificationService;
        this.clock = clock;
    }

    /**
     * Process an order
     *
     * Huawei specification: method length ≤50 lines, single responsibility
     */
    public Order processOrder(Order order) {
        processing = true;
        try {
            validateOrder(order);
            checkInventory(order);
            Order savedOrder = calculateAndSave(order);
            processPayment(savedOrder);
            sendNotification(savedOrder);
            return savedOrder;
        } finally {
            processing = false;
        }
    }

    // State query method
    public boolean isProcessing() {
        return processing;
    }

    // Private method: single responsibility
    private void validateOrder(Order order) {
        if (order == null) {
            throw new IllegalArgumentException("order must not be null");
        }
        if (order.getItems() == null || order.getItems().isEmpty()) {
            throw new IllegalArgumentException("order items must not be empty");
        }
    }

    private void checkInventory(Order order) {
        for (OrderItem item : order.getItems()) {
            if (!inventoryService.isAvailable(item.getProductId(), item.getQuantity())) {
                throw new InsufficientStockException(
                    "insufficient product stock: " + item.getProductId()
                );
            }
        }
    }

    private Order calculateAndSave(Order order) {
        BigDecimal total = calculateTotal(order);
        order.setTotalAmount(total);
        order.setCreatedAt(LocalDateTime.now(clock));
        order.setStatus(OrderStatus.PENDING);
        return orderRepository.save(order);
    }

    private BigDecimal calculateTotal(Order order) {
        return order.getItems().stream()
            .map(item -> item.getPrice()
                .multiply(BigDecimal.valueOf(item.getQuantity())))
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    private void processPayment(Order order) {
        PaymentResult result = paymentService.pay(
            new PaymentRequest(order.getId(), order.getTotalAmount())
        );
        if (!result.isSuccess()) {
            throw new PaymentException("payment failed: " + result.getMessage());
        }
        order.setStatus(OrderStatus.PAID);
        orderRepository.save(order);
    }

    private void sendNotification(Order order) {
        notificationService.sendOrderConfirmation(order);
    }
}
```

### 6.2 Corresponding Test Code

```java
@ExtendWith(MockitoExtension.class)
@DisplayName("OrderService unit tests")
class OrderServiceTest {

    @InjectMocks
    private OrderService orderService;

    @Mock
    @DisplayName("Mock order repository - isolate database dependency")
    private OrderRepository orderRepository;

    @Mock
    @DisplayName("Mock payment service - isolate external payment system")
    private PaymentService paymentService;

    @Mock
    @DisplayName("Mock inventory service - isolate inventory system")
    private InventoryService inventoryService;

    @Mock
    @DisplayName("Mock notification service - isolate messaging system")
    private NotificationService notificationService;

    private Clock fixedClock;

    @BeforeEach
    void setUp() {
        fixedClock = Clock.fixed(
            Instant.parse("2026-01-01T00:00:00Z"),
            ZoneId.systemDefault()
        );
        orderService = new OrderService(
            orderRepository, paymentService, inventoryService,
            notificationService, fixedClock
        );
    }

    // ==================== Exception scenario tests (Huawei highest priority) ====================

    @Test
    @DisplayName("US001-process order-order is null-throw IllegalArgumentException")
    void testProcessOrder_nullOrder_throwIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class, () -> {
            orderService.processOrder(null);
        });
    }

    @Test
    @DisplayName("US001-process order-order items are empty-throw IllegalArgumentException")
    void testProcessOrder_emptyItems_throwIllegalArgumentException() {
        Order order = new Order();
        order.setItems(Collections.emptyList());

        assertThrows(IllegalArgumentException.class, () -> {
            orderService.processOrder(order);
        });
    }

    // ==================== Boundary condition tests ====================

    @Test
    @DisplayName("US001-process order-insufficient stock-throw InsufficientStockException")
    void testProcessOrder_insufficientStock_throwInsufficientStockException() {
        Order order = createTestOrder();

        when(inventoryService.isAvailable(any(), anyInt())).thenReturn(false);

        assertThrows(InsufficientStockException.class, () -> {
            orderService.processOrder(order);
        });
    }

    // ==================== Normal business flow tests ====================

    @Test
    @DisplayName("US001-process order-normal case-return the processed order")
    void testProcessOrder_normalCase_returnProcessedOrder() {
        Order order = createTestOrder();

        when(inventoryService.isAvailable(any(), anyInt())).thenReturn(true);
        when(orderRepository.save(any())).thenAnswer(inv -> inv.getArgument(0));
        when(paymentService.pay(any())).thenReturn(PaymentResult.success("txn-123"));

        Order result = orderService.processOrder(order);

        assertAll("verify the processed order",
            () -> assertEquals(OrderStatus.PAID, result.getStatus()),
            () -> assertNotNull(result.getCreatedAt()),
            () -> assertNotNull(result.getTotalAmount())
        );

        verify(notificationService, times(1)).sendOrderConfirmation(any());
    }

    private Order createTestOrder() {
        Order order = new Order();
        order.setItems(Arrays.asList(
            new OrderItem(1L, BigDecimal.TEN, 2)
        ));
        return order;
    }
}
```

---

## 7. Summary

Comparison of Huawei testability design principles with the industry:

| Principle | Industry Method | Huawei Practice |
|------|---------|---------|
| Dependency management | Create dependencies as needed | Mandatory dependency injection |
| Method design | No length limit | Methods ≤50 lines, single responsibility |
| State management | State is not observable | Provide state query methods |
| Interface design | Depend on concrete implementations | Depend on interfaces, interface segregation |
| Static dependencies | Allowed | Avoid as much as possible |
| Check timing | Optional check | Mandatory check for code review |

These principles ensure that the code has good testability from the design stage, reducing the cost of later testing and maintenance.
