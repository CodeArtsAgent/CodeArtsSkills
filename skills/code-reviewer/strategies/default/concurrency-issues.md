<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# General Concurrency Issue Analysis Guide

## Capability Goals

Based on general principles of concurrent programming, identify cross-language thread safety risks, determine real race conditions and synchronization issues, and distinguish concurrency safety from false positive scenarios.

---

## Preliminary Assessment

### Identify the Concurrency Context

Obtain the following information:
- **Concurrency model**: Multithreading, multiprocessing, asynchronous tasks, coroutines, event loop, Actor model
- **Unit of execution**: Threads, processes, tasks, coroutines, work units
- **Shared resources**: Global variables, static variables, heap objects, shared memory, files, database connections
- **Synchronization mechanisms**:
  - Mutual exclusion locks (mutex/lock)
  - Reader-writer lock (reader-writer lock)
  - Semaphore (semaphore)
  - Condition variable (condition variable)
  - Atomic operations (atomic operations)
  - Message passing (message passing)
  - Event notification (event notification)
- **Memory visibility**: Memory model, cache coherence, instruction reordering

---

## General Analysis Process

### Step 1 — Identify Concurrent Execution Points

Locate code segments that may execute concurrently:

**Signs of concurrent execution**:
- Explicit creation of execution units (threads/processes/tasks)
- Asynchronous calls or deferred execution
- Event handlers or callback functions
- Parallel loops or batch processing
- Timers or schedulers
- Message queue consumers

**Example features** (language-agnostic):
```
// Pseudocode example
CreateThread(function)
ExecuteAsync(function)
ParallelFor(collection, function)
AddEventListener(event, handler)
SetTimer(delay, function)
WorkQueue.Submit(task)
```

### Step 2 — Trace Shared Resource Access

#### 2.1 Identify Shared State

**Shared resource types**:
- **Global variables**: Accessible program-wide
- **Static variables**: Shared at class or module level
- **Heap objects**: Passed by reference
- **Singleton objects**: Globally unique instance
- **Cache structures**: Shared lookup tables or maps
- **Collection containers**: Arrays, lists, maps, sets
- **External resources**: Files, database connections, network sockets

#### 2.2 Analyze Access Patterns

**Access types**:
- **Read-read**: Generally safe (no modification)
- **Read-write**: Data race (reading an inconsistent state)
- **Write-write**: Data race (lost update)
- **Compound operation**: Non-atomic multi-step operation

**Compound operation examples**:
```
// Pseudocode
counter++                   // Read-modify-write
list.Add(element)           // Check-modify
map[key] = value            // Lookup-insert/update
if (balance >= amount) {
    balance -= amount       // Check-act (TOCTOU)
}
```

### Step 3 — Verify Synchronization Mechanisms

#### 3.1 Synchronization Coverage Check

Verify whether synchronization mechanisms cover all shared resource accesses:

**Checkpoints**:
- Are all read operations protected
- Are all write operations protected
- Is the lock scope complete
- Are there unprotected access paths

**Synchronization patterns** (conceptual level):
```
// Pseudocode: mutual exclusion lock protection
AcquireLock(mutex)
try {
    // Critical section: access shared resource
    sharedData.Modify()
} finally {
    ReleaseLock(mutex)
}

// Pseudocode: atomic operation
atomicVariable.AtomicIncrement()

// Pseudocode: reader-writer lock
AcquireReadLock(rwLock)
try {
    // Read operation
    Read(sharedData)
} finally {
    ReleaseReadLock(rwLock)
}
```

#### 3.2 Effectiveness of Synchronization Mechanisms

Verify the correctness of synchronization mechanisms:
- Is the lock granularity appropriate
- Are there lock ordering issues
- Is memory visibility guaranteed
- Is atomicity satisfied

### Step 4 — Detect Race Conditions

#### 4.1 Common Race Patterns

**Time window races**:
- Check-Then-Act
- Read-Modify-Write
- Double-Checked Pattern

**Execution order dependencies**:
- Initialization order
- Dependence on specific execution timing
- Unsynchronized state transitions

**Example scenarios**:
```
// Scenario 1: Check-act race
if (resource.IsAvailable()) {   // Check
    // Time window: another thread may acquire the resource
    resource.Use()              // Act - may fail
}

// Scenario 2: Non-atomic compound operation
currentValue = counter.Read()
newValue = currentValue + 1
counter.Write(newValue)         // Lost update

// Scenario 3: Double check
if (instance == null) {         // First check
    AcquireLock()
    if (instance == null) {     // Second check
        instance = CreateObject()   // Possible visibility issue
    }
    ReleaseLock()
}
```

---

## Risk Pattern Classification

### CAT-0051 Race Condition (Race Condition)

**Definition**: The program's execution behavior depends on uncontrollable thread execution timing, leading to unpredictable results.

**Trigger conditions**:
- Check-act pattern is not atomic
- Compound operations lack synchronization protection
- Lazy initialization or singleton pattern not correctly synchronized
- State-dependent operations not executed atomically

**General case: account balance check**

```
// Dangerous pattern (pseudocode)
class Account {
    balance = 0

    method Withdraw(amount) {
        if (balance >= amount) {      // Check
            // Time window: another thread may also pass the check
            balance = balance - amount    // Act
            return SUCCESS
        }
        return FAILURE
    }
}

// Race scenario:
// Initial balance: 100
// Thread 1: Withdraw(100) -> check passes (100 >= 100)
// Thread 2: Withdraw(100) -> check passes (100 >= 100)
// Thread 1: balance = 0
// Thread 2: balance = -100  // Wrong! Overdraft
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
class Account {
    balance = 0
    mutex = CreateLock()

    method Withdraw(amount) {
        AcquireLock(mutex)
        try {
            if (balance >= amount) {
                balance = balance - amount
                return SUCCESS
            }
            return FAILURE
        } finally {
            ReleaseLock(mutex)
        }
    }
}
```

**General case: lazy-initialized singleton**

```
// Dangerous pattern (pseudocode)
global instance = null

function GetInstance() {
    if (instance == null) {        // Check
        instance = CreateObject()      // Act - multiple threads may create simultaneously
    }
    return instance
}

// Race scenario:
// Thread 1: check that instance is null
// Thread 2: check that instance is null
// Thread 1: create object A, instance = A
// Thread 2: create object B, instance = B  // Overwrites, object A lost
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
global instance = null
global lock = CreateLock()

function GetInstance() {
    AcquireLock(lock)
    try {
        if (instance == null) {
            instance = CreateObject()
        }
        return instance
    } finally {
        ReleaseLock(lock)
    }
}
```

---

### CAT-0052 Improper Locking (Improper Locking)

**Definition**: The way locks are used causes deadlock, livelock, performance issues, or insufficient protection.

**Trigger conditions**:
- Inconsistent acquisition order of multiple locks
- Improper lock granularity (too large or too small)
- Calling external code or blocking operations while holding a lock
- Circular dependencies caused by nested locks

**General case: deadlock scenario**

```
// Dangerous pattern (pseudocode)
global lockA = CreateLock()
global lockB = CreateLock()

// Thread 1
function Operation1() {
    AcquireLock(lockA)
    // Perform some operations
    AcquireLock(lockB)      // AB order
    // Critical section
    ReleaseLock(lockB)
    ReleaseLock(lockA)
}

// Thread 2
function Operation2() {
    AcquireLock(lockB)
    // Perform some operations
    AcquireLock(lockA)      // BA order - deadlock risk!
    // Critical section
    ReleaseLock(lockA)
    ReleaseLock(lockB)
}

// Deadlock scenario:
// Time 1: Thread 1 acquires lockA
// Time 2: Thread 2 acquires lockB
// Time 3: Thread 1 tries to acquire lockB (held by Thread 2) - blocks
// Time 4: Thread 2 tries to acquire lockA (held by Thread 1) - blocks
// Result: the two threads wait for each other, deadlock
```

**Safe pattern**:
```
// Safe implementation: unified lock order (pseudocode)
function Operation1() {
    AcquireLock(lockA)
    AcquireLock(lockB)      // Unified AB order
    // Critical section
    ReleaseLock(lockB)
    ReleaseLock(lockA)
}

function Operation2() {
    AcquireLock(lockA)      // Unified AB order
    AcquireLock(lockB)
    // Critical section
    ReleaseLock(lockB)
    ReleaseLock(lockA)
}
```

**General case: lock granularity too large**

```
// Dangerous pattern (pseudocode)
class DataProcessor {
    lock = CreateLock()
    dataset = []

    method ProcessAll() {
        AcquireLock(lock)
        // Lock held for too long
        for each data in dataset {
            PerformExpensiveComputation(data)    // CPU-intensive
        }
        PerformNetworkRequest()            // IO blocking
        ReleaseLock(lock)
        // Issue: blocks all other threads from accessing dataset
    }
}
```

**Safe pattern**:
```
// Safe implementation: narrow the lock scope (pseudocode)
class DataProcessor {
    lock = CreateLock()
    dataset = []

    method ProcessAll() {
        localCopy = []
        AcquireLock(lock)
        localCopy = Copy(dataset)   // Fast copy
        ReleaseLock(lock)

        // Perform expensive operations without lock
        for each data in localCopy {
            PerformExpensiveComputation(data)
        }
        PerformNetworkRequest()
    }
}
```

---

### CWD-1130 Missing Synchronization (Missing Synchronization)

**Definition**: Concurrent access to shared resources lacks necessary synchronization mechanisms, leading to data races.

**Trigger conditions**:
- Read and write operations of shared variables are unprotected
- Concurrent modification of collection containers is unsynchronized
- Lazy initialization does not use appropriate synchronization
- Mistakenly assuming certain operations are atomic

**General case: shared counter**

```
// Dangerous pattern (pseudocode)
global counter = 0

function Increment() {
    counter = counter + 1    // Data race
}

function Get() {
    return counter            // Data race
}

// Problem analysis:
// "counter++" actually consists of three operations:
// 1. Read the current value of counter
// 2. Compute the new value (+1)
// 3. Write the new value

// Race scenario (initial value = 0):
// Thread 1: read = 0
// Thread 2: read = 0
// Thread 1: compute = 1, write = 1
// Thread 2: compute = 1, write = 1
// Result: counter = 1 after two increments (should be 2)
```

**Safe pattern**:
```
// Option 1: use a mutual exclusion lock (pseudocode)
global counter = 0
global lock = CreateLock()

function Increment() {
    AcquireLock(lock)
    counter = counter + 1
    ReleaseLock(lock)
}

function Get() {
    AcquireLock(lock)
    value = counter
    ReleaseLock(lock)
    return value
}

// Option 2: use atomic operations (pseudocode)
global counter = CreateAtomicInteger(0)

function Increment() {
    counter.AtomicIncrement()
}

function Get() {
    return counter.AtomicRead()
}
```

**General case: concurrent collection modification**

```
// Dangerous pattern (pseudocode)
global sharedList = []

function Thread1() {
    sharedList.Add(element1)    // Data race
}

function Thread2() {
    sharedList.Add(element2)    // Data race
}

// Problems:
// - Internal state of the list corrupted
// - Elements lost
// - Program crash
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
global sharedList = []
global listLock = CreateLock()

function ThreadFunction(element) {
    AcquireLock(listLock)
    sharedList.Add(element)
    ReleaseLock(listLock)
}
```

---

### CWD-1132 Unsynchronized access to shared data in a multithreaded context

**Definition**: Accessing shared data structures in a multithreaded environment lacks complete synchronization protection.

**Trigger conditions**:
- Iteration and modification of collection containers occur concurrently
- Partial protection of complex data structures
- Object lifecycle management issues
- Iterator or cursor invalidation

**General case: iterator invalidation**

```
// Dangerous pattern (pseudocode)
global sharedList = [1, 2, 3, 4, 5]

// Thread 1: iterate
function ReaderThread() {
    for each element in sharedList {
        Process(element)    // The list may be modified during iteration
    }
}

// Thread 2: modify
function WriterThread() {
    sharedList.Add(6)          // May cause internal reallocation
    sharedList.Remove(firstElement)  // Iterator invalidation
}

// Problems:
// - Iterator invalidation causes crash
// - Reads an inconsistent state
// - Elements skipped or processed twice
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
global sharedList = []
global lock = CreateLock()

function ReaderThread() {
    AcquireLock(lock)
    for each element in sharedList {
        Process(element)
    }
    ReleaseLock(lock)
}

function WriterThread() {
    AcquireLock(lock)
    sharedList.Add(element)
    ReleaseLock(lock)
}
```

**General case: producer-consumer**

```
// Dangerous pattern (pseudocode)
global queue = []

function Producer() {
    task = CreateTask()
    queue.Add(task)        // Data race
}

function Consumer() {
    if (queue.IsNotEmpty()) {     // Check
        task = queue.Take()  // Act - TOCTOU race
        Process(task)
    }
}

// Race scenario:
// Consumer 1: check that queue is non-empty (has 1 element)
// Consumer 2: check that queue is non-empty (has 1 element)
// Consumer 1: take task (queue becomes empty)
// Consumer 2: attempt to take - error! Queue already empty
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
global queue = []
global lock = CreateLock()
global conditionVariable = CreateConditionVariable()

function Producer() {
    task = CreateTask()
    AcquireLock(lock)
    queue.Add(task)
    Notify(conditionVariable)       // Wake up waiting consumers
    ReleaseLock(lock)
}

function Consumer() {
    AcquireLock(lock)
    while (queue.IsEmpty()) {
        Wait(conditionVariable, lock)  // Release lock and wait
    }
    task = queue.Take()
    ReleaseLock(lock)

    Process(task)
}
```

---

### CWD-1134 Incorrect Synchronization (Incorrect Synchronization)

**Definition**: Although a synchronization mechanism is used, it is used incorrectly and still cannot guarantee thread safety.

**Trigger conditions**:
- Incomplete lock scope
- Incorrect critical section protection range
- Mismatched synchronization granularity
- Incorrect use of atomic operations

**General case: lock scope too small**

```
// Dangerous pattern (pseudocode)
class BankAccount {
    balance = 0
    lock = CreateLock()

    method Transfer(targetAccount, amount) {
        // Step 1: debit
        AcquireLock(this.lock)
        this.balance -= amount
        ReleaseLock(this.lock)

        // Intermediate state: money debited but not deposited
        // If the program crashes now, the amount is lost

        // Step 2: deposit
        AcquireLock(targetAccount.lock)
        targetAccount.balance += amount
        ReleaseLock(targetAccount.lock)

        // Issue: transfer is not atomic
    }
}
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
class BankAccount {
    balance = 0
    lock = CreateLock()

    method Transfer(targetAccount, amount) {
        // Lock both accounts simultaneously
        AcquireLock(this.lock)
        AcquireLock(targetAccount.lock)

        if (this.balance >= amount) {
            this.balance -= amount
            targetAccount.balance += amount
        }

        ReleaseLock(targetAccount.lock)
        ReleaseLock(this.lock)
    }
}
```

**General case: atomic operation misuse**

```
// Dangerous pattern (pseudocode)
global atomicCounter = CreateAtomicInteger(0)

function ConditionalIncrement() {
    currentValue = atomicCounter.Read()        // Atomic read
    if (currentValue < 100) {
        newValue = currentValue + 1
        atomicCounter.Write(newValue)          // Atomic write
    }
    // Issue: there is a time window between read and write
}

// Race scenario:
// currentValue = 99
// Thread 1: read = 99
// Thread 2: read = 99
// Thread 1: check < 100, write 100
// Thread 2: check < 100, write 100
// Result: the counter may exceed the limit
```

**Safe pattern**:
```
// Safe implementation: use compare-and-swap (pseudocode)
global atomicCounter = CreateAtomicInteger(0)

function ConditionalIncrement() {
    while (true) {
        currentValue = atomicCounter.Read()
        if (currentValue >= 100) {
            break
        }
        newValue = currentValue + 1
        // Atomic operation: update only if the counter is still the current value
        if (atomicCounter.CompareAndSwap(currentValue, newValue)) {
            break    // Success
        }
        // Retry on failure
    }
}
```

---

### CWD-1135 No timeout set when synchronously accessing remote resources

**Definition**: Performing potentially blocking synchronous operations without setting a timeout, causing threads to possibly block indefinitely.

**Trigger conditions**:
- Lock acquisition has no timeout limit
- Condition variable wait has no timeout
- Network IO operations have no timeout
- External resource access has no timeout

**General case: lock wait without timeout**

```
// Dangerous pattern (pseudocode)
global lock = CreateLock()

function ProcessTask() {
    AcquireLock(lock)              // May block indefinitely
    // Critical section
    ReleaseLock(lock)
}

// Problem scenario:
// If the lock-holding thread crashes or deadlocks,
// other threads will wait forever
```

**Safe pattern**:
```
// Safe implementation: use timeout (pseudocode)
global lock = CreateLock()

function ProcessTask() {
    if (TryAcquireLock(lock, timeout=30s)) {
        try {
            // Critical section
        } finally {
            ReleaseLock(lock)
        }
    } else {
        // Handle timeout
        LogError("acquire lock timeout")
        return FAILURE
    }
}
```

**General case: condition wait without timeout**

```
// Dangerous pattern (pseudocode)
global queue = []
global lock = CreateLock()
global condition = CreateConditionVariable()

function WorkerThread() {
    while (true) {
        AcquireLock(lock)
        while (queue.IsEmpty()) {
            Wait(condition, lock)      // May wait forever
        }
        task = queue.Take()
        ReleaseLock(lock)

        Process(task)
    }
}

// Issue: if there is never a task, the thread blocks forever
```

**Safe pattern**:
```
// Safe implementation (pseudocode)
function WorkerThread() {
    while (notStopped) {
        AcquireLock(lock)

        timedOut = false
        while (queue.IsEmpty() and notStopped) {
            if (not WaitWithTimeout(condition, lock, timeout=60s)) {
                timedOut = true
                break
            }
        }

        if (notStopped and not timedOut) {
            task = queue.Take()
            ReleaseLock(lock)
            Process(task)
        } else {
            ReleaseLock(lock)
            if (timedOut) {
                PerformHeartbeatOrCleanup()
            }
        }
    }
}
```

---

### CWD-1137 Use of non-reentrant functions in a concurrent context

**Definition**: Calling non-reentrant functions in signal handlers, interrupt handlers, or asynchronous callbacks may cause data corruption or deadlock.

**Trigger conditions**:
- Calling non-reentrant-safe functions in signal/interrupt handlers
- Modifying shared state in asynchronous callbacks
- Using locks or allocating memory in handlers
- Calling complex library functions in handlers

**General concepts**:

**Characteristics of reentrant functions**:
- Do not use static or global variables
- Do not modify shared state
- Do not call non-reentrant-safe functions
- All state is passed through parameters

**General case: dangerous operations in signal handlers**

```
// Dangerous pattern (pseudocode)
global logBuffer = []
global lock = CreateLock()

function SignalHandler(signal) {
    // Dangerous operation 1: use a lock
    AcquireLock(lock)                  // May deadlock
    logBuffer.Add("signal received")
    ReleaseLock(lock)

    // Dangerous operation 2: memory allocation
    newObject = AllocateMemory()         // Not reentrant-safe

    // Dangerous operation 3: complex output
    Print("processing signal")           // Usually not reentrant-safe
}

// Problem scenario:
// Main program: acquire lock
// A signal arrives at this moment, interrupting the main program
// Signal handler: attempt to acquire lock - deadlock!
```

**Safe pattern**:
```
// Safe implementation: only set a flag (pseudocode)
global signalReceivedFlag = 0

function SignalHandler(signal) {
    // Only set an atomic flag or simple variable
    signalReceivedFlag = 1
    // Do nothing else
}

function MainLoop() {
    while (true) {
        if (signalReceivedFlag == 1) {
            signalReceivedFlag = 0
            // Handle safely in the main thread
            ProcessSignal()
        }

        // Normal work
        ExecuteTask()
    }
}
```

---

## General Concurrency Principles

### 1. Happens-Before Relationship

**Concept**: Operation A happens-before operation B means the result of A is visible to B.

**How it is established**:
- Program order within the same thread
- Lock release happens-before subsequent acquisition
- Atomic write happens-before atomic read (with an appropriate memory order)
- Thread start happens-before all operations of that thread
- All operations of a thread happen-before thread end detection

### 2. Memory Visibility

**Issue**: Modifications by one thread may not be visible to other threads.

**Causes**:
- CPU cache
- Compiler optimizations
- Instruction reordering

**Solutions**:
- Use synchronization mechanisms (locks, atomic operations)
- Use memory barriers or an appropriate memory order
- Avoid relying on unsynchronized shared state

### 3. Atomicity

**Definition**: An operation executes as an indivisible whole — either it fully completes or it does not execute at all.

**Examples of non-atomic operations**:
- Compound assignment: `x++`, `x += 1`
- Read and write of 64-bit values on 32-bit systems
- Multi-field updates of objects
- Check-modify operations on collections

**Guaranteeing atomicity**:
- Use locks to protect the entire operation sequence
- Use atomic types provided by the language
- Use immutable data structures

### 4. Visibility

**Definition**: When modifications by one thread to a shared variable become visible to other threads.

**Problem scenario**:
```
// Pseudocode
global flag = false
global data = 0

// Thread 1
function Writer() {
    data = 42
    flag = true    // May be reordered before data = 42
}

// Thread 2
function Reader() {
    if (flag) {
        Use(data)  // May read data = 0
    }
}
```

**Solution**: Use appropriate synchronization mechanisms to establish a happens-before relationship.

---

## Summary of Typical Trigger Conditions

| Concurrency issue type | High-frequency trigger conditions |
|------------|------------|
| Race condition | Check-act, read-modify-write, lazy initialization, singleton pattern |
| Improper locking | Inconsistent lock order, improper lock granularity, calling external code while holding a lock |
| Missing synchronization | Unprotected shared variables, concurrent collection access, unsynchronized lazy initialization |
| Unsynchronized access | Iterator invalidation, producer-consumer, lifecycle issues |
| Incorrect synchronization | Wrong lock scope, atomic operation misuse, incomplete critical section |
| No timeout set | Lock wait, condition wait, IO operations, external resource access |
| Non-reentrant | Complex operations in signal handlers, interrupt handling, asynchronous callbacks |

---

## Analysis Conclusion Template

```
## Conclusion
[Issue existence determination] + [Severity assessment: High/Medium/Low] + [Issue type]

## Concurrency Context and Shared Resources
- Concurrency type: [multithreading/multiprocessing/asynchronous tasks/...]
- Execution model: [specific concurrency execution mode]
- Issue location: [file:line number] [function/method name]
- Shared resources: [specific shared variables/objects/resources]
- Access pattern: [read-read/read-write/write-write/compound operation]
- Data flow analysis: [detailed execution path and data flow]

## Evidence Chain and Logical Reasoning
1. Code evidence: the specific code segment showing concurrent access
2. Concurrency analysis: possible thread interleaving scenarios
3. Issue description: the specific concurrency safety issue
4. Reasoning process: analysis based on concurrency principles

## Real Trigger Conditions
1. Concurrency scenario: [specific concurrent execution situation]
2. Execution sequence: [operation sequence that leads to the issue]
3. Trigger difficulty: [Easy/Medium/Hard]
4. Exploitability: [High/Medium/Low]

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Ease of triggering |
| Impact scope | High/Medium/Low | Data corruption/crash/deadlock |
| Stability | High/Medium/Low | Impact on system reliability |
| Performance | High/Medium/Low | Impact on system performance |

## Boundaries and Uncertainty
- Established facts: [clear evidence]
- Assumptions requiring verification: [points requiring further confirmation]
- Suggested investigation directions: [further analysis suggestions]
- Language-specific considerations: [notes specific to the programming language]
```

---

## Typical False Positive Scenarios

**Should not be reported as issues**:
- Shared resources correctly protected by synchronization mechanisms
- Use of immutable objects or value types
- Thread-local storage or thread-private data
- Code in a single-threaded context
- Variables correctly protected by atomic operations
- Concurrency models using message passing instead of shared memory
- Read-heavy, write-light scenarios using reader-writer locks correctly
- Use of thread-safe data structures or libraries

**Common non-issue scenarios**:
```
// Scenario 1: immutable object (pseudocode)
class ImmutableConfig {
    readonly property value1
    readonly property value2

    constructor(v1, v2) {
        value1 = v1
        value2 = v2
    }
}
// Sharing immutable objects across threads is safe

// Scenario 2: thread-local storage (pseudocode)
threadLocalVariable buffer = []
// Each thread has an independent copy of the buffer

// Scenario 3: function-local variables (pseudocode)
function Process() {
    localVariable temp = 0    // Allocated on the stack, thread-private
    temp = Compute()
    return temp
}
```

---

## Non-"Execution Logic" Statement

This document serves only as a knowledge reference and guidance for concurrency issue analysis, and does not represent the execution logic or final judgment of any automated tool. Analysis should:

1. Incorporate the concurrency features of the specific programming language
2. Consider the project's actual concurrency model
3. Evaluate the actual needs of the business scenario
4. Weigh performance against safety
5. Refer to language-specific best practices

Final judgment should be based on:
- The complete code context
- The concurrency semantics of the language
- Runtime environment characteristics
- The actual business requirements
- The balance between performance and safety

---

**Document version**: v1.0
**Scope of application**: General concurrent programming
**Last updated**: 2025-01
