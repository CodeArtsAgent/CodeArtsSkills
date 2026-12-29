<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## Capability Goal

Based on an understanding of ArkTS (HarmonyOS) resource lifecycle and component/page lifecycle in business scenarios, determine real resource management risks, and avoid treating a GC language as a manual-memory management language or performing only syntax-level pattern matching.

---

## Prerequisites

Before analysis, clarify the following elements:

- Resource type
  (file / Socket / database connection / media resource / Timer / Listener / Native handle, etc.)
- Lifecycle model
  (GC managed / explicit close / release / off)
- Whether an **explicit release API** exists
- Whether the code is in a Promise / async / callback / event-driven environment
- Whether it is bound to the Page / Component / Ability lifecycle
- Whether it involves `@ohos.*` system or Native resources

---

## Analysis Process

### Step 1 — Identify Resource Acquisition Points

Locate resource creation or binding behavior in ArkTS:

- File / IO: `fs.open`
- Network: `socket.connect`, `http.createHttp`
- Database: `rdb.getRdbStore`
- Media: `media.createAudioPlayer`
- Timers: `setInterval`, `setTimeout`
- Event listeners: `on(...)`
- System / Native resources: objects returned by `@ohos.*` modules

**ArkTS example**

```arkts
@Entry
@Component
struct FilePage {
  private file?: fs.File

  async aboutToAppear() {
    this.file = await fs.open('/data/test.txt')
  }
}
````

Analysis points:

* Whether a Promise is returned
* Whether there is a failure or early-return branch
* Whether a paired release API exists (`close / release / off`)

---

### Step 2 — Trace the Resource Lifecycle

* **Forward tracing**: create → use → all possible exit points
* **Backward tracing**: whether a release corresponds to a valid creation, and whether it is released repeatedly
* **Ownership transfer**: whether the resource is passed to other components or asynchronous callbacks
* **Asynchronous control-flow review**:

  * Whether there is an early `return` in the Promise chain
  * Whether `finally` is missing
* **Listener rules**:

  * `on` must have a matching `off`
  * Listeners must be removed when the page is destroyed
* **Core ArkTS understanding**:

  * GC only manages JS objects
  * System / Native resources must be released explicitly

#### ❌ Incorrect example: early return in aboutToAppear causes a leak

```arkts
@Entry
@Component
struct FilePage {
  private file?: fs.File

  async aboutToAppear() {
    this.file = await fs.open('/data/test.txt')
    if (!this.isEnabled()) {
      return  // ❌ file is not closed
    }
    await this.readFile()
  }
}
```

#### ✅ Correct example: release resources in finally

```arkts
@Entry
@Component
struct FilePage {
  private file?: fs.File

  async aboutToAppear() {
    this.file = await fs.open('/data/test.txt')
    try {
      if (!this.isEnabled()) return
      await this.readFile()
    } finally {
      await fs.close(this.file)
      this.file = undefined
    }
  }
}
```

---

### Step 3 — Verify Initialization Completeness

* Whether the resource is used before it is fully initialized
* Whether Promises are `await`ed
* Whether member variables may be in a half-initialized state
* Whether they may be `undefined / null`

#### ❌ Incorrect example: used before initialization completes

```arkts
@Entry
@Component
struct PlayerPage {
  private player?: media.AudioPlayer

  async aboutToAppear() {
    this.player = await media.createAudioPlayer()
    this.player.play() // ❌ not yet prepared
  }
}
```

#### ✅ Correct example

```arkts
@Entry
@Component
struct PlayerPage {
  private player?: media.AudioPlayer

  async aboutToAppear() {
    this.player = await media.createAudioPlayer()
    await this.player.prepare()
    this.player.play()
  }
}
```

---

### Step 4 — Check Error and Destruction Paths

* Whether allocated resources are cleaned up when creation fails
* Whether resources are released on Promise reject
* Whether `aboutToDisappear / onDestroy` releases everything completely
* Whether entering the page multiple times creates resources repeatedly

#### ❌ Incorrect example: listener not removed when the page is destroyed

```arkts
@Entry
@Component
struct EventPage {
  private emitter = new EventEmitter()

  aboutToAppear() {
    this.emitter.on('change', this.onChange)
  }

  private onChange() {
    // ...
  }
}
```

#### ✅ Correct example

```arkts
@Entry
@Component
struct EventPage {
  private emitter = new EventEmitter()

  aboutToAppear() {
    this.emitter.on('change', this.onChange)
  }

  aboutToDisappear() {
    this.emitter.off('change', this.onChange)
  }

  private onChange() {
    // ...
  }
}
```

---

## Risk Patterns

### 1. Resource Leak (CAT-0005)

System or Native resources are not explicitly released on all paths.

**Triggers**:

* Promise early return
* Files / Sockets / Players not closed when the page is destroyed
* Listeners / Timers not removed

---

### 2. Incorrect Initialization (CAT-0053)

Using a resource object whose initialization is incomplete.

---

### 3. Uncontrolled Resource Consumption (CAT-0054)

The frequency or number of resource creations is not limited.

#### Example: timer created each time the page is entered

```arkts
@Entry
@Component
struct TimerPage {
  private timerId?: number

  aboutToAppear() {
    this.timerId = setInterval(() => {
      this.doWork()
    }, 1000)
  }
  // ❌ no clearInterval
}
```

---

### 4. Deserialization of Untrusted Data (CWD-1171)

Data is deserialized from an untrusted source without validation.

---

### 5. Modification of Assumed-Immutable Data (CWD-1172)

Modifying external or shared objects that are expected to be read-only.

---

### 6. Improper Access to protected/private Members (CWD-1176)

Using `as any` or dynamic property access to bypass encapsulation.

---

### 7. Incorrect Implementation of clone Method (CWD-1177)

Resource handles are incorrectly shared when copying objects.

---

### 8. Incorrect Sandbox or Path Boundary (CWD-1180)

Paths for file or data access are not restricted.

---

### 9. Incorrect Type Conversion (CAT-0055)

Incorrect type assertions lead to resource misuse.

---

### 10. Cross-Scope References to Resources (CAT-0056)

#### ❌ Example: asynchronous callback still uses the resource after the page is destroyed

```arkts
@Entry
@Component
struct AsyncPage {
  private file?: fs.File

  async aboutToAppear() {
    this.file = await fs.open('/data/a.txt')
    asyncTask().then(() => {
      fs.read(this.file!) // ❌ the page may already be destroyed
    })
  }

  onDestroy() {
    this.file && fs.close(this.file)
  }
}
```

---

### 11. Access to Expired or Closed Resources (CAT-0057)

Continuing to use a resource object after it is released.

---

### 12. Resources Not Closed or Released Incorrectly (CAT-0058)

Incorrect release order, partial release, or racy release.

#### Example: media resource not released

```arkts
@Entry
@Component
struct PlayerPage {
  private player?: media.AudioPlayer

  async aboutToAppear() {
    this.player = await media.createAudioPlayer()
    await this.player.prepare()
    this.player.play()
  }

  // ❌ no release
}
```

---

## Code Analysis Perspectives

### Control-Flow Analysis

Focus on Promise chains, lifecycle hooks, and early returns.

### Data-Flow Analysis

Trace resource objects: create → use → release.

### Ownership Analysis

Clarify which Page / Component / Ability is responsible for releasing the resource.

### Concurrency Analysis

Analyze asynchronous callbacks, event concurrency, and race risks.

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Resource Type and Lifecycle
- Resource type: [file / Socket / Listener / Native handle, etc.]
- Creation location: [file:line number] [lifecycle function]
- Release location: [file:line number] or "not released"
- Lifecycle owner: [Page / Component / Ability]

## Evidence Chain and Logical Reasoning
1. Code evidence
2. Lifecycle path
3. Defect description
4. Reasoning process
```

---

## Not "Execution Logic"

This document serves only as a knowledge and reasoning guide for ArkTS resource management. It does not perform automatic scanning or generate fix code. The model should judge based on the ArkTS lifecycle and business semantics rather than mechanical matching.

---

## Typical False Positive Scenarios

Should not report:

* Pure JS objects (no system or Native resources)
* Internal resources whose lifecycle is managed by the framework
* Explicit pooling / reuse designs
* System resources that are global singletons

```

---
