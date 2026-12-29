<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Java Resource Management Security Guide

## Capability Objective

Based on Java resource management characteristics and common problem patterns, identify real resource leaks, improper closure, and concurrency safety risks, and avoid pattern-matching false positives.

---

## Pre-assessment

Obtain:
- Java version: Java 7+ supports try-with-resources
- Resource types: file streams, database connections, network connections, thread pools, etc.
- Whether the `AutoCloseable` or `Closeable` interface is implemented
- Concurrent access in a multithreaded environment
- Exception handling mechanisms: whether resource closure is handled correctly
- Input sources: user input/network data/file system

---

## Analysis Process

### Step 1 — Identify resource operation points
Locate resource-related operations:
- Acquisition: `new FileInputStream()`, `Connection`, `Socket`, `ExecutorService`
- Closing: `close()`, `shutdown()`, `disconnect()`
- Reading and writing: `read()`, `write()`, `executeQuery()`
- Stream conversion: `BufferedReader`, `InputStreamReader`

### Step 2 — Verify the resource lifecycle
- Check whether resources are correctly closed on all code paths
- Verify resource cleanup in exception handling
- Confirm the use of finally blocks or try-with-resources

### Step 3 — Check concurrency safety
- Whether multithreaded access to shared resources is synchronized
- Whether the connection pool configuration is reasonable
- Whether race conditions exist

### Step 4 — Analyze reference management
- Whether unnecessary strong references are held
- Whether expired objects are cleaned up from collections
- Whether caches have an eviction mechanism

---

## Risk Pattern Classification

### CAT-J001 Resources not properly closed (resource leaks)
Resources (files, connections, streams, etc.) are not closed on all execution paths after acquisition.

**Triggers**:
- Missing `close()` calls
- Resources not closed on exception paths
- Missing or incomplete finally blocks
- Not using try-with-resources (Java 7+)
- Only the outer layer of nested resources is closed

**Example**:
```java
// Incorrect example: resource leak on exception
public void readFile(String path) throws IOException {
    FileInputStream fis = new FileInputStream(path);
    // If an exception is thrown here, fis will never be closed
    byte[] data = new byte[1024];
    fis.read(data);
    fis.close(); // May never be reached
}

// Correct example: use try-with-resources
public void readFileSafe(String path) throws IOException {
    try (FileInputStream fis = new FileInputStream(path)) {
        byte[] data = new byte[1024];
        fis.read(data);
    } // Automatically closed, even if an exception occurs
}

// Correct example: traditional finally approach
public void readFileTraditional(String path) throws IOException {
    FileInputStream fis = null;
    try {
        fis = new FileInputStream(path);
        byte[] data = new byte[1024];
        fis.read(data);
    } finally {
        if (fis != null) {
            try {
                fis.close();
            } catch (IOException e) {
                // Log the error
            }
        }
    }
}
```

**Analysis**:
Trace resources from creation to all possible exit points, verify the close logic for each branch, check exception and error handling, and confirm the closing order of nested resources.

---

### CAT-J002 Database connections not released
Database connections, Statements, and ResultSets not properly closed, causing connection pool exhaustion.

**Triggers**:
- Connection not closed
- PreparedStatement/Statement not closed
- ResultSet not closed
- Connections not returned to the pool on exception
- Transactions not committed or rolled back

**Example**:
```java
// Incorrect example: multiple resource leak risks
public List<User> getUsers() {
    Connection conn = null;
    PreparedStatement stmt = null;
    ResultSet rs = null;
    try {
        conn = dataSource.getConnection();
        stmt = conn.prepareStatement("SELECT * FROM users");
        rs = stmt.executeQuery();
        List<User> users = new ArrayList<>();
        while (rs.next()) {
            users.add(new User(rs.getString("name")));
        }
        return users;
    } catch (SQLException e) {
        // All three resources leak on exception
        throw new RuntimeException(e);
    }
    // Not closed in the normal case either
}

// Correct example: nested try-with-resources
public List<User> getUsersSafe() {
    try (Connection conn = dataSource.getConnection();
         PreparedStatement stmt = conn.prepareStatement("SELECT * FROM users");
         ResultSet rs = stmt.executeQuery()) {

        List<User> users = new ArrayList<>();
        while (rs.next()) {
            users.add(new User(rs.getString("name")));
        }
        return users;
    } catch (SQLException e) {
        throw new RuntimeException(e);
    }
    // All resources are automatically closed in reverse order
}

// Correct example: use Spring JdbcTemplate (recommended)
public List<User> getUsersSpring() {
    return jdbcTemplate.query("SELECT * FROM users",
        (rs, rowNum) -> new User(rs.getString("name")));
    // The framework manages connections automatically
}
```

**Analysis**:
Verify the closing chain of all database resources, check exception paths, confirm that the connection pool configuration is reasonable, and identify scenarios where connections are held for a long time.

---

### CAT-J003 Streams not properly closed in the chain
Inner streams leak in I/O stream wrapping chains.

**Triggers**:
- Only the outer wrapper stream is closed
- Creation failure of an intermediate stream causes the inner stream to leak
- Forgetting to close the original stream during stream conversion
- Using the `new BufferedReader(new FileReader())` pattern

**Example**:
```java
// Incorrect example: the inner stream may leak
public String readText(String path) throws IOException {
    BufferedReader reader = null;
    try {
        // If the BufferedReader constructor fails, the FileReader will leak
        reader = new BufferedReader(new FileReader(path));
        return reader.readLine();
    } finally {
        if (reader != null) {
            reader.close();
        }
    }
}

// Correct example: nested try-with-resources
public String readTextSafe(String path) throws IOException {
    try (FileReader fr = new FileReader(path);
         BufferedReader reader = new BufferedReader(fr)) {
        return reader.readLine();
    }
}

// More concise correct example
public String readTextBest(String path) throws IOException {
    try (BufferedReader reader = new BufferedReader(new FileReader(path))) {
        return reader.readLine();
    }
    // Closing the BufferedReader automatically closes the inner FileReader
}

// Java 11+ best practice
public String readTextModern(String path) throws IOException {
    return Files.readString(Path.of(path));
}
```

**Analysis**:
Identify stream wrapping patterns, verify the closing guarantees for each stream layer, and check constructor exception handling.

---

### CAT-J004 Thread pools not properly shut down
ExecutorService not shut down, causing thread leaks and preventing the application from exiting.

**Triggers**:
- `shutdown()` or `shutdownNow()` not called after creating a thread pool
- Thread pools still running when the application shuts down
- Using `Executors.newCachedThreadPool()` to create unlimited threads
- Not waiting for completion after submitting tasks

**Example**:
```java
// Incorrect example: thread pool leak
public class TaskProcessor {
    public void processTasks(List<Task> tasks) {
        ExecutorService executor = Executors.newFixedThreadPool(10);
        for (Task task : tasks) {
            executor.submit(task::execute);
        }
        // Forgot to shut down; threads are never released
    }
}

// Correct example: ensure shutdown
public class TaskProcessorSafe {
    public void processTasks(List<Task> tasks) {
        ExecutorService executor = Executors.newFixedThreadPool(10);
        try {
            for (Task task : tasks) {
                executor.submit(task::execute);
            }
        } finally {
            executor.shutdown();
            try {
                if (!executor.awaitTermination(60, TimeUnit.SECONDS)) {
                    executor.shutdownNow();
                }
            } catch (InterruptedException e) {
                executor.shutdownNow();
                Thread.currentThread().interrupt();
            }
        }
    }
}

// Best practice: use a member variable + lifecycle management
public class TaskProcessorBest {
    private final ExecutorService executor;

    public TaskProcessorBest() {
        this.executor = Executors.newFixedThreadPool(10);
    }

    public void processTasks(List<Task> tasks) {
        for (Task task : tasks) {
            executor.submit(task::execute);
        }
    }

    public void close() {
        executor.shutdown();
        try {
            if (!executor.awaitTermination(60, TimeUnit.SECONDS)) {
                executor.shutdownNow();
            }
        } catch (InterruptedException e) {
            executor.shutdownNow();
            Thread.currentThread().interrupt();
        }
    }
}
```

**Analysis**:
Identify thread pool creation points, verify shutdown logic, check application shutdown hooks, and confirm task waiting mechanisms.

---

### CAT-J005 Collections holding references to expired objects
Collections storing large numbers of objects no longer in use cause memory leaks.

**Triggers**:
- Caches growing without bound
- Listeners not unregistered
- Static collections holding objects
- Long-lived objects holding references to short-lived objects
- Keys or values in a Map not cleaned up

**Example**:
```java
// Incorrect example: unbounded cache growth
public class UserCache {
    private static final Map<Long, User> cache = new HashMap<>();

    public User getUser(Long id) {
        return cache.computeIfAbsent(id, this::loadUser);
        // The cache is never cleaned up, eventually leading to OOM
    }

    private User loadUser(Long id) {
        // Load from the database
        return new User(id);
    }
}

// Correct example: use an LRU cache
public class UserCacheSafe {
    private final Map<Long, User> cache = new LinkedHashMap<Long, User>(
        100, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Long, User> eldest) {
            return size() > 100; // Limit the size
        }
    };

    public synchronized User getUser(Long id) {
        return cache.computeIfAbsent(id, this::loadUser);
    }
}

// Best practice: use Caffeine/Guava Cache
public class UserCacheBest {
    private final Cache<Long, User> cache = Caffeine.newBuilder()
        .maximumSize(1000)
        .expireAfterAccess(10, TimeUnit.MINUTES)
        .build();

    public User getUser(Long id) {
        return cache.get(id, this::loadUser);
    }
}

// Incorrect example: listener leak
public class EventPublisher {
    private final List<EventListener> listeners = new ArrayList<>();

    public void addListener(EventListener listener) {
        listeners.add(listener);
        // If the listener is an Activity/Fragment, it causes a memory leak
    }
}

// Correct example: use weak references
public class EventPublisherSafe {
    private final List<WeakReference<EventListener>> listeners =
        new CopyOnWriteArrayList<>();

    public void addListener(EventListener listener) {
        listeners.add(new WeakReference<>(listener));
    }

    public void notifyListeners(Event event) {
        listeners.removeIf(ref -> ref.get() == null);
        for (WeakReference<EventListener> ref : listeners) {
            EventListener listener = ref.get();
            if (listener != null) {
                listener.onEvent(event);
            }
        }
    }
}
```

**Analysis**:
Identify long-lived collections, verify object removal mechanisms, check caching strategies, and confirm listener unregistration.

---

### CAT-J006 ClassLoader leaks
ClassLoaders not released, causing large amounts of class metadata to be unable to be reclaimed.

**Triggers**:
- Dynamic class loading without cleanup
- ClassLoader leaks on web application redeployment
- Thread pools holding ClassLoader references
- ThreadLocal holding classes loaded by ClassLoaders
- JDBC drivers not deregistered

**Example**:
```java
// Incorrect example: ThreadLocal causing a ClassLoader leak
public class RequestContext {
    private static final ThreadLocal<UserSession> context =
        new ThreadLocal<>();

    public static void setSession(UserSession session) {
        context.set(session);
        // If the thread belongs to a thread pool, the ThreadLocal holds the session
        // The session holds references to classes loaded by the ClassLoader
    }
}

// Correct example: clean up ThreadLocal promptly
public class RequestContextSafe {
    private static final ThreadLocal<UserSession> context =
        new ThreadLocal<>();

    public static void setSession(UserSession session) {
        context.set(session);
    }

    public static void clearSession() {
        context.remove(); // Must be cleaned up
    }

    public static UserSession getSession() {
        return context.get();
    }
}

// Usage example (such as a Servlet Filter)
public class RequestFilter implements Filter {
    @Override
    public void doFilter(ServletRequest request, ServletResponse response,
                        FilterChain chain) throws IOException, ServletException {
        try {
            RequestContextSafe.setSession(new UserSession());
            chain.doFilter(request, response);
        } finally {
            RequestContextSafe.clearSession(); // Ensure cleanup
        }
    }
}

// Incorrect example: JDBC driver leak
public class DataSourceConfig {
    static {
        try {
            Class.forName("com.mysql.jdbc.Driver");
            // The driver is not deregistered on web application redeployment
        } catch (ClassNotFoundException e) {
            throw new RuntimeException(e);
        }
    }
}

// Correct example: deregister in a ServletContextListener
public class DriverCleanupListener implements ServletContextListener {
    @Override
    public void contextDestroyed(ServletContextEvent sce) {
        Enumeration<Driver> drivers = DriverManager.getDrivers();
        while (drivers.hasMoreElements()) {
            Driver driver = drivers.nextElement();
            try {
                DriverManager.deregisterDriver(driver);
            } catch (SQLException e) {
                // Log the error
            }
        }
    }
}
```

**Analysis**:
Check ThreadLocal usage, verify web application shutdown hooks, identify dynamic class loading, and confirm driver deregistration.

---

### CAT-J007 Concurrent resource access conflicts
Multiple threads access shared resources unsafely.

**Triggers**:
- Multiple threads sharing the same connection object
- Non-thread-safe streams used by multiple threads
- Other threads still using a resource when it is closed
- Improper connection pool configuration causing contention
- Missing synchronization protection

**Example**:
```java
// Incorrect example: shared connection
public class DatabaseService {
    private Connection connection; // Shared connection

    public void init() throws SQLException {
        connection = DriverManager.getConnection(url, user, password);
    }

    public List<String> query(String sql) throws SQLException {
        // Multithreaded calls will cause conflicts
        Statement stmt = connection.createStatement();
        ResultSet rs = stmt.executeQuery(sql);
        // ...
    }
}

// Correct example: use a connection pool
public class DatabaseServiceSafe {
    private final DataSource dataSource;

    public DatabaseServiceSafe(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    public List<String> query(String sql) throws SQLException {
        try (Connection conn = dataSource.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(sql)) {

            List<String> results = new ArrayList<>();
            while (rs.next()) {
                results.add(rs.getString(1));
            }
            return results;
        }
        // Each thread uses its own connection
    }
}

// Incorrect example: shared stream
public class LogWriter {
    private FileWriter writer;

    public void init(String path) throws IOException {
        writer = new FileWriter(path, true);
    }

    public void log(String message) throws IOException {
        writer.write(message + "\n"); // Not thread-safe
    }
}

// Correct example: synchronize or use a thread-safe logging library
public class LogWriterSafe {
    private final FileWriter writer;
    private final Object lock = new Object();

    public LogWriterSafe(String path) throws IOException {
        this.writer = new FileWriter(path, true);
    }

    public void log(String message) throws IOException {
        synchronized (lock) {
            writer.write(message + "\n");
            writer.flush();
        }
    }

    public void close() throws IOException {
        synchronized (lock) {
            writer.close();
        }
    }
}

// Best practice: use slf4j + logback
public class LogWriterBest {
    private static final Logger logger =
        LoggerFactory.getLogger(LogWriterBest.class);

    public void log(String message) {
        logger.info(message); // The framework guarantees thread safety
    }
}
```

**Analysis**:
Identify shared resources, verify synchronization mechanisms, check connection pool configuration, and confirm thread safety.

---

### CAT-J008 Double closing of resources
The same resource being closed multiple times causes exceptions or inconsistent state.

**Triggers**:
- Both the finally block and the catch block call close
- Manual close after try-with-resources
- Multiple variables pointing to the same resource
- Closing child resources after closing the parent resource

**Example**:
```java
// Incorrect example: double close
public void processFile(String path) throws IOException {
    FileInputStream fis = new FileInputStream(path);
    try {
        // Process the file
    } catch (IOException e) {
        fis.close(); // First close
        throw e;
    } finally {
        fis.close(); // Second close, may throw an exception
    }
}

// Correct example: close only in finally
public void processFileSafe(String path) throws IOException {
    FileInputStream fis = null;
    try {
        fis = new FileInputStream(path);
        // Process the file
    } finally {
        if (fis != null) {
            fis.close(); // Close only once
        }
    }
}

// Best example: try-with-resources
public void processFileBest(String path) throws IOException {
    try (FileInputStream fis = new FileInputStream(path)) {
        // Process the file
    } // Automatically closed, and closed only once
}

// Incorrect example: double close of wrapper stream
public void writeData(OutputStream os) throws IOException {
    BufferedOutputStream bos = new BufferedOutputStream(os);
    try {
        bos.write(data);
        bos.flush();
    } finally {
        bos.close(); // Close the BufferedOutputStream
        os.close();  // Then close the underlying stream, which may cause problems
    }
}

// Correct example: close only the outermost stream
public void writeDataSafe(OutputStream os) throws IOException {
    try (BufferedOutputStream bos = new BufferedOutputStream(os)) {
        bos.write(data);
        bos.flush();
    } // Close only the BufferedOutputStream, which automatically closes the underlying stream
}
```

**Analysis**:
Trace close call sites, verify resource reference relationships, and check wrapping patterns.

---

### CAT-J009 Path traversal via external input
Constructing file paths from unvalidated external input leads to path traversal attacks.

**Triggers**:
- User input concatenated directly into file paths
- Paths containing `../` not normalized
- File names not validated, allowing access to arbitrary files
- Symbolic links bypassing restrictions

**Example**:
```java
// Incorrect example: path traversal vulnerability
public File loadUserFile(String filename) {
    // A user passing "../../etc/passwd" can access system files
    return new File("/app/userfiles/" + filename);
}

// Correct example: path validation
public File loadUserFileSafe(String filename) throws IOException {
    // Normalize the path
    Path basePath = Paths.get("/app/userfiles").toRealPath();
    Path filePath = basePath.resolve(filename).normalize();

    // Verify that the final path is within the allowed directory
    if (!filePath.startsWith(basePath)) {
        throw new SecurityException("Invalid file path");
    }

    // Verify that the file name does not contain dangerous characters
    if (filename.contains("..") || filename.contains("/") ||
        filename.contains("\\")) {
        throw new SecurityException("Invalid filename");
    }

    return filePath.toFile();
}

// Best practice: whitelist validation
public File loadUserFileBest(String filename) throws IOException {
    // Allow only alphanumerics and some symbols
    if (!filename.matches("^[a-zA-Z0-9_.-]+$")) {
        throw new SecurityException("Invalid filename format");
    }

    Path basePath = Paths.get("/app/userfiles").toRealPath();
    Path filePath = basePath.resolve(filename).toRealPath();

    if (!filePath.startsWith(basePath)) {
        throw new SecurityException("Path traversal detected");
    }

    return filePath.toFile();
}
```

**Analysis**:
Trace file path sources, verify input validation, check path normalization, and confirm permission control.

---

### CAT-J010 Missing resource limits
Resource usage not limited, leading to denial of service.

**Triggers**:
- Reading files without size limits
- Network requests without timeouts
- File uploads without size limits
- Unbounded recursion depth
- Unbounded collection size

**Example**:
```java
// Incorrect example: unbounded reading
public String readFile(String path) throws IOException {
    StringBuilder sb = new StringBuilder();
    try (BufferedReader reader = new BufferedReader(new FileReader(path))) {
        String line;
        while ((line = reader.readLine()) != null) {
            sb.append(line);
            // A malicious file may be GB in size, leading to OOM
        }
    }
    return sb.toString();
}

// Correct example: limit the size
public String readFileSafe(String path, long maxSize) throws IOException {
    File file = new File(path);
    if (file.length() > maxSize) {
        throw new IOException("File too large: " + file.length());
    }

    StringBuilder sb = new StringBuilder();
    long bytesRead = 0;
    try (BufferedReader reader = new BufferedReader(new FileReader(path))) {
        String line;
        while ((line = reader.readLine()) != null) {
            bytesRead += line.length();
            if (bytesRead > maxSize) {
                throw new IOException("File content exceeds limit");
            }
            sb.append(line).append("\n");
        }
    }
    return sb.toString();
}

// Incorrect example: HTTP request without timeout
public String fetchUrl(String url) throws IOException {
    URLConnection conn = new URL(url).openConnection();
    try (InputStream is = conn.getInputStream();
         BufferedReader reader = new BufferedReader(
             new InputStreamReader(is))) {
        // Blocked forever if the server does not respond
        return reader.lines().collect(Collectors.joining("\n"));
    }
}

// Correct example: set timeouts and size limits
public String fetchUrlSafe(String url) throws IOException {
    URLConnection conn = new URL(url).openConnection();
    conn.setConnectTimeout(5000);  // Connection timeout 5 seconds
    conn.setReadTimeout(10000);    // Read timeout 10 seconds

    final long MAX_SIZE = 1024 * 1024; // 1MB

    try (InputStream is = conn.getInputStream();
         ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {

        byte[] data = new byte[8192];
        int bytesRead;
        long totalRead = 0;

        while ((bytesRead = is.read(data)) != -1) {
            totalRead += bytesRead;
            if (totalRead > MAX_SIZE) {
                throw new IOException("Response too large");
            }
            buffer.write(data, 0, bytesRead);
        }

        return buffer.toString(StandardCharsets.UTF_8);
    }
}
```

**Analysis**:
Identify external input points, verify size limits, check timeout configuration, and confirm boundary control.

---

## Code Analysis Perspectives

### 1. Resource lifecycle analysis
Trace the complete path of resources from acquisition to release, and verify the cleanup logic at all exit points.

### 2. Exception path analysis
Check resource cleanup in exceptional cases, and verify the use of finally blocks and try-with-resources.

### 3. Concurrency safety analysis
Verify resource access in multithreaded environments, and check synchronization mechanisms and thread-local storage.

### 4. Reference chain analysis
Trace object reference relationships, identify memory leak risks, and verify cache and collection cleanup.

---

## Typical Trigger Conditions

| Risk Pattern | High-frequency Trigger Conditions |
|---------|-------------|
| File stream leaks | Missing exception handling, not using try-with-resources |
| Database connection leaks | ResultSet/Statement not closed, transaction not completed |
| Thread pool leaks | shutdown not called, still running when the application shuts down |
| Collection leaks | Static collections, unbounded cache growth, listeners not unregistered |
| ClassLoader leaks | ThreadLocal not cleaned up, JDBC driver not deregistered |
| Concurrency conflicts | Shared connections, streams accessed by multiple threads |
| Path traversal | User input not validated, paths not normalized |
| Resource exhaustion | No size limits, no timeout settings |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Resource Operation Details
- Resource type: [file stream/database connection/thread pool/network connection]
- Operation location: [file:line number] [method name]
- Acquisition method: [new FileInputStream/getConnection, etc.]
- Close status: [closed/not closed/not closed on some paths]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines
2. Resource lifecycle: path from acquisition to release
3. Exception paths: whether cleanup during exceptions is handled
4. Problem description: the specific resource management problem

## Real Trigger Conditions
Input conditions, exception scenarios, concurrency situations, external dependencies

## Impact Assessment
| Dimension | Assessment | Description |
|------|------|------|
| Resource leak risk | High/Medium/Low | Long-running operation leading to OOM/connection exhaustion |
| Concurrency safety | High/Medium/Low | Data corruption/exceptions/inconsistency |
| Security risk | High/Medium/Low | Path traversal/information disclosure/DoS |

## Recommended Changes
Solution 1: use try-with-resources
```java
// Code example
```

Solution 2: traditional finally approach
```java
// Code example
```

Recommended: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, recommended investigation points
```

---

## Not "Execution Logic"

This document serves only as a knowledge reference and structured guide; it does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in combination with specific business scenarios rather than perform mechanical matching.

---

## Typical False-Positive Scenarios

Should not report:
- Correct use of try-with-resources where resources implement AutoCloseable
- Resources managed automatically by frameworks (such as Spring-managed DataSource)
- Resources already correctly closed in finally blocks
- Use of connection pools with reasonable configuration
- Caches with explicit eviction policies and size limits
- Internal method calls where resources are managed by the caller
- Temporary resources in test code

---

## Resource Management Best Practices

| Scenario | Traditional Approach | Recommended Approach | Notes |
|------|---------|---------|---------|
| File I/O | Close in finally | try-with-resources | Java 7+ |
| Database access | Manually close connections | Connection pool + try-with-resources | Use HikariCP/Druid |
| HTTP requests | Manually close streams | HttpClient 4.5+/Java 11 HttpClient | Set timeouts |
| Thread pools | Manual management | ExecutorService + shutdown | Clean up on application shutdown |
| Caches | HashMap | Caffeine/Guava Cache | Limit size and expiration |
| Logging | FileWriter | slf4j + logback/log4j2 | Framework-managed |
| Scheduled tasks | Timer | ScheduledExecutorService | Supports concurrency |

---

## Java Version Differences

| Feature | Java Version | Description |
|------|----------|------|
| try-with-resources | Java 7+ | Automatic resource management |
| try-with-resources with multiple resources | Java 9+ | Can use effectively final variables |
| Stream API | Java 8+ | Stream resources need to be closed |
| HttpClient | Java 11+ | Modern HTTP client |
| Files API | Java 7+ | NIO.2 file operations |

---

**Document Version**: v1.0 | **Applicable Languages**: Java 8+
