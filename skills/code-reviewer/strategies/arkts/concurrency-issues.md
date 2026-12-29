<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# ArkTS Concurrency Issue Analysis Guide

## Capability Goal

Based on the ArkTS concurrency model and memory consistency model, determine real thread-safety risks, identify triggerable race conditions, and distinguish concurrency-safe scenarios from false positives.

---

## Prerequisites

Obtain:
- **Concurrency model**: TaskPool (task pool), Worker threads, asynchronous concurrency (async/await, Promise)
- **Memory model**: Actor model (isolated memory space), shared memory (sendableClass)
- **Shared resources**:
  - Sendable data: classes decorated with @Sendable, collections.Array/Map/Set
  - Cross-thread data: serializable objects passed via postMessage
  - Global singletons, AppStorage, LocalStorage
- **Synchronization mechanisms**:
  - ArkTS has no traditional lock mechanism; it relies on the Actor model
  - Atomic operations: Atomics API
  - Message passing: postMessage/on/once
- **Asynchronous operations**: Promise, async/await, callback functions, EventEmitter
- **Whether Sendable is used**: collections library, @Sendable classes, @Concurrent decorator

---

## Analysis Process

### Step 1 — Identify Concurrency Patterns

Locate concurrency execution points:
- **TaskPool tasks**: `taskpool.execute()`, `Task.constructor()`, `TaskGroup`
- **Worker threads**: `new Worker()`, `worker.postMessage()`
- **Asynchronous concurrency**: `async` functions, `Promise`, `@Concurrent` decorator
- **Timers**: `setTimeout()`, `setInterval()`
- **UI event loop**: component event callbacks, lifecycle callbacks
- **Concurrent container operations**: concurrent access to `collections.Array`, `collections.Map`

**Key characteristics of the ArkTS concurrency model**:
```typescript
// TaskPool - lightweight task concurrency
import taskpool from '@ohos.taskpool';

@Concurrent
function heavyTask(data: number): number {
  return data * 2;
}

// Task submission
let task = new taskpool.Task(heavyTask, 100);
taskpool.execute(task).then(result => {
  console.log('Result:', result);
});

// Worker - independent thread with isolated memory
// main thread
let worker = new worker.ThreadWorker('workers/MyWorker.ts');
worker.postMessage({ type: 'start', data: 100 });
worker.on('message', (msg) => {
  console.log('Received from Worker:', msg);
});
```

### Step 2 — Trace Shared Resource Access

**Note on ArkTS specifics**: by default the Actor model is used with memory isolation between threads, but there are exceptions:

- **Sendable data sharing**:
  - Classes decorated with `@Sendable` can be referenced across threads
  - The `collections` library containers (Array/Map/Set) support concurrent access
  - Check whether data races exist

- **AppStorage/LocalStorage**:
  - Application-level global state that may be accessed concurrently by multiple components
  - Verify read/write protection

- **Singleton pattern**:
  - Static instances may be accessed in multiple concurrent contexts
  - Lazy initialization carries race risk

**Key tracing points**:
1. Identify `@Sendable` classes and `collections` containers
2. Check the access patterns of global state (AppStorage, singletons)
3. Analyze data passing between TaskPool tasks
4. Verify data consistency of Worker message passing

### Step 3 — Verify Synchronization Mechanisms

**ArkTS synchronization strategies**:
1. **Actor model isolation** (recommended):
   - Each Worker/TaskPool task has independent memory
   - Communicate through message passing with automatic serialization/deserialization

2. **Sendable + atomic operations**:
   - Use `Atomics` for atomic reads and writes
   - `collections` containers have built-in thread-safety guarantees

3. **Message queues**:
   - Serialize operations via `postMessage`
   - Avoid directly sharing mutable state

**Check points**:
- Whether Sendable objects are incorrectly assumed to be automatically thread-safe
- Whether atomic operations are correctly used in Sendable classes
- Whether message passing may cause ordering problems
- Whether race conditions are caused by callback hell

### Step 4 — Detect Race Conditions

**ArkTS-specific race scenarios**:
1. **Non-atomic compound operations on Sendable objects**
2. **check-then-act on AppStorage**
3. **Timing dependencies in Worker message handling**
4. **Assumptions about TaskPool task completion order**
5. **Races between asynchronous operations and UI updates**

---

## Risk Pattern Classification

### CAT-0051 Race Condition

The application's execution behavior depends on the relative execution timing of multiple TaskPool tasks or Worker threads, leading to inconsistent state when execution order cannot be guaranteed.

**Trigger conditions**:
- check-then-act on Sendable objects is not atomic
- read-modify-write operations on AppStorage are not synchronized
- Multiple TaskPool tasks modify shared Sendable data simultaneously
- Worker message handling depends on a specific order that is not guaranteed
- Incorrect assumptions about when asynchronous operations complete

**Analysis method**:
1. Identify all modification operations on shared Sendable state
2. Check whether a check-then-act time window exists
3. Verify whether compound operations are made atomic using Atomics
4. Trace TaskPool execution paths that may lead to inconsistency

**Typical vulnerability patterns**:

```typescript
// Dangerous: non-atomic increment on a Sendable object
@Sendable
class Counter {
  count: number = 0;

  increment(): void {
    this.count++; // non-atomic: read -> modify -> write
  }
}

let counter = new Counter();
// Concurrent increment calls from multiple TaskPool tasks cause counting errors

// Dangerous: check-then-act on AppStorage
// Task 1
if (AppStorage.get('user') === undefined) {
  // time window! Task 2 may check and initialize at the same time
  AppStorage.setOrCreate('user', new User());
}

// Dangerous: relying on TaskPool task completion order
let results: number[] = [];
for (let i = 0; i < 10; i++) {
  taskpool.execute(new taskpool.Task(processData, i))
    .then(result => {
      results.push(result); // order not guaranteed!
    });
}

// Safe: use atomics with Atomics
import { collections } from '@kit.ArkTS';

@Sendable
class SafeCounter {
  private buffer: SharedArrayBuffer = new SharedArrayBuffer(4);
  private view: Int32Array = new Int32Array(this.buffer);

  increment(): void {
    Atomics.add(this.view, 0, 1); // atomic increment
  }

  get count(): number {
    return Atomics.load(this.view, 0);
  }
}

// Safe: use TaskGroup to guarantee order
let group = new taskpool.TaskGroup();
for (let i = 0; i < 10; i++) {
  group.addTask(new taskpool.Task(processData, i));
}
let results = await taskpool.execute(group); // results match the task insertion order

// Safe: use concurrent collections
let safeArray = new collections.Array<number>();
// collections containers guarantee thread safety internally
```

**Protective measures**:
- Use the `Atomics` API for atomic operations
- Use the concurrent-safe containers of the `collections` library
- Avoid implementing compound operations in Sendable objects; use message passing instead
- Use `TaskGroup` to manage task dependencies and ordering
- Encapsulate state within a single Actor (Worker) to avoid cross-thread sharing

---

### CAT-0052 Improper Locking

**Note**: ArkTS does not provide a traditional lock mechanism, but similar problems still exist:
- Blocking in Worker message handling
- Improper serialization of asynchronous operations
- Serialization bottlenecks in resource access

**Trigger conditions**:
- A Worker synchronously waits for another Worker's response (deadlock risk)
- A message handler blocks waiting for an asynchronous operation
- Excessive serialization causes performance bottlenecks
- The UI thread is blocked for a long time

**Analysis method**:
1. Identify message dependencies between Workers
2. Check the execution time of message handler functions
3. Verify whether circular waits exist
4. Evaluate the performance impact of serialization

**Typical vulnerability patterns**:

```typescript
// Dangerous: circular dependency between Workers (deadlock risk)
// Worker A
worker.postMessage({ type: 'request', target: 'B' });
// wait for B's response... then continue

// Worker B (at the same time)
worker.postMessage({ type: 'request', target: 'A' });
// wait for A's response... then continue
// Result: the two Workers wait on each other, deadlock

// Dangerous: blocking message handler
worker.on('message', async (msg) => {
  // long synchronous operation blocks message handling
  let result = heavyComputation(msg.data); // blocks other messages
  worker.postMessage({ result });
});

// Dangerous: excessive blocking of the UI thread
@Entry
@Component
struct MyPage {
  build() {
    Button('Process Data')
      .onClick(async () => {
        // time-consuming operation executed directly on the UI thread
        let result = await processHugeData(); // blocks UI, causes stutter
        this.updateUI(result);
      })
  }
}

// Safe: avoid circular dependencies, use the mediator pattern
// Use the main thread as the coordinator
// Workers A/B communicate only with the main thread and do not connect directly

// Safe: handle messages asynchronously to avoid blocking
worker.on('message', (msg) => {
  // return immediately, process asynchronously
  processMessageAsync(msg).then(result => {
    worker.postMessage({ result });
  });
});

// Safe: move time-consuming operations to TaskPool
@Entry
@Component
struct MyPage {
  build() {
    Button('Process Data')
      .onClick(async () => {
        // use TaskPool for time-consuming tasks
        let task = new taskpool.Task(processHugeData);
        let result = await taskpool.execute(task);
        this.updateUI(result);
      })
  }
}
```

**Protective measures**:
- Avoid direct dependencies between Workers; use a star topology (main thread at the center)
- Keep message handlers lightweight; make time-consuming operations asynchronous
- Use TaskPool for time-consuming computation to avoid blocking the UI or Workers
- Avoid circular waits by design; use timeout mechanisms
- Divide Worker responsibilities reasonably to reduce cross-Worker collaboration

---

### CWD-1130 Missing Synchronization

Access to shared resources lacks the necessary synchronization mechanism, leading to data races or inconsistent state.

**Trigger conditions**:
- Sendable object fields are not operated on atomically
- AppStorage reads and writes do not account for concurrency
- Lazy initialization of global singletons is not synchronized
- collections containers are misused (assumed to be absolutely thread-safe)
- State synchronization across Workers is missing

**Analysis method**:
1. Identify all `@Sendable` classes and shared data
2. Check concurrent access to AppStorage/LocalStorage
3. Verify the thread safety of the singleton pattern
4. Trace state consistency between Workers

**Typical vulnerability patterns**:

```typescript
// Dangerous: unsynchronized fields of a Sendable class
@Sendable
class UserManager {
  private users: Map<string, User> = new Map(); // not thread-safe!

  addUser(id: string, user: User): void {
    this.users.set(id, user); // concurrent calls from multiple TaskPool tasks cause problems
  }
}

// Dangerous: unsynchronized concurrent access to AppStorage
// Component A
let count = AppStorage.get<number>('counter') || 0;
count++; // time window
AppStorage.set('counter', count); // Component B may modify it at the same time

// Dangerous: unsynchronized lazy singleton initialization
class DatabaseManager {
  private static instance?: DatabaseManager;

  static getInstance(): DatabaseManager {
    if (!this.instance) { // race condition!
      this.instance = new DatabaseManager();
    }
    return this.instance;
  }
}

// Dangerous: misuse of collections containers
let sharedArray = new collections.Array<number>();
// although the container itself is thread-safe, compound operations are not:
if (sharedArray.length === 0) { // check
  sharedArray.push(1); // act - other threads may modify it in between!
}

// Safe: use concurrent collections
@Sendable
class UserManager {
  private users: collections.Map<string, User> = new collections.Map();

  addUser(id: string, user: User): void {
    this.users.set(id, user); // collections.Map guarantees thread safety
  }
}

// Safe: protect AppStorage with atomic operations
import { Atomics } from '@kit.ArkTS';

// use a dedicated Counter class together with Atomics
@Sendable
class AppCounter {
  private buffer: SharedArrayBuffer = new SharedArrayBuffer(4);
  private view: Int32Array = new Int32Array(this.buffer);

  increment(): number {
    return Atomics.add(this.view, 0, 1);
  }

  get value(): number {
    return Atomics.load(this.view, 0);
  }
}

// Safe: singleton with eager initialization
class DatabaseManager {
  private static readonly instance: DatabaseManager = new DatabaseManager();

  static getInstance(): DatabaseManager {
    return this.instance; // initialized at class load, thread-safe
  }

  private constructor() {} // prevent external instantiation
}

// Safe: atomic compound operations
function addIfEmpty(array: collections.Array<number>, value: number): boolean {
  // use atomic CAS operations
  let buffer = new SharedArrayBuffer(4);
  let lock = new Int32Array(buffer);

  // try to acquire the "lock"
  if (Atomics.compareExchange(lock, 0, 0, 1) === 0) {
    try {
      if (array.length === 0) {
        array.push(value);
        return true;
      }
      return false;
    } finally {
      Atomics.store(lock, 0, 0); // release
    }
  }
  return false;
}
```

**Protective measures**:
- Use `collections` containers or `Atomics` inside Sendable classes
- Make AppStorage operations atomic or restrict them to a single thread
- Use eager initialization or the double-checked locking (DCL) pattern for singletons
- Understand the thread-safety boundaries of collections containers
- Prefer message passing over shared state

---

### CWD-1132 Unsynchronized Access to Shared Data in a Multithreaded Context

Shared data is accessed in a TaskPool or Worker environment without proper synchronization, leading to data races or inconsistency.

**Trigger conditions**:
- Non-Sendable objects are accessed by multiple TaskPool tasks
- Ordinary Array/Map is used in a concurrent environment
- References are shared between Workers (bypassed through serialization)
- UI state and background task state are inconsistent

**Analysis method**:
1. Identify all data accessed by TaskPool tasks
2. Check whether data types are Sendable/collections
3. Trace the data flow of Worker postMessage
4. Verify the synchronization of UI state updates

**Typical vulnerability patterns**:

```typescript
// Dangerous: non-Sendable object shared in TaskPool
class Config { // not @Sendable
  settings: Map<string, string> = new Map();
}

let config = new Config();

@Concurrent
function updateConfig(key: string, value: string): void {
  config.settings.set(key, value); // error! non-Sendable object
}

// concurrent modification by multiple tasks causes problems
taskpool.execute(new taskpool.Task(updateConfig, 'k1', 'v1'));
taskpool.execute(new taskpool.Task(updateConfig, 'k2', 'v2'));

// Dangerous: ordinary collection in a concurrent environment
let dataList: Array<number> = []; // not collections.Array

@Concurrent
function addData(value: number): void {
  dataList.push(value); // not thread-safe!
}

// Dangerous: race between UI state and background tasks
@Entry
@Component
struct DataView {
  @State data: string[] = [];

  aboutToAppear() {
    // background task modifies data
    taskpool.execute(new taskpool.Task(loadData))
      .then(result => {
        this.data = result; // race: the user may interact at the same time
      });

    // user interaction modifies data at the same time
    this.data.push('user input');
  }
}

// Safe: use Sendable and collections
@Sendable
class Config {
  settings: collections.Map<string, string> = new collections.Map();
}

let config = new Config();

@Concurrent
function updateConfig(cfg: Config, key: string, value: string): void {
  cfg.settings.set(key, value); // safe: collections guarantee thread safety
}

// Safe: use concurrent collections
let dataList: collections.Array<number> = new collections.Array();

@Concurrent
function addData(list: collections.Array<number>, value: number): void {
  list.push(value); // thread-safe
}

// Safe: serialize UI updates
@Entry
@Component
struct DataView {
  @State data: string[] = [];
  private loading: boolean = false;

  aboutToAppear() {
    this.loading = true;
    taskpool.execute(new taskpool.Task(loadData))
      .then(result => {
        if (this.loading) { // check whether still loading
          this.data = result;
          this.loading = false;
        }
      });
  }

  onUserInput(input: string) {
    if (!this.loading) { // wait for loading to complete
      this.data.push(input);
    }
  }
}
```

**Protective measures**:
- TaskPool tasks use only Sendable data or copies passed as parameters
- Use the `collections` library instead of ordinary collections
- Worker communication relies on serialization; avoid shared references
- Use unidirectional data flow for UI state updates
- Pass background task results via messages instead of directly modifying shared state

---

### CWD-1134 Incorrect Synchronization

Synchronization mechanisms are used improperly, still failing to guarantee thread safety or causing performance problems.

**Trigger conditions**:
- Atomics are used on too small a scope to protect the complete operation
- Compound operations on collections containers assume atomicity
- Message ordering dependencies are not guaranteed
- Improper Worker lifecycle management causes message loss

**Analysis method**:
1. Verify whether Atomics operations cover the complete critical section
2. Check compound operations on collections containers
3. Trace timing dependencies of message passing
4. Verify the timing of Worker creation and destruction

**Typical vulnerability patterns**:

```typescript
// Dangerous: Atomics scope too small
@Sendable
class BankAccount {
  private balanceBuffer: SharedArrayBuffer = new SharedArrayBuffer(4);
  private balance: Int32Array = new Int32Array(this.balanceBuffer);

  transfer(amount: number): boolean {
    let current = Atomics.load(this.balance, 0);
    if (current >= amount) {
      // time window! other tasks may check and transfer at the same time
      Atomics.sub(this.balance, 0, amount); // does not protect the whole operation
      return true;
    }
    return false;
  }
}

// Dangerous: non-atomic compound operations on collections
let userMap = new collections.Map<string, User>();

function addUserIfAbsent(id: string, user: User): boolean {
  if (!userMap.has(id)) { // check
    userMap.set(id, user); // act - another insert may occur in between
    return true;
  }
  return false;
}

// Dangerous: message ordering assumption
// main thread
worker.postMessage({ type: 'init', data: config });
worker.postMessage({ type: 'process', data: input });
// assumes process always executes after init - not guaranteed!

// Dangerous: Worker destroyed early
let worker = new worker.ThreadWorker('workers/MyWorker.ts');
worker.postMessage({ type: 'task', data: largeData });
worker.terminate(); // destroyed immediately, messages may be lost!

// Safe: use CAS to protect the complete operation
@Sendable
class BankAccount {
  private balanceBuffer: SharedArrayBuffer = new SharedArrayBuffer(4);
  private balance: Int32Array = new Int32Array(this.balanceBuffer);

  transfer(amount: number): boolean {
    while (true) {
      let current = Atomics.load(this.balance, 0);
      if (current < amount) {
        return false; // insufficient balance
      }

      let newBalance = current - amount;
      // CAS: if current is unchanged, update to newBalance
      let result = Atomics.compareExchange(
        this.balance, 0, current, newBalance
      );

      if (result === current) {
        return true; // success
      }
      // retry on failure
    }
  }
}

// Safe: a single atomic operation or locking
function addUserIfAbsent(
  userMap: collections.Map<string, User>,
  id: string,
  user: User
): boolean {
  // option 1: set directly and use the return value to decide
  let oldValue = userMap.set(id, user);
  return oldValue === undefined;

  // option 2: use a custom lock mechanism
  // (requires implementation together with Atomics)
}

// Safe: use a state machine to guarantee message ordering
class WorkerController {
  private worker: worker.ThreadWorker;
  private state: 'init' | 'ready' | 'processing' = 'init';
  private pendingTasks: Array<any> = [];

  constructor() {
    this.worker = new worker.ThreadWorker('workers/MyWorker.ts');
    this.worker.on('message', (msg) => {
      if (msg.type === 'ready') {
        this.state = 'ready';
        this.processPendingTasks();
      }
    });
  }

  sendTask(data: any) {
    if (this.state === 'ready') {
      this.worker.postMessage({ type: 'process', data });
      this.state = 'processing';
    } else {
      this.pendingTasks.push(data);
    }
  }

  private processPendingTasks() {
    while (this.pendingTasks.length > 0) {
      let data = this.pendingTasks.shift();
      this.sendTask(data);
    }
  }
}

// Safe: wait for the Worker to finish before destroying it
let worker = new worker.ThreadWorker('workers/MyWorker.ts');
worker.postMessage({ type: 'task', data: largeData });

worker.once('message', (msg) => {
  if (msg.type === 'done') {
    worker.terminate(); // destroy after the task completes
  }
});
```

**Protective measures**:
- Use CAS loops to protect the atomicity of compound operations
- Add extra protection for compound operations on collections containers
- Implement a message ordering control mechanism or state machine
- Ensure all messages are processed before destroying a Worker
- Reduce dependence on message ordering by design

---

### CWD-1135 Missing Timeout When Synchronously Accessing Remote Resources

When synchronously accessing remote resources or services without a timeout, TaskPool tasks or Workers may be blocked indefinitely.

**Trigger conditions**:
- HTTP requests without a timeout
- Worker message waits without a timeout
- Promises without timeout protection
- File IO operations without a timeout
- Database queries without a timeout

**Analysis method**:
1. Identify all network/IO operations
2. Check whether timeout parameters are set
3. Verify the handling logic after a timeout
4. Evaluate the impact of blocking operations on the system

**Typical vulnerability patterns**:

```typescript
// Dangerous: HTTP request without a timeout
import http from '@ohos.net.http';

@Concurrent
async function fetchData(url: string): Promise<string> {
  let httpRequest = http.createHttp();
  // no timeout set; waits forever when the server does not respond
  let response = await httpRequest.request(url);
  return response.result.toString();
}

// Dangerous: Worker message wait without a timeout
function sendAndWait(worker: worker.ThreadWorker, data: any): Promise<any> {
  return new Promise((resolve) => {
    worker.postMessage(data);
    worker.once('message', (msg) => {
      resolve(msg); // if the Worker never responds, pending forever
    });
  });
}

// Dangerous: Promise chain without a timeout
async function processData(data: any): Promise<void> {
  let step1 = await longOperation1(data);
  let step2 = await longOperation2(step1); // may wait forever
  let step3 = await longOperation3(step2);
}

// Dangerous: file read without a timeout
import fs from '@ohos.file.fs';

@Concurrent
async function readFile(path: string): Promise<string> {
  let file = fs.openSync(path, fs.OpenMode.READ_ONLY);
  // may block for a long time when reading large files
  let content = fs.readSync(file.fd, new ArrayBuffer(1024 * 1024));
  fs.closeSync(file);
  return content.toString();
}

// Safe: HTTP with a timeout
import http from '@ohos.net.http';

@Concurrent
async function fetchData(url: string): Promise<string> {
  let httpRequest = http.createHttp();
  let response = await httpRequest.request(url, {
    method: http.RequestMethod.GET,
    connectTimeout: 10000, // connection timeout 10 seconds
    readTimeout: 30000,    // read timeout 30 seconds
  });
  return response.result.toString();
}

// Safe: Worker message wait with a timeout
function sendAndWait(
  worker: worker.ThreadWorker,
  data: any,
  timeoutMs: number = 5000
): Promise<any> {
  return new Promise((resolve, reject) => {
    let timer = setTimeout(() => {
      reject(new Error('Worker response timeout'));
    }, timeoutMs);

    worker.postMessage(data);
    worker.once('message', (msg) => {
      clearTimeout(timer);
      resolve(msg);
    });
  });
}

// Safe: timeout wrapper for Promises
function withTimeout<T>(
  promise: Promise<T>,
  timeoutMs: number
): Promise<T> {
  return Promise.race([
    promise,
    new Promise<T>((_, reject) =>
      setTimeout(() => reject(new Error('Timeout')), timeoutMs)
    )
  ]);
}

async function processData(data: any): Promise<void> {
  let step1 = await withTimeout(longOperation1(data), 10000);
  let step2 = await withTimeout(longOperation2(step1), 10000);
  let step3 = await withTimeout(longOperation3(step2), 10000);
}

// Safe: file operations with chunking and timeouts
@Concurrent
async function readFileSafe(path: string): Promise<string> {
  let startTime = Date.now();
  let maxTime = 30000; // 30-second timeout

  let file = fs.openSync(path, fs.OpenMode.READ_ONLY);
  let chunks: ArrayBuffer[] = [];
  let buffer = new ArrayBuffer(64 * 1024); // 64KB chunks

  try {
    while (true) {
      if (Date.now() - startTime > maxTime) {
        throw new Error('File read timeout');
      }

      let bytesRead = fs.readSync(file.fd, buffer);
      if (bytesRead === 0) break;

      chunks.push(buffer.slice(0, bytesRead));
    }

    return chunks.map(c => new TextDecoder().decode(c)).join('');
  } finally {
    fs.closeSync(file);
  }
}
```

**Protective measures**:
- Set `connectTimeout` and `readTimeout` for all HTTP requests
- Use `Promise.race` to implement timeouts for Worker message waits
- Add a timeout wrapper to Promise chains
- Use chunked reads with timeout checks for large file IO
- Set statement timeout parameters for database queries
- Perform cleanup and retry logic after a timeout

---

### CWD-1137 Improper Use of Functions in a Concurrent Context

Using APIs or patterns unsuitable for concurrency in a TaskPool or Worker environment may cause data corruption or unexpected behavior.

**Trigger conditions**:
- Accessing UI-related APIs from TaskPool tasks
- Using non-Sendable parameters in @Concurrent functions
- Directly manipulating DOM or component state in Workers
- Modifying external closure variables in callback functions
- Using global state without considering concurrency

**Analysis method**:
1. Identify the context of TaskPool/@Concurrent functions
2. Check whether UI-thread-only APIs are used
3. Verify whether parameter types are Sendable
4. Trace the access patterns of closure variables
5. Check the concurrency safety of global state

**Typical vulnerability patterns**:

```typescript
// Dangerous: TaskPool task accessing UI APIs
@Concurrent
function processAndUpdate(data: number[]): void {
  let result = heavyComputation(data);
  // error! TaskPool tasks cannot access the UI directly
  AppStorage.set('result', result); // may crash or cause undefined behavior
}

// Dangerous: @Concurrent function using non-Sendable parameters
class ComplexData { // not @Sendable
  items: Array<number> = [];
  metadata: Map<string, string> = new Map();
}

@Concurrent
function process(data: ComplexData): void {
  // error! ComplexData is not Sendable
  // TaskPool will attempt serialization but may fail
  for (let item of data.items) {
    console.log(item);
  }
}

// Dangerous: Worker modifying external closure variables
let globalCounter = 0;

function startWorker() {
  let worker = new worker.ThreadWorker('workers/CounterWorker.ts');
  worker.on('message', (msg) => {
    globalCounter += msg.increment; // data race!
  });
}

// Dangerous: modifying shared state in callbacks
let sharedArray: number[] = [];

for (let i = 0; i < 10; i++) {
  taskpool.execute(new taskpool.Task(compute, i))
    .then(result => {
      sharedArray.push(result); // not thread-safe!
    });
}

// Safe: TaskPool tasks return data; the UI thread performs updates
@Concurrent
function processData(data: number[]): number {
  return heavyComputation(data);
}

// main thread
taskpool.execute(new taskpool.Task(processData, inputData))
  .then(result => {
    AppStorage.set('result', result); // safe operation on the UI thread
  });

// Safe: use Sendable types
@Sendable
class ComplexData {
  items: collections.Array<number> = new collections.Array();
  metadata: collections.Map<string, string> = new collections.Map();
}

@Concurrent
function process(data: ComplexData): void {
  // correct: ComplexData is Sendable
  for (let item of data.items) {
    console.log(item);
  }
}

// Safe: use a Sendable Counter together with Atomics
@Sendable
class SafeCounter {
  private buffer: SharedArrayBuffer = new SharedArrayBuffer(4);
  private view: Int32Array = new Int32Array(this.buffer);

  increment(value: number): void {
    Atomics.add(this.view, 0, value);
  }

  get value(): number {
    return Atomics.load(this.view, 0);
  }
}

let globalCounter = new SafeCounter();

function startWorker() {
  let worker = new worker.ThreadWorker('workers/CounterWorker.ts');
  worker.postMessage({ counter: globalCounter });
  // the Worker calls counter.increment() internally
}

// Safe: use concurrent collections
let sharedArray = new collections.Array<number>();

for (let i = 0; i < 10; i++) {
  taskpool.execute(new taskpool.Task(compute, i))
    .then(result => {
      sharedArray.push(result); // collections guarantee thread safety
    });
}
```

**Protective measures**:
- TaskPool tasks perform computation only; results are returned to the main thread to update the UI
- @Concurrent function parameters must be Sendable or primitive types
- Workers communicate with the main thread via message passing and avoid directly accessing external state
- Use collections containers or Atomics to protect shared state
- Follow the principle "compute in TaskPool, keep state on the main thread" by design
- Avoid capturing mutable variables in closures within a concurrent context

---

## Code Analysis Perspectives

### Parallel Analysis
- **TaskPool task graph**: draw task submissions and dependency relationships
- **Worker communication graph**: trace message passing and data flow
- **Execution path analysis**: identify possible concurrent execution paths
- **Resource contention analysis**: locate contended access to Sendable objects and collections containers

### Synchronization Analysis
- **Atomics usage check**: verify the coverage of atomic operations
- **Message ordering analysis**: check message dependencies and timing assumptions
- **collections container analysis**: evaluate the atomicity of compound operations
- **Memory model verification**: confirm the data passing method (serialization vs. sharing)

### Race Detection
- **Sendable object races**: check non-atomic compound operations
- **AppStorage races**: identify check-then-act patterns
- **Task completion order**: verify whether task execution order is relied upon
- **UI vs. background races**: check conflicts in state updates

---

## Typical Trigger Conditions

| Concurrency Type | High-Frequency Trigger Conditions |
|---------|------------|
| Race condition | Non-atomic operations on Sendable objects, AppStorage check-then-act, TaskPool order dependency |
| Blocking issues | Worker circular waits, blocking message handling, time-consuming operations on the UI thread |
| Missing synchronization | Non-Sendable sharing, concurrent ordinary collections, unsynchronized singletons |
| Unsynchronized access | Ordinary objects in TaskPool, races between UI state and background tasks |
| Incorrect synchronization | Atomics scoped too narrowly, collections compound operations, message ordering assumptions |
| Missing timeouts | HTTP without timeouts, Worker message waits, Promises without timeout protection |
| Improper API usage | TaskPool accessing UI, non-Sendable parameters, closure variable modification |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + concurrency type]

## Concurrency Context and Shared Resources
- Concurrency type: [race condition/blocking issues/missing synchronization, etc.]
- Issue location: [file:line number] [function name]
- Shared resources: [Sendable object/collections container/AppStorage]
- Data race path: [detailed TaskPool/Worker execution flow]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and concurrent access patterns
2. Concurrency analysis: TaskPool task/Worker thread execution path
3. Vulnerability description: the specific concurrency safety issue
4. Reasoning: why it leads to a thread-safety issue

## Real Trigger Conditions
TaskPool scheduling conditions, Worker message timing, UI interaction timing

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty of triggering conditions |
| Scope of impact | High/Medium/Low | Data inconsistency/application crash/performance degradation |
| Stability | High/Medium/Low | Blocking/stuttering/ANR |
| Availability | High/Medium/Low | UI freeze/Worker hung |

## Suggested Fix
Option 1 + ArkTS code example + pros and cons
Recommendation: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points
```

---

## Not "Execution Logic"

This document is only a knowledge reference and structured guide. It does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in combination with specific ArkTS business scenarios, not perform mechanical matching.

---

## Typical False Positive Scenarios

Should not report:
- A single operation on `collections` containers (thread safety is already guaranteed)
- AppStorage/LocalStorage accessed only on the main thread
- Data passed between Workers via serialization (no shared references)
- TaskPool tasks using Sendable parameters and return values
- Operations correctly protected by Atomics
- Eagerly initialized singletons (at class load)
- @State/@Prop of UI components (the framework guarantees thread safety)
- Ordered task execution managed by TaskGroup
- Asynchronous operations that correctly use timeouts and error handling

---

## ArkTS Concurrency Safety Best Practices

### Core Principles
1. **Prefer the Actor model**: isolate Worker threads and communicate via message passing
2. **Minimize shared state**: use message passing instead of shared memory whenever possible
3. **Sendable + collections**: use the official concurrent containers when sharing is unavoidable
4. **Atomics for primitives**: use the Atomics API for simple atomic operations
5. **Single responsibility for the UI thread**: UI updates only on the main thread, computation in TaskPool

### Design Patterns
- **Compute-intensive**: TaskPool + @Concurrent decorator
- **Independent threads**: Worker + message passing
- **Shared data**: @Sendable classes + collections containers
- **Atomic operations**: Atomics API
- **Order guarantee**: TaskGroup or message queues

### Performance Optimization
- TaskPool suits a large number of short tasks (automatic scheduling)
- Workers suit long-running independent threads
- Avoid frequent cross-thread communication (serialization overhead)
- Pass data in batches to reduce the number of messages
- Use TypedArray and SharedArrayBuffer to optimize passing large data

---

**Document Version**: v1.0
**Applicable Platform**: HarmonyOS NEXT (API 12+)
**ArkTS Version**: 5.0+
**Update Date**: 2026-01-27
