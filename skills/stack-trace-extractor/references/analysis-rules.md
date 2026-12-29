<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Analysis Rules

This file provides mapping templates from "exception/deadlock/thread crash" to "root cause and fix recommendations".
When outputting, prioritize matching based on the key frames, messages, and thread context in the log, and avoid generic recommendations.

## Rule Format

- Defect type: The category the exception belongs to (used for the summary table and analysis classification)
- Base confidence: The initial score when this exception type is matched
- High-risk signals: High-priority code smells that should be scanned in the stack frames
- Secondary suspect hint: The direction for searching the caller's suspect location
- Common root causes: Sorted from high frequency to low frequency
- Fix recommendations: Option 1 (recommended) + Option 2 (alternative)
- Verification steps: The fastest way to confirm the root cause
- Prevention recommendations: Engineering practices to prevent this type of problem from recurring

---

## Java Rules

### NullPointerException
- Defect type: Null handling
- Base confidence: High (the direct exception frame is explicit)
- High-risk signals: ⚑ No null check in chained calls (e.g., `obj.getA().getB()`); ⚑ Method return value used directly without checking
- Secondary suspect hint: Check the frame above the exception frame to see whether the passed parameters or return value may be null
- Common root causes: Object not initialized; an intermediate object in a chained call is null; dependency injection failure.
- Fix recommendations:
  - Option 1 (recommended): Add `Objects.requireNonNull(obj, "description")` at the service layer for uniform interception, throwing a meaningful business exception
  - Option 2: Switch to wrapping nullable return values with `Optional<T>`, forcing callers to handle the null case
- Verification steps: Add `log.debug("obj={}", obj)` above the exception frame, then reproduce, and confirm whether the object is null.
- Prevention recommendations:
  1) Uniformly wrap the return values of all external dependencies (DB/API) with `Optional<T>`
  2) Integrate NullAway / SpotBugs `@NonNull` static checks in CI to intercept null propagation during the build stage

### ConcurrentModificationException
- Defect type: Concurrency problem
- Base confidence: High (the symptom directly corresponds to the exception name)
- High-risk signals: ⚑ `add/remove/put` operations during iteration; ⚑ Multiple threads sharing a mutable collection without lock protection
- Secondary suspect hint: Check where the collection is modified; usually in the same method or on a multi-thread-shared code path
- Common root causes: Concurrent modification while iterating a collection.
- Fix recommendations:
  - Option 1 (recommended): In single-threaded scenarios, use `Iterator.remove()` or first copy with `new ArrayList<>(list)` before iterating
  - Option 2: In multi-threaded scenarios, replace with `CopyOnWriteArrayList` / `ConcurrentHashMap`
- Verification steps: Add logging at the collection modification site to print the thread name, and confirm whether multiple threads are operating at the same time.
- Prevention recommendations:
  1) Code Review standards: Directly modifying the iterated collection inside an iteration block is prohibited
  2) In multi-threaded scenarios, uniformly use the concurrent collections in the `java.util.concurrent` package

### DeadLock / ThreadBlocked
- Defect type: Concurrency problem
- Base confidence: High (the JVM has an explicit deadlock marker) / Medium (only BLOCKED with no cross-reference)
- High-risk signals: ⚑ The `locked` and `waiting to lock` addresses of two threads form a cycle; ⚑ Multiple levels of nested `synchronized`
- Secondary suspect hint: Cross-search the lock addresses held and waited for by the two BLOCKED threads
- Common root causes: Inconsistent lock order; lock not released; circular dependency in the wait chain.
- Fix recommendations:
  - Option 1 (recommended): Unify the global locking order (sorted by resource ID) to eliminate the circular wait
  - Option 2: Switch to `tryLock(timeout, unit)` + fallback on failure, to avoid infinite blocking and log it
- Verification steps: Compare the `locked` and `waiting to lock` addresses of the two threads and confirm the circular wait relationship.
- Prevention recommendations:
  1) Document the global lock order convention and check it one by one during Code Review
  2) Periodically run `jstack` or enable `-XX:+PrintConcurrentLocks` to monitor thread states

### OutOfMemoryError
- Defect type: State management
- Base confidence: High (the error type directly corresponds)
- High-risk signals: ⚑ Unbounded cache or static collection that keeps growing; ⚑ Large objects repeatedly created in a loop without being released
- Secondary suspect hint: Check business code paths that frequently allocate large objects or where caches hold references
- Common root causes: Object leak; unbounded cache growth; bulk loading of large objects.
- Fix recommendations:
  - Option 1 (recommended): Use MAT / jmap to localize the hot classes in the GC Root reachability chain, and fix the leak specifically
  - Option 2: Add an LRU upper limit and TTL to caches; switch large data to batched streaming processing
- Verification steps: Use `jmap -histo <pid>` to find the class with the most instances and confirm the source of memory usage.
- Prevention recommendations:
  1) Caches must be configured with a size upper limit and an expiration policy (Guava Cache / Caffeine)
  2) Integrate memory stress test cases in CI and monitor heap growth trends

### StackOverflowError
- Defect type: Boundary condition
- Base confidence: High (repeated frames in the call stack are the evidence)
- High-risk signals: ⚑ The same method appears repeatedly in the stack frames; ⚑ No input boundary validation at the entry of the recursive method
- Secondary suspect hint: Check the method corresponding to the repeatedly appearing stack frame and find its recursion entry
- Common root causes: Missing recursion termination condition; abnormal recursion depth; mutual recursion.
- Fix recommendations:
  - Option 1 (recommended): Complete the termination condition and add input parameter boundary protection (e.g., a depth upper limit)
  - Option 2: Switch to an iterative implementation, using an explicit stack (`Deque`) instead of recursion
- Verification steps: Print the call depth counter at the entry of the recursive method and confirm whether there is a non-terminating path.
- Prevention recommendations:
  1) Recursive methods must have documentation explaining the maximum expected depth and termination condition
  2) Unit tests must cover boundary inputs (empty collection, single node, maximum depth)

### RejectedExecutionException
- Defect type: State management
- Base confidence: High
- High-risk signals: ⚑ Tasks still submitted after the thread pool is shut down; ⚑ No bounded queue capacity planning
- Secondary suspect hint: Check the capacity configuration and task submission rate where the thread pool is created
- Common root causes: Thread pool already shut down; queue full.
- Fix recommendations:
  - Option 1 (recommended): Configure `CallerRunsPolicy` or custom degradation logic, while monitoring the queue length
  - Option 2: Increase `corePoolSize` / `queueCapacity`, and stop submissions in the shutdown process
- Verification steps: Print the thread pool's `getActiveCount()` / `getQueue().size()` to confirm the actual load at rejection time.
- Prevention recommendations:
  1) Bring thread pool configuration into the observability system, and alert when queue usage exceeds the threshold
  2) Explicitly `shutdown` + `awaitTermination` in application startup/shutdown hooks to prevent task loss

### TimeoutException / SocketTimeoutException
- Defect type: IO exception
- Base confidence: High (directly corresponds to the timeout scenario)
- High-risk signals: ⚑ Timeout configuration does not match the SLA; ⚑ No retry and circuit breaker protection
- Secondary suspect hint: Check downstream service response time monitoring and confirm which layer timed out
- Common root causes: Downstream is slow; timeout configuration too small; network jitter.
- Fix recommendations:
  - Option 1 (recommended): Separate connection timeout from read timeout and align them with the SLA; add a circuit breaker (Resilience4j)
  - Option 2: Use link tracing to localize slow call nodes and optimize them specifically
- Verification steps: Print the target URL of the call and the actual elapsed time, and compare with the SLA to confirm the source of the timeout.
- Prevention recommendations:
  1) All external calls must be configured with explicit timeouts; using the default infinite wait is prohibited
  2) Integrate a circuit breaker (Resilience4j CircuitBreaker) and configure a fallback

### IllegalArgumentException / IllegalStateException
- Defect type: Logic error
- Base confidence: Medium (needs to be confirmed with the message)
- High-risk signals: ⚑ The caller passes through directly without parameter validity checks; ⚑ The state machine has skip-step transitions
- Secondary suspect hint: Check the caller's input parameter construction logic
- Common root causes: Invalid parameter; object state does not meet preconditions.
- Fix recommendations:
  - Option 1 (recommended): Add `Guava Preconditions.checkArgument` / `checkState` pre-assertions in the caller
  - Option 2: Validate uniformly at the callee's entry, throwing a business exception with context
- Verification steps: Print the exception message, localize the specific invalid value, and trace its construction source.
- Prevention recommendations:
  1) Establish a unified parameter validation utility class and force all public method entries to call it
  2) Add unit tests for enum and state machine transitions covering invalid paths

### ClassNotFoundException / NoClassDefFoundError
- Defect type: Type error
- Base confidence: High (directly points to the missing class name)
- High-risk signals: ⚑ The target jar is missing from the packaged artifact; ⚑ Multi-version dependency conflict
- Secondary suspect hint: Check the classpath configuration and the Maven/Gradle dependency tree
- Common root causes: The jar is missing from the classpath; dependency version conflict.
- Fix recommendations:
  - Option 1 (recommended): Use `mvn dependency:tree | grep <class>` to localize the conflicting version and then exclude the old version
  - Option 2: Check whether the target class exists in the packaged artifact with `jar -tf`
- Verification steps: Directly search for the class name in the exception and confirm whether the jar containing it is on the runtime classpath.
- Prevention recommendations:
  1) Add a dependency conflict detection step (`enforcer` plugin) in the CI build stage
  2) Pin the versions of key dependencies to avoid implicit upgrades of transitive dependencies

### SQLException / DataIntegrityViolationException
- Defect type: State management
- Base confidence: High (the message usually contains the specific reason)
- High-risk signals: ⚑ No uniqueness pre-check at the business layer; ⚑ No idempotency design for batch writes
- Secondary suspect hint: Check the business code that triggered the SQL and whether the input parameters violate constraints
- Common root causes: SQL syntax error; unique constraint/foreign key conflict; transaction isolation level problem.
- Fix recommendations:
  - Option 1 (recommended): Perform a uniqueness pre-check at the business layer (idempotent Token / check-then-write) to avoid constraint conflicts
  - Option 2: Print the full SQL + parameters and execute manually in the database to localize the specific reason
- Verification steps: Print the full SQL and parameter values and execute manually in the database to confirm.
- Prevention recommendations:
  1) Implement idempotent design for important write operations (unique index + idempotent Token)
  2) Integration tests cover boundary scenarios (duplicate submission, concurrent writes)

---

## Python Rules

### AttributeError (NoneType)
- Defect type: Null handling
- Base confidence: High (NoneType directly corresponds to a None reference)
- High-risk signals: ⚑ Method return value used for attribute access directly without checking; ⚑ Chained attribute access without protection
- Secondary suspect hint: Trace the source of the target object (method return value or external input) one frame up
- Common root causes: Variable may be None but is not protected; method returns None but the caller does not check.
- Fix recommendations:
  - Option 1 (recommended): Add `if x is not None` protection, or switch to the `Optional` pattern for uniform null handling
  - Option 2: Use type annotations + mypy static checks to intercept at the CI stage
- Verification steps: Add `print(f"obj={obj!r}")` above the exception frame, then reproduce, and confirm whether the object is None.
- Prevention recommendations:
  1) Enable mypy strict mode for the whole project, prohibiting implicit `Optional` propagation
  2) Add explicit type annotations (`Optional[T]` / `T | None`) to methods that may return None

### TypeError / ValueError
- Defect type: Type error
- Base confidence: Medium (needs to be combined with the type or value information in the message)
- High-risk signals: ⚑ External data used directly without schema validation; ⚑ Implicit type conversion
- Secondary suspect hint: Check the construction of entry parameters or the external data parsing logic
- Common root causes: Invalid parameter type or value; external data used directly without validation.
- Fix recommendations:
  - Option 1 (recommended): Use pydantic / jsonschema for structured validation at the entry, failing early
  - Option 2: Add `isinstance` checks + explicit TypeError messages
- Verification steps: Print the types and values of the variables involved in the exception frame, and confirm the specific source of invalidity.
- Prevention recommendations:
  1) Uniformly parse external inputs (HTTP request body, configuration files, message queues) with pydantic models
  2) Integrate mypy / pyright static type checks in CI

### KeyError / IndexError
- Defect type: Boundary condition
- Base confidence: High (the message directly gives the missing key or out-of-bounds index)
- High-risk signals: ⚑ dict accessed directly with `[]` without a default value; ⚑ list access without length boundary checks
- Secondary suspect hint: Check the construction source of the container data (API response / database / configuration file)
- Common root causes: Container access out of bounds or key not found; upstream data structure does not match expectations.
- Fix recommendations:
  - Option 1 (recommended): `dict.get(key, default)` / `lst[i] if i < len(lst)` + upstream data structure validation
  - Option 2: Validate upstream data with a pydantic model to clarify the field contract
- Verification steps: Print the container contents and the actual key/index, and confirm whether it is due to missing fields in upstream data.
- Prevention recommendations:
  1) Prohibit direct `[]` indexing of external data; uniformly use the `get()` method with a default value
  2) Establish contract tests (Contract Testing) for third-party API responses

### RuntimeError: dictionary changed size during iteration
- Defect type: Concurrency problem
- Base confidence: High (the message fully matches)
- High-risk signals: ⚑ `dict[key] = ...` or `del dict[key]` inside an iteration block; ⚑ dict shared across multiple threads
- Secondary suspect hint: Locations in the same code path that write to the same dict
- Common root causes: Modifying the dict during iteration; sharing a dict across multiple threads without locking.
- Fix recommendations:
  - Option 1 (recommended): Snapshot first with `list(d.items())` then iterate; simplest for single-threaded scenarios
  - Option 2: In multi-threaded scenarios, switch to `threading.Lock` protection or operate on a copy after `copy.copy(d)`
- Verification steps: Add thread name logging at the iteration block and the write operation to confirm whether it is concurrent modification by multiple threads.
- Prevention recommendations:
  1) Code Review standards: Prohibit directly adding or deleting keys inside the loop body when iterating a dict
  2) Switch multithread-shared state to thread-safe containers or lock-based encapsulation

### RecursionError
- Defect type: Boundary condition
- Base confidence: High (repeated frames in the call stack are the evidence)
- High-risk signals: ⚑ Recursive method without input boundary protection; ⚑ Mutual recursion (A→B→A)
- Secondary suspect hint: Check the recursion entry of the method corresponding to the repeated stack frame and confirm the trigger condition
- Common root causes: Insufficient recursion termination conditions; mutual recursion (A calls B, B calls A).
- Fix recommendations:
  - Option 1 (recommended): Add explicit base conditions and input parameter boundary protection (e.g., maximum depth)
  - Option 2: Switch to an iterative (explicit stack) implementation to fundamentally eliminate the recursion depth limit
- Verification steps: Print the call depth at the recursion entry and confirm the trigger path and abnormal input.
- Prevention recommendations:
  1) Recursive functions must have documentation explaining the termination condition and maximum expected depth
  2) Unit tests cover boundary inputs (empty, single element, extremely deep structure)

### MemoryError
- Defect type: State management
- Base confidence: High
- High-risk signals: ⚑ One-shot `list()` materialization of large datasets; ⚑ Global or class variables holding references to large numbers of objects
- Secondary suspect hint: Check business code that loads at once or cumulatively holds large numbers of objects
- Common root causes: Loading excessively large data at once; intermediate results not released; unbounded cache.
- Fix recommendations:
  - Option 1 (recommended): Switch to generators (`yield`) and chunked processing to avoid full materialization
  - Option 2: Use `tracemalloc` to localize memory hot spots and then optimize specifically
- Verification steps: Capture memory snapshots with `tracemalloc` and compare before/after differences to localize the growth source.
- Prevention recommendations:
  1) Prioritize streaming/generator patterns for big data processing scenarios; one-shot `list()` of full data is prohibited
  2) Integrate memory stress testing in CI and fail the build when it exceeds the threshold

### Thread Crash (Exception in thread Thread-N)
- Defect type: Concurrency problem
- Base confidence: High (there is an explicit thread name and Traceback)
- High-risk signals: ⚑ Thread function without a top-level try-except; ⚑ ThreadPoolExecutor without calling `future.result()`
- Secondary suspect hint: Check the caller of the thread function (where the thread is created) and confirm whether the startup parameters are correct
- Common root causes: Thread function did not catch the exception; `ThreadPoolExecutor` did not call `future.result()` to perceive the exception.
- Fix recommendations:
  - Option 1 (recommended): Uniformly `try-except Exception` at the thread entry + error reporting; configure `threading.excepthook`
  - Option 2: Switch `ThreadPoolExecutor` to `as_completed` + `future.result()` to actively perceive exceptions
- Verification steps: Add logging at the thread function entry to confirm the startup parameters, reproduce, then compare the thread name with the task type.
- Prevention recommendations:
  1) All thread functions must have top-level exception catching and structured log reporting
  2) Use `threading.excepthook` (Python 3.8+) to configure global thread exception monitoring

### Python Deadlock
- Defect type: Concurrency problem
- Base confidence: Medium (Python has no native deadlock detection; needs to be inferred from the hang symptom)
- High-risk signals: ⚑ Inconsistent `lock.acquire()` order in multiple places; ⚑ `Queue.join` without a corresponding `task_done()`; ⚑ Blocking IO calls in asyncio
- Secondary suspect hint: Check all `with lock:` / `lock.acquire()` code paths and find where the acquisition order is inconsistent
- Common root causes: Lock order reversal; lock not released; `Queue.join` without a corresponding `task_done()`; asyncio blocking IO.
- Fix recommendations:
  - Option 1 (recommended): Unify the lock order (sorted by `id(lock)`) and mandate the `with lock:` statement
  - Option 2: In asyncio, wrap blocking calls as `loop.run_in_executor` to avoid stalling the event loop
- Verification steps: Get a thread dump with SIGQUIT (Linux) / Ctrl+Break (Windows), and check whether all threads are stuck waiting for locks.
- Prevention recommendations:
  1) Document the global lock acquisition order and check multi-lock code paths one by one during Code Review
  2) Periodically use `faulthandler.dump_traceback_later()` to monitor thread hangs

### ZeroDivisionError
- Defect type: Boundary condition
- Base confidence: High (the direct exception frame is explicit)
- High-risk signals: ⚑ No non-zero denominator check before division; ⚑ The denominator comes from user input or external data
- Secondary suspect hint: Check the assignment source of the denominator variable (user input / configuration / computation result)
- Common root causes: Denominator is 0; dynamic computation result not validated.
- Fix recommendations:
  - Option 1 (recommended): Add `if divisor == 0: raise ValueError("divisor must not be zero")` before division
  - Option 2: Uniformly validate the numeric range of user input or external data (intercept at the entry)
- Verification steps: Print the denominator variable value and its source, and confirm when it is 0.
- Prevention recommendations:
  1) Functions involving division must state the preconditions (denominator non-zero) in their documentation
  2) Unit tests must cover the boundary test case where the denominator is 0

### ImportError / ModuleNotFoundError
- Defect type: Type error
- Base confidence: High (the message directly gives the missing module name)
- High-risk signals: ⚑ The dependency is missing from requirements.txt; ⚑ The virtual environment is not activated
- Secondary suspect hint: Check whether requirements.txt / pyproject.toml includes this dependency
- Common root causes: Dependency not installed; virtual environment not activated; module name misspelled.
- Fix recommendations:
  - Option 1 (recommended): `pip install <module>` and update `requirements.txt`, pinning the version in CI
  - Option 2: Confirm the current Python environment (`which python`) and ensure the virtual environment is activated
- Verification steps: Use `pip show <module>` to confirm it is installed, and `python -c "import <module>"` to validate.
- Prevention recommendations:
  1) Use `pip-tools` / `poetry` to lock dependency versions and avoid environment drift
  2) CI installs dependencies from a clean virtual environment and runs tests to ensure requirements.txt is complete

---

## Confidence Strategy

| Situation | Confidence adjustment |
|------|------------|
| Exception type + key frame + message all consistent | High, output the primary suspect directly |
| Exception type consistent, but no key frame line number | Downgrade to medium, need to explain the missing evidence |
| Only a symptom with no stack trace / all frames are framework code | Low, must request more logs from the user (business code frames, thread dump, etc.) |
| Multiple possible root causes | Medium, list all hypotheses and annotate each one's confidence |
