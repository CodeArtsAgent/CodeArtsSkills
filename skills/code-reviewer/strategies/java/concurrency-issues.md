## Capability Objective

Based on the concurrency model and memory consistency model, determine real thread-safety risks, identify triggerable race conditions, and distinguish concurrency-safety from false-positive scenarios.

---

## Pre-assessment

Obtain:
- Concurrency model: threads/coroutines/Actor model/processes
- Memory model: memory barriers, visibility, atomicity guarantees
- Shared resources: global variables, static variables, shared data structures
- Synchronization mechanisms: locks, semaphores, condition variables, atomic operations, lock-free data structures
- Lock granularity objects: scope of lock coverage, lock hold time, nesting levels
- Whether thread-safe libraries are used: concurrent containers, atomic types
- Whether asynchronous operations exist: callbacks, Future, Promise, async/await

---

## Analysis Process

### Step 1 — Identify concurrency patterns
Locate concurrency execution points:
- Thread creation: `pthread_create`, `Thread.start`, `std::thread`
- Coroutines/task pools: async/await, goroutine, Task
- Thread pool execution: `ExecutorService.submit`, `ThreadPool.enqueue`
- Timers/event loops: Timer, EventLoop, Scheduler
- Inter-process communication: shared memory, message queues, sockets
- Interrupt handling: signal handlers, ISR

### Step 2 — Trace shared resource access
- Identify shared state: global variables, static variables, heap data, caches
- Access patterns: read-read, read-write, write-write operations
- Data dependencies: check-then-act patterns
- Error checking: validate-then-modify patterns
- Compound operations: increment, decrement, CAS operations

### Step 3 — Verify synchronization mechanisms
- Lock coverage: whether all accesses to shared resources are protected by locks
- Lock ordering: whether potential deadlock cycles exist
- Lock granularity: whether the lock scope is too large or too small
- Atomic operations: whether atomic operations can replace locks
- Lock-free techniques: whether CAS and memory barriers are used correctly
- Read-write locks: whether read and write scenarios are correctly distinguished

### Step 4 — Detect race conditions
- Check-then-act (time-of-check-time-of-use, TOCTOU)
- Data race: concurrent reads and writes without protection
- Deadlock risk: inconsistent ordering of multiple locks
- Livelock risk: cyclic waiting caused by retry logic
- Priority inversion: high-priority threads blocked by low-priority threads
- Memory consistency issues: missing memory barriers

---

## Risk Pattern Classification

### CAT-0051 Race conditions
The execution behavior of an application depends on the relative timing of multiple processes or threads, leading to inconsistent state when the execution order cannot be guaranteed.

**Trigger conditions**:
- Check-then-act is not atomic
- Multiple threads modify a shared variable simultaneously: `counter++`
- TOCTOU in file operations: `open` the file after an `isFile` check
- Resource leaks: allocated resources tampered with by other threads before release
- Incorrect implementation of the double-checked locking pattern

**Analysis methods**:
1. Identify all modification operations on shared state
2. Check whether a check-then-use time window exists
3. Verify whether compound operations are atomic
4. Trace execution paths that may cause inconsistency

**Typical vulnerability patterns**:
```java
// Dangerous: check-then-act
if (user == null) {
    user = new User(); // Multiple threads may execute this simultaneously
}

// Dangerous: non-atomic increment
count++; // Actually three steps: read -> modify -> write

// Safe: use synchronization or atomic operations
synchronized(lock) {
    if (user == null) {
        user = new User();
    }
}
// Or
user = user != null ? user : new User(); // Atomic reference update
```

**Protective measures**:
- Use synchronized blocks to protect the entire check-then-act sequence
- Use atomic operation classes: `AtomicInteger`, `AtomicReference`
- Use concurrent collections: `ConcurrentHashMap`, `CopyOnWriteArrayList`
- Use optimistic locking: CAS operations, version number mechanisms
- Use immutable objects to avoid state changes

---

### CAT-0052 Improper locking
The way locks are used may lead to deadlocks, livelocks, or performance degradation.

**Trigger conditions**:
- Inconsistent lock acquisition order: AB order vs BA order
- Holding a lock while acquiring another lock: nested locks, callbacks holding locks
- Lock granularity too large: long lock hold time blocking other threads
- Lock granularity too small: unable to protect critical operations
- Inattention to reentrancy levels when using reentrant locks

**Analysis methods**:
1. Draw the lock call graph and identify nested lock paths
2. Check the order of lock acquisition across different code paths
3. Verify the lock hold time and the operations covered
4. Check whether lock leaks exist (locks not released)
5. Identify locks that may be held in callbacks

**Typical vulnerability patterns**:
```java
// Dangerous: inconsistent lock acquisition order
// Thread 1
synchronized(lockA) {
    synchronized(lockB) { ... }
}
// Thread 2
synchronized(lockB) {
    synchronized(lockA) { ... } // May deadlock
}

// Dangerous: holding a lock in a callback
synchronized(lock) {
    callback.apply(() -> {
        // The callback may acquire other locks, causing deadlock
    });
}

// Dangerous: lock granularity too large
synchronized(lock) {
    // Lock held too long, blocking other threads
    heavyCompute();
    networkCall();
    ioOperation();
}

// Safe: standardize lock order, narrow the lock scope
// All threads acquire locks in a fixed order
synchronized(lockA) {
    synchronized(lockB) { ... }
}

// Narrow the lock scope, protect only the critical region
result = precompute();
synchronized(lock) {
    updateState(result);
}
postProcess();
```

**Protective measures**:
- Establish a unified lock acquisition order and enforce it strictly
- Avoid nested locks where possible; use a global lock instead of multiple fine-grained locks
- Reduce lock granularity and protect only the operations that truly need synchronization
- Use `tryLock` with a timeout to avoid deadlocks
- Use read-write locks (ReadWriteLock) to improve performance in read-heavy, write-light scenarios
- Avoid calling callbacks or external code while holding a lock

---

### CWD-1130 Missing synchronization
Access to shared resources lacks the necessary synchronization mechanisms, leading to data races or inconsistent state.

**Trigger conditions**:
- Shared variable reads and writes are not locked: global variables, static variables, class member variables
- Lazy initialization is not synchronized: first assignment of static variables
- Caches are not synchronized: local caches inconsistent with shared state
- Publish/subscribe is not synchronized: producer-consumer patterns lacking queue protection
- `volatile` is mistakenly assumed to guarantee atomicity

**Analysis methods**:
1. Identify all variables accessible by multiple threads
2. Check whether read and write operations are protected by synchronization
3. Verify the correctness of `volatile` usage (it only guarantees visibility)
4. Check the safety of lazy initialization patterns
5. Trace data-passing paths across threads

**Typical vulnerability patterns**:
```java
// Dangerous: shared variable not synchronized
class Counter {
    private int count = 0; // Accessed concurrently by multiple threads
    public void increment() { count++; }
    public int get() { return count; }
}

// Dangerous: lazy initialization not synchronized
class Singleton {
    private static Singleton instance;
    public static Singleton getInstance() {
        if (instance == null) { // Race condition
            instance = new Singleton();
        }
        return instance;
    }
}

// Safe: use synchronization protection
class Counter {
    private int count = 0;
    private final Object lock = new Object();
    public void increment() {
        synchronized(lock) { count++; }
    }
    public int get() {
        synchronized(lock) { return count; }
    }
}

// Safe: use atomic classes
class Counter {
    private final AtomicInteger count = new AtomicInteger(0);
    public void increment() { count.incrementAndGet(); }
    public int get() { return count.get(); }
}
```

**Protective measures**:
- Use the `synchronized` keyword or `ReentrantLock` to protect shared state
- Use thread-safe collections: `ConcurrentHashMap`, `CopyOnWriteArrayList`
- Use atomic classes: `AtomicInteger`, `AtomicReference`, `AtomicBoolean`
- Use double-checked locking (DCL) or static initialization for lazy initialization
- Use immutable objects to avoid state synchronization issues
- Consider using lock-free data structures or algorithms

---

### CWD-1132 Unsynchronized access to shared data in a multithreaded context
Shared data is accessed in a multithreaded environment without proper synchronization, leading to data races or inconsistency.

**Trigger conditions**:
- Multiple threads read and write shared data structures simultaneously: List, Map, Set
- Non-thread-safe collections modified concurrently: `add`/`remove` on `ArrayList`
- Iterators iterated concurrently while the collection is modified: `ConcurrentModificationException`
- Fields of shared objects modified concurrently by multiple threads
- Improper use of ThreadLocal, leaking data to other threads

**Analysis methods**:
1. Identify all data structures that may be accessed by multiple threads
2. Check whether the data structure type is thread-safe
3. Trace iterator usage and check for concurrent modification
4. Verify ThreadLocal cleanup logic
5. Check code paths for concurrent access

**Typical vulnerability patterns**:
```java
// Dangerous: concurrent access to non-thread-safe collections
List<String> list = new ArrayList<>(); // Not thread-safe
// Problems arise when multiple threads call it simultaneously

// Dangerous: concurrent modification during iteration
for (String item : list) {
    if (shouldRemove(item)) {
        list.remove(item); // ConcurrentModificationException
    }
}

// Dangerous: shared object fields not synchronized
class SharedObject {
    public String name; // Multiple threads read and write simultaneously
}

// Safe: use thread-safe collections
List<String> list = new CopyOnWriteArrayList<>();
List<String> map = new ConcurrentHashMap<>();

// Safe: synchronized iteration
synchronized(list) {
    Iterator<String> it = list.iterator();
    while (it.hasNext()) {
        String item = it.next();
        if (shouldRemove(item)) {
            it.remove(); // Remove using the iterator
        }
    }
}

// Safe: protect shared object access
class SharedObject {
    private String name;
    private final Object lock = new Object();
    public String getName() {
        synchronized(lock) { return name; }
    }
    public void setName(String name) {
        synchronized(lock) { this.name = name; }
    }
}
```

**Protective measures**:
- Use concurrent collections: `ConcurrentHashMap`, `ConcurrentLinkedQueue`
- Use appropriate defensive copy collections: `CopyOnWriteArrayList`, `Collections.synchronizedList`
- Use explicit synchronization or concurrent iterators during iteration
- Use `BlockingQueue` to implement the producer-consumer pattern
- Add appropriate synchronization mechanisms to custom shared objects
- Use ThreadLocal correctly and clean it up promptly

---

### CWD-1134 Incorrect synchronization
Synchronization mechanisms are used improperly and still fail to guarantee thread safety or cause performance issues.

**Trigger conditions**:
- Lock scope too small to protect the complete operation
- Using `volatile` instead of `synchronized` to protect compound operations
- Synchronized blocks lock the wrong object: locking `this` instead of the shared object
- Using string literals as lock objects (may be pooled by optimization)
- Forgetting to release the lock or failing to release it in exceptions

**Analysis methods**:
1. Verify whether synchronized blocks cover all accesses to shared resources
2. Check whether the lock object is correct, whether it is shared or local
3. Verify lock release logic, including exception paths
4. Check whether the usage scenarios of `volatile` are correct
5. Identify race conditions caused by synchronization scope being too small

**Typical vulnerability patterns**:
```java
// Dangerous: lock scope too small
public void transfer(Account from, Account to, int amount) {
    synchronized(from) { // Only one account is locked
        int balance = from.getBalance();
        if (balance >= amount) {
            synchronized(to) { // A different lock
                from.withdraw(amount);
                to.deposit(amount); // May be inconsistent
            }
        }
    }
}

// Dangerous: using a local variable as a lock
public void processData() {
    Object lock = new Object(); // A new lock is created on each call
    synchronized(lock) { // Ineffective synchronization
        // ...
    }
}

// Dangerous: using a string literal as a lock
synchronized("MY_LOCK") { // May be shared by the string constant pool
    // ...
}

// Dangerous: volatile does not guarantee atomicity of compound operations
private volatile int counter;
public void increment() { counter++; } // Not atomic

// Safe: correct lock scope and object
private final Object transferLock = new Object();
public void transfer(Account from, Account to, int amount) {
    synchronized(transferLock) { // Use a global lock to protect the transfer
        int balance = from.getBalance();
        if (balance >= amount) {
            from.withdraw(amount);
            to.deposit(amount);
        }
    }
}

// Safe: use try-finally to ensure lock release
lock.lock();
try {
    // Critical section code
} finally {
    lock.unlock(); // Ensure the lock is released
}
```

**Protective measures**:
- Use a dedicated lock object to avoid locking the wrong object
- Use `final` to modify the lock object to prevent reassignment
- Use `try-finally` to ensure the reentrant lock (REentrantLock) is released
- The synchronization scope must be large enough to cover all operations in the critical section
- Understand the limitations of `volatile`: it only guarantees visibility, not atomicity
- For operations spanning multiple methods, use external coordination instead of internal locks

---

### CWD-1135 Missing timeout when synchronously accessing remote resources
Failure to set a timeout when synchronously accessing remote resources or services may cause threads to be permanently blocked, affecting system availability.

**Trigger conditions**:
- Network requests without timeout: HTTP requests, database queries, FTP uploads
- Socket reads and writes without timeout: `socket.read()`, `socket.write()`
- Lock acquisition without timeout: `lock.lock()` may cause deadlock
- Condition variable waiting without timeout: `condition.wait()` may wait forever
- Remote calls without timeout: RPC calls, message queue consumption

**Analysis methods**:
1. Identify all blocking operations: network, IO, locks, waits
2. Check whether reasonable timeouts are set
3. Verify the handling logic after timeout
4. Check whether timeout-enabled APIs are used
5. Evaluate the impact of blocking operations on system availability

**Typical vulnerability patterns**:
```java
// Dangerous: HTTP request without timeout
HttpClient client = HttpClient.newHttpClient();
HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create(url))
    .build();
HttpResponse<String> response = client.send(request, BodyHandlers.ofString());
// If the server does not respond, the thread is permanently blocked

// Dangerous: network socket without timeout
Socket socket = new Socket(host, port);
InputStream in = socket.getInputStream();
byte[] buffer = new byte[1024];
in.read(buffer); // May block forever

// Dangerous: lock acquisition without timeout
lock.lock(); // If the lock is held, the thread waits forever
// Critical section
lock.unlock();

// Dangerous: condition wait without timeout
synchronized(condition) {
    condition.wait(); // May wait forever
}

// Safe: HTTP request with timeout
HttpClient client = HttpClient.newBuilder()
    .connectTimeout(Duration.ofSeconds(30))
    .build();
HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create(url))
    .timeout(Duration.ofSeconds(60))
    .build();
HttpResponse<String> response = client.send(request, BodyHandlers.ofString());

// Safe: Socket with timeout
Socket socket = new Socket();
socket.connect(new InetSocketAddress(host, port), 5000);
socket.setSoTimeout(10000);
InputStream in = socket.getInputStream();
byte[] buffer = new byte[1024];
in.read(buffer); // Waits at most 10 seconds

// Safe: lock with timeout
if (lock.tryLock(30, TimeUnit.SECONDS)) {
    try {
        // Critical section
    } finally {
        lock.unlock();
    }
} else {
    // Handle lock acquisition timeout
}
```

**Protective measures**:
- Set connection and read timeouts for all network requests
- Set timeouts for socket operations: `setSoTimeout`
- Use `tryLock` instead of `lock` and set a timeout
- Use timeout-enabled versions of wait methods: `wait(timeout)`
- Set reasonable timeouts for RPC calls
- Set timeouts for message consumption to avoid infinite waiting
- Implement appropriate error handling and retry logic after timeout

---

### CWD-1137 Using non-reentrant functions in a concurrent context
Calling non-reentrant functions in a multithreaded environment or interrupt context may cause data corruption or deadlock.

**Trigger conditions**:
- Calling non-reentrant functions in signal handlers
- Using non-async-signal-safe functions in asynchronous signal handling
- Using non-reentrant functions in thread pool callbacks
- Using shared state without synchronization in timer callbacks
- Multiple threads calling non-reentrant APIs of a shared library simultaneously

**Analysis methods**:
1. Identify all asynchronously executed contexts: signal handling, interrupts, callbacks
2. Check the functions called in these contexts
3. Verify whether these functions are reentrant or thread-safe
4. Check whether shared state is accessed
5. Confirm whether async-signal-safe functions are used

**Typical vulnerability patterns**:
```c
// Dangerous: signal handler calls a non-reentrant function
#include <signal.h>
#include <stdio.h>

void signal_handler(int sig) {
    printf("Signal received\n"); // printf is not reentrant!
}

int main() {
    signal(SIGINT, signal_handler);
    while(1);
    return 0;
}

// Dangerous: using malloc in an asynchronous signal
#include <signal.h>
#include <stdlib.h>

void signal_handler(int sig) {
    void* ptr = malloc(1024); // malloc is not reentrant!
    free(ptr);
}

// Dangerous: modifying global state
int global_counter = 0;

void signal_handler(int sig) {
    global_counter++; // Data race!
}

// Safe: use reentrant functions
#include <signal.h>
#include <unistd.h>

void signal_handler(int sig) {
    write(STDOUT_FILENO, "Signal\n", 7); // write is an async-signal-safe function
}

// Safe: use atomic operations
#include <signal.h>
#include <stdatomic.h>

atomic_int global_counter = ATOMIC_VAR_INIT(0);

void signal_handler(int sig) {
    atomic_fetch_add(&global_counter, 1);
}
```

**Protective measures**:
- Use only async-signal-safe functions (such as `write`, `_exit`) in signal handlers
- Avoid calling memory allocation functions (`malloc`/`free`) in asynchronous contexts
- Use atomic operations or the `volatile sig_atomic_t` type to protect shared state
- In signal handlers, only set flag bits and let the main loop handle the actual logic
- Use thread-local storage to avoid shared state
- Check function documentation to confirm reentrancy and thread safety
- Use dedicated locking mechanisms (such as spinlocks) in interrupt contexts (ISR)

---

## Code Analysis Perspectives

### Parallel analysis
- **Thread graph analysis**: Draw thread creation and communication graphs to identify concurrency points
- **Execution path analysis**: Trace possible execution paths of different threads
- **Interleaving scenario analysis**: Identify problems caused by critical interleaved execution
- **Resource contention analysis**: Identify contended access to shared resources

### Synchronization analysis
- **Lock graph analysis**: Draw lock acquisition and release graphs to identify deadlock cycles
- **Lock granularity analysis**: Evaluate lock coverage and hold time
- **Synchronization mechanism matching**: Verify the synchronization consistency of read and write operations
- **Memory model analysis**: Check memory visibility and reordering issues

### Race detection
- **Data race detection**: Identify unprotected concurrent reads and writes
- **TOCTOU detection**: Identify check-time-of-use race windows
- **Atomicity verification**: Check the atomicity guarantees of compound operations
- **Consistency issues**: Identify scenarios that may cause inconsistent state

---

## Typical Trigger Conditions

| Concurrency Type | High-frequency Trigger Conditions |
|---------|------------|
| Race conditions | check-then-act not atomic, compound operations, incorrect double-checked locking |
| Improper locking | inconsistent lock order, nested locks, long lock hold time, lock leaks |
| Missing synchronization | shared variables not locked, lazy initialization not synchronized, volatile misuse |
| Unsynchronized access | non-thread-safe collections, concurrent iterator modification, shared object fields |
| Incorrect synchronization | lock scope too small, wrong lock object, lock not released, volatile abuse |
| Missing timeout | network requests, Socket operations, lock acquisition, condition waits |
| Non-reentrant functions | signal handlers calling non-async-safe functions, shared state used in interrupts |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + concurrency type]

## Concurrency Context and Shared Resources
- Concurrency type: [race condition/improper locking/missing synchronization, etc.]
- Issue location: [file:line number] [function name]
- Shared resources: [variable/data structure/object]
- Data race path: [detailed data flow tracing]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and concurrent access patterns
2. Concurrency analysis: thread execution paths and interleaving scenarios
3. Vulnerability description: specific concurrency safety issues
4. Reasoning: why it leads to thread safety issues

## Real Trigger Conditions
Thread scheduling conditions, execution order, exploitability assessment

## Impact Assessment
| Dimension | Assessment | Description |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty of triggering conditions |
| Impact scope | High/Medium/Low | Data inconsistency/deadlock/DoS/undefined behavior |
| Stability | High/Medium/Low | Deadlock/livelock/performance degradation |
| Availability | High/Medium/Low | Thread blocking/system hang |

## Recommended Changes
Solution 1 + code example + pros and cons
Recommended: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, recommended investigation points
```

---

## Not "Execution Logic"

This document serves only as a knowledge reference and structured guide; it does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in combination with specific business scenarios rather than perform mechanical matching.

---

## Typical False-Positive Scenarios

Should not report:
- Correct use of thread-safe libraries and concurrent collections
- Shared variables accessed only in a single-threaded environment
- Single-step operations protected by atomic variables
- Correctly implemented synchronization mechanisms and lock ordering
- ThreadLocal variables not passed across threads
- Concurrent access to immutable objects
- Independent objects created independently on each call
- Code regions that have passed strict synchronization checks
- Use of try-finally to ensure lock release

---

## List of Async-Signal-Safe Functions

Only the following functions may be used in signal handlers:
- `write()`, `read()`, `_exit()`
- Atomic operations of type `sig_atomic_t`
- `signal()`, `sigaction()`
- `kill()`
- `pause()`

Avoid using: `printf`, `malloc`, `free`, `fprintf`, `strcat`, etc.

---

**Document Version**: v1.0 | **Applicable Languages**: Multi-language general-purpose (C/C++/Java/Python, etc.)
