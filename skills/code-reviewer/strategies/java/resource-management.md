<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## Capability Objective

Based on Java resource lifecycle, exception model, and concurrency semantics, understand business scenarios, determine real resource management risks, and avoid treating a GC language as a "no resource management needed" pattern-matching scan.

---

## Pre-assessment

Before analysis, clarify the following key elements:

- Resource types
  (file / Socket / database connection / thread / thread pool / lock / IO stream / NIO Channel, etc.)
- Lifecycle model
  (GC-managed objects + explicit close / release / shutdown)
- Whether `AutoCloseable / Closeable` is implemented
- Whether `try-with-resources` is used
- Whether multithreading / thread pools / asynchronous execution exist
- Whether container- or framework-managed resources are involved (Spring / Servlet / Netty, etc.)

---

## Analysis Process

### Step 1 — Identify resource acquisition points

Locate resource creation or acquisition behavior in Java:

- File / IO: `new FileInputStream`, `Files.newInputStream`
- Network: `Socket`, `ServerSocket`, `HttpClient`
- Database: `DataSource.getConnection`
- NIO: `FileChannel.open`
- Concurrency: `new Thread`, `Executors.newFixedThreadPool`
- Locks: `Lock.lock`
- External resources: JNI / native handles

**Java example**

```java
Connection conn = dataSource.getConnection();
````

Analysis points:

* Whether `AutoCloseable` is implemented
* Whether exception paths exist
* Whether an explicit release API exists (`close / unlock / shutdown`)

---

### Step 2 — Trace the resource lifecycle

* **Forward tracing**: creation → use → all normal and abnormal exits
* **Backward tracing**: whether releases correspond to valid creations
* **Ownership transfer**: whether resources are passed across methods / threads / callbacks
* **Exception flow control review**:

  * Whether released before `catch`
  * Whether `finally` is missing
* **Concurrency review**:

  * Whether released before the thread ends
  * Whether resources are returned after task completion

#### ❌ Incorrect example: exception path causing a connection leak

```java
public void query() throws SQLException {
    Connection conn = dataSource.getConnection();
    Statement stmt = conn.createStatement();
    ResultSet rs = stmt.executeQuery("SELECT * FROM t");
    // ❌ If executeQuery throws an exception, conn is never closed
}
```

#### ✅ Correct example: try-with-resources

```java
public void query() throws SQLException {
    try (Connection conn = dataSource.getConnection();
         Statement stmt = conn.createStatement();
         ResultSet rs = stmt.executeQuery("SELECT * FROM t")) {
        // use rs
    }
}
```

---

### Step 3 — Verify initialization completeness

* Whether the resource is used before it is fully constructed
* Whether return status is ignored
* Whether "partially initialized objects" exist
* Whether member variables may be in an illegal state

#### ❌ Incorrect example: initialization success not checked

```java
Socket socket = new Socket(host, port);
socket.getOutputStream().write(data); // ❌ May not have connected successfully
```

---

### Step 4 — Check error and destruction paths

* Whether already-created resources are released on constructor failure
* Whether exception paths release consistently
* Whether lifecycle methods (`destroy / close / shutdown`) are complete
* Whether resources are created many times and released few times

---

## Risk Patterns

### 1. Resource leaks (CAT-0005)

Resources implementing `Closeable / AutoCloseable` are not released on all paths.

**Triggers**:

* try-with-resources not used
* close omitted on exception paths
* Early return
* Connections / streams not returned

---

### 2. Incorrect initialization (CAT-0053)

Using resources that are not fully initialized.

**Triggers**:

* Continuing to use a resource after construction failure
* Member resources lazily initialized without state protection

---

### 3. Uncontrolled resource consumption (CAT-0054)

Resource creation frequency or quantity not limited.

#### Example: unbounded thread creation

```java
public void handle() {
    new Thread(() -> doWork()).start(); // ❌ No upper limit
}
```

**Resources of concern**:

* Threads / thread pools
* Database connections
* File handles
* Sockets

---

### 4. Deserialization of untrusted data (CWD-1171)

Deserializing objects from untrusted sources.

**Triggers**:

* `ObjectInputStream.readObject`
* Data source and type not validated

---

### 5. Modification of data assumed to be immutable (CWD-1172)

Modifying data structures that should be read-only or shared.

**Triggers**:

* Modifying passed-in collections
* Modifying cached objects
* Modifying shared data under multiple threads

---

### 6. Incorrect access to protected/private members (CWD-1176)

Bypassing access control mechanisms.

**Triggers**:

* Reflective access to private fields
* `setAccessible(true)`

---

### 7. Incorrect clone method implementation (CWD-1177)

Object cloning causing resource sharing or leaks.

**Triggers**:

* Sharing Connection / Stream after clone
* Shallow copy holding external resources

---

### 8. Incorrect sandbox or path boundaries (CWD-1180)

File paths not restricted.

**Triggers**:

* Path concatenation without validation
* Using user input as file paths

---

### 9. Incorrect type casting (CAT-0055)

Unsafe type casting.

**Triggers**:

* Downcasting without validation
* Misjudgment due to generic type erasure

---

### 10. Cross-scope references to resources (CAT-0056)

Resource lifecycle shorter than the usage period.

#### ❌ Example: using a closed connection across threads

```java
Connection conn = dataSource.getConnection();
executor.submit(() -> use(conn));
conn.close(); // ❌
```

---

### 11. Accessing closed or invalid resources (CAT-0057)

Continuing to use a resource after it is closed.

---

### 12. Resources not closed or released incorrectly (CAT-0058)

Incorrect release order or method.

#### Example: lock not released in finally

```java
lock.lock();
doWork();
// ❌ unlock not called
```

---

### 13. Unsafe reflection (CWD-1612)

Reflection bypassing security controls.

---

### 14. Binding to unrestricted network addresses (CWD-1624)

Service exposure surface too large.

---

### 15. Exposing mutable objects to untrusted domains (CWD-1625)

Returning references to internal mutable objects.

---

### 16. Unsafe temporary files (CAT-0059)

Improper handling of temporary files.

---

## Code Analysis Perspectives

### Control flow analysis

Check try / catch / finally and early returns.

### Data flow analysis

Trace resources: creation → use → release.

### Ownership analysis

Clarify which method / thread / component is responsible for releasing the resource.

### Concurrency analysis

Focus on thread safety, race conditions, and resource sharing.

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Resource Types and Lifecycle
- Resource type: [file / connection / thread / lock, etc.]
- Creation location: [file:line number] [method name]
- Release location: [file:line number] or "not released"
- Ownership model: [exclusive / shared / pooled]

## Evidence Chain and Logical Reasoning
1. Code evidence
2. Lifecycle tracing
3. Defect description
4. Reasoning process
```

---

## Not "Execution Logic"

This document is a reasoning and cognition guide for Java resource management; it does not perform scans or automatic fixes. The model should make judgments based on the exception model, concurrency semantics, and business context rather than mechanical rule matching.

---

## Typical False-Positive Scenarios

Should not report:

* Resources managed by try-with-resources
* Container-managed lifecycles (such as Spring-managed DataSource)
* Explicit connection pool return operations
* Global singleton thread pools (with an explicit shutdown policy)

```

---
