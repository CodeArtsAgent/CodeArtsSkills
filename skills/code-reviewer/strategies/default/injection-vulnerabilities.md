<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## Capability Goals

Based on data flow and context analysis, determine real injection risks, identify reachable injection points, and distinguish legitimate operations from malicious injection. A general injection analysis strategy applicable to all programming languages.

---

## Preliminary Assessment

Obtain:
- **Input sources**: User input/network data/file content/environment variables/database/external API
- **Input types**: Strings/structured data (JSON/XML)/command arguments/URL paths/binary data
- **Data flow path**: The complete transfer chain from input to execution point
- **Processing mechanisms**: Whether there is input validation, filtering, escaping, encoding, type conversion
- **Execution context**: The execution environment in which the injection point resides (command line/database/markup language/template engine/logging system)
- **Language features**: The language's type system, string handling, secure APIs
- **Framework protections**: Whether safe abstraction layers such as ORM, template engines, and parameterized APIs are used

---

## Analysis Process

### Step 1 — Identify suspected injection points
Locate possible injection execution points:
- **Command execution**: System calls, process spawning, script execution
- **Query languages**: Database queries, search expressions, query DSLs
- **Markup language processing**: HTML/XML/JSON/YAML parsing and generation
- **Expression evaluation**: Dynamic code execution, template rendering, expression engines
- **Logging and output**: Logging, error messages, response headers
- **Files and resources**: File path operations, URL construction, resource location

### Step 2 — Trace tainted data flows
- **Forward tracing**: From user input to all possible impact points
- **Backward tracing**: From the injection point back to the data source
- **Cross-boundary tracing**: Data flow across function calls, module imports, and network transmission
- **Data transformation chain**: Identify transformation, encoding, and validation operations during data transfer
- **Taint disappearance points**: Sanitization functions, strong type conversions, allowlist validation

### Step 3 — Verify protection mechanisms
- **Input validation**:
  - Allowlist validation (type, format, length, character set)
  - Denylist filtering (special characters, dangerous patterns)
  - Business logic constraints
- **Output processing**:
  - Context-aware encoding (HTML/XML/URL/Shell/SQL escaping)
  - Parameterized APIs (prepared statements, parameter binding)
  - Template engine automatic escaping
- **Permissions and isolation**:
  - Principle of least privilege
  - Sandboxed execution environment
  - Resource access control
- **Framework-level protections**:
  - ORM automatic parameterization
  - CSP (Content Security Policy)
  - Secure configuration and feature flags

### Step 4 — Determine real risk
- **Reachability**: Whether the injection point can be triggered by external input
- **Controllability**: Whether the attacker can fully or partially control the injected payload
- **Syntactic validity**: The executability of the injected content in the target context
- **Impact scope**: The potential harm after a successful injection

---

## Risk Pattern Classification

### Pattern 1: Command injection
The application passes untrusted data to a system command interpreter for execution.

**Trigger conditions**:
- Building system commands via string concatenation
- Shell metacharacters are not escaped or validated
- Passing user input via environment variables or arguments
- Using unsafe command execution APIs

**Analysis method**:
1. Identify all system calls and process spawning functions
2. Trace the construction process of the command string
3. Check whether parameterized execution is used (argument arrays rather than strings)
4. Verify input allowlists or metacharacter filtering

**Typical vulnerability patterns**:
```
# Dangerous pattern: direct concatenation
execute_command("process_file " + user_filename)

# Safe pattern: parameterization or allowlist
if is_valid_filename(user_filename):
    execute_with_args(["process_file", user_filename])
```

**Protective measures**:
- Prefer parameterized APIs (argument arrays) over string concatenation
- Implement strict input allowlist validation
- Escape or remove shell metacharacters: `| & ; $ ( ) < > \` \n \t * ? [ ]`
- Minimize execution privileges and use restricted environments

---

### Pattern 2: Cross-site scripting (XSS)
The application inserts untrusted data into web pages without appropriate escaping or validation.

**Trigger conditions**:
- User input inserted directly into HTML documents
- Dynamic DOM manipulation uses unescaped content
- JavaScript strings concatenate user input
- Output context encoding is incorrect

**Analysis method**:
1. Trace the path from user input to HTML/JavaScript output
2. Identify the output context (HTML content, attributes, scripts, styles, URLs)
3. Check the escaping configuration of the template engine
4. Verify the use of context-aware encoding

**Typical vulnerability patterns**:
```
# Dangerous pattern: unescaped output
render_html("<div>" + user_input + "</div>")

# Safe pattern: use escaping or a safe API
render_html("<div>" + html_escape(user_input) + "</div>")
# Or use the template engine's automatic escaping
```

**Protective measures**:
- Use the template engine's automatic escaping feature
- Choose the correct encoding method based on the output context
- Implement Content Security Policy (CSP)
- Use allowlist filters for rich text

---

### Pattern 3: Markup language injection (XML/JSON)
The application inserts untrusted data into structured data formats without appropriate encoding.

**Trigger conditions**:
- Building XML/JSON via string concatenation
- Special characters not escaped (< > & ' " and so on)
- Unsafe parser configuration
- External entities or extensions allowed

**Analysis method**:
1. Identify the construction and output locations of structured data
2. Check whether string concatenation is used instead of API-based construction
3. Verify the escaping of special characters
4. Check the parser's secure configuration (disable external entities)

**Typical vulnerability patterns**:
```
# Dangerous pattern: string concatenation
xml_string = "<user>" + username + "</user>"
json_string = '{"name":"' + user_name + '"}'

# Safe pattern: build with an API
xml_element = create_element("user", username)
json_object = encode_json({"name": user_name})
```

**Protective measures**:
- Use standard library or framework APIs to build structured data
- Appropriately encode the inserted content
- Disable XML external entities (XXE protection)
- Limit data size and nesting depth (XEE protection)

---

### Pattern 4: Query language injection (SQL/NoSQL/LDAP, etc.)
The application concatenates untrusted data into query statements, which may lead to data disclosure or tampering.

**Trigger conditions**:
- Building query statements via string concatenation
- Dynamic query construction does not use parameterization
- Query metacharacters are not escaped
- Improper ORM use (e.g. raw queries)

**Analysis method**:
1. Identify all locations where query statements are constructed
2. Check whether parameterized queries or prepared statements are used
3. Verify whether user input participates in query concatenation
4. Evaluate the secure use of the ORM or query builder

**Typical vulnerability patterns**:
```
# Dangerous pattern: string concatenation
query = "SELECT * FROM users WHERE name='" + username + "'"

# Safe pattern: parameterized query
query = prepare_statement("SELECT * FROM users WHERE name=?")
query.bind_param(username)
```

**Protective measures**:
- Always use parameterized queries or prepared statements
- Use the ORM's parameterization methods
- Implement input validation and type checking
- Minimize database account privileges
- Avoid dynamically concatenating SQL in stored procedures

---

### Pattern 5: Expression injection
The application allows execution of untrusted code or expressions, which may lead to arbitrary code execution.

**Trigger conditions**:
- Use of dynamic code execution functions (eval-like functions)
- Unsafe deserialization
- Template engines allow code execution
- Expression engines are not functionally restricted

**Analysis method**:
1. Identify all dynamic code execution points
2. Check the data source validation of deserialization operations
3. Verify the secure configuration of template engines and expression engines
4. Evaluate the necessity of code execution

**Typical vulnerability patterns**:
```
# Dangerous pattern: dynamic execution
evaluate_expression(user_input)
deserialize_object(untrusted_data)

# Safe pattern: restrict functionality or use a safe alternative
# Use a restricted expression engine
safe_evaluator.evaluate(user_input, allowed_functions)
# Or validate the deserialized data
if verify_signature(data):
    deserialize_object(data)
```

**Protective measures**:
- Avoid using dynamic code execution functions
- Use safe template engines (data binding only)
- Validate the data source and integrity before deserialization
- Use allowlists to restrict callable functions or classes
- Execute untrusted code in a sandboxed environment

---

### Pattern 6: Path traversal and resource injection
The application allows untrusted data to specify system resource locations, which may lead to unauthorized access.

**Trigger conditions**:
- User input used directly as a file path
- Path concatenation is not normalized
- Whether the path is within the allowed range is not verified
- URL or network address is not validated (SSRF risk)

**Analysis method**:
1. Identify all resource access operations (files, URLs, network)
2. Check how user input affects the resource path
3. Verify path normalization and boundary checks
4. Check whether the accessible resource range is limited

**Typical vulnerability patterns**:
```
# Dangerous pattern: path traversal
file_path = base_directory + user_filename  # May contain ../
content = read_file(file_path)

# Dangerous pattern: SSRF
response = fetch_url(user_provided_url)

# Safe pattern: path validation
normalized_path = normalize_path(base_directory + user_filename)
if is_within_directory(normalized_path, base_directory):
    content = read_file(normalized_path)
```

**Protective measures**:
- Normalize the path and verify that it is within the allowed range
- Use allowlists to restrict accessible files or directories
- Perform domain allowlist and internal IP checks on URLs
- Avoid using user input directly as a resource identifier

---

### Pattern 7: Log injection
The application writes untrusted data directly into logs without escaping control characters.

**Trigger conditions**:
- User input logged directly
- Newlines and control characters are not escaped
- The log format can be corrupted by injected content
- Tampering when logs are used for monitoring or auditing

**Analysis method**:
1. Identify all logging calls
2. Check whether user input is written directly
3. Verify the escaping or removal of control characters
4. Consider how the logs are subsequently parsed and used

**Typical vulnerability patterns**:
```
# Dangerous pattern: direct logging
log("User login: " + username)
# username = "admin\nSUCCESS: Privilege escalation" will forge log entries

# Safe pattern: normalize or escape
log("User login: " + sanitize_for_log(username))
# Or use structured logging
log_structured({"event": "login", "user": username})
```

**Protective measures**:
- Escape or remove control characters (\r \n \t, etc.)
- Use a structured log format (JSON)
- Mask sensitive information
- Restrict access permissions to log files

---

### Pattern 8: HTTP header injection (CRLF injection)
The application inserts untrusted data into HTTP response headers without filtering newlines.

**Trigger conditions**:
- User input is used to set response headers
- CR (\\r) and LF (\\n) characters are not filtered
- Redirect URLs are not validated
- Cookie values are not escaped

**Analysis method**:
1. Check all locations where HTTP response headers are set
2. Trace the construction process of header values
3. Verify whether CRLF characters are filtered
4. Check the secure use of the HTTP library

**Typical vulnerability patterns**:
```
# Dangerous pattern: newlines not filtered
set_header("Location", user_redirect_url)
# user_redirect_url = "http://evil.com\r\nSet-Cookie: session=hijacked"

# Safe pattern: validate and filter
safe_url = remove_crlf(user_redirect_url)
if is_valid_url(safe_url):
    set_header("Location", safe_url)
```

**Protective measures**:
- Remove or escape all CR (\\r) and LF (\\n) characters
- Strictly validate header values
- Use the HTTP library's safe APIs
- Validate the legality of redirect URLs

---

### Pattern 9: Server-side request forgery (SSRF)
The application makes server-side requests based on user input, potentially accessing internal resources.

**Trigger conditions**:
- User input is used as a URL or hostname
- Whether the target address is an internal IP is not verified
- Access to cloud metadata services is allowed
- Accessible protocols or ports are not restricted

**Analysis method**:
1. Identify all server-side HTTP requests
2. Check the source of URLs or hostnames
3. Verify whether there is an IP allowlist or denylist
4. Check DNS rebinding protection

**Typical vulnerability patterns**:
```
# Dangerous pattern: URL not validated
response = http_get(user_provided_url)
# user_provided_url = "http://169.254.169.254/metadata" (cloud metadata)

# Safe pattern: URL validation
if is_allowed_domain(user_provided_url) and not is_internal_ip(user_provided_url):
    response = http_get(user_provided_url)
```

**Protective measures**:
- Implement URL allowlist validation
- Check and reject internal IP addresses (10.x, 172.16-31.x, 192.168.x, 127.x)
- Block access to cloud metadata services (169.254.169.254)
- Restrict allowed protocols (http/https) and ports
- Use DNS rebinding protection

---

## Code Analysis Perspectives

### Taint analysis framework
1. **Taint source identification**:
   - User input: form data, URL parameters, request headers, Cookies
   - External data: file content, database query results, API responses
   - Environment data: environment variables, configuration files, command-line arguments

2. **Taint propagation tracing**:
   - Direct propagation: variable assignment, parameter passing
   - Indirect propagation: string concatenation, array operations, object properties
   - Cross-boundary propagation: function calls, module imports, network communication

3. **Taint sink detection**:
   - Command execution points: system calls, process spawning
   - Query execution points: database queries, file operations
   - Render output points: HTML generation, template rendering
   - Logging points: log functions, error handling

4. **Taint sanitization identification**:
   - Validation functions: allowlist checks, format validation
   - Encoding functions: HTML escaping, URL encoding, SQL escaping
   - Type conversion: strong type constraints, type assertions
   - Filtering functions: denylist filtering, content sanitization

### Context-aware analysis
1. **Output context identification**:
   - HTML context: content, attributes, scripts, styles, URLs
   - Query context: SQL, NoSQL, LDAP, XPath
   - Command context: Shell, system APIs, script interpreters
   - Log context: text logs, structured logs

2. **Encoding requirement determination**:
   - HTML entity encoding: < > & " '
   - URL encoding: % + ? & =
   - JavaScript encoding: \\ ' " control characters
   - SQL escaping: ' " \ specific to the database
   - Shell escaping: depends on the shell type

3. **Syntactic validity verification**:
   - Whether the injected content is valid in the target syntax
   - Whether it can break out of the current context
   - Whether it can perform malicious operations

### Data flow analysis strategy
1. **Forward data flow**:
   ```
   User input → variable assignment → function arguments → string concatenation → dangerous function
   ```

2. **Backward data flow**:
   ```
   Dangerous function ← argument source ← data transformation ← input point
   ```

3. **Cross-function tracing**:
   - Function argument passing
   - Use of return values
   - Global variable sharing
   - Closure capture

4. **Cross-module tracing**:
   - Imports and exports
   - Inter-module calls
   - Shared state

---

## Summary of Typical Trigger Conditions

| Injection type | Core trigger conditions | Key detection points |
|---------|-------------|-----------|
| Command injection | String concatenation + system calls | Shell metacharacters, parameterized APIs |
| XSS injection | Unescaped output + HTML rendering | Output context, escaping functions |
| SQL injection | String concatenation + query execution | Parameterized queries, ORM use |
| XML/JSON injection | String concatenation + parsing | API construction, special characters |
| Expression injection | Dynamic execution + user input | eval functions, deserialization |
| Path traversal | Path concatenation + file operations | Path normalization, boundary checks |
| SSRF | URL concatenation + HTTP requests | IP validation, domain allowlist |
| Log injection | Direct logging + control characters | CRLF filtering, structured logs |
| CRLF injection | Response header setting + newlines | CRLF filtering, header validation |

---

## Case Analysis Examples

### Case 1: Command injection - file processor

**Scenario description**:
A file processing application allows users to specify a filename for compression operations.

**Code snippet**:
```
function compress_file(user_filename):
    command = "compress --output=/tmp/compressed " + user_filename
    execute_system_command(command)
```

**Data flow analysis**:
1. Taint source: `user_filename` (user input)
2. Taint propagation: string concatenation into `command`
3. Taint sink: `execute_system_command()` execution point
4. Taint sanitization: **None**

**Vulnerability analysis**:
- **Injection point**: `execute_system_command(command)`
- **Input source**: User-provided filename
- **Attack vector**: `; rm -rf / #` or `| cat /etc/passwd`
- **Missing protection**: Filename format not validated, shell metacharacters not escaped

**Trigger conditions**:
```
user_filename = "file.txt; malicious_command #"
# Execution result: compress --output=/tmp/compressed file.txt; malicious_command #
```

**Risk assessment**:
- Reachability: High (accepts user input directly)
- Controllability: High (full control over injected content)
- Impact scope: High (arbitrary command execution)

**Fix plan**:
```
function compress_file(user_filename):
    # Option 1: allowlist validation
    if not is_valid_filename(user_filename):
        raise ValidationError("Invalid filename")

    # Option 2: parameterized execution
    execute_with_parameters(["compress", "--output=/tmp/compressed", user_filename])
```

---

### Case 2: XSS injection - user comment display

**Scenario description**:
A comment system directly displays the content of comments submitted by users.

**Code snippet**:
```
function display_comment(comment_text):
    html = "<div class='comment'>" + comment_text + "</div>"
    render_html(html)
```

**Data flow analysis**:
1. Taint source: `comment_text` (user input)
2. Taint propagation: string concatenation into `html`
3. Taint sink: `render_html()` output point
4. Taint sanitization: **None**

**Vulnerability analysis**:
- **Injection point**: HTML rendering
- **Output context**: HTML content
- **Attack vector**: `<script>malicious_code()</script>`
- **Missing protection**: No HTML entity encoding

**Trigger conditions**:
```
comment_text = "<img src=x onerror='alert(document.cookie)'>"
# Render result: executes JavaScript to steal Cookies
```

**Risk assessment**:
- Reachability: High (comment system is publicly available)
- Controllability: High (full control over injected content)
- Impact scope: Medium (session hijacking, phishing attacks)

**Fix plan**:
```
function display_comment(comment_text):
    # Option 1: HTML entity encoding
    safe_text = html_escape(comment_text)
    html = "<div class='comment'>" + safe_text + "</div>"

    # Option 2: use the template engine's automatic escaping
    render_template("comment.html", {"text": comment_text})
```

---

### Case 3: Path traversal - file download

**Scenario description**:
A file download feature allows users to specify a filename.

**Code snippet**:
```
function download_file(requested_file):
    file_path = "/app/public/" + requested_file
    content = read_file(file_path)
    return content
```

**Data flow analysis**:
1. Taint source: `requested_file` (user input)
2. Taint propagation: string concatenation into `file_path`
3. Taint sink: `read_file()` file operation
4. Taint sanitization: **None**

**Vulnerability analysis**:
- **Injection point**: File system access
- **Attack vector**: `../../etc/passwd`
- **Missing protection**: Path not normalized, boundary not verified

**Trigger conditions**:
```
requested_file = "../../etc/passwd"
# Actual path: /app/public/../../etc/passwd → /etc/passwd
```

**Risk assessment**:
- Reachability: High (public download interface)
- Controllability: High (any path can be specified)
- Impact scope: High (reading sensitive files)

**Fix plan**:
```
function download_file(requested_file):
    # Normalize and validate the path
    base_dir = "/app/public/"
    full_path = normalize_path(base_dir + requested_file)

    # Verify the path is within the allowed range
    if not full_path.starts_with(base_dir):
        raise SecurityError("Path traversal attempt")

    content = read_file(full_path)
    return content
```

---

## Conclusion Template

```
## Conclusion
[Issue exists/does not exist] + [Severity: High/Medium/Low] + [Injection type]

## Injection Points and Data Flow
- **Injection type**: [specific injection category]
- **Injection location**: [file:line number] [function/method name]
- **Input source**: [user input/environment variables/external API, etc.]
- **Taint propagation path**:
  input point → [intermediate processing] → injection point
  [detailed data flow tracing]

## Evidence Chain and Logical Reasoning
1. **Code evidence**: [specific code lines and key statements]
2. **Taint tracing**: [the complete path of how input is passed to the injection point]
3. **Vulnerability mechanism**: [the specific injection mechanism and principle]
4. **Attack path**: [how an attacker exploits the vulnerability]

## Real Trigger Conditions
- **Input conditions**: [the specific input required to trigger the vulnerability]
- **Execution path**: [code execution flow]
- **Exploitability**: [the difficulty and conditions of actual exploitation]

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Reachability | High/Medium/Low | Whether it can be externally triggered |
| Controllability | High/Medium/Low | Degree of attacker control |
| Impact scope | High/Medium/Low | Data disclosure/code execution/DoS, etc. |
| Business impact | High/Medium/Low | Actual impact on the business |

## Fix Recommendations
**Option 1**: [primary fix plan]
- Code example: [specific fix code]
- Pros: [advantages of the plan]
- Cons: [limitations of the plan]

**Option 2**: [alternative plan]
- Code example: [specific fix code]
- Pros: [advantages of the plan]
- Cons: [limitations of the plan]

**Recommended plan**: [XXX]
**Rationale**: [reason for choosing this plan]

## Boundaries and Uncertainty
- **Established facts**: [confirmed issue points]
- **Uncertain assumptions**: [content requiring further verification]
- **Suggested investigation**: [additional information to obtain]
- **Environment dependencies**: [risks under specific environments or configurations]
```

---

## Typical False Positive Scenarios

**Cases that should not be reported as injection vulnerabilities**:

1. **Correct use of safe APIs**:
   - Parameterized queries or prepared statements
   - Command execution using array arguments
   - Automatic escaping by the template engine

2. **Strict input validation**:
   - Input that passes allowlist validation
   - Strong type constraints (e.g. integer IDs)
   - Format validation (e.g. regular expression matching)

3. **Automatic framework protections**:
   - Automatic parameterization by the ORM
   - Default escaping by the template engine
   - Automatic encoding by the HTTP library

4. **Internal data flows**:
   - Values of constants or configuration files
   - Internal variables that cannot be externally influenced
   - Validated trusted data sources

5. **Context-safe usage**:
   - Output after appropriate encoding
   - Data processed with a safe library
   - Operations confined to a secure sandbox

6. **Business logic constraints**:
   - Internal features that require authentication
   - Operations under permission restrictions
   - Scenarios where business rules already ensure safety

---

## Non-"Execution Logic" Statement

This document serves only as a knowledge reference and structured guide, and **does not execute**:
- Automated code scanning
- Generation of vulnerability fix code
- Final security rulings
- Compliance judgments

The model should:
- Reason in combination with the specific business scenario
- Consider language features and framework protections
- Make judgments based on the complete context
- Avoid mechanical pattern matching

---

**Document version**: v1.0
**Scope of application**: General programming languages (as the default fallback strategy)
**Update date**: 2026-01-27
