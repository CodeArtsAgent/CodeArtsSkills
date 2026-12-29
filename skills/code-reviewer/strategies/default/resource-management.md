# General — Resource Management Issue Analysis Guide (Language-Agnostic)

**Goal**
Determine real risks based on resource lifecycle and business semantics, avoiding mere pattern matching; provide a structured review process, risk classification, and language-agnostic case proof chains (*contains no fix plans or suggestions*).

---

## Preliminary Assessment (facts that must be confirmed first)

* Resource type: memory / files / handles / sockets / connections / locks / subscriptions/listeners / temp files / threads, etc.
* Ownership model: exclusive, shared, borrowed (short-term/long-term), pooled, or framework-managed.
* Lifecycle boundaries: allocation point, usage scope, release point, transfer across scopes.
* Whether there is language runtime or framework management (GC, RAII, automatic closing, etc.).
* Concurrency environment: whether accessed across threads/coroutines, and what synchronization mechanisms exist.
* Async/callback paths: exceptions or early returns in callbacks, Promises/futures, or the event loop.

---

## Analysis Process (collect evidence step by step)

### Step 1 — Locate allocation/acquisition points

Identify all calls with semantics such as `allocate()`/`acquire()`/`open()`/`connect()`/`subscribe()`, and record the variable name, call line, and its failure branches (return error codes, exception branches, null branches).

### Step 2 — Trace the lifecycle (forward & backward)

* **Forward tracing**: Follow the control flow from the allocation point to all exits, and check whether each path has corresponding release or transfer responsibility.
* **Backward tracing**: From the release point upward, confirm whether the corresponding allocation exists, and check for double release/release in multiple places.
* **Ownership transfer**: Whether the resource is transferred via return value, callback parameter, queue, global structure, or message passing; whether the original holder still has subsequent access after transfer.
* **Async paths**: On callback, task failure, timeout, or cancellation paths, check whether resources will be left behind.
* **Listeners/subscriptions**: Pair registration points with deregistration points, and whether registration is cancelled on destruction.

### Step 3 — Verify initialization and validity

* Whether the resource is immediately and fully initialized after allocation (risks of partial initialization/deferred fields).
* Whether handles are explicitly checked for invalid values (null/invalid token), and verified before use.
* State semantics when returning objects/handles: whether "usable" is guaranteed or marked as "partially constructed".

### Step 4 — Error and exception path review

* Whether cleanup paths are complete when allocation fails, construction is partial, or an exception is thrown.
* Release consistency in scenarios with multiple early returns (early return).
* Cases where ignoring return values/error codes causes failed release calls to be overlooked.

### Step 5 — Concurrency and race analysis

* Identify concurrent access and release points for the same resource, and check synchronization/atomicity semantics.
* Whether resource release order dependencies (B can only be safely released after A is released) are respected.
* The interaction between async cancellation/timeout and concurrent release.

### Step 6 — Resource consumption control

* Check resource acquisition in loops/recursion/high-frequency paths, whether there is unbounded growth or pooled resources not returned.
* Whether service-level concurrency limits (file descriptors, connections, threads) may be exhausted.

---

## Detection Points (static/dynamic indicators)

* Static: static paths where allocation calls have no corresponding release calls; returning references to local resources; ownership transfer semantics not visible in function signatures.
* Dynamic/runtime: continuously rising descriptor counts, memory/handle exhaustion, errors such as "resource not released" or "operation performed on a closed resource" appearing in logs.
* Pattern traps: do not misjudge RAII/automatic management or pooled return as leaks.

---

## Risk Patterns (categorized with examples — each item includes trigger conditions and analysis clues)

### 1. Resource Leak (Resource Leak)

**Trigger**: After allocation, some branches do not release; exception/early return paths are missed; async callbacks do not clean up registrations or resources are not returned to the pool.
**Analysis**: The control flow graph covers all exits, annotations mark allocation/release, identify paths without release and list the input conditions that trigger them.

### 2. Use of a released or closed resource (Use-after-release / Use-after-close)

**Trigger**: Continuing to call operations after release/close; async callbacks hold stale handles; deferred access across threads.
**Analysis**: Trace all access points forward from the release point, confirm whether access may occur after release, and record the conditions/time window.

### 3. Double free / Double close (Double free / Double close)

**Trigger**: The same resource is released multiple times in different branches or concurrent paths, or the handle is not cleared/invalidated after release.
**Analysis**: Reverse-match release points to allocation points, and check whether there are multiple release paths without protection.

### 4. Partial or uninitialized use (Partial/Uninitialized init)

**Trigger**: Construction/initialization is interrupted, some fields are not set, or deferred initialization is not marked.
**Analysis**: Check the assignment semantics and return points of all fields of the object/struct, and verify whether there is a path returning a "partially constructed" result.

### 5. Unclear or incorrectly assumed ownership/borrow semantics (Ownership mismatch)

**Trigger**: A resource is returned without clearly stating responsibility; a reference to a stack/temporary resource is passed to long-term storage.
**Analysis**: Trace the transfer chain and annotate responsibility boundaries, determining who should be responsible for release, when, and where.

### 6. Uncontrolled resource consumption (Resource exhaustion / Unbounded growth)

**Trigger**: Creating threads/connections/handles without limits, pooled objects not returned, and continuous allocation in loops.
**Analysis**: Measure allocation frequency, concurrent growth paths, and pooled return behavior, and annotate the paths and preconditions that may reach system limits.

### 7. Cross-scope access or stale references (Dangling reference)

**Trigger**: Returning a reference to a stack/local variable, or storing a temporary object's handle in long-term storage.
**Analysis**: Trace the lifecycle from the reference creation point to the last use point, and determine whether it exceeds the validity period of the original resource.

### 8. Leftover resources in async/event callbacks (Leaked resources in async flows)

**Trigger**: Callbacks are not cancelled, resources are not closed after a task is cancelled or times out, or event registrations are not deregistered.
**Analysis**: List registration points and event trigger/cancel/timeout paths, and check whether deregistration/cancellation covers all termination paths.

### 9. Wrong release order or dependency errors (Wrong release order / dependency issues)

**Trigger**: Dependencies exist between resources, but the reverse release order causes some resources to become invalid or throw exceptions.
**Analysis**: Draw the dependency graph and confirm that the release order is consistent across all paths.

### 10. Incorrect use of pooled/reused resources (Pool misuse)

**Trigger**: Resources taken from the pool are not returned or are used after being returned; state is not reset after reuse.
**Analysis**: Trace the resource checkout/checkin paths, and record exception/early return paths that may arise after checkout.

### 11. Predictable or unsafe temp files/paths (Unsafe temp files)

**Trigger**: Predictable paths, incorrect permission settings, temp files not deleted, or symlink attack surface.
**Analysis**: Locate temp file creation points, and review path construction, permission settings, and cleanup logic.

---

## Typical Examples (pseudocode — language-agnostic, using placeholder function names)

> Note: Examples are only to illustrate trigger conditions and evidence chains, and contain no fix or improvement suggestions.

### Example A — Leak caused by early return after allocation (pseudocode)

```
1 func process(input):
2     h = open_resource("X")    // allocate / acquire
3     if input.invalid:
4         return ERROR          // <- early return path without releasing h
5     use(h)
6     close(h)
```

**Evidence chain**: Allocation point line 2; release point line 6; there is a control flow from line 2 to line 4 that does not include release.
**Reproducible condition**: When input.invalid is true.
**Facts to investigate**: Whether some caller takes over the resource (ownership transfer) or expects the framework to reclaim it automatically (managed semantics).

### Example B — Listener not deregistered in async callback

```
1 subscribe(event, handler)   // register
2 ...
3 // The object/context is destroyed, but unsubscribe is not called
```

**Evidence chain**: Registration point, object destruction point, and missing deregistration.
**Trigger condition**: Object lifecycle ends or the connection is disconnected.
**To confirm**: Who bears the registration/deregistration responsibility, and whether there is a cancellation path that executes on exception or cancellation.

### Example C — Returning a temporary/stack handle (stale reference)

```
1 func get_ref():
2     temp = create_local_resource()
3     return reference_to(temp)   // Return local reference
```

**Evidence chain**: The point where the temporary is created and the point where the reference is returned; the usage location may be after the temporary resource becomes invalid.
**Trigger condition**: The caller uses the reference after the return.

### Example D — Pooled resource not returned (risk of resource exhaustion)

```
1 r = pool.acquire()
2 if error:
3     return
4 // Forgot to return to pool
```

**Evidence chain**: The checkout point exists with the exception early return path, and no return point is seen.
**Trigger condition**: Frequent exception or early return branches lead to pool exhaustion.

### Example E — Continued access after release (use of a closed resource)

```
1 close(conn)
2 conn.send(data)   // Access after release
```

**Evidence chain**: The release point and the subsequent access point are in a control-flow-reachable relationship.
**Trigger condition**: The release path and the subsequent operation are misaligned in the same execution flow or in a concurrent scenario.

---

## Evidence and Conclusion Output Template (for generating language-agnostic review conclusions)

```
## Conclusion
[Issue exists/No issue found + Severity: High/Medium/Low + Risk type: e.g. resource leak/Use-after-release]

## Resource Overview
- Resource type: [memory/file/connection/lock/subscription/...]
- Allocation location: [file:line number/function name/module]
- Suspected release location: [file:line number/function name/module] or "not released"
- Inferred ownership model: [exclusive/shared/borrowed/pooled/managed/unclear]

## Key Evidence Chain (numbered by step)
1. Allocation evidence: [code fragment/line number]
2. Usage path: [key usage line numbers or control flow nodes]
3. Release/deregistration evidence: [code fragment/line number] or "missing"
4. Exception/error branches: [list uncovered branches]
5. Concurrency/async correlation: [list paths that may occur simultaneously]

## Trigger Conditions (reproduction prerequisites)
- Input conditions:
- Control flow paths:
- Timing/concurrency conditions:

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Resource consumption | High/Medium/Low | |
| Stability | High/Medium/Low | |
| Security | High/Medium/Low | |
| Availability | High/Medium/Low | |

## Boundaries and Uncertainty
- Confirmed facts: [...]
- Unconfirmed assumptions: [...]
- Suggested investigation points (for collecting more facts, not fix suggestions):
  - Whether runtime/framework managed semantics exist
  - Whether ownership transfer is documented along the call chain
  - The probability and frequency of concurrent/async triggers
  - Runtime monitoring data (handle counts/error logs)
```

---

## Non-Report/Exempt Scenarios (common misjudgment cases)

* Release behavior guaranteed by managed mechanisms (automatic garbage collection, RAII, the language's built-in context management).
* Intentional long-term holding of resources by global/singleton objects (designed to exist for the lifetime of the process).
* Pooled resources that clearly have return semantics and whose return occurs at a visible location.
* Deferred release that is a business design (documented or explained in comments).
* Not releasing for testing in debug/development mode (and controlled by conditional compilation).

---

## Usage Notes (brief guidance for the review model)

* Prioritize collecting facts (line numbers, call points, control flow branches, concurrency context, exception paths).
* When outputting the conclusion, center on the evidence chain, clearly state what is **proven** and what is **assumed**, and list verifiable investigation points.
* Strictly avoid misjudgments based on language API names: map specific calls to general semantics (allocate/release/transfer/deregister).
* Do not provide fix code or suggestions; give only issue existence, evidence, and points requiring further verification.

---

This document is a general fallback analysis guide for resource management issues. It is intended to provide a unified review process and evidence template on top of existing language/framework-specific rules, helping to determine real risks and form reproducible, verifiable conclusions (contains no fix suggestions).
