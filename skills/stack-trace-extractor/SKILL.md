---
name: stack-trace-extractor
description: "Used to precisely extract the core stack traces of multithreaded crashes, deadlocks, or exceptions from log files. Whenever the user mentions a log file path or expresses any intent to troubleshoot a fault, this skill must be triggered immediately, including but not limited to: analyzing logs, looking at errors in logs, troubleshooting service anomalies, localizing the root cause, checking for deadlocks or thread problems, null pointer exceptions (NullPointer, NullPointerException), stack traces (Exception, Traceback), thread crashes. Regardless of how the user phrases it (such as \"analyze error.log\", \"there is an exception in the log\", \"the service crashed again\", \"look at the error\", \"help me troubleshoot the problem\"), as long as a log path or fault diagnosis semantics are involved, this skill must be used. Supports multiple log formats such as log, txt, csv, json, xlsx, and excel."
metadata:
  version: 1.0.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Stack Trace Extractor

## Coverage

- Language scope: Java, Python (mainstream exceptions and concurrency problems).
- Event scope:
    - Exception / Error
    - Multithreaded crash (abnormal thread exit, thread pool task exception)
    - Deadlock (thread mutual locking, wait chain)

## Workflow

> **Important**: Do not use the Read tool to open the log file itself directly. Only pass the path to the script, to avoid filling the context with the contents of large files.

### Step 1: Extract the summary

1. Receive the log file path provided by the user.
2. Run the summary extraction: `python scripts/extract_traces.py "<log_file>" --compact --pretty`
3. Read the returned `total_events` and handle it according to the following branches:
    - **`total_events = 0`**: Inform the user that no exception event was extracted, and suggest confirming whether the log format is a supported type (`.log / .txt / .json / .csv / .xlsx`), or checking whether the log content contains a complete exception section.
    - **`total_events ≤ 5`**: After showing the summary table to the user, perform a full drill-down and analysis on each event one by one.
    - **`total_events > 5`**: Show the summary table to the user, ask which events need focused analysis (or the user says "analyze all"), then analyze them one by one as needed.

### Step 2: Full drill-down

For each event N to be analyzed, run: `python scripts/extract_traces.py "<log_file>" --event N --pretty`

### Step 3: Analyze and output

For each event, perform the following analysis in sequence. **The following three sections must be output strictly in order according to the output template, none of which can be omitted**:

- **Context log**: When `context_block` is non-empty, display it completely line by line; when it is empty, omit this section heading;
- **Raw stack trace**: Output `raw_block` verbatim line by line, without truncation, omission, or replacement with any descriptive text;
- **Root cause analysis**: Contains all subsections — call chain, suspect localization, defect mechanism, fix recommendations, verification steps, related problems, and prevention recommendations — each of which must be output completely.

### Detailed analysis steps

#### Format preprocessing

The script automatically identifies the file format and completes the conversion. Simply pass the path of a file in any format to the script; the Agent does not need to manually read or convert any file:
- `.xlsx / .xls`: The script uses `openpyxl` to read the cells of all Sheets (requires `pip install openpyxl`)
- `.json / .jsonl`: The script extracts fields such as `message` / `msg` / `stack_trace` / `stacktrace` / `exception` / `error` / `stackTrace` / `error_msg` / `detail` from each record
- `.csv`: The script extracts log columns such as `message` / `msg` / `log` / `content` / `stack_trace` / `stacktrace` / `exception` / `error` / `stackTrace` / `error_msg` / `detail`
- `.log / .txt`: Processed directly as text, no preprocessing required
- Compressed formats (`.gz / .zip`): Please decompress manually first, then pass it to the script

#### Event identification

Identify event blocks in the log:
- Java exception: `Exception in thread`, `Caused by`, `at ...(...:line)`
- Java deadlock: `Found one Java-level deadlock`, `BLOCKED`
- Python exception: `Traceback (most recent call last):`, exception type on the last line
- Python thread crash: `Exception in thread Thread-...`

Generate structured entries: `type`, `message`, `thread`, `location`, `kind`, `raw_block`.

#### Deduplication and trimming

Merge and count entries with the same first frame + same exception type, keeping the first raw block.

#### Root cause analysis

For each event, perform the following in sequence:

1. **Match rules**: Based on `analysis-rules.md`, determine the defect type (null handling / concurrency problem / boundary condition / state management / type error / IO exception) and the base confidence (high / medium / low).
2. **Scan high-risk signals**: Check for high-priority code smells in the actual stack frames (see the high-risk signals section), and mark them as soon as they are found.
3. **Call chain**: Display it as an annotated tree diagram, with the following rules:
    - The indentation level corresponds to the call depth, and each level of `└─` represents one call; the outermost business frame is flush left, without `└─`
    - Format of each frame: `methodName()  [fileName:lineNumber]  ← inferred purpose (1-5 chars)`
    - For the root cause frame (the innermost exception location), replace `└─` with `💥` and write out the exception type and message directly
    - If the stack trace exceeds 6 levels, use `│  ... (N framework frames omitted)` as a placeholder for the intermediate non-business framework frames, keeping only the business frames
    - When `Caused by` exists, add one line below the tree diagram: `> Caused by wrapping chain: root cause exception → (wrapped as) → final exception`, with the arrow direction pointing from the root cause to the final throw
    - Method purpose annotations (`←`) are given only when they can be clearly inferred from the method name; do not write them when the name is obscure or uncertain, to avoid misleading
    - **After the tree diagram, 1-3 sentences describing the execution path must be appended**, using natural language to describe "where the request/task enters → which key layers it passes through → where it crashes", to help readers understand the full picture of the call chain
4. **Suspect localization**:
    - **Primary suspect** (the business code line closest to the exception frame): Must include 1 sentence of **evidence explanation** explaining why that line is suspected (e.g., "this frame is the innermost direct throw location of `Caused by`")
    - **Secondary suspect** (the caller, which may be where the data source or parameter construction is wrong): Also include 1 sentence of evidence explanation, indicating how this layer provided wrong input or context for the root cause
5. **Defect mechanism**:
    - **One-sentence root cause summary**: First summarize the core problem in ≤ 20 chars (e.g., "the call chain does not perform a null check on the input parameter")
    - **Expected behavior**: What the code / system should do
    - **Actual behavior**: What the code / system actually does
    - **Reason for mismatch**: Why the two do not match; must cite the specific code path or variable name as evidence
    - **Trigger condition**: Under what condition / data state this defect is triggered; the more specific, the better
6. **Fix recommendations**: Provide Option 1 (recommended) + Option 2, each with a Before/After code snippet (when it can be inferred from the stack trace) + "principle explanation".
7. **Verification steps**: How to confirm the root cause fastest (add logs / add assertions / minimal reproduction test case).
8. **Related problems**: Point out other code paths or downstream callers that may be affected.
9. **Prevention recommendations**: Give 1-2 engineering recommendations to prevent this type of problem from recurring (coding standards / static checks / test completion / configuration hardening).
10. If it is a deadlock, add the thread wait relationships (text diagram).
11. If the confidence is low, proactively state "insufficient evidence" and give a request for the minimum additional information.

## Confidence rating

| Level | Score range | Basis for judgment |
|------|----------|----------|
| High | 80-100% | Direct exception frame / error message clearly points to the code line / exception type fully matches the symptom |
| Medium | 50-79% | Intermediate frame in the call chain / symptom matches but no direct line number evidence |
| Low | <50% | Long inference path / weak evidence / multiple possible root causes → must request more logs |

## High-risk signals

When encountering the following code smells, mark them in the analysis (mark format: ⚑ High-risk signal):

**High priority (basically confirmed as a defect):**
- Chained calls directly without null/None checks
- Lock acquisition order reversed relative to other threads (deadlock)
- Recursive method without a termination condition
- Collection/array accessed directly without bounds checking

**Medium priority (requires further confirmation):**
- Exception swallowed after being caught (empty catch block / `pass`)
- Mutable default argument (Python `def f(lst=[])`)
- Side effects in a pure function (modified an input parameter)
- Deeply nested complex conditions (risk of logic inversion)

## Troubleshooting strategies

When evidence is insufficient, use as needed:

- **Data flow tracing**: Trace the source of variables layer by layer upward from the exception frame; suitable for NPE / AttributeError(NoneType).
- **Binary search troubleshooting**: Add logs in the middle of a large call chain to confirm whether the defect is in the first half or the second half.
- **Hypothesis validation**: List the possible root causes one by one → predict observable evidence for each → check against the logs and eliminate them one by one.
- **Reduce reproduction**: Gradually remove irrelevant code or configuration, reduce it to a minimal reproducible test case, then confirm that the error is still triggered; suitable when log information is vague or framework/third-party library interference is suspected.

## Output template

> **Mandatory requirement**: The following is the output format that must be strictly followed. All sections for each event must be output completely;
> `raw_block` and `context_block` must be presented verbatim line by line, and must not be replaced with summaries, ellipses, or any descriptive text.

~~~markdown
## Exception Summary
| # | Event Type | Defect Type | Type | Message | Thread | Location | Count |
|---|----------|----------|------|------|------|------|------|
| 1 | Exception | Null handling | NullPointerException | user.shippingAddress is null | http-nio-8080-exec-1 | OrderService.java:58 | 3 |
| 2 | Deadlock | Concurrency/Lock | Deadlock | Worker-Thread-1 ↔ Worker-Thread-2 mutually waiting on Lock-A / Lock-B | Worker-Thread-1, Worker-Thread-2 | TransferService.java:61 | 1 |
| 3 | Thread crash | Concurrency/State management | NullPointerException | task.payload is null | pool-1-thread-3 | TaskExecutor.java:47 | 1 |

---

## Event #1 · NullPointerException · http-nio-8080-exec-1

### Context Log
> ERROR/WARN logs before the exception occurred (from `context_block`; show if present, omit this section if absent)

```text
[2026-03-23 17:42:00.460] [...] [http-nio-8080-exec-1] [ERROR] - [Order processing failed, userId=9527, starting rollback]
```

### Raw Stack Trace
> The following is the complete raw stack trace from the log, output line by line, without truncation

```text
java.lang.RuntimeException: Failed to process order for user 9527
    at com.shop.api.OrderController.submitOrder(OrderController.java:34)
    at com.shop.api.OrderController.handle(OrderController.java:21)
    ... 4 more
Caused by: java.lang.NullPointerException: user.shippingAddress is null
    at com.shop.service.OrderService.buildShipment(OrderService.java:58)
    at com.shop.service.OrderService.createOrder(OrderService.java:39)
    at com.shop.api.OrderController.submitOrder(OrderController.java:31)
```

### Root Cause Analysis

#### Call Chain
```
OrderController.submitOrder()          [OrderController.java:31]  ← request entry
  └─ OrderService.createOrder()        [OrderService.java:39]     ← main order creation flow
       └─ OrderService.buildShipment() [OrderService.java:58]
            └─ 💥 NullPointerException: user.shippingAddress is null
```
> Caused by wrapping chain: `NullPointerException` → (wrapped as) → `RuntimeException: Failed to process order for user 9527`

- **Primary suspect (95%)**: `OrderService.java:58` — called a method on `user.shippingAddress` without a null check
- **Secondary suspect (60%)**: `OrderService.java:39` — the caller did not check whether shippingAddress is empty before entering buildShipment

#### Defect Mechanism
- **Expected behavior**: `OrderService.buildShipment()` obtains a valid `shippingAddress` object and builds the shipping information
- **Actual behavior**: `user.shippingAddress` is null, and calling its method throws NullPointerException
- **Reason for mismatch**: `OrderService.createOrder()` did not check whether the user has set a shipping address before calling `buildShipment`
- **Trigger condition**: Triggered when the user placing the order has not filled in a shipping address

#### Fix Recommendations
- **Option 1 (recommended)**: Validate early at the entry of `buildShipment`

  ```java
  // Before
  public Shipment buildShipment(User user) {
      return new Shipment(user.shippingAddress.getCity());
  }

  // After
  public Shipment buildShipment(User user) {
      Objects.requireNonNull(user.shippingAddress,
          "shippingAddress must not be null for userId=" + user.getId());
      return new Shipment(user.shippingAddress.getCity());
  }
  ```

  **Principle explanation**: Intercept at the nearest business layer, converting an implicit NPE into an explicit exception with context information, making it easier for the upper layer to catch it and for log localization

- **Option 2**: Null-check before the call in `OrderService.createOrder()` and return an error response early; the drawback is that the validation logic is scattered and not centralized inside buildShipment

#### Verification Steps
After adding `log.debug("shippingAddress={}", user.shippingAddress)` at `OrderService.java:57`, construct a user request without a shipping address to reproduce, and confirm whether shippingAddress is null

#### Related Problems
- All locations calling `OrderService.buildShipment()` need to be checked to see whether they handle the case where shippingAddress is null
- The nullability contract of the `User.shippingAddress` field needs to be clarified (whether `Optional<Address>` should be used)

#### Prevention Recommendations
- Uniformly wrap optional fields of all external inputs with `Optional<T>` to force callers to handle null values
- Integrate NullAway / SpotBugs `@NonNull` / `@Nullable` annotation checks in CI to intercept null propagation during the build stage

---

## Event #2 · Deadlock · Worker-Thread-1 ↔ Worker-Thread-2

### Raw Stack Trace
> The following is the complete raw deadlock block from the log, output line by line, without truncation

```text
Found one Java-level deadlock:
=============================
"Worker-Thread-2":
  waiting to lock monitor 0x00007f8a... (object 0x..., a com.shop.lock.LockA),
  which is held by "Worker-Thread-1"
"Worker-Thread-1":
  waiting to lock monitor 0x00007f8b... (object 0x..., a com.shop.lock.LockB),
  which is held by "Worker-Thread-2"

Java stack information for the threads listed above:
===================================================
"Worker-Thread-2":
        at com.shop.service.TransferService.withdraw(TransferService.java:82)
        - waiting to lock <0x...> (a com.shop.lock.LockA)
        at com.shop.service.TransferService.transfer(TransferService.java:61)
        - locked <0x...> (a com.shop.lock.LockB)
"Worker-Thread-1":
        at com.shop.service.TransferService.deposit(TransferService.java:105)
        - waiting to lock <0x...> (a com.shop.lock.LockB)
        at com.shop.service.TransferService.transfer(TransferService.java:61)
        - locked <0x...> (a com.shop.lock.LockA)

Found 1 deadlock.
```

### Root Cause Analysis

#### Thread Wait Relationships
```
Worker-Thread-1 ──holds──▶ Lock-A ──waits for──▶ Lock-B ◀──holds── Worker-Thread-2
Worker-Thread-2 ──holds──▶ Lock-B ──waits for──▶ Lock-A ◀──holds── Worker-Thread-1
                                    💥 Circular wait, deadlock
```

- **Primary suspect (95%)**: `TransferService.java:61` (the `transfer` method) — the two threads acquire `Lock-A` / `Lock-B` in opposite order, forming a circular wait
- **Secondary suspect (55%)**: `TransferService.java:82 / 105` — the locking order of `withdraw` and `deposit` is inconsistent with that of `transfer`

#### Defect Mechanism
- **Expected behavior**: `Worker-Thread-1` and `Worker-Thread-2` execute transfers concurrently, each completing `withdraw + deposit` and then releasing the locks
- **Actual behavior**: Thread-1 holds Lock-A and waits for Lock-B; Thread-2 holds Lock-B and waits for Lock-A; both are blocked permanently
- **Reason for mismatch**: The locking order inside the `transfer` method is not fixed, and the lock acquisition order is reversed under different call paths
- **Trigger condition**: Two concurrent transfer requests are triggered at the same time, and the lock resources of the involved accounts form a cross dependency

#### Fix Recommendations
- **Option 1 (recommended)**: Sort globally by resource ID to unify the locking order, breaking the circular wait condition

  ```java
  // Before (locking order determined by the call path, with risk of reversal)
  // Path A: lock lockA first, then lockB
  // Path B: lock lockB first, then lockA

  // After (fixed global order based on account ID)
  Lock first  = fromId < toId ? lockA : lockB;
  Lock second = fromId < toId ? lockB : lockA;
  synchronized (first) {
      synchronized (second) {
          // execute transfer logic
      }
  }
  ```

  **Principle explanation**: All threads acquire locks in the same order, so the cycle "A waits for B, B waits for A" is impossible, fundamentally eliminating the deadlock

- **Option 2**: Switch to `ReentrantLock.tryLock(timeout, TimeUnit)` with timeout abandonment and retry; this can reduce the deadlock duration but cannot fundamentally eliminate it, and it increases retry complexity

#### Verification Steps
In a stress test environment, continuously call `transfer` with high concurrency (≥ 50 threads), and periodically run `jstack <pid> | grep -A5 "deadlock"` to confirm that `Found X deadlock` no longer appears after the fix; or, in a unit test, use two threads to simulate crossed transfers and verify that they no longer block permanently

#### Related Problems
- Investigate other methods in the same class that involve multiple locks, and confirm whether the locking order is consistent with the specification after the fix
- Evaluate whether the two locks can be merged into a single lock or switched to a database row lock, reducing concurrency complexity at the architecture level

#### Prevention Recommendations
- Establish team standards: in multi-lock scenarios, locks must be acquired in a globally sorted order by resource ID; add "locking order" as a mandatory check item in the code review checklist
- Register `ThreadMXBean.findDeadlockedThreads()` at application startup for periodic detection (e.g., every minute), and alert immediately when a deadlock occurs in production

---

## Event #3 · Thread Crash · pool-1-thread-3

### Raw Stack Trace
> The following is the complete raw stack trace from the log, output line by line, without truncation

```text
Exception in thread "pool-1-thread-3" java.lang.NullPointerException: task.payload is null
    at com.shop.worker.TaskExecutor.process(TaskExecutor.java:47)
    at com.shop.worker.TaskExecutor.run(TaskExecutor.java:28)
    at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1136)
    at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:635)
    at java.lang.Thread.run(Thread.java:840)
```

### Root Cause Analysis

#### Call Chain
```
TaskExecutor.run()            [TaskExecutor.java:28]   ← Runnable entry, no try-catch protection
  └─ TaskExecutor.process()   [TaskExecutor.java:47]
       └─ 💥 NullPointerException: task.payload is null
│  ... (ThreadPoolExecutor / Thread framework frames omitted)
```
> Thread crash characteristics: the exception was not caught, and `pool-1-thread-3` exits directly; the thread pool silently adds a new thread, the task result is permanently lost, and it does not trigger caller awareness

- **Primary suspect (95%)**: `TaskExecutor.java:47` — called a method on `task.payload` without a null check
- **Secondary suspect (70%)**: `TaskExecutor.java:28` — `run()` is not wrapped in try-catch, so any unchecked exception will terminate the whole thread

#### Defect Mechanism
- **Expected behavior**: `TaskExecutor.process()` processes the task payload, and after completion the thread returns to the thread pool waiting for the next task
- **Actual behavior**: `task.payload` is null, a chained call throws `NullPointerException`, and the thread crashes and exits directly
- **Reason for mismatch**: `run()` does not catch exceptions; `process()` does not perform a null pre-check on the input parameter `payload`
- **Trigger condition**: Triggered when the `payload` field of the task object submitted to the thread pool is not assigned (null)

#### Fix Recommendations
- **Option 1 (recommended)**: Wrap all task logic inside `run()` with try-catch to ensure the thread stays alive and records the failure

  ```java
  // Before
  public void run() {
      process(task);
  }

  // After
  public void run() {
      try {
          process(task);
      } catch (Exception e) {
          log.error("Task failed, taskId={}", task.getId(), e);
          // As needed: report failure status / retry / send alert
      }
  }
  ```

  **Principle explanation**: Runnable's `run()` does not declare checked exceptions, so any uncaught RuntimeException will terminate the thread; catching uniformly at the entry ensures the thread stays alive while recording the complete context for troubleshooting

- **Option 2**: Set a global fallback with an `UncaughtExceptionHandler` for `ThreadPoolExecutor`; suitable when the Runnable implementation cannot be modified

  ```java
  executor.setThreadFactory(r -> {
      Thread t = new Thread(r);
      t.setUncaughtExceptionHandler((thread, ex) ->
          log.error("Uncaught exception in {}", thread.getName(), ex));
      return t;
  });
  ```

  **Principle explanation**: A fallback solution that cannot prevent the thread crash but ensures the exception is recorded; the fundamental fix still needs to catch inside `run()`

#### Verification Steps
Construct a task with a null `payload` and submit it to the thread pool; confirm that before the fix the thread exits (the thread pool log shows a new thread being created), and after the fix the thread stays alive and the error log is output normally

#### Related Problems
- Check all `Runnable` / `Callable` implementations submitted to this thread pool, and confirm that they all have exception handling
- If `Future` is used to receive the return value, ensure that `Future.get()` is called and `ExecutionException` is caught; otherwise the exception will be silently swallowed
- Investigate the task submitter: on which paths `task.payload` may be null, and whether a pre-check is needed before submission

#### Prevention Recommendations
- Encapsulate unified `SafeRunnable` / `SafeCallable` base classes with built-in try-catch + logging, and force all asynchronous tasks to go through the safe channel after inheriting them
- Introduce thread pool monitoring metrics (compare `completedTaskCount` with the submission volume), and trigger an alert when tasks are silently lost

---

~~~

## Deadlock Text Diagram Template

```text
Thread-A --waits_for--> Lock-1 --held_by--> Thread-B
Thread-B --waits_for--> Lock-2 --held_by--> Thread-A
```

## Constraint Rules

- **Each analyzed event must fully output the following three sections, and must not be omitted or merged for any reason (content duplication, user not explicitly requesting, excessive length, etc.)**:
    1. **Context Log** (show `context_block` verbatim line by line when non-empty; omit this section heading when empty)
    2. **Raw Stack Trace** (`raw_block` verbatim line by line, must not be truncated, rewritten, or replaced with any descriptive text)
    3. **Root Cause Analysis** (call chain + suspect localization + defect mechanism + fix recommendations + verification steps + related problems + prevention recommendations; all seven subsections are indispensable)

  **If any section is missing or replaced by a summary, the output is considered unqualified.**

- **Do not use the Read / file-reading tools to open the log file itself directly**; only pass the file path to the script, let the script handle extraction, and the raw log content must not enter the context. For large files, first use `--compact` for a summary, then `--event N` for drill-down as needed.
- **`raw_block` must be output fully verbatim line by line, and no stack frame may be truncated, omitted, replaced with ellipses, or rewritten; when `context_block` is non-empty, it must likewise be shown fully verbatim, without summarization.**
- Do not fabricate stack frames that do not exist in the log.
- The primary suspect / secondary suspect must come from the actual stack frames, and must not be inferred out of thin air.
- When multiple `Caused by` exist, prioritize the innermost root cause (the last `Caused by`).
- When the confidence is low, do not directly give a "definite root cause"; you must explain the uncertainty.
- The expected behavior / actual behavior of the defect mechanism must be supported by log evidence, and must not rely purely on speculation.
- Before/After code is given only when the specific implementation can be inferred from the stack trace; otherwise keep the textual description.
- Output the summary before the details, and avoid copying large blocks of logs verbatim.
- Do not use adding an empty `try/catch(Exception e){}` or Python `except: pass` as a fix — that only masks the symptom; you must localize and fix the root cause.

## Additional Resources

- Rules and regex: `references/patterns.md`
- Root cause knowledge base: `references/analysis-rules.md`
