## Capability Goals

Understand business scenarios based on the resource lifecycle, determine real resource management risks, and avoid pattern-matching scanning.

---

## Prerequisite Assessment

Obtain: resource types (memory/files/locks, etc.), ownership model, lifecycle characteristics, whether RAII/smart pointers are used, and whether the environment is multi-threaded.

---

## Analysis Process

### Step 1 — Identify Resource Allocation Points
Locate allocation operations such as `malloc`, `fopen`, `socket`, `lock`, and resource acquisition operations such as `new`, `open`, `acquire`; record handle variables and failure-branch handling.

### Step 2 — Trace the Resource Lifecycle
- **Forward tracing**: from allocation to all exits, ensure every branch releases
- **Backward tracing**: verify from release that it corresponds to a valid allocation, and check for double frees
- **Ownership transfer**: whether resources are handed over across functions, and whether the original holder relinquishes responsibility
- **Review asynchronous flow control**: for asynchronous operations, check whether early returns in callbacks or Promise chains cause resources not to be closed.
- For resources held in listeners, confirm they are removed during destruction
- For arkts-related objects, if a release method is provided, explicit release is required

### Step 3 — Verify Initialization Completeness
- Whether initialization happens immediately after allocation
- Partial initialization risks (some fields of a struct)
- Resource handles initialized to NULL/invalid values

### Step 4 — Check Error Paths
- Cleanup logic for allocation failures
- Consistency of resource release on exception paths
- State flags for partially constructed objects

---

## Risk Patterns

### 1. Resource Leak (CAT-0005)
Allocated resources are not released on all execution paths. For arkts-related objects, if a release method is provided, explicit release is required.
**Trigger**: premature `return`, missed conditional branches, exception paths, objects no longer used but not cleaned up.
**Analysis**: Draw a control flow graph and verify release completeness at every exit.

### 2. Incorrect Initialization (CAT-0053)
Using uninitialized handles or partially constructed structs.
**Trigger**: incomplete conditional initialization, returning partial objects, delayed initialization not flagged, member variables not initialized in the constructor initializer list.
**Analysis**: Check the completeness of objects at all return points, and verify the completeness of constructor initializer lists.

### 3. Uncontrolled Resource Consumption (CAT-0054)
Insufficient control over the allocation and maintenance of limited resources, which may lead to resource exhaustion and performance degradation. If the issue is about memory allocation being too large or too small, it is classified as memory safety and is not the focus here.
**Trigger**:
- CPU resources: excessively deep recursion, infinite loops, while loops without a timeout
- File descriptors/handles: unbounded concurrent open files, unbounded Socket connections
- Thread/process pools: unbounded thread or process creation
- Database connections: connection pool exhaustion, unreleased connections
- Frequent access to the same variable or function causing performance degradation
**Analysis**: Review loop and recursion logic to avoid infinite loops or excessively deep recursion, trace the pairing of resource creation and release, and check whether resource upper limits exist.

### 4. Deserialization of Untrusted Data (CWD-1171)
Deserializing data from untrusted sources without security validation.
**Trigger**:
- Using unsafe deserialization libraries (e.g., Java's ObjectInputStream, Python's pickle)
- Deserialized data not subject to type checking, size limits, or integrity validation
- Directly trusting the field values of deserialized objects
**Analysis**: Trace the deserialized data sources, check whether validation logic exists, and assess possible gadget chains that could be exploited.

### 5. Modification of Assumed Immutable Data (CWD-1172)
Modifying immutable objects passed in from outside, or modifying data structures that should be read-only.
**Trigger**:
- Modifying fields of const objects (misuse of const_cast in C++)
- Modifying string literals or read-only memory regions
- Modifying returned internal buffers or cached data
- Modifying shared data expected to be read-only under multiple threads
**Analysis**: Trace data modification points, verify whether the object should be immutable, and check whether concurrent access risks exist.

### 6. Incorrect Access to protect/private Members (CWD-1176)
Bypassing access control mechanisms to access protected/private members.
**Trigger**:
- Using reflection to access private members
- Using casts to bypass access restrictions
- Abuse of friend classes
- Direct memory operations to access private fields
**Analysis**: Examine how access control mechanisms are bypassed and assess security risks.

### 7. Incorrect clone Method Implementation (CWD-1177)
Issues in object clone method implementation cause shallow copies or resources not being copied correctly.
**Trigger**:
- Only implementing shallow copy without handling pointer/reference types
- Not copying all necessary fields
- Resources not correctly initialized during cloning
- Ignoring exception safety
**Analysis**: Check the implementation completeness of the clone method, verify the semantics of shallow and deep copies, and assess resource management.

### 8. Creating a chroot Jail Without Changing the Working Directory (CWD-1180)
Creating a chroot environment without correctly setting the working directory, which may lead to directory traversal attacks.
**Trigger**:
- Calling chroot without calling chdir
- The chroot directory being accessible by the parent process
- Path concatenation not validated
**Analysis**: Check the chdir operation after the chroot call, and verify the security of the directory path.

### 9. Incorrect Type Conversion (CAT-0055)
Unsafe type conversions cause resources or values to be misinterpreted.
**Trigger**:
- Downcast without type checking (ignoring dynamic_cast failure)
- Numeric type conversion causing overflow or precision loss
- Incompatible pointer type conversion
- C-style casts replacing safe C++ conversions
**Analysis**: Trace the type conversion chain, verify type safety, and check whether runtime type checks exist.

### 10. Cross-Scope References to Resources (CAT-0056)
Resource handles or references passed beyond the scope in which they are valid.
**Trigger**:
- Returning references or pointers to stack variables
- Passing references to temporary objects for long-term storage
- Holding references to destroyed objects in asynchronous callbacks
- Passing short-lived resources across threads
**Analysis**: Trace the reference passing paths and verify whether the object lifecycle covers all usage points.

### 11. Accessing Expired or Closed Resources (CAT-0057)
Accessing closed, expired, or invalid resource handles.
**Trigger**:
- Continuing to use a handle after closing a file/Socket
- Using an already released database connection
- Accessing expired caches, Tokens
- Unintentionally reusing resources after they become invalid
**Analysis**: Trace resource close points, check all subsequent accesses, and verify resource invalidation check logic.

### 12. Resources Not Closed or Incorrectly Released (CAT-0058)
Resource release is done incorrectly or fails.
**Trigger**:

- Incorrect release order (due to dependencies)

- Partial release (only some resources released)

- Incorrect release parameters

- Ignoring the return value of the release function

- Release race conditions under multiple threads

- For resources held in listeners, confirm they are removed during destruction

- For resource-related objects, if a release method is provided, explicit release is required

  **Analysis**: Verify the completeness of release logic, check the release order, and assess failure handling.

### 13. Unsafe Reflection (CWD-1612)
Using reflection mechanisms to bypass security checks or access sensitive fields.
**Trigger**:
- Reflective access to private fields or methods
- Dynamically invoking unvalidated classes/methods
- Reflective loading of untrusted classes
- Bypassing access control security checks
**Analysis**: Trace reflection usage points, verify access control and data validation, and assess security risks.

### 14. Binding to Unrestricted IP Addresses (CWD-1624)
Services binding to all network interfaces or unrestricted addresses.
**Trigger**:
- Binding to 0.0.0.0 or ::(all interfaces)
- No restriction on source IP access
- No distinction between internal and external networks
**Analysis**: Check the network service binding configuration and assess the network exposure surface.

### 15. Passing or Returning Mutable Objects to Untrusted Domains (CWD-1625)
Exposing internal mutable objects to untrusted callers.
**Trigger**:
- Directly returning internal collection objects (such as List/Map)
- Passing mutable member variables to external code
- Returning without copying mutable parameters
- Returning mutable references to internal state via getters
**Analysis**: Check API return values, verify mutability risks, and assess the need for defensive copying.

### 16. Insecure Temporary Files (CAT-0059)
Temporary files created or handled improperly, which may be exploited by attackers.
**Trigger**:
- Predictable temporary file paths
- Incorrect file permissions not set
- Temporary files not deleted in a timely manner
- Creating temporary files in shared directories
- Symlink attacks
**Analysis**: Check the way temporary files are created, verify permission settings, and assess cleanup mechanisms.

### 17. Improper Use of std::move (CWD-1847)
Incorrect use of move semantics causes resource invalidation or unexpected behavior.
**Trigger**:
- Continuing to use the original object after moving
- Calling std::move on const objects
- Misuse in types where move semantics do not apply
- Repeatedly moving container elements within a loop
- Ignoring the object state after moving
**Analysis**: Trace the use of std::move, verify the lifecycle of the moved-from object, and check subsequent accesses.

---

## Code Analysis Perspectives

### Control Flow Analysis
Ensure every execution path releases resources. Check cleanup consistency across `if/else`, `for/while`, `switch`, and `goto`.

### Data Flow Analysis
Trace the handle definition-use chain, verify that initialization occurs before use, and that after use the handle is not used again on error paths.

### Ownership Analysis
Clarify exclusive ownership, shared ownership, and borrow semantics; analyze transfer boundaries and responsibilities.

### Concurrency Analysis
Identify shared resources and verify synchronization mechanisms and atomic operations.

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Resource Type and Lifecycle
- Resource type: [memory/file/lock, etc.]
- Allocation location: [file:line] [function name]
- Release location: [file:line] [function name] or "not released"
- Ownership model: [exclusive/shared/borrow]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines
2. Lifecycle tracing: resource path
3. Defect description: specific issue
4. Reasoning: why it causes the issue

## Real Trigger Conditions
Input conditions, control flow paths, timing conditions

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Resource consumption | High/Medium/Low | |
| Stability | High/Medium/Low | |
| Security | High/Medium/Low | |
| Availability | High/Medium/Low | |

## Fix Suggestions
Option 1 + code example + pros and cons
Recommendation: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points
```

---

## Not an "Execution Logic"

This document is for knowledge reference and structured guidance only; it does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in the context of specific business scenarios rather than perform mechanical matching.

---

## Typical False Positives

Should not be reported:
- Smart pointers that conform to RAII semantics
- Global/static resources that are never released (a design decision)
- Return-to-pool operations for pooled resources
- Deferred release designs
- Allocations not released under `#ifdef DEBUG`
