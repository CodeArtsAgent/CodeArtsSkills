<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# ArkTS Injection Issue Analysis Guide

## Capability Goal

Based on ArkTS language characteristics and the HarmonyOS framework, use data-flow and context analysis to determine real injection risks, identify reachable injection points, and distinguish legitimate data association from malicious injection.

---

## Prerequisites

Obtain:
- **Input sources**: user input / network data (HTTP requests) / Preferences storage / distributed data / RelationalStore database / sensor data
- **Input types**: string / JSON / object / array / URL / file path
- **Data-flow paths**: the complete chain from input to the execution point (across UIAbility, across modules, across processes)
- **Encoding and escaping mechanisms**: whether input validation, filtering, escaping, or encoding is applied
- **Execution context**: the execution environment of the injection point (Web component / database / system commands / file system / network requests)
- **Frameworks and APIs**: HarmonyOS SDK version, security APIs and protection mechanisms in use
- **Whether an ORM is used**: parameterized queries for RelationalStore, secure API abstraction layers

---

## Analysis Process

### Step 1 — Identify Suspected Injection Points
Locate possible injection execution points in ArkTS:
- **Web component injection**: `Web({ src: userInput })`, `webController.loadUrl()`, `webController.runJavaScript()`
- **SQL queries**: string-concatenated queries on RelationalStore, dynamic SQL construction
- **Command execution**: `@ohos.zlib` compression/decompression, Native calls, system capability calls
- **URL navigation**: `router.pushUrl()`, concatenation of `want.uri`
- **File operations**: path concatenation, file reads and writes with `@ohos.file.fs`
- **Network requests**: URL concatenation, header injection with `@ohos.net.http`
- **Log output**: user input in `hilog.info()`
- **Preferences storage**: dynamic concatenation of keys and values

### Step 2 — Trace Tainted Data Flows
- **Breadth-first tracing**: from user input (@State/@Prop/@Link/@Provide) to all possible impact points
- **Backward tracing**: from the injection point back to data sources (UIAbility parameters, network responses, database query results)
- **Cross-module tracing**: identify data passed via `import/export`, EventHub, Emitter
- **Data transformation chains**: identify transformation operations such as `JSON.parse()`, `JSON.stringify()`, and string templates
- **Taint sink points**: input validation functions, encoding functions, type conversion

### Step 3 — Verify Protection Mechanisms
- **Input validation**: regular expressions, length limits, type checks, allowlists
- **Output encoding**: HTML entity encoding, URL encoding, SQL escaping
- **Parameterized queries**: `?` placeholders and bound parameters in RelationalStore
- **Permission control**: `requestPermissionsFromUser()`, system capability access permissions
- **Framework protection**: Web component security configuration, CSP policies

### Step 4 — Determine Real Risk
- **Reachability**: whether the injection point can be triggered by external input (via UIAbility parameters, network requests, user input)
- **Controllability**: whether an attacker can control the injected payload
- **Context**: the syntactic validity of the injected content in the target context
- **Scope of impact**: the potential harm after a successful injection (data leak, XSS, file access, privilege escalation)

---

## Risk Pattern Classification

### CAT-0020 Command Injection

Although ArkTS has no direct shell command execution, injection may be triggered in the following ways:

**Trigger conditions**:
- System commands are invoked through Native interfaces (C++/N-API)
- Untrusted paths are passed when using system capabilities such as `@ohos.zlib`
- Malicious applications are launched through `@ohos.app.ability.Want`
- File path concatenation leads to path traversal

**Analysis method**:
1. Identify all Native calls and system capability calls
2. Trace the sources of parameters passed to these APIs
3. Check whether inputs are validated against an allowlist
4. Verify path normalization handling

**Typical vulnerability patterns**:
```typescript
// Dangerous: unvalidated file path concatenation
import fs from '@ohos.file.fs';

@Entry
@Component
struct FileViewer {
  @State filename: string = '';

  loadFile() {
    // user input "../../../etc/passwd" may cause path traversal
    let filePath = `/data/storage/el2/base/files/${this.filename}`;
    let file = fs.openSync(filePath, fs.OpenMode.READ_ONLY);
    // ... read the file
  }
}

// Safe: path validation and normalization
import fs from '@ohos.file.fs';

function sanitizeFilename(filename: string): string {
  // remove path separators and special characters
  return filename.replace(/[^a-zA-Z0-9_.-]/g, '');
}

@Entry
@Component
struct FileViewer {
  @State filename: string = '';

  loadFile() {
    let safeFilename = sanitizeFilename(this.filename);
    // allowlist validation
    if (!/^[a-zA-Z0-9_.-]+$/.test(safeFilename)) {
      console.error('Invalid filename');
      return;
    }
    let filePath = `/data/storage/el2/base/files/${safeFilename}`;
    let file = fs.openSync(filePath, fs.OpenMode.READ_ONLY);
    // ... read the file
  }
}
```

**Protective measures**:
- Validate file paths against an allowlist
- Normalize paths with `path.normalize()`
- Verify that the final path is within the allowed directory
- Access system resources following the principle of least privilege

---

### CWD-1073 XSS Injection (Cross-Site Scripting)

The ArkTS Web component is the primary XSS attack surface.

**Trigger conditions**:
- User input is used directly as the Web component URL: `Web({ src: userInput })`
- `runJavaScript()` is used to execute dynamically built scripts
- HTML containing user input is loaded via `loadData()`
- Data injected into HTML is not escaped

**Analysis method**:
1. Identify all Web component usages
2. Trace the data sources passed to `src`, `runJavaScript()`, `loadData()`
3. Check whether HTML entity encoding is used
4. Verify the Web component security configuration (CSP, JavaScript permissions)

**Typical vulnerability patterns**:
```typescript
// Dangerous: unescaped user input inserted directly into HTML
import web_webview from '@ohos.web.webview';

@Entry
@Component
struct WebPage {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State userComment: string = '';

  build() {
    Column() {
      Web({ src: 'about:blank', controller: this.controller })
        .onControllerAttached(() => {
          // user input: <script>alert('XSS')</script>
          let html = `<html><body><div>${this.userComment}</div></body></html>`;
          this.controller.loadData(html, 'text/html', 'UTF-8');
        })
    }
  }
}

// Safe: HTML entity encoding
function escapeHtml(unsafe: string): string {
  return unsafe
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

@Entry
@Component
struct WebPage {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State userComment: string = '';

  build() {
    Column() {
      Web({ src: 'about:blank', controller: this.controller })
        .onControllerAttached(() => {
          let safeComment = escapeHtml(this.userComment);
          let html = `<html><body><div>${safeComment}</div></body></html>`;
          this.controller.loadData(html, 'text/html', 'UTF-8');
        })
    }
  }
}

// Safer: avoid dynamic HTML and use message passing
@Entry
@Component
struct WebPage {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State userComment: string = '';

  build() {
    Column() {
      Web({ src: 'local://index.html', controller: this.controller })
        .onControllerAttached(() => {
          // pass data through a secure message passing mechanism
          this.controller.runJavaScript(
            `window.setComment(${JSON.stringify(this.userComment)})`
          );
        })
    }
  }
}
```

**Protective measures**:
- Apply HTML entity encoding to all user input
- Use the Web component content security policy (CSP)
- Disable unnecessary JavaScript execution: `.javaScriptAccess(false)`
- Use message passing (`postMessage`) instead of concatenating HTML directly
- Validate and restrict loadable URLs to a domain allowlist

---

### CWD-1085 JSON Injection

Improper JSON handling in ArkTS may lead to data structure tampering.

**Trigger conditions**:
- JSON is built with string concatenation: `'{"name":"' + userInput + '"}'`
- The structure of JSON parse results is not validated
- User input is used directly to build a JSON body in network requests

**Analysis method**:
1. Identify usages of `JSON.parse()` and `JSON.stringify()`
2. Check whether string concatenation is used to build JSON
3. Verify structural validation of parsed JSON
4. Trace the use of JSON data in network requests

**Typical vulnerability patterns**:
```typescript
// Dangerous: building JSON with string concatenation
import http from '@ohos.net.http';

@Entry
@Component
struct UserProfile {
  @State username: string = '';

  async updateProfile() {
    // user input: ", "role": "admin
    let jsonStr = `{"username": "${this.username}"}`;
    // result: {"username": "", "role": "admin"}

    let httpRequest = http.createHttp();
    httpRequest.request('https://api.example.com/user', {
      method: http.RequestMethod.POST,
      header: { 'Content-Type': 'application/json' },
      extraData: jsonStr
    });
  }
}

// Safe: use JSON.stringify()
import http from '@ohos.net.http';

@Entry
@Component
struct UserProfile {
  @State username: string = '';

  async updateProfile() {
    // JSON.stringify automatically escapes special characters
    let data = { username: this.username };
    let jsonStr = JSON.stringify(data);

    let httpRequest = http.createHttp();
    httpRequest.request('https://api.example.com/user', {
      method: http.RequestMethod.POST,
      header: { 'Content-Type': 'application/json' },
      extraData: jsonStr
    });
  }
}

// Best practice: use type-safe objects
import http from '@ohos.net.http';

interface UserProfile {
  username: string;
  email?: string;
}

@Entry
@Component
struct UserProfile {
  @State username: string = '';

  async updateProfile() {
    let profile: UserProfile = {
      username: this.username.trim()
    };

    // input validation
    if (!/^[a-zA-Z0-9_]{3,20}$/.test(profile.username)) {
      console.error('Invalid username format');
      return;
    }

    let httpRequest = http.createHttp();
    httpRequest.request('https://api.example.com/user', {
      method: http.RequestMethod.POST,
      header: { 'Content-Type': 'application/json' },
      extraData: JSON.stringify(profile)
    });
  }
}
```

**Protective measures**:
- Always use `JSON.stringify()` to build JSON
- Validate the structure and types of JSON parse results
- Use TypeScript interfaces to define the expected data structure
- Validate data integrity before network transmission

---

### CWD-1086 CRLF Injection

HTTP header injection risk in ArkTS network requests.

**Trigger conditions**:
- User input is used directly to set HTTP request headers
- Response data contains unfiltered newline characters
- Log records contain unescaped user input

**Analysis method**:
1. Check all HTTP request header settings
2. Verify whether CRLF characters (`\r\n`) are filtered
3. Check how user input is handled in log output

**Typical vulnerability patterns**:
```typescript
// Dangerous: unvalidated request headers
import http from '@ohos.net.http';

@Entry
@Component
struct ApiClient {
  @State authToken: string = '';

  async fetchData() {
    // user input: "token\r\nX-Admin: true"
    let httpRequest = http.createHttp();
    httpRequest.request('https://api.example.com/data', {
      method: http.RequestMethod.GET,
      header: {
        'Authorization': `Bearer ${this.authToken}`
      }
    });
  }
}

// Safe: filter CRLF characters
import http from '@ohos.net.http';

function sanitizeHeader(value: string): string {
  return value.replace(/[\r\n]/g, '');
}

@Entry
@Component
struct ApiClient {
  @State authToken: string = '';

  async fetchData() {
    let safeToken = sanitizeHeader(this.authToken);

    let httpRequest = http.createHttp();
    httpRequest.request('https://api.example.com/data', {
      method: http.RequestMethod.GET,
      header: {
        'Authorization': `Bearer ${safeToken}`
      }
    });
  }
}
```

**Protective measures**:
- Remove or escape all CR (`\r`) and LF (`\n`) characters
- Strictly validate request header values
- Use the security APIs provided by the framework to set request headers
- Avoid logging unescaped user input

---

### CWD-1089 Log Injection

Logging security issues in ArkTS applications.

**Trigger conditions**:
- User input is logged directly using logging APIs such as `hilog.info()`
- Control characters and newline characters are not escaped
- Log content can be parsed as control commands of the log system

**Analysis method**:
1. Identify all `hilog` calls
2. Check whether user input is written directly to logs
3. Verify whether special characters are escaped

**Typical vulnerability patterns**:
```typescript
// Dangerous: logging user input directly
import hilog from '@ohos.hilog';

@Entry
@Component
struct LoginPage {
  @State username: string = '';

  login() {
    // user input: "admin\n[ERROR] Fake error message"
    hilog.info(0x0000, 'LoginTag', `User login attempt: ${this.username}`);
    // the log output may be forged into an error message
  }
}

// Safe: normalize log content
import hilog from '@ohos.hilog';

function sanitizeLogMessage(message: string): string {
  return message
    .replace(/[\r\n\t]/g, ' ')  // replace control characters with spaces
    .replace(/[^\x20-\x7E]/g, '?');  // replace non-printable characters
}

@Entry
@Component
struct LoginPage {
  @State username: string = '';

  login() {
    let safeUsername = sanitizeLogMessage(this.username);
    hilog.info(0x0000, 'LoginTag', `User login attempt: ${safeUsername}`);
  }
}

// Best practice: use structured logging
import hilog from '@ohos.hilog';

@Entry
@Component
struct LoginPage {
  @State username: string = '';

  login() {
    // use an object to record structured information
    let logData = {
      event: 'login_attempt',
      username: this.username.substring(0, 50),  // limit the length
      timestamp: new Date().toISOString()
    };
    hilog.info(0x0000, 'LoginTag', JSON.stringify(logData));
  }
}
```

**Protective measures**:
- Remove or escape control characters (CRLF, tabs)
- Use a structured log format (JSON)
- Limit the length of log content
- Mask sensitive information

---

### CAT-0022 Code Injection

Dynamic code execution risks in ArkTS.

**Trigger conditions**:
- `runJavaScript()` of the Web component is used to execute dynamic code
- The `eval()` or `Function()` constructor is used (although not recommended)
- Untrusted modules are dynamically imported
- Code injection at the Native layer

**Analysis method**:
1. Identify usages of `runJavaScript()`
2. Check the source of the script content passed in
3. Verify whether an input validation mechanism exists

**Typical vulnerability patterns**:
```typescript
// Dangerous: dynamically concatenating JavaScript code
import web_webview from '@ohos.web.webview';

@Entry
@Component
struct Calculator {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State expression: string = '';

  calculate() {
    // user input: "1; alert(document.cookie); "
    let script = `calculate('${this.expression}')`;
    this.controller.runJavaScript(script);
  }

  build() {
    Column() {
      Web({ src: 'local://calculator.html', controller: this.controller })
    }
  }
}

// Safe: pass data using JSON
import web_webview from '@ohos.web.webview';

@Entry
@Component
struct Calculator {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State expression: string = '';

  calculate() {
    // pass data safely using JSON.stringify
    let script = `calculate(${JSON.stringify(this.expression)})`;
    this.controller.runJavaScript(script);
  }

  build() {
    Column() {
      Web({ src: 'local://calculator.html', controller: this.controller })
    }
  }
}

// Best practice: use message passing instead of code execution
import web_webview from '@ohos.web.webview';

@Entry
@Component
struct Calculator {
  controller: web_webview.WebviewController = new web_webview.WebviewController();
  @State expression: string = '';

  calculate() {
    // validate the input format
    if (!/^[0-9+\-*/().\s]+$/.test(this.expression)) {
      console.error('Invalid expression');
      return;
    }

    // pass data safely using postMessage
    this.controller.postMessage('calculate', {
      expression: this.expression
    });
  }

  build() {
    Column() {
      Web({ src: 'local://calculator.html', controller: this.controller })
        .onMessageEvent((event) => {
          // receive the calculation result
        })
    }
  }
}
```

**Protective measures**:
- Avoid using `runJavaScript()` to execute dynamic code
- Use `postMessage()` for secure message passing
- Strictly validate script content that must be executed
- Pass data safely with `JSON.stringify()`
- Implement an allowlist mechanism to restrict executable operations

---

### CAT-0023 Resource Injection

File path traversal and SSRF risks in ArkTS.

**Trigger conditions**:
- User input is used directly as a file path
- URLs are built from user input
- The validity of file paths is not validated

**Analysis method**:
1. Identify all file operations and network requests
2. Check how paths and URLs are built
3. Verify path normalization and allowlist mechanisms

**Typical vulnerability patterns**:
```typescript
// Dangerous: path traversal
import fs from '@ohos.file.fs';

@Entry
@Component
struct FileManager {
  @State filename: string = '';

  openFile() {
    // user input: "../../../etc/sensitive_data"
    let path = `/data/storage/el2/base/files/${this.filename}`;
    let file = fs.openSync(path, fs.OpenMode.READ_ONLY);
  }
}

// Dangerous: SSRF
import http from '@ohos.net.http';

@Entry
@Component
struct ImageViewer {
  @State imageUrl: string = '';

  loadImage() {
    // user input: "http://internal-server/admin"
    let httpRequest = http.createHttp();
    httpRequest.request(this.imageUrl);
  }
}

// Safe: path validation
import fs from '@ohos.file.fs';
import util from '@ohos.util';

@Entry
@Component
struct FileManager {
  @State filename: string = '';
  private readonly baseDir = '/data/storage/el2/base/files/';

  openFile() {
    // normalize the filename and remove path separators
    let safeFilename = this.filename.replace(/[/\\]/g, '');

    // validate the filename format
    if (!/^[a-zA-Z0-9_.-]+$/.test(safeFilename)) {
      console.error('Invalid filename');
      return;
    }

    let path = this.baseDir + safeFilename;

    // verify the final path is within the allowed range
    if (!path.startsWith(this.baseDir)) {
      console.error('Path traversal detected');
      return;
    }

    try {
      let file = fs.openSync(path, fs.OpenMode.READ_ONLY);
      // process the file
    } catch (err) {
      console.error('File operation failed', err);
    }
  }
}

// Safe: URL allowlist validation
import http from '@ohos.net.http';

@Entry
@Component
struct ImageViewer {
  @State imageUrl: string = '';
  private readonly allowedDomains = ['cdn.example.com', 'images.example.com'];

  loadImage() {
    // parse the URL
    let url: URL;
    try {
      url = new URL(this.imageUrl);
    } catch (err) {
      console.error('Invalid URL');
      return;
    }

    // validate the protocol
    if (url.protocol !== 'https:') {
      console.error('Only HTTPS is allowed');
      return;
    }

    // validate the domain allowlist
    if (!this.allowedDomains.includes(url.hostname)) {
      console.error('Domain not allowed');
      return;
    }

    // check for internal IPs
    if (this.isInternalIP(url.hostname)) {
      console.error('Internal IP not allowed');
      return;
    }

    let httpRequest = http.createHttp();
    httpRequest.request(this.imageUrl);
  }

  private isInternalIP(hostname: string): boolean {
    // check private IP ranges
    let ipPattern = /^(127\.|10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)/;
    return ipPattern.test(hostname);
  }
}
```

**Protective measures**:
- Normalize paths and verify they are within the allowed range
- Use allowlists to restrict accessible files and URLs
- Restrict domains and check for internal IPs on URLs
- Remove dangerous patterns such as `../` from paths
- Access resources following the principle of least privilege

---

### CAT-0024 SQL Injection

SQL injection risks in ArkTS RelationalStore.

**Trigger conditions**:
- SQL statements are built with string concatenation
- Parameterized queries are not used
- WHERE clauses are built dynamically

**Analysis method**:
1. Identify all database operations
2. Check how SQL statements are built
3. Verify whether placeholders and bound parameters are used

**Typical vulnerability patterns**:
```typescript
// Dangerous: SQL string concatenation
import relationalStore from '@ohos.data.relationalStore';

@Entry
@Component
struct UserList {
  @State searchName: string = '';
  private store: relationalStore.RdbStore;

  async searchUsers() {
    // user input: "' OR '1'='1"
    let sql = `SELECT * FROM users WHERE name = '${this.searchName}'`;
    // result: SELECT * FROM users WHERE name = '' OR '1'='1'
    let resultSet = await this.store.querySql(sql);
  }
}

// Safe: use parameterized queries
import relationalStore from '@ohos.data.relationalStore';

@Entry
@Component
struct UserList {
  @State searchName: string = '';
  private store: relationalStore.RdbStore;

  async searchUsers() {
    // use placeholders
    let sql = 'SELECT * FROM users WHERE name = ?';
    let resultSet = await this.store.querySql(sql, [this.searchName]);
  }
}

// Best practice: use RdbPredicates
import relationalStore from '@ohos.data.relationalStore';

@Entry
@Component
struct UserList {
  @State searchName: string = '';
  private store: relationalStore.RdbStore;

  async searchUsers() {
    // RdbPredicates handles parameterization automatically
    let predicates = new relationalStore.RdbPredicates('users');
    predicates.equalTo('name', this.searchName);

    let resultSet = await this.store.query(predicates, ['id', 'name', 'email']);
  }

  async searchUsersWithPattern() {
    // fuzzy queries are also parameterized
    let predicates = new relationalStore.RdbPredicates('users');
    predicates.like('name', `%${this.searchName}%`);

    let resultSet = await this.store.query(predicates);
  }
}

// Complex query example
import relationalStore from '@ohos.data.relationalStore';

@Entry
@Component
struct AdvancedSearch {
  @State name: string = '';
  @State minAge: number = 0;
  @State status: string = '';
  private store: relationalStore.RdbStore;

  async searchUsers() {
    let predicates = new relationalStore.RdbPredicates('users');

    // build a complex query with chained calls
    if (this.name) {
      predicates.like('name', `%${this.name}%`);
    }
    if (this.minAge > 0) {
      predicates.greaterThanOrEqualTo('age', this.minAge);
    }
    if (this.status) {
      predicates.equalTo('status', this.status);
    }

    predicates.orderByAsc('name');
    predicates.limitAs(100);

    let resultSet = await this.store.query(predicates);
  }
}
```

**Protective measures**:
- Always use parameterized queries (`?` placeholders)
- Prefer the `RdbPredicates` API
- Validate input and check types
- Limit the number of query results
- Use database accounts with least privilege
- Add extra validation for sensitive operations

---

### CWD-1113 CSV Injection

Security issues with CSV file export in ArkTS.

**Trigger conditions**:
- User input is written directly into CSV cells
- Formula characters (`=`, `-`, `+`, `@`) are not escaped
- The exported CSV is opened in applications such as Excel

**Analysis method**:
1. Identify CSV export operations
2. Check whether user input is written directly
3. Verify whether dangerous characters are escaped

**Typical vulnerability patterns**:
```typescript
// Dangerous: unescaped CSV export
import fs from '@ohos.file.fs';

@Entry
@Component
struct DataExporter {
  @State userData: Array<{name: string, email: string}> = [];

  exportToCsv() {
    let csvContent = 'Name,Email\n';
    this.userData.forEach(user => {
      // user input: "=cmd|' /C calc'!A0"
      csvContent += `${user.name},${user.email}\n`;
    });

    let filePath = '/data/storage/el2/base/files/export.csv';
    let file = fs.openSync(filePath, fs.OpenMode.CREATE | fs.OpenMode.WRITE_ONLY);
    fs.writeSync(file.fd, csvContent);
    fs.closeSync(file);
  }
}

// Safe: escape dangerous characters
import fs from '@ohos.file.fs';

function escapeCsvField(field: string): string {
  // if the field starts with a formula character, prefix it with a single quote
  if (/^[=+\-@]/.test(field)) {
    field = "'" + field;
  }

  // if the field contains commas, quotes, or newlines, wrap it in double quotes and escape inner quotes
  if (/[",\r\n]/.test(field)) {
    field = '"' + field.replace(/"/g, '""') + '"';
  }

  return field;
}

@Entry
@Component
struct DataExporter {
  @State userData: Array<{name: string, email: string}> = [];

  exportToCsv() {
    let csvContent = 'Name,Email\n';
    this.userData.forEach(user => {
      let safeName = escapeCsvField(user.name);
      let safeEmail = escapeCsvField(user.email);
      csvContent += `${safeName},${safeEmail}\n`;
    });

    let filePath = '/data/storage/el2/base/files/export.csv';
    let file = fs.openSync(filePath, fs.OpenMode.CREATE | fs.OpenMode.WRITE_ONLY);
    fs.writeSync(file.fd, csvContent);
    fs.closeSync(file);
  }
}

// Safer implementation: use a CSV library
import fs from '@ohos.file.fs';

class CsvWriter {
  private fields: string[][] = [];

  addRow(row: string[]) {
    this.fields.push(row.map(field => this.escapeField(field)));
  }

  private escapeField(field: string): string {
    // remove or escape dangerous characters
    let safe = field.replace(/[\r\n]/g, ' ');

    // handle formula injection
    if (/^[=+\-@]/.test(safe)) {
      safe = "'" + safe;
    }

    // handle special characters
    if (/[",]/.test(safe)) {
      safe = '"' + safe.replace(/"/g, '""') + '"';
    }

    return safe;
  }

  toString(): string {
    return this.fields.map(row => row.join(',')).join('\n');
  }
}

@Entry
@Component
struct DataExporter {
  @State userData: Array<{name: string, email: string}> = [];

  exportToCsv() {
    let csv = new CsvWriter();
    csv.addRow(['Name', 'Email']);

    this.userData.forEach(user => {
      csv.addRow([user.name, user.email]);
    });

    let filePath = '/data/storage/el2/base/files/export.csv';
    let file = fs.openSync(filePath, fs.OpenMode.CREATE | fs.OpenMode.WRITE_ONLY);
    fs.writeSync(file.fd, csv.toString());
    fs.closeSync(file);
  }
}
```

**Protective measures**:
- Prefix cells starting with `=`, `-`, `+`, `@` with a single quote
- Escape CSV special characters (commas, quotes, newlines)
- Use safe CSV processing libraries
- Filter or replace dangerous function names
- Document safe export options

---

## Code Analysis Perspectives

### Taint Analysis
- **Taint sources**:
  - User input variables decorated with `@State`/`@Prop`/`@Link`
  - Route parameters obtained via `router.getParams()`
  - Response data from `http.request()`
  - Stored data from `Preferences.get()`
  - Query results from `RelationalStore.query()`
- **Taint propagation**:
  - Variable assignment, function parameter passing
  - String template concatenation, array operations
  - JSON serialization/deserialization
  - Data passing across UIAbility
- **Taint sinks**:
  - Web component `src`/`runJavaScript()`/`loadData()`
  - Database `querySql()`/`executeSql()`
  - File system `openSync()`/`readSync()`
  - Network request `request()`
- **Taint sanitization**:
  - Input validation functions (`test()`/regular expressions)
  - Encoding functions (`encodeURIComponent()`/`JSON.stringify()`)
  - Type conversion and allowlist filtering

### Context Analysis
- **Web context**: HTML content, attributes, JavaScript, CSS, URL
- **SQL context**: WHERE clauses, ORDER BY, LIKE patterns
- **File path context**: absolute paths, relative paths, sandbox restrictions
- **Network request context**: URL, Header, Body

### Data-Flow Analysis
- **Forward tracing**: the complete path from `@State` to the `Web` component
- **Backward tracing**: from `querySql()` back to the user input source
- **Cross-UIAbility tracing**: data passed via `want.parameters`
- **Cross-module tracing**: data shared via `import/export`

### Validation Mechanism Analysis
- **Input validation**: regular expressions, length limits, type checks
- **Output encoding**: HTML escaping, URL encoding, SQL escaping
- **Parameterized queries**: `RdbPredicates`, `?` placeholders
- **Framework protection**: Web component CSP, JavaScript permission control

---

## Typical Trigger Conditions

| Injection Type | High-Frequency Trigger Conditions (ArkTS) |
|---------|---------------------|
| XSS injection | `Web({ src: userInput })`, `runJavaScript()` concatenation |
| SQL injection | `querySql()` string concatenation, not using `RdbPredicates` |
| Command injection | Native calls, file path concatenation `../` |
| JSON injection | Building JSON with string concatenation, not using `JSON.stringify()` |
| CRLF injection | HTTP Header without `\r\n` filtering |
| Log injection | `hilog.info()` logging user input directly |
| Resource injection | Unvalidated file paths, URLs without allowlist checks |
| Code injection | `runJavaScript()` dynamically concatenating scripts |
| CSV injection | Formula characters `=+-@` not escaped on export |

---

## ArkTS-Specific Risk Points

### UIAbility Parameter Passing
```typescript
// Dangerous: unvalidated route parameters
import router from '@ohos.router';

@Entry
@Component
struct DetailPage {
  @State userId: string = '';

  aboutToAppear() {
    let params = router.getParams() as Record<string, string>;
    this.userId = params['userId'];  // may be injected
    this.loadUserData();
  }

  loadUserData() {
    // use unvalidated parameters directly
    let sql = `SELECT * FROM users WHERE id = '${this.userId}'`;
  }
}

// Safe: validate route parameters
import router from '@ohos.router';

@Entry
@Component
struct DetailPage {
  @State userId: string = '';

  aboutToAppear() {
    let params = router.getParams() as Record<string, string>;
    let rawUserId = params['userId'];

    // validate the parameter format
    if (rawUserId && /^[0-9]+$/.test(rawUserId)) {
      this.userId = rawUserId;
      this.loadUserData();
    } else {
      console.error('Invalid userId parameter');
      router.back();
    }
  }

  loadUserData() {
    // use a parameterized query
    let predicates = new relationalStore.RdbPredicates('users');
    predicates.equalTo('id', this.userId);
  }
}
```

### EventHub Data Passing
```typescript
// Dangerous: unvalidated event data
import common from '@ohos.app.ability.common';

@Entry
@Component
struct ReceiverPage {
  private context = getContext(this) as common.UIAbilityContext;

  aboutToAppear() {
    this.context.eventHub.on('updateUser', (data) => {
      // use event data directly
      this.updateDatabase(data.username, data.email);
    });
  }

  updateDatabase(username: string, email: string) {
    let sql = `UPDATE users SET email = '${email}' WHERE name = '${username}'`;
  }
}

// Safe: validate event data
import common from '@ohos.app.ability.common';

interface UserUpdateData {
  username: string;
  email: string;
}

@Entry
@Component
struct ReceiverPage {
  private context = getContext(this) as common.UIAbilityContext;

  aboutToAppear() {
    this.context.eventHub.on('updateUser', (data: UserUpdateData) => {
      // validate the data structure and content
      if (this.isValidUserData(data)) {
        this.updateDatabase(data.username, data.email);
      } else {
        console.error('Invalid user data received');
      }
    });
  }

  private isValidUserData(data: any): data is UserUpdateData {
    return typeof data === 'object' &&
           typeof data.username === 'string' &&
           typeof data.email === 'string' &&
           /^[a-zA-Z0-9_]{3,20}$/.test(data.username) &&
           /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email);
  }

  updateDatabase(username: string, email: string) {
    let predicates = new relationalStore.RdbPredicates('users');
    predicates.equalTo('name', username);
    let valuesBucket = { email: email };
    this.store.update(valuesBucket, predicates);
  }
}
```

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + injection type]

## Injection Point and Data Flow
- Injection type: [XSS/SQL injection/command injection, etc.]
- Injection location: [file:line number] [component/function name]
- Input source: [@State variable/router parameter/network response/database query, etc.]
- Taint propagation path: [detailed data-flow tracing]
- Execution context: [Web component/RelationalStore/file system/network request]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and data flow
2. Taint tracing: the complete path from input source to injection point
3. Vulnerability description: the specific injection vulnerability mechanism
4. Reasoning: why it leads to an injection attack, ArkTS-specific risk factors

## Real Trigger Conditions
- Input conditions: how the user provides malicious input
- Data-flow path: how the data reaches the injection point
- Exploitability assessment: whether the attacker can actually trigger it


## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for an attacker to control, ArkTS environment constraints |
| Scope of impact | High/Medium/Low | Data leak/XSS/file access/privilege escalation |
| Business impact | High/Medium/Low | User data security/application stability |

## Fix Suggestions

### Option 1: Input Validation
```typescript
// example code
function validateInput(input: string): boolean {
  return /^[a-zA-Z0-9_]{3,20}$/.test(input);
}
```
**Pros**: simple and direct, intercepts early
**Cons**: may be too strict and affect the user experience

### Option 2: Use Secure APIs (recommended)
```typescript
// example code
let predicates = new relationalStore.RdbPredicates('users');
predicates.equalTo('name', username);
```
**Pros**: framework-level protection, less error-prone
**Cons**: requires refactoring existing code

## ArkTS-Specific Protection Suggestions
- Use `RdbPredicates` instead of string-concatenated SQL
- Enable strict security configuration for the Web component
- Enforce validation on router parameters
- Validate the type and format before passing EventHub data
- Enable TypeScript strict mode to strengthen type safety

## Boundaries and Uncertainties
- Confirmed facts: [confirmed code issues]
- Uncertain assumptions: [situations that need runtime verification]
- Suggested investigation points: [code paths that need further inspection]
```

---

## Typical False Positive Scenarios

Should not report:
- Correct usage of the `RdbPredicates` API
- Building JSON using `JSON.stringify()`
- Using `JSON.stringify()` in the Web component to pass data to JavaScript
- Input that is used after strict regular-expression validation
- Automatic escaping mechanisms provided by the framework (such as ArkUI data binding)
- File paths validated against an allowlist
- Internal fixed data flows that cannot be triggered externally
- Output that has been processed by secure functions
- Security guarantees provided by the TypeScript type system

---

## Not "Execution Logic"

This document is only a knowledge reference and structured guide. It does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. Analyzers should reason in combination with ArkTS language characteristics, HarmonyOS framework capabilities, and specific business scenarios, not perform mechanical matching.

---

**Document Version**: v1.0 | **Applicable Language**: ArkTS (HarmonyOS)
