# General Memory Safety Analysis Guide

## Capability Goals

Based on the memory management model and runtime characteristics of the programming language, identify real memory safety risks and avoid false positives based on surface patterns.

---

## Preliminary Assessment

Obtain the following key information:
- **Memory management model**: Manual management/automatic garbage collection/reference counting/ownership system
- **Type system**: Static typing/dynamic typing/degree of type safety
- **Runtime checks**: Bounds checking/null checking/type checking
- **Concurrency model**: Shared memory/message passing/data race protection
- **Input sources**: User input/network data/files/trusted data sources

---

## Analysis Process

### Step 1 — Identify memory-related operations
Locate memory operation patterns in the language:
- **Allocation**: Object creation, collection initialization, dynamic allocation
- **Release**: Explicit release, scope end, garbage collection trigger
- **Copy**: Assignment operations, deep copy, shallow copy
- **Access**: Index access, property access, indirect reference

### Step 2 — Verify bounds and capacity
- Check whether collection/array access has bounds verification
- Verify whether buffer/container capacity is sufficient
- Confirm the length limits of string/sequence operations

### Step 3 — Check input constraints
- Whether external input is validated and sanitized
- Whether size/length/range parameters are trusted
- Whether there are memory-related parameters that can be externally controlled

### Step 4 — Analyze reference lifecycle
- The validity range of references/pointers
- Use of references after object destruction
- Cross-scope reference passing
- Risk of dereferencing null/undefined values

---

## Risk Pattern Classification

### CAT-M001 Unhandled memory allocation failure
Lack of appropriate error handling when a memory allocation operation fails.

**Trigger conditions**:
- The allocation operation returns null/error but is not checked
- Large object allocation may exhaust memory
- Cumulative allocation in loops is not limited
- Allocation in resource-constrained environments

**Analysis points**:
Check the return value handling of allocation operations, verify the completeness of error paths, and confirm the handling logic for resource exhaustion scenarios.

**General example**:
```
// Issue: allocation result not checked
buffer = allocate_memory(size)
buffer.write(data)  // If allocation fails, this will crash

// Improvement: check the allocation result
buffer = allocate_memory(size)
if buffer is null:
    handle_error()
    return
buffer.write(data)
```

---

### CAT-M002 Out-of-bounds access to collections/arrays
Accessing collection elements using an index outside the valid range.

**Trigger conditions**:
- Negative indices (in languages that do not support negative indices)
- Index value greater than or equal to the collection size
- Incorrect loop boundary conditions
- Unvalidated external input index
- Access operations on empty collections

**Analysis points**:
Verify the controllability of the index source, check the correctness of boundary conditions, and confirm whether dynamic changes in collection size are considered.

**General example**:
```
// Issue: index range not validated
index = get_user_input()
value = array[index]  // May be out of bounds

// Improvement: validate the index range
index = get_user_input()
if index < 0 or index >= array.length:
    handle_error()
    return
value = array[index]
```

---

### CAT-M003 Null reference/null pointer dereference
Accessing a reference whose value is null/undefined/uninitialized.

**Trigger conditions**:
- Operations that may return null are not checked
- Uninitialized variables used directly
- Conditional branches cause references to be null
- Handling when lookup/search operations find no result
- Optional types are not checked for presence

**Analysis points**:
Trace the assignment paths of references, verify all cases where they may be null, and check the validation logic before use.

**General example**:
```
// Issue: null value not checked
result = find_item(key)
process(result.data)  // result may be null

// Improvement: check for null
result = find_item(key)
if result is null:
    handle_not_found()
    return
process(result.data)
```

---

### CAT-M004 Use after reference invalidation
Using a reference that points to a destroyed/released object.

**Trigger conditions**:
- Continuing to hold a reference after the object is destroyed
- Collection modification causes iterator/reference invalidation
- Inconsistent object lifecycle across threads
- References captured by closures outlive their scope
- Weak references whose validity is not checked

**Analysis points**:
Analyze the temporal relationship between the object lifecycle and reference usage, verify the effect of collection modification on references, and check reference validity in asynchronous scenarios.

**General example**:
```
// Issue: modifying the collection during iteration
for item in collection:
    if should_remove(item):
        collection.remove(item)  // The iterator may be invalidated

// Improvement: collect and then delete
to_remove = []
for item in collection:
    if should_remove(item):
        to_remove.append(item)
for item in to_remove:
    collection.remove(item)
```

---

### CAT-M005 Resource leak
Allocated resources are not correctly released or reclaimed.

**Trigger conditions**:
- Exception/error paths lack resource cleanup
- Circular references prevent garbage collection
- Long-lived objects hold temporary resources
- Explicitly managed resources are not released
- Event listeners/callbacks are not deregistered

**Analysis points**:
Trace resource release on all code paths, check the completeness of exception handling, and identify possible circular reference patterns.

**General example**:
```
// Issue: error path does not release the resource
resource = acquire_resource()
if operation_fails():
    return  // Resource leak

// Improvement: use try-finally or the RAII pattern
resource = acquire_resource()
try:
    perform_operation()
finally:
    release_resource(resource)
```

---

### CAT-M006 Buffer/container overflow
Writing data exceeding the capacity into a fixed-size buffer or container.

**Trigger conditions**:
- Write length exceeds the buffer size
- String concatenation does not check the total length
- Serialization operations exceed the target capacity
- Cumulative append operations are not size-limited
- Unvalidated external data length

**Analysis points**:
Verify the length parameter of write operations, check the static and dynamic limits of buffer capacity, and confirm length validation of external data.

**General example**:
```
// Issue: data length not validated
fixed_buffer = create_buffer(MAX_SIZE)
data = get_network_data()
fixed_buffer.write(data)  // data may exceed MAX_SIZE

// Improvement: validate and truncate
fixed_buffer = create_buffer(MAX_SIZE)
data = get_network_data()
if data.length > MAX_SIZE:
    data = data.substring(0, MAX_SIZE)
fixed_buffer.write(data)
```

---

### CAT-M007 Integer overflow affecting memory operations
Integer arithmetic overflow leads to memory allocation or access errors.

**Trigger conditions**:
- Overflow when computing memory size via multiplication
- Overflow when accumulating index values via addition
- Type conversion causing value truncation
- User-controllable numeric parameters not range-checked
- Anomalies caused by mixing signed/unsigned values

**Analysis points**:
Check the numeric computations used for memory operations, verify the range limits of integer types, and confirm validation of external numeric inputs.

**General example**:
```
// Issue: multiplication overflow
count = get_user_input()
size = count * ITEM_SIZE  // May overflow
buffer = allocate(size)

// Improvement: check for overflow
count = get_user_input()
if count > MAX_SAFE_COUNT:
    handle_error()
    return
size = count * ITEM_SIZE
buffer = allocate(size)
```

---

### CAT-M008 Type confusion/unsafe type conversion
Unsafe type conversion leads to incorrect memory interpretation.

**Trigger conditions**:
- Forced type conversion bypasses type checking
- Reflection/dynamic type operations are not validated
- Serialization/deserialization type mismatch
- Incorrect generic/template type assumptions
- Trusting the types of external data

**Analysis points**:
Verify the safety of type conversions, check the validation logic of dynamic type operations, and confirm type consistency at serialization boundaries.

**General example**:
```
// Issue: type conversion not validated
obj = deserialize(data)
result = obj as SpecificType  // The type may not match
result.specific_method()

// Improvement: validate the type
obj = deserialize(data)
if not isinstance(obj, SpecificType):
    handle_type_error()
    return
result = obj as SpecificType
result.specific_method()
```

---

### CAT-M009 Concurrent access conflict
Unsafe memory access in a multithreaded/concurrent environment.

**Trigger conditions**:
- Shared data without synchronization protection
- Check-then-use (TOCTOU) race conditions
- Concurrent modification of non-thread-safe collections
- Object destroyed in one thread and accessed in another
- Incorrect atomicity assumptions

**Analysis points**:
Identify shared memory access patterns, verify the completeness of synchronization mechanisms, and check thread safety guarantees.

**General example**:
```
// Issue: no synchronization protection
// Thread 1
if cache.contains(key):
    value = cache.get(key)  // May have been removed by another thread

// Improvement: atomic operation
value = cache.get_or_null(key)
if value is null:
    handle_miss()
```

---

### CAT-M010 Unvalidated external data operations
Using unvalidated external data for memory-related operations.

**Trigger conditions**:
- User input used directly as index/offset
- Length fields in network data not validated
- Size parameters in file parsing used directly
- Pointers/references in deserialized data
- Count/range parameters in API responses

**Analysis points**:
Trace the flow of external data, verify the validation logic of all external inputs, and confirm range and legality checks before use.

**General example**:
```
// Issue: external data not validated
packet = receive_network_packet()
length = packet.read_length_field()
buffer = allocate(length)  // length may be a malicious value

// Improvement: validate the range
packet = receive_network_packet()
length = packet.read_length_field()
if length <= 0 or length > MAX_PACKET_SIZE:
    handle_invalid_packet()
    return
buffer = allocate(length)
```

---

## Code Analysis Perspectives

### 1. Data flow analysis
Trace the complete path of data from the input source to the memory operation, and verify the constraints at each transformation point.

### 2. Control flow analysis
Check the consistency of memory operations on all code paths (including exceptions and error handling).

### 3. Lifecycle analysis
Verify the complete lifecycle of objects/resources from creation to destruction, and identify the validity range of references.

### 4. Concurrency analysis
Identify shared state access patterns and verify the correctness and completeness of synchronization mechanisms.

---

## Language Feature Considerations

Differences in memory safety guarantees across programming languages:

| Feature | High-safety languages | Medium-safety languages | Low-safety languages |
|------|----------|------------|----------|
| Bounds checking | Enforced at runtime | Partial checks | No checks |
| Null safety | Guaranteed by the type system | Runtime checks | Manual checks |
| Memory management | Automatic GC | Reference counting/hybrid | Manual management |
| Type safety | Static strong typing | Dynamic typing | Weak typing |

**Analysis strategy**: Adjust the focus according to language features; focus on logic errors in high-safety languages and on low-level memory operations in low-safety languages.

---

## Typical False Positive Scenarios

The following should not be reported as memory safety issues:
- The language runtime already provides bounds checking protection
- Language-recommended safe APIs are used
- Input data has been sufficiently validated
- Scenarios already excluded by compiler/interpreter static analysis
- Operations on trusted data in an internal controlled environment
- Safe abstractions already provided by frameworks/libraries

---

## Conclusion Template

```
## Conclusion
[Issue existence] + [Severity: High/Medium/Low] + [Risk type]

## Memory Operation Details
- Operation type: [allocation/release/access/modification]
- Operation location: [file:line number] [function/method name]
- Data source: [user input/network/file/internal]
- Relevant language features: [specific language mechanism]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code fragment
2. Data flow tracing: the path from input to the problematic operation
3. Missing validation: the missing check or protection
4. Issue description: the specific memory safety risk

## Real Trigger Conditions
- Input conditions: input characteristics required to trigger the issue
- Trigger path: the execution path that leads to the issue
- External controllability: parameters controlled by the attacker

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Ease of external triggering |
| Impact scope | High/Medium/Low | Data disclosure/crash/code execution |
| Probability of occurrence | High/Medium/Low | Likelihood of triggering in the actual environment |

## Fix Suggestions
**Option 1**: [specific fix plan]
```
[code example]
```

**Option 2 (optional)**: [alternative plan]

**Recommendation**: [recommended plan and rationale]

## Boundaries and Uncertainty
- Established facts: [proven issues]
- Unconfirmed assumptions: [assumptions requiring verification]
- Suggested investigation points: [directions for further checking]
```

---

## Non-"Execution Logic" Statement

This document serves as a knowledge reference and analysis framework and does not represent automated scanning rules or final judgment criteria. Analysis should combine specific language features, business scenarios, and code context for comprehensive reasoning, avoiding mechanical pattern matching.

---

**Document version**: v1.0 | **Scope of application**: General programming language memory safety analysis
