<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## Capability Objective

Based on the sensitive information lifecycle and data flow analysis, determine real information disclosure risks, identify reachable disclosure points, and distinguish legitimate data processing from malicious disclosure.

---

## Pre-assessment

Obtain:
- Sensitive information types: password/key/token/personal information/configuration information/debug information
- Data storage locations: memory/disk/cache/logs/database/configuration files
- Transmission methods: HTTP/HTTPS/Socket/IPC/command-line arguments/environment variables
- Lifecycle: creation/use/storage/transmission/destruction
- Access control: permissions/encryption/masking/audit logs
- Data flow path: the complete delivery chain from generation to destruction

---

## Analysis Process

### Step 1 — Identify sensitive information generation points
Locate the generation and storage of sensitive information:
- User input: passwords, credit card numbers, personally identifiable information
- Configuration information: API keys, database credentials, access tokens
- System information: file paths, environment variables, internal IP addresses
- Debug information: stack traces, exception details, internal state
- Temporary data: buffers, caches, intermediate computation results

### Step 2 — Trace the sensitive information data flow
- Forward tracing: from sensitive information generation to all possible output locations
- Backward tracing: from logs/error messages/responses back to data sources
- Cross-boundary tracing: identify data transfer across processes, networks, and layers
- Transformation point tracing: record data format conversion, encoding, and decoding nodes

### Step 3 — Verify protection mechanisms
- Encryption protection: transport encryption (SSL/TLS), storage encryption
- Masking: log masking, response masking, display masking
- Access control: permission verification, principle of least privilege
- Cleanup mechanisms: memory zeroing, cache clearing, log rotation
- Secure configuration: no echo of passwords, hiding sensitive configuration

### Step 4 — Determine real disclosure risk
- Reachability: whether the disclosure point can be accessed externally
- Exposure scope: the completeness and sensitivity of the disclosed data
- Exploitability: whether an attacker can obtain the disclosed information
- Impact assessment: potential harm after disclosure

---

## Risk Pattern Classification

### CWD-1275 Error messages containing sensitive information
The application exposes sensitive information in error messages, such as debug information, internal paths, and database details.

**Trigger conditions**:
- Exception stack traces returned directly to users
- Error messages containing file paths, line numbers, or system information
- Database error messages exposing table structures and field names
- System error messages containing internal IPs and version numbers
- Error handling that does not distinguish internal from external environments

**Analysis methods**:
1. Identify all exception handling and error response locations
2. Check whether exception information is output directly to users
3. Verify whether error message masking mechanisms exist
4. Distinguish error handling logic between development and production environments

**Typical vulnerability patterns**:
```java
// Dangerous: directly exposing the exception stack
} catch (Exception e) {
    response.getWriter().write("Error: " + e.toString());
    e.printStackTrace(response.getWriter());
}

// Dangerous: database errors exposing detailed information
} catch (SQLException e) {
    response.getWriter().write("Database error: " + e.getMessage());
    // May expose: Table 'users' doesn't exist
}

// Safe: unified error handling
} catch (Exception e) {
    logger.error("Error occurred", e);
    response.getWriter().write("An internal error occurred. Please try again.");
}
```

**Protective measures**:
- Implement a unified exception handling mechanism that does not expose internal information to users
- Disable detailed error output in production and log it to the server logs
- Use generic error messages; record specific information only to logs
- Classify error messages, distinguishing user errors from system errors
- Implement error message masking rules

---

### CWD-1276 Sensitive information inserted in debug code
Sensitive information is hardcoded in debug or test code, leading to information disclosure.

**Trigger conditions**:
- Hardcoded passwords, keys, and tokens in source code
- Sensitive information in comments
- Debug output containing sensitive data
- Test data using real credentials
- Configuration files committed to version control containing keys

**Analysis methods**:
1. Search for common sensitive information keywords: password, secret, token, key, api_key
2. Check whether string constants in the code contain sensitive information
3. Verify whether debug code has not been cleaned up
4. Check configuration files and test files

**Typical vulnerability patterns**:
```java
// Dangerous: hardcoded password
private static final String DB_PASSWORD = "admin123";
private static final String API_KEY = "EXAMPLE_REDACTED_KEY";

// Dangerous: sensitive information in comments
// TODO: Remove this key - prod: EXAMPLE_REDACTED_KEY

// Dangerous: debug output
System.out.println("Connecting with user: admin, pass: password123");

// Safe: use configuration files or environment variables
private static final String DB_PASSWORD = System.getenv("DB_PASSWORD");
// Or use a key management system
```

**Protective measures**:
- Use environment variables, configuration files, or key management systems to store sensitive information
- Use .gitignore to exclude files containing sensitive information
- Implement pre-commit hooks to check for sensitive information
- Use secret scanning tools to detect sensitive information in code
- Use placeholders or sample data instead of real credentials

---

### CWD-1277 Sensitive information in serializable classes
Serializable classes contain sensitive fields, causing sensitive information to be serialized during transmission or storage.

**Trigger conditions**:
- Sensitive fields not marked as transient
- Serialized objects containing passwords, keys, and tokens
- Getters/setters for sensitive information fields that can be accessed
- Serialized data transmitted or stored without encryption

**Analysis methods**:
1. Identify all classes implementing the Serializable interface
2. Check whether the fields in the class contain sensitive information
3. Verify whether sensitive fields are marked as transient
4. Check how serialized data is stored and transmitted

**Typical vulnerability patterns**:
```java
// Dangerous: sensitive fields not marked as transient
public class User implements Serializable {
    private String username;
    private String password; // Will be serialized
    private String creditCard; // Will be serialized
}

// Dangerous: sensitive information exposed through getters
public class User implements Serializable {
    private transient String password; // Not included during serialization
    public String getPassword() { return password; } // Still accessible via reflection
}

// Safe: mark sensitive fields as transient
public class User implements Serializable {
    private String username;
    private transient String password; // Not included during serialization
    private transient String apiKey; // Not included during serialization
}

// Safe: implement custom serialization
public class User implements Serializable {
    private String username;
    private String password;

    private void writeObject(ObjectOutputStream out) throws IOException {
        out.defaultWriteObject();
        // Do not write the password field
    }
}
```

**Protective measures**:
- Mark sensitive fields as transient to avoid serialization
- Implement custom serialization methods to control serialized content
- Encrypt serialized data in transit and at rest
- Consider using a safer format such as JSON instead of serialization
- Restrict access to sensitive fields

---

### CWD-1278 Sensitive information in caches
Caching mechanisms store sensitive information, creating a risk of information disclosure.

**Trigger conditions**:
- HTTP response headers caching sensitive information
- Browser caches containing sensitive data
- Server-side caches (such as Redis, Memcached) storing unencrypted sensitive information
- CDN caching sensitive resources
- Cache keys containing sensitive information

**Analysis methods**:
1. Identify all caching mechanisms: browser cache, CDN cache, application cache
2. Check whether the cached data content contains sensitive information
3. Verify whether cache keys contain sensitive data
4. Check cache-related headers such as Cache-Control and Set-Cookie

**Typical vulnerability patterns**:
```java
// Dangerous: sensitive information cached in response headers
response.setHeader("Cache-Control", "max-age=3600");
response.getWriter().write(userData); // Sensitive information may be cached

// Dangerous: Set-Cookie does not prohibit caching
response.setHeader("Set-Cookie", "token=" + token + "; Path=/");

// Dangerous: Redis stores unencrypted passwords
redis.set("user:" + userId + ":password", password);

// Safe: prevent sensitive information from being cached
response.setHeader("Cache-Control", "no-cache, no-store, must-revalidate");
response.setHeader("Pragma", "no-cache");
response.setHeader("Expires", "0");

// Safe: set HttpOnly and Secure on cookies
response.setHeader("Set-Cookie",
    "token=" + token + "; Path=/; HttpOnly; Secure; SameSite=Strict");

// Safe: cache encrypted sensitive information
redis.set("user:" + userId + ":data", encrypt(sensitiveData));
```

**Protective measures**:
- Set correct Cache-Control headers on responses containing sensitive information
- Set cookies as HttpOnly and Secure, and prohibit caching
- Encrypt or hash sensitive information before server-side caching
- Avoid passing sensitive information in URL parameters
- Implement cache key naming rules that do not include sensitive information

---

### CWD-1279 Sensitive information exposed through process invocation
When invoking external processes, sensitive information is leaked through command-line arguments or environment variables.

**Trigger conditions**:
- Passwords passed through command-line arguments: `curl -u user:password url`
- Sensitive information passed to untrusted processes through environment variables
- Command-line arguments visible in process information (such as /proc)
- Logs recording the complete command line

**Analysis methods**:
1. Identify all process invocations: exec, system, ProcessBuilder
2. Check whether command-line arguments contain sensitive information
3. Verify the security of environment variable passing
4. Check whether process information is accessible to other users

**Typical vulnerability patterns**:
```bash
# Dangerous: password in command-line arguments
wget --user=admin --password=secret123 http://example.com
# ps aux shows the complete command line

# Dangerous: passing sensitive information through environment variables
export API_KEY="sk-1234567890"
./script.sh
# Other processes may read the environment variables

# Dangerous: direct concatenation in a shell
mysql -u root -p$password -e "SELECT * FROM users"

# Safe: pass the password via standard input
mysql -u root -p -e "SELECT * FROM users" <<< "password"

# Safe: use a configuration file
cat > config.txt <<EOF
user=admin
password=secret123
EOF
wget --config=config.txt http://example.com
rm -f config.txt

# Safe: clean up the environment after process startup
unset API_KEY
```

**Protective measures**:
- Avoid passing sensitive information through command-line arguments
- Use standard input, named pipes, or Unix domain sockets to pass sensitive data
- Clean up sensitive information in environment variables after process startup
- Restrict access to process information
- Use short-lived temporary tokens rather than long-term credentials

---

### CWD-1280 Sensitive information in logs
Log files record sensitive information, leading to information disclosure.

**Trigger conditions**:
- Logs directly recording user input without filtering
- Logs recording request parameters (such as the password field)
- Logs containing complete HTTP requests/responses
- Logs recording internal system information, credentials, and tokens
- Log file permissions too broad, accessible without authorization

**Analysis methods**:
1. Identify all log recording calls
2. Check whether log content contains user input or internal data
3. Verify the access permissions of log files
4. Check whether log transmission and storage are encrypted

**Typical vulnerability patterns**:
```java
// Dangerous: directly logging all request parameters
logger.info("Request: " + request.toString());

// Dangerous: logging the password field
logger.info("User login: " + username + ", password: " + password);

// Dangerous: logging the authentication token
logger.info("Auth token: " + request.getHeader("Authorization"));

// Dangerous: exception stack containing sensitive information
} catch (SQLException e) {
    logger.error("Database error", e); // May expose the connection string
}

// Safe: implement log masking
logger.info("User login: " + username);
// Do not log the password field

// Safe: use structured logging and filter sensitive fields
LogEntry entry = new LogEntry()
    .setUsername(username)
    .setAction("login")
    .setTimestamp(now);
logger.info(SecureLogFormatter.format(entry));

// Safe: custom exception messages avoid sensitive information
} catch (SQLException e) {
    logger.error("Database operation failed: " + e.getErrorCode());
}
```

**Protective measures**:
- Implement a log masking policy to filter sensitive fields
- Use a whitelist rather than a blacklist for fields logged in logs
- Set appropriate log file permissions to restrict access
- Rotate and clean up log files periodically
- Disable detailed logging for sensitive systems; record only necessary information
- Use structured log formats to facilitate filtering and auditing

---

### CWD-1281 Sensitive information in source code
Sensitive information is hardcoded or included in comments in source code files.

**Trigger conditions**:
- Hardcoded database connection strings in source code
- Configuration files containing API keys or access tokens
- Comments containing test credentials or internal information
- Sensitive data hardcoded in SQL statements
- JavaScript files containing keys or tokens

**Analysis methods**:
1. Scan string constants in the source code
2. Check sensitive fields in configuration files
3. Search for common sensitive information patterns: passwords, keys, tokens, credentials
4. Verify whether development or test environment configurations have been committed

**Typical vulnerability patterns**:
```java
// Dangerous: hardcoded database connection string
String connStr = "jdbc:mysql://db.example.com:3306/mydb?user=admin&password=secret";

// Dangerous: configuration file containing API keys
// config.properties
paypal.client_id=AX-1234567890abcdef
paypal.client_secret=EK-xxx1234567890abcdef

// Dangerous: JavaScript containing keys
var apiKey = "AIzaSyBd-Yl-xxx"; // Google Maps API Key

// Safe: use environment variables
String connStr = String.format(
    "jdbc:mysql://%s:%d/%s?user=%s&password=%s",
    System.getenv("DB_HOST"),
    Integer.parseInt(System.getenv("DB_PORT")),
    System.getenv("DB_NAME"),
    System.getenv("DB_USER"),
    System.getenv("DB_PASSWORD")
);

// Safe: use a configuration management service
String apiKey = ConfigService.getValue("paypal.client_secret");

// Safe: use a sample configuration file and exclude it
// config.example.properties
paypal.client_id=YOUR_CLIENT_ID_HERE
paypal.client_secret=YOUR_CLIENT_SECRET_HERE
```

**Protective measures**:
- Use environment variables or configuration management systems to store sensitive information
- Provide a sample configuration file and exclude the actual configuration
- Use .gitignore to exclude sensitive files
- Implement pre-commit checks to prevent committing sensitive information
- Use secret management services (such as AWS Secrets Manager, HashiCorp Vault)
- Rotate keys and tokens periodically

---

### CWD-1287 WSDL files containing sensitive information
WSDL (Web Services Description Language) files expose sensitive information or internal implementation details.

**Trigger conditions**:
- WSDL files exposing internal service endpoint URLs
- Descriptions containing internal system information
- WSDL files containing debug information or comments
- WSDL accessible to unauthorized users
- WSDL exposing service interfaces not intended to be public

**Analysis methods**:
1. Identify all WSDL files and SOAP service endpoints
2. Check WSDL content for sensitive information
3. Verify access control on WSDL files
4. Check whether the WSDL exposes internal service structures

**Typical vulnerability patterns**:
```xml
<!-- Dangerous: WSDL exposes internal endpoints -->
<wsdl:service name="InternalService">
    <wsdl:port name="InternalServicePort" binding="tns:InternalServiceBinding">
        <soap:address location="http://internal-server:8080/service"/>
    </wsdl:port>
</wsdl:service>

<!-- Dangerous: WSDL contains descriptions with sensitive information -->
<wsdl:documentation>
    This service accesses internal database at 192.0.2.50
    with credentials: admin/admin123
</wsdl:documentation>

<!-- Safe: use production endpoints -->
<wsdl:service name="PublicService">
    <wsdl:port name="PublicServicePort" binding="tns:PublicServiceBinding">
        <soap:address location="https://api.example.com/service"/>
    </wsdl:port>
</wsdl:service>

<!-- Safe: implement WSDL access control -->
// Restrict access in web.xml
<security-constraint>
    <web-resource-collection>
        <web-resource-name>WSDL</web-resource-name>
        <url-pattern>*.wsdl</url-pattern>
    </web-resource-collection>
    <auth-constraint>
        <role-name>developer</role-name>
    </auth-constraint>
</security-constraint>
```

**Protective measures**:
- Implement authentication and authorization for WSDL access
- Use production environment endpoints rather than internal addresses in WSDL
- Clean up sensitive descriptions and debug information in WSDL
- Audit public WSDL documents periodically
- Consider using other, more secure API description formats (such as OpenAPI)
- Disable or restrict WSDL access in production

---

### CWD-1288 Sensitive information improperly handled before storage or transmission
Sensitive information is not subjected to appropriate encryption, encoding, or masking before storage or transmission.

**Trigger conditions**:
- Passwords stored in plaintext
- Sensitive information transmitted without encryption (HTTP instead of HTTPS)
- Sensitive fields using reversible encoding instead of encryption
- Encryption using weak keys or deprecated algorithms
- Credit card numbers not stored according to PCI-DSS requirements

**Analysis methods**:
1. Identify all storage and transmission points of sensitive information
2. Check whether storage uses encryption or hashing
3. Verify whether transmission uses TLS/SSL
4. Check encryption algorithms and key management
5. Verify compliance with industry standards (such as PCI-DSS)

**Typical vulnerability patterns**:
```java
// Dangerous: passwords stored in plaintext
public void saveUser(String username, String password) {
    db.execute("INSERT INTO users (username, password) VALUES (?, ?)",
        username, password);
}

// Dangerous: transmitting sensitive information in plaintext
httpClient.post("http://example.com/api/credit-card", cardInfo);

// Dangerous: using a weak hash algorithm
String hashedPassword = MD5.hash(password);

// Dangerous: ECB mode encryption
 Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");

// Safe: store passwords with strong hashing
public void saveUser(String username, String password) {
    String hashedPassword = BCrypt.hashpw(password, BCrypt.gensalt());
    db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
        username, hashedPassword);
}

// Safe: transmit sensitive information over HTTPS
httpsClient.post("https://example.com/api/credit-card", cardInfo);

// Safe: use strong encryption
 Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
// Safe: handle credit card numbers according to the PCI-DSS specification
String token = tokenizationService.tokenize(cardNumber);
db.execute("INSERT INTO payments (card_token, ...) VALUES (?, ?)", token, ...);
```

**Protective measures**:
- Store passwords using strong hash algorithms (BCrypt, Argon2, PBKDF2)
- Store sensitive information using strong encryption algorithms (AES-256)
- Use TLS 1.2+ for transmission
- Comply with industry security standards (GDPR, PCI-DSS, HIPAA)
- Implement a key management system (KMS)
- Rotate encryption keys periodically

---

### CWD-1289 Sensitive information not cleared after use
Sensitive information remains in memory beyond the necessary time, creating a risk of disclosure.

**Trigger conditions**:
- Password character arrays not zeroed after use
- Sensitive buffers not cleared before reuse
- Temporary files containing sensitive information not deleted
- Debug dumps containing sensitive memory data
- Allocated sensitive memory not released promptly

**Analysis methods**:
1. Identify all memory usage of sensitive information
2. Check cleanup operations after sensitive data is used
3. Verify the lifecycle management of temporary files
4. Check whether memory dump risks exist
5. Trace the release and cleanup paths of sensitive data

**Typical vulnerability patterns**:
```java
// Dangerous: String passwords cannot be cleared
public boolean login(String password) {
    boolean authenticated = checkPassword(password);
    // The password string remains in memory and can be accessed before GC
    return authenticated;
}

// Dangerous: arrays not cleared after use
public void processCreditCard(String cardNumber) {
    // Processing logic
    cardInfo = cardNumber;
    // cardNumber remains on the heap and is not cleared
}

// Dangerous: temporary file not deleted
File tempFile = File.createTempFile("temp", ".dat");
writeSensitiveData(tempFile);
// Forgot to delete tempFile

// Safe: use char[] and clear it
public boolean login(char[] password) {
    boolean authenticated = checkPassword(password);
    char[] passwordCopy = password.clone();
    checkPassword(passwordCopy); // Use a copy
    Arrays.fill(password, '\0'); // Clear the password
    Arrays.fill(passwordCopy, '\0'); // Clear the copy
    return authenticated;
}

// Safe: clean up sensitive data after use
public void processCreditCard(String cardNumber) {
    try {
        // Processing logic
        char[] cardChars = cardNumber.toCharArray();
        ...
        Arrays.fill(cardChars, '\0'); // Clear
    } finally {
        cardNumber = null; // Help GC
    }
}

// Safe: automatically delete the temporary file
File tempFile = File.createTempFile("temp", ".dat");
tempFile.deleteOnExit();
writeSensitiveData(tempFile);
```

**Protective measures**:
- Use char[] rather than String to store passwords and clear it after use
- Clean up sensitive data immediately when it is no longer used
- Set deleteOnExit() on temporary files or actively delete them
- Avoid sensitive data passing through unnecessary intermediate storage
- Use secure string libraries that clean up automatically
- Restrict memory dumps in production environments

---

### CWD-1292 File descriptor leaks
Resources such as file descriptors and socket handles are not properly closed, potentially leading to information disclosure.

**Trigger conditions**:
- Files not closed after opening
- Socket connections not closed promptly
- Temporary file descriptor leaks
- Resources not cleaned up on error paths
- Exceptions causing resources to remain unclosed

**Analysis methods**:
1. Identify all file and socket operations
2. Trace resource allocation and release pairing
3. Check resource cleanup on all execution paths
4. Verify resource release in exception handling
5. Check whether resource leak monitoring exists

**Typical vulnerability patterns**:
```java
// Dangerous: file not closed
public void readFile(String path) {
    FileInputStream fis = new FileInputStream(path);
    byte[] data = new byte[1024];
    fis.read(data);
    // fis not closed, file descriptor leak
}

// Dangerous: unhandled exceptions causing resource leaks
public void readFile(String path) {
    FileInputStream fis = new FileInputStream(path);
    byte[] data = new byte[1024];
    fis.read(data);
    processData(data);
    fis.close(); // Not executed if processData throws an exception
}

// Safe: use try-with-resources
public void readFile(String path) {
    try (FileInputStream fis = new FileInputStream(path)) {
        byte[] data = new byte[1024];
        fis.read(data);
        processData(data);
    } // Automatically closed
}

// Safe: clean up resources in finally
public void readFile(String path) {
    FileInputStream fis = null;
    try {
        fis = new FileInputStream(path);
        byte[] data = new byte[1024];
        fis.read(data);
        processData(data);
    } finally {
        if (fis != null) {
            fis.close();
        }
    }
}
```

**Protective measures**:
- Use try-with-resources or RAII for automatic resource management
- Ensure resource release in finally blocks
- Implement resource leak monitoring and alerting
- Limit the number of simultaneously open file descriptors
- Audit resource management in the code periodically

---

### CWD-1286 Sensitive information in persistent cookies
Cookies store sensitive information that is persisted, increasing the risk of information disclosure.

**Trigger conditions**:
- Cookies containing passwords or credential information
- Cookies containing session tokens without HttpOnly and Secure set
- Cookies with excessively long expiration times
- Cookies without the SameSite attribute
- Multiple pieces of sensitive information stored in the same cookie

**Analysis methods**:
1. Identify all Set-Cookie operations
2. Check whether cookie content contains sensitive information
3. Verify cookie security attributes (HttpOnly, Secure, SameSite)
4. Check cookie expiration time settings
5. Verify cookie domain and path settings

**Typical vulnerability patterns**:
```java
// Dangerous: cookie contains a password
Cookie cookie = new Cookie("user", username + ":" + password);
cookie.setMaxAge(86400); // 24 hours
response.addCookie(cookie);

// Dangerous: sensitive cookie without security attributes
Cookie sessionCookie = new Cookie("session", sessionId);
response.addCookie(cookie);

// Dangerous: excessively long expiration time
Cookie authCookie = new Cookie("auth", authToken);
authCookie.setMaxAge(31536000); // 1 year
response.addCookie(authCookie);

// Safe: store only the session ID and set security attributes
Cookie sessionCookie = new Cookie("JSESSIONID", sessionId);
sessionCookie.setHttpOnly(true);
sessionCookie.setSecure(true);
sessionCookie.setSameSite(Cookie.SameSite.STRICT);
sessionCookie.setMaxAge(-1); // Session cookie
response.addCookie(sessionCookie);

// Safe: use a short-lived token
Cookie authCookie = new Cookie("access_token", accessToken);
authCookie.setHttpOnly(true);
authCookie.setSecure(true);
authCookie.setSameSite(Cookie.SameSite.LAX);
authCookie.setMaxAge(3600); // 1 hour
response.addCookie(authCookie);
```

**Protective measures**:
- Store only session identifiers in cookies, not sensitive information
- Set HttpOnly to prevent XSS from accessing cookies
- Set Secure to ensure cookies are transmitted only over HTTPS
- Set SameSite to prevent CSRF attacks
- Set reasonable expiration times and avoid permanent cookies
- Rotate session tokens periodically

---

## Code Analysis Perspectives

### Data flow analysis
- **Sensitive source identification**: Identify all generation locations of sensitive information
- **Taint tracking**: Trace from sensitive sources to all possible disclosure points
- **Sink analysis**: Identify output sinks such as logs, responses, files, and network
- **Cleanup verification**: Verify whether sensitive data is correctly cleaned up after use

### Lifecycle analysis
- **Creation stage**: How sensitive information is generated and initialized
- **Usage stage**: How sensitive information flows and is processed within the system
- **Storage stage**: How sensitive information is stored (memory, disk, database)
- **Transmission stage**: How sensitive information is transmitted between different components
- **Destruction stage**: How sensitive information is cleaned up and deleted

### Security control analysis
- **Encryption protection**: Verify storage and transmission encryption
- **Masking**: Verify log and response masking
- **Access control**: Verify access permissions for sensitive information
- **Cleanup mechanisms**: Verify resource release and data cleanup

---

## Typical Trigger Conditions

| Disclosure Type | High-frequency Trigger Conditions |
|---------|-------------|
| Error message disclosure | Exceptions thrown to users, stack traces output |
| Debug code disclosure | Hardcoded keys, credentials in comments |
| Serialization disclosure | Sensitive fields not transient, missing custom serialization |
| Cache disclosure | Cache-Control not set, improper cookie configuration |
| Process invocation disclosure | Command-line arguments containing sensitive information, environment variable leaks |
| Log disclosure | Direct logging of user input, logs containing credentials |
| Source code disclosure | Hardcoded connection strings, configuration files not excluded |
| WSDL disclosure | Internal endpoints exposed, missing access control |
| Improper storage/transmission | Passwords stored in plaintext, sensitive data transmitted over HTTP |
| Sensitive information not cleared | String passwords not cleared, temporary files not deleted |
| File descriptor leaks | Resources not closed, missing exception handling |
| Persistent cookie disclosure | Cookies containing credentials, missing security attributes |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + disclosure type]

## Sensitive Information and Disclosure Points
- Sensitive information type: [password/key/personal information, etc.]
- Generation location: [file:line number] [function name]
- Disclosure point: [log/response/file/process, etc.]
- Data flow path: [detailed data flow tracing]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and sensitive information
2. Data flow tracing: the complete path from generation to disclosure
3. Vulnerability description: specific information disclosure risks
4. Reasoning: why it leads to information disclosure

## Real Trigger Conditions
Input conditions, data flow paths, exploitability assessment

## Impact Assessment
| Dimension | Assessment | Description |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for an attacker to obtain |
| Information sensitivity | High/Medium/Low | Degree of data sensitivity |
| Impact scope | High/Medium/Low | Account takeover/data breach/system intrusion |
| Compliance impact | High/Medium/Low | GDPR/PCI-DSS, etc. |

## Recommended Changes
Solution 1 + code example + pros and cons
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
- Correct implementations using environment variables or key management systems
- Configuration files already excluded via .gitignore
- Logs that already implement masking filters
- Sensitive fields already marked as transient
- Cookies already set with HttpOnly and Secure attributes
- Correct implementations using strong hashing or strong encryption
- Resource management using try-with-resources
- Information sharing only with trusted internal systems
- Masked sample or test data
- Compliant data anonymization processing

---

## Sensitive Information Identification Patterns

### Common sensitive information types
- **Credentials**: password, passwd, pwd, secret, apiKey, accessToken, token, credential
- **Connection information**: connection_string, jdbc_url, mongo_uri, postgres_url
- **Encryption keys**: private_key, public_key, signing_key, encryption_key, secret_key
- **Personal information**: ssn, credit_card, passport, bank_account, email, phone, address
- **Configuration information**: config, setting, environment, db_host, db_user, db_pass
- **IP addresses**: ip, hostname, server, endpoint, url

### Sensitive information locations
- String constants in source code
- Configuration files (.properties, .yaml, .json, .ini)
- Environment variables
- Log files
- Databases
- Version control history

---

**Document Version**: v1.0 | **Applicable Languages**: Multi-language general-purpose
