<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# ArkTS Memory Safety Guide

## Capability Goal

Based on ArkTS language characteristics and runtime behavior, identify real memory safety risks, including lifecycle management, concurrent access, and native interop scenarios, and avoid pattern-matching false positives.

---

## Prerequisites

Obtain:
- Language characteristics: ArkTS is based on TypeScript and has automatic garbage collection (GC), but lifecycle management still needs attention
- Whether native interop (Native/C++ FFI) is used
- Data sharing method: SharedArrayBuffer, TaskPool, Worker
- Concurrency model: multithreaded access, asynchronous operations
- Input sources: user input / network data / file system / IPC communication
- UI component lifecycle management

---

## Analysis Process

### Step 1 — Identify Memory Operation Points
Locate memory-related operations:
- Large object allocation: arrays, collections, image/video resources
- Native memory interop: Native API, ArrayBuffer, TypedArray
- Resource management: file handles, database connections, network connections
- UI components: references decorated with @State, @Link, @Provide
- Global variables and singleton objects

### Step 2 — Verify Boundary Integrity
- Check whether array access indexes are out of bounds
- Verify ArrayBuffer/TypedArray operation boundaries
- Confirm length limits for string slicing and concatenation
- Check loop iteration boundary conditions

### Step 3 — Check Input Constraints
- Whether external input is validated for type and range
- Whether network data deserialization is safe
- Whether the file read size is controlled
- Whether IPC message parameters are validated

### Step 4 — Analyze Object Lifecycles
- Reference access after a UI component is destroyed
- Object usage in asynchronous callbacks
- Data passing in Worker/TaskPool
- Memory leaks caused by circular references
- Access to released native resources

---

## Risk Pattern Classification

### CAT-A001 Improperly Allocating Large Objects
Large object allocation may cause memory exhaustion or performance problems.

**Triggers**:
- Oversized arrays or collections are allocated without checking available memory
- Large objects are created repeatedly in a loop
- Image/video resource loading is not size-limited
- User-controlled array length parameters are not validated

**Example**:

```arkts
// Incorrect example: user input directly controls the array size
function createBuffer(size: number): Uint8Array {
  return new Uint8Array(size); // size may be a malicious oversized value
}

// Correct example: validate the input range
function createBufferSafe(size: number): Uint8Array {
  const MAX_SIZE = 10 * 1024 * 1024; // 10MB
  if (size <= 0 || size > MAX_SIZE) {
    throw new Error(`Invalid size: ${size}`);
  }
  return new Uint8Array(size);
}
```

**Analysis**:
Validate the size parameters of all large object allocations, check whether there is an upper bound, and confirm how exceptional cases are handled.

---

### CAT-A002 Array Index Out of Bounds
Accessing an array with an invalid index.

**Triggers**:
- Negative index access (ArkTS does not support negative indexes)
- Index greater than or equal to the array length
- Incorrect loop bounds: `i <= arr.length` should be `i < arr.length`
- User-provided index is not validated

**Example**:

```arkts
// Incorrect example: index bounds not checked
function getElement(arr: number[], index: number): number {
  return arr[index]; // may return undefined
}

// Correct example: bounds check
function getElementSafe(arr: number[], index: number): number | null {
  if (index < 0 || index >= arr.length) {
    return null;
  }
  return arr[index];
}

// Incorrect example: loop out of bounds
const data: string[] = ['a', 'b', 'c'];
for (let i = 0; i <= data.length; i++) { // should be i < data.length
  console.log(data[i]); // the last iteration accesses undefined
}
```

**Analysis**:
Validate the index sources of all array accesses, check boundary conditions, and confirm the correctness of loop iterations.

---

### CAT-A003 TypedArray and ArrayBuffer Boundary Overflow
Operating on binary data beyond the allocated range.

**Triggers**:
- ArrayBuffer allocation size does not match actual usage
- TypedArray view exceeds the underlying buffer range
- Offset and length parameters are calculated incorrectly
- Boundaries are inconsistent when interacting with native code

**Example**:

```arkts
// Incorrect example: offset may be out of bounds
function writeData(buffer: ArrayBuffer, offset: number, data: Uint8Array): void {
  const view = new Uint8Array(buffer);
  for (let i = 0; i < data.length; i++) {
    view[offset + i] = data[i]; // offset + i may exceed the buffer size
  }
}

// Correct example: boundary validation
function writeDataSafe(buffer: ArrayBuffer, offset: number, data: Uint8Array): void {
  const view = new Uint8Array(buffer);
  if (offset < 0 || offset + data.length > view.length) {
    throw new Error(`Buffer overflow: offset=${offset}, data.length=${data.length}, buffer.length=${view.length}`);
  }
  view.set(data, offset);
}

// Incorrect example: TypedArray view out of bounds
const buffer = new ArrayBuffer(16);
const view = new Uint32Array(buffer, 0, 5); // error: requires 20 bytes but the buffer is only 16 bytes
```

**Analysis**:
Trace the ArrayBuffer sizes and the offset and length parameters of all TypedArray views, and validate boundary conditions.

---

### CAT-A004 Access After UI Component Lifecycle
Accessing component state or methods after the component is destroyed.

**Triggers**:
- Asynchronous callback accesses @State after aboutToDisappear()
- Uncleared timers access a destroyed component
- Event listeners are not removed and keep firing
- Old page state is still updated after navigation

**Example**:

```arkts
// Incorrect example: the timer keeps running after the component is destroyed
@Entry
@Component
struct BadComponent {
  @State counter: number = 0;
  private timerId: number = -1;

  aboutToAppear() {
    this.timerId = setInterval(() => {
      this.counter++; // still executes after the component is destroyed
    }, 1000);
  }

  build() {
    Text(`${this.counter}`)
  }
}

// Correct example: clear the timer on destruction
@Entry
@Component
struct GoodComponent {
  @State counter: number = 0;
  private timerId: number = -1;

  aboutToAppear() {
    this.timerId = setInterval(() => {
      this.counter++;
    }, 1000);
  }

  aboutToDisappear() {
    if (this.timerId !== -1) {
      clearInterval(this.timerId);
      this.timerId = -1;
    }
  }

  build() {
    Text(`${this.counter}`)
  }
}
```

**Analysis**:
Check all asynchronous operations, timers, and event listeners, and confirm they are properly cleaned up in aboutToDisappear().

---

### CAT-A005 Memory Leak Caused by Circular References
Objects reference each other so GC cannot reclaim them.

**Triggers**:
- Parent and child components hold strong references to each other
- Closures capture large objects
- Global variables hold component references
- Event listeners hold `this` references
- Caches have no eviction policy

**Example**:

```arkts
// Incorrect example: closure causes a memory leak
class DataManager {
  private largeData: Uint8Array = new Uint8Array(10 * 1024 * 1024);

  registerCallback() {
    // the closure holds this, so largeData cannot be released
    globalEventBus.on('update', () => {
      console.log(this.largeData.length);
    });
  }
}

// Correct example: use weak references or clean up promptly
class DataManagerSafe {
  private largeData: Uint8Array = new Uint8Array(10 * 1024 * 1024);
  private callbackId: string = '';

  registerCallback() {
    this.callbackId = globalEventBus.on('update', () => {
      console.log(this.largeData.length);
    });
  }

  destroy() {
    if (this.callbackId) {
      globalEventBus.off('update', this.callbackId);
      this.callbackId = '';
    }
    this.largeData = null; // explicitly release
  }
}

// Incorrect example: global cache grows without bound
class GlobalCache {
  private static cache: Map<string, Object> = new Map();

  static set(key: string, value: Object) {
    this.cache.set(key, value); // never evicted
  }
}

// Correct example: LRU cache
class LRUCache {
  private cache: Map<string, Object> = new Map();
  private maxSize: number = 100;

  set(key: string, value: Object) {
    if (this.cache.size >= this.maxSize) {
      const firstKey = this.cache.keys().next().value;
      this.cache.delete(firstKey);
    }
    this.cache.set(key, value);
  }
}
```

**Analysis**:
Trace object reference relationships, check global variables and closures, and verify the completeness of cleanup logic.

---

### CAT-A006 Worker/TaskPool Data Passing Errors
Ownership and lifecycle problems when passing data across threads.

**Triggers**:
- Passing non-serializable objects
- Continuing to access a transferred ArrayBuffer after passing it
- Unsynchronized concurrent access to SharedArrayBuffer
- Data races in Worker message handling

**Example**:

```arkts
// Incorrect example: continuing to use an ArrayBuffer after passing it
function sendToWorker(worker: Worker, buffer: ArrayBuffer) {
  worker.postMessage(buffer, [buffer]); // transfer ownership
  const view = new Uint8Array(buffer); // error: buffer is detached
  console.log(view[0]); // runtime error
}

// Correct example: pass a copy or check ownership
function sendToWorkerSafe(worker: Worker, buffer: ArrayBuffer) {
  const copy = buffer.slice(0); // create a copy
  worker.postMessage(copy, [copy]);
  // the original buffer is still usable
  const view = new Uint8Array(buffer);
  console.log(view[0]);
}

// Incorrect example: SharedArrayBuffer without synchronization
const shared = new SharedArrayBuffer(4);
const view = new Int32Array(shared);

// thread 1
view[0]++; // data race

// thread 2
view[0]++; // data race

// Correct example: use Atomics
const sharedSafe = new SharedArrayBuffer(4);
const viewSafe = new Int32Array(sharedSafe);

// thread 1
Atomics.add(viewSafe, 0, 1);

// thread 2
Atomics.add(viewSafe, 0, 1);
```

**Analysis**:
Check all Worker message passing, verify usage of ArrayBuffers after transfer, and confirm the synchronization mechanisms of SharedArrayBuffer.

---

### CAT-A007 Native Code Interop Memory Issues
Memory management problems when ArkTS interacts with C++/Native.

**Triggers**:
- Pointers passed to native code are released before the callback
- Memory returned by native code is not released correctly
- Byte-order mismatch causes data parsing errors
- Buffer sizes are inconsistent

**Example**:

```arkts
// Incorrect example: passing a local variable to a native asynchronous call
function callNative() {
  const buffer = new ArrayBuffer(1024);
  // assume nativeAsyncCall will use buffer later
  nativeAsyncCall(buffer, (result) => {
    // buffer may have been reclaimed by GC
    console.log(result);
  });
}

// Correct example: ensure the lifecycle
class NativeCallManager {
  private activeBuffers: Set<ArrayBuffer> = new Set();

  callNative(buffer: ArrayBuffer) {
    this.activeBuffers.add(buffer); // keep the reference
    nativeAsyncCall(buffer, (result) => {
      this.activeBuffers.delete(buffer); // release the reference
      console.log(result);
    });
  }
}

// Native interface definition example
interface NativeAPI {
  // incorrect: does not state who is responsible for releasing memory
  allocateMemory(size: number): ArrayBuffer;

  // correct: memory ownership is explicit
  allocateMemory(size: number): ArrayBuffer; // the caller is responsible for managing the returned buffer
  freeMemory(buffer: ArrayBuffer): void; // explicit release method
}
```

**Analysis**:
Trace all native API calls, verify memory ownership, and check lifecycles in asynchronous scenarios.

---

### CAT-A008 Resource Leak
System resources are not released correctly.

**Triggers**:
- File handles are not closed
- Database connections are not closed
- Network requests are not canceled
- Image resources are not released
- Hardware resources such as Camera/Audio are not released

**Example**:

```arkts
// Incorrect example: file not closed
async function readFileBad(path: string): Promise<string> {
  const file = await fs.open(path);
  const content = await file.read();
  return content; // file not closed
}

// Correct example: use try-finally
async function readFileGood(path: string): Promise<string> {
  const file = await fs.open(path);
  try {
    const content = await file.read();
    return content;
  } finally {
    await file.close();
  }
}

// Incorrect example: image resource leak
@Component
struct ImageList {
  @State images: PixelMap[] = [];

  loadImages(urls: string[]) {
    urls.forEach(url => {
      image.createPixelMap(url).then(pixelMap => {
        this.images.push(pixelMap);
      });
    });
  }
  // PixelMaps are not released when the component is destroyed
}

// Correct example: clean up resources
@Component
struct ImageListSafe {
  @State images: PixelMap[] = [];

  loadImages(urls: string[]) {
    urls.forEach(url => {
      image.createPixelMap(url).then(pixelMap => {
        this.images.push(pixelMap);
      });
    });
  }

  aboutToDisappear() {
    this.images.forEach(pixelMap => {
      pixelMap.release(); // release native resources
    });
    this.images = [];
  }
}
```

**Analysis**:
Check all resource acquisition operations, verify the corresponding release logic, and confirm cleanup on exceptional paths.

---

### CAT-A009 Null Pointer/Undefined Access
Accessing null, undefined, or non-existent properties.

**Triggers**:
- Function return values are not checked for null/undefined
- Optional chaining operator used incorrectly
- Object properties are accessed without checking existence
- Array elements may be undefined
- JSON parse results are not validated

**Example**:

```arkts
// Incorrect example: null not checked
function processUser(user: User | null) {
  console.log(user.name); // user may be null
}

// Correct example: null check
function processUserSafe(user: User | null) {
  if (user === null) {
    return;
  }
  console.log(user.name);
}

// or use optional chaining
function processUserOptional(user: User | null) {
  console.log(user?.name ?? 'Unknown');
}

// Incorrect example: JSON parsing not validated
function parseConfig(json: string): Config {
  const obj = JSON.parse(json);
  return {
    host: obj.host, // obj.host may not exist
    port: obj.port
  };
}

// Correct example: validate the structure
function parseConfigSafe(json: string): Config | null {
  try {
    const obj = JSON.parse(json);
    if (typeof obj.host !== 'string' || typeof obj.port !== 'number') {
      return null;
    }
    return { host: obj.host, port: obj.port };
  } catch (e) {
    return null;
  }
}
```

**Analysis**:
Trace all values that may be null/undefined, and check the validation logic before access.

---

### CAT-A010 Unvalidated Untrusted Input
Using external data directly causes security problems.

**Triggers**:
- Network data type and range are not validated
- User input is used directly for array indexes or size allocation
- File content format is not checked
- URL parameters are not sanitized
- IPC message parameters are not validated

**Example**:

```arkts
// Incorrect example: network data used directly
async function loadUserData(userId: string) {
  const response = await http.get(`/api/user/${userId}`);
  const data = JSON.parse(response.body);
  const buffer = new ArrayBuffer(data.bufferSize); // data.bufferSize is not validated
  return buffer;
}

// Correct example: validate and constrain
async function loadUserDataSafe(userId: string) {
  const response = await http.get(`/api/user/${userId}`);
  const data = JSON.parse(response.body);

  // validate the type
  if (typeof data.bufferSize !== 'number') {
    throw new Error('Invalid bufferSize type');
  }

  // validate the range
  const MAX_SIZE = 10 * 1024 * 1024; // 10MB
  if (data.bufferSize <= 0 || data.bufferSize > MAX_SIZE) {
    throw new Error(`Invalid bufferSize: ${data.bufferSize}`);
  }

  const buffer = new ArrayBuffer(data.bufferSize);
  return buffer;
}

// Incorrect example: URL parameters used directly
function navigateToPage(params: Record<string, string>) {
  const index = parseInt(params.index);
  const items = getItems();
  return items[index]; // index may be out of bounds or NaN
}

// Correct example: validate parameters
function navigateToPageSafe(params: Record<string, string>) {
  const index = parseInt(params.index);
  if (isNaN(index)) {
    return null;
  }

  const items = getItems();
  if (index < 0 || index >= items.length) {
    return null;
  }

  return items[index];
}
```

**Analysis**:
Identify all external input sources, verify the checking logic before use, and confirm boundary and type constraints.

---

### CAT-A011 Asynchronous Race Condition
Data inconsistency caused by concurrent access.

**Triggers**:
- Multiple asynchronous operations modify the same state
- Check-then-use time window (TOCTOU)
- Promise races cause state corruption
- Conflicting asynchronous UI state updates

**Example**:

```arkts
// Incorrect example: race condition
@Component
struct Counter {
  @State count: number = 0;

  async increment() {
    const current = this.count;
    await someAsyncOperation();
    this.count = current + 1; // updates may be lost if called multiple times
  }
}

// Correct example: atomic operation
@Component
struct CounterSafe {
  @State count: number = 0;
  private updating: boolean = false;

  async increment() {
    if (this.updating) {
      return; // prevent concurrency
    }

    this.updating = true;
    try {
      await someAsyncOperation();
      this.count++; // increment directly
    } finally {
      this.updating = false;
    }
  }
}

// Incorrect example: TOCTOU
class CacheManager {
  private cache: Map<string, Data> = new Map();

  async get(key: string): Promise<Data> {
    if (!this.cache.has(key)) { // check
      const data = await fetchData(key);
      this.cache.set(key, data); // use - may be called multiple times
    }
    return this.cache.get(key)!;
  }
}

// Correct example: avoid TOCTOU
class CacheManagerSafe {
  private cache: Map<string, Data> = new Map();
  private loading: Set<string> = new Set();

  async get(key: string): Promise<Data> {
    if (this.cache.has(key)) {
      return this.cache.get(key)!;
    }

    if (this.loading.has(key)) {
      // wait for the in-flight request
      while (this.loading.has(key)) {
        await new Promise(resolve => setTimeout(resolve, 10));
      }
      return this.cache.get(key)!;
    }

    this.loading.add(key);
    try {
      const data = await fetchData(key);
      this.cache.set(key, data);
      return data;
    } finally {
      this.loading.delete(key);
    }
  }
}
```

**Analysis**:
Identify all concurrent access points, check synchronization mechanisms, and verify the atomicity of state updates.

---

### CAT-A012 String Operation Out of Bounds
Boundary errors in string handling.

**Triggers**:
- substring/slice parameters exceed the string length
- Regular expression match results are not checked
- String concatenation causes excessive memory usage
- Improper Unicode handling

**Example**:

```arkts
// Incorrect example: index not checked
function getSubstring(str: string, start: number, length: number): string {
  return str.substring(start, start + length); // may be out of bounds
}

// Correct example: bounds check
function getSubstringSafe(str: string, start: number, length: number): string | null {
  if (start < 0 || start >= str.length) {
    return null;
  }
  const end = Math.min(start + length, str.length);
  return str.substring(start, end);
}

// Incorrect example: regex match not checked
function extractEmail(text: string): string {
  const match = text.match(/[\w.-]+@[\w.-]+/);
  return match[0]; // match may be null
}

// Correct example: check the match result
function extractEmailSafe(text: string): string | null {
  const match = text.match(/[\w.-]+@[\w.-]+/);
  return match ? match[0] : null;
}
```

**Analysis**:
Check the boundary parameters of all string operations, and verify how regular expression results are handled.

---

## Code Analysis Perspectives

### 1. Data-Flow Analysis
Trace the complete path of data from input to use, and validate the type and boundary constraints at each conversion point.

### 2. Lifecycle Analysis
Check that creation and destruction of objects, components, and resources are paired, and verify validity in asynchronous scenarios.

### 3. Concurrency Analysis
Identify multithreaded access points, verify synchronization mechanisms, and check race conditions.

### 4. Type Analysis
Trace type changes of values, check null/undefined handling, and verify the safety of type assertions.

---

## Typical Trigger Conditions

| Risk Pattern | High-Frequency Trigger Conditions |
|---------|-------------|
| Array out of bounds | User-provided indexes, incorrect loop bounds |
| Memory leak | Uncleared timers, unremoved event listeners, global variable references |
| Lifecycle errors | Access after component destruction, use of invalid objects in asynchronous callbacks |
| Resource leak | Files/connections not closed, image resources not released |
| Null pointer | null/undefined not checked, optional properties accessed directly |
| Concurrency conflict | SharedArrayBuffer without synchronization, concurrent state updates |
| Native interop | Buffer size mismatch, incorrect lifecycle management |
| Input validation | Network data used directly, user input not checked |
| TypedArray out of bounds | Incorrect offset, incorrect length calculation |
| Race condition | TOCTOU, Promise concurrency, modification after state check |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Memory/Resource Operation Details
- Operation type: [allocate/access/release/pass]
- Operation location: [file:line number] [function/component name]
- Resource type: [array/ArrayBuffer/UI component/file/network]
- Risk point: [specific operation or function call]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and context
2. Data-flow tracing: input source to dangerous operation
3. Boundary validation: size/length/index checks
4. Lifecycle analysis: object validity window
5. Vulnerability description: the specific memory/resource safety issue

## Real Trigger Conditions
Input conditions, trigger path, external controllability, timing requirements

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for an attacker to control |
| Scope of impact | High/Medium/Low | Application crash/data leak/denial of service |
| Stability | High/Medium/Low | Trigger probability and environment dependency |

## Fix Suggestions
Option 1: boundary checks/input validation + code example
Option 2: lifecycle management + code example
Option 3: resource cleanup + code example
Recommendation: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points, required context information
```

---

## Not "Execution Logic"

This document is only a knowledge reference and structured guide. It does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in combination with ArkTS runtime characteristics and specific business scenarios, not perform mechanical matching.

---

## Typical False Positive Scenarios

Should not report:
- Optional property access correctly annotated using the TypeScript type system (with optional chaining)
- Array accesses that have been bounds-checked
- Resources correctly cleaned up using try-finally
- Component lifecycles automatically managed by the framework (such as simple @State)
- Verified internal function calls
- SharedArrayBuffer operations that correctly use Atomics
- Normal GC-managed objects (not large objects, not native resources)

---

## Security Practice Suggestions

### 1. Boundary Checks
```arkts
// always validate array indexes
if (index >= 0 && index < arr.length) {
  return arr[index];
}

// validate the input range
if (size <= 0 || size > MAX_SIZE) {
  throw new Error('Invalid size');
}
```

### 2. Null Checks
```arkts
// use optional chaining and nullish coalescing
const name = user?.profile?.name ?? 'Unknown';

// or check explicitly
if (user && user.profile) {
  console.log(user.profile.name);
}
```

### 3. Resource Cleanup
```arkts
// UI component lifecycle
aboutToDisappear() {
  // clear timers
  if (this.timerId !== -1) {
    clearInterval(this.timerId);
  }

  // remove listeners
  this.eventBus.off('update', this.callback);

  // release native resources
  this.pixelMap?.release();
}

// file operations
try {
  // use the resource
} finally {
  await file.close();
}
```

### 4. Concurrency Safety
```arkts
// use Atomics with SharedArrayBuffer
Atomics.add(sharedArray, index, 1);
const value = Atomics.load(sharedArray, index);

// avoid race conditions
if (!this.loading) {
  this.loading = true;
  try {
    await operation();
  } finally {
    this.loading = false;
  }
}
```

### 5. Input Validation
```arkts
function validateInput(data: unknown): Data | null {
  // type check
  if (typeof data !== 'object' || data === null) {
    return null;
  }

  // structure validation
  const obj = data as Record<string, unknown>;
  if (typeof obj.name !== 'string' || typeof obj.age !== 'number') {
    return null;
  }

  // range check
  if (obj.age < 0 || obj.age > 150) {
    return null;
  }

  return obj as Data;
}
```

---

## ArkTS-Specific Notes

### 1. @State and @Link References
- @State variables should not be accessed after the component is destroyed
- Data of the parent component referenced by @Link may already be invalid
- Avoid accessing component state in asynchronous callbacks when the component may already be destroyed

### 2. Worker and TaskPool
- Understand ArrayBuffer transfer semantics
- SharedArrayBuffer must use Atomics
- Serialization limits: functions and objects with circular references cannot be passed

### 3. Native Interop
- Make memory ownership explicit
- Pay attention to byte order and alignment
- Validate buffer size consistency

### 4. UI Rendering
- Avoid allocating large objects in render functions
- Release image resources promptly
- Use virtual scrolling for long lists

---

**Document Version**: v1.0 | **Applicable Language**: ArkTS (based on TypeScript)
**Target Platform**: HarmonyOS/OpenHarmony
**Update Date**: 2026-01
