<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# C++ Injection Issue Analysis Guidance Document

## Capability Goals

Based on data flow and context analysis, determine the real injection risks in C++ programs, identify reachable injection points, and distinguish legitimate associations from malicious injections.

---

## Prerequisite Assessment

Obtain:
- **Input sources**: command-line arguments (`argv`), standard input (`cin`/`scanf`), file reads (`fstream`), network sockets (`socket`), environment variables (`getenv`), shared memory, pipes
- **Input types**: C strings (`char*`), C++ strings (`std::string`), binary data, JSON/XML/Protobuf, command arguments, file paths
- **Data flow paths**: the complete propagation chain from input to the execution point, including pointer passing, reference passing, and container operations
- **Memory safety mechanisms**: buffer boundary checks, smart pointer usage, RAII patterns, input validation
- **Execution contexts**: system calls, database queries, XML/JSON parsing, log output, network responses, file operations
- **Language features**: pointer operations, string concatenation, formatted output, dynamic memory, STL containers
- **Third-party libraries**: Boost, libcurl, MySQL Connector, JSON libraries (nlohmann/json), XML parsers (libxml2/pugixml)

---

## Analysis Process

### Step 1 — Identify Suspected Injection Points
Locate possible injection execution points:
- **Command execution**: `system()`, `popen()`, the `execl()`/`execv()` family, `fork()`+`exec()`, WinAPI `CreateProcess()`
- **SQL queries**: native SQL string concatenation, dynamic query construction (MySQL C API, SQLite, PostgreSQL libpq)
- **Format strings**: `printf()`/`sprintf()`/`snprintf()`, `syslog()`, formatted log output
- **XML/JSON processing**: libxml2, pugixml, RapidXML, nlohmann/json, Boost.PropertyTree
- **File operations**: `fopen()` path concatenation, `system()` invocation of file tools, file path traversal
- **Network output**: HTTP response header construction, HTML generation, Socket data sending
- **Log output**: syslog, custom logging systems, formatted logs

### Step 2 — Trace the Tainted Data Flow
- **Pointer and reference tracing**: trace the data flow of `char*`, `std::string&`, and smart pointers
- **Container propagation**: data passing through `std::vector`, `std::map`, `std::string`
- **Function call chains**: parameter passing and return values across function boundaries
- **Memory copy**: `strcpy()`, `strcat()`, `memcpy()`, `std::string::append()`
- **Type conversion**: conversion between C-style strings and C++ strings, use of `c_str()`
- **Taint sanitization points**: input validation functions, escaping functions, whitelist filtering, parameterized APIs

### Step 3 — Verify Protection Mechanisms
- **Input validation**: regular expressions (`std::regex`), character whitelists, length limits, type checks
- **Output encoding**: HTML entity encoding, URL encoding, SQL escaping, Shell escaping
- **Parameterized queries**: MySQL Prepared Statement, SQLite bound parameters, ORM libraries
- **Safe APIs**: using `execv()` instead of `system()`, using argument arrays instead of command strings
- **Boundary checks**: `strncpy()`, `snprintf()`, automatic `std::string` management, smart pointers
- **Compiler protections**: `-D_FORTIFY_SOURCE=2`, Address Sanitizer (ASan), memory-safety compile options

### Step 4 — Determine the Real Risk
- **Reachability**: whether the injection point can be triggered by external input
- **Controllability**: whether an attacker can control the injected payload (considering pointer operations and memory layout)
- **Context**: the syntactic validity of the injected content in the target context
- **Impact scope**: code execution, memory corruption, privilege escalation, data leakage

---

## Risk Pattern Classification

### CAT-0020 Command Injection
The application passes untrusted data as a command, or as part of a command, to an operating system executor.

**C++-specific trigger conditions**:
- Using `system()` with concatenated user input
- Using `popen()` to execute commands containing user input
- Unsafe `execl()`/`execlp()` calls (using a shell interpreter)
- Building commands with format strings: `sprintf(cmd, "ls %s", user_input)`
- Passing user input to shell commands via environment variables

**Analysis method**:
1. Search for all calls to `system()`, `popen()`, and the `exec*` family
2. Trace how command strings are built, checking for `strcat()`, `sprintf()`, or `std::string` concatenation
3. Verify whether the argument-array form `execv()`/`execvp()` is used
4. Check Shell metacharacter filtering: `| & ; $ ` ( ) < > \n \t '  "`

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: direct concatenation with system()
#include <cstdlib>
#include <string>

void bad_ping(const std::string& host) {
    std::string cmd = "ping -c 4 " + host;
    system(cmd.c_str());  // host may contain "; rm -rf /"
}

// Dangerous case 2: building a command with sprintf
void bad_list_files(const char* dirname) {
    char cmd[256];
    sprintf(cmd, "ls -la %s", dirname);  // buffer overflow + command injection
    system(cmd);
}

// Dangerous case 3: popen injection
void bad_grep(const std::string& pattern, const std::string& file) {
    std::string cmd = "grep '" + pattern + "' " + file;
    FILE* pipe = popen(cmd.c_str(), "r");  // pattern may contain ' ; evil_cmd ; '
    // ... read output
    pclose(pipe);
}

// Safe case 1: use execv to avoid shell interpretation
#include <unistd.h>
#include <vector>

void safe_ping(const std::string& host) {
    // whitelist validation
    if (!is_valid_hostname(host)) {
        throw std::invalid_argument("Invalid hostname");
    }

    pid_t pid = fork();
    if (pid == 0) {
        // child process: call execv directly without going through the shell
        const char* args[] = {"ping", "-c", "4", host.c_str(), nullptr};
        execv("/bin/ping", const_cast<char* const*>(args));
        _exit(1);
    }
    // parent process: wait for the child process
    waitpid(pid, nullptr, 0);
}

// Safe case 2: whitelist validation + escaping
bool is_valid_hostname(const std::string& host) {
    static const std::regex pattern("^[a-zA-Z0-9.-]+$");
    return std::regex_match(host, pattern) && host.length() < 255;
}

std::string shell_escape(const std::string& input) {
    std::string result;
    for (char c : input) {
        if (strchr("$`\"\\!", c)) {
            result += '\\';
        }
        result += c;
    }
    return result;
}
```

**Protective measures**:
- **First choice**: use `execv()`/`execvp()` with argument arrays to avoid shell interpretation
- **Second choice**: strict whitelist validation (hostnames, file names, numeric parameters)
- **Last resort**: if a shell must be used, escape all special characters
- Use `fork()`+`execve()` to fully control the child process environment
- Lower process privileges using `setuid()`/`setgid()`
- Restrict the available paths for command execution (chroot, container isolation)

---

### CWD-1073 XSS Injection (Cross-Site Scripting)
When a C++ backend generates HTML output, user input is not properly escaped.

**C++-specific trigger conditions**:
- CGI/FastCGI programs outputting HTML directly
- C++ web frameworks (such as Crow, Drogon) not escaping template variables
- Using `std::cout`/`printf` to output directly to the HTTP response
- Manually concatenating HTML strings

**Analysis method**:
1. Identify all HTTP response output locations
2. Check how HTML content is built (string concatenation, template engines)
3. Verify whether special HTML characters are escaped: `< > & " ' /`
4. Distinguish output contexts (HTML content, attributes, JavaScript, CSS)

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: CGI program outputs directly
#include <iostream>
#include <cstdlib>

void bad_cgi_handler() {
    const char* user_name = getenv("QUERY_STRING");

    std::cout << "Content-Type: text/html\r\n\r\n";
    std::cout << "<html><body>";
    std::cout << "<h1>Welcome, " << (user_name ? user_name : "Guest") << "</h1>";
    // If user_name is <script>alert('XSS')</script>, it will be executed
    std::cout << "</body></html>";
}

// Dangerous case 2: web framework not escaping
#include "crow_all.h"

void bad_web_handler(const crow::request& req, crow::response& res) {
    std::string comment = req.url_params.get("comment");

    res.write("<div class='comment'>" + comment + "</div>");
    // comment may contain </div><script>alert(1)</script><div>
    res.end();
}

// Safe case 1: HTML entity encoding
std::string html_encode(const std::string& input) {
    std::string result;
    result.reserve(input.size() * 1.2);

    for (char c : input) {
        switch (c) {
            case '<':  result += "&lt;"; break;
            case '>':  result += "&gt;"; break;
            case '&':  result += "&amp;"; break;
            case '"':  result += "&quot;"; break;
            case '\'': result += "&#x27;"; break;
            case '/':  result += "&#x2F;"; break;
            default:   result += c; break;
        }
    }
    return result;
}

void safe_cgi_handler() {
    const char* user_name = getenv("QUERY_STRING");
    std::string safe_name = html_encode(user_name ? user_name : "Guest");

    std::cout << "Content-Type: text/html; charset=UTF-8\r\n";
    std::cout << "X-Content-Type-Options: nosniff\r\n";
    std::cout << "X-Frame-Options: DENY\r\n";
    std::cout << "Content-Security-Policy: default-src 'self'\r\n\r\n";
    std::cout << "<html><body>";
    std::cout << "<h1>Welcome, " << safe_name << "</h1>";
    std::cout << "</body></html>";
}

// Safe case 2: automatic escaping with a template engine (inja example)
#include "inja/inja.hpp"

void safe_template_handler(const std::string& user_input) {
    inja::Environment env;
    inja::json data;
    data["user_input"] = user_input;

    // inja escapes HTML by default
    std::string html = env.render("<p>{{ user_input }}</p>", data);
    std::cout << html;
}
```

**Protective measures**:
- Perform context-aware encoding on all output (HTML entity, JavaScript, URL)
- Use template engines with automatic escaping (Jinja2 C++, Mustache)
- Implement Content Security Policy (CSP) headers
- Use whitelist filters for rich text
- Set `HttpOnly` and `Secure` Cookie flags

---

### CAT-0024 SQL Injection
The application concatenates untrusted data into SQL queries.

**C++-specific trigger conditions**:
- Using MySQL C API `mysql_query()` with concatenated SQL strings
- Using SQLite3 `sqlite3_exec()` to execute concatenated queries directly
- Building SQL statements with `sprintf()`/`std::string`
- Improper use of ORM frameworks (e.g., dynamic SQL in SOCI)

**Analysis method**:
1. Identify all database query execution points
2. Check how SQL statements are built (string concatenation vs. parameterization)
3. Trace how user input enters SQL strings
4. Verify whether Prepared Statement or parameter binding is used

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: MySQL C API string concatenation
#include <mysql/mysql.h>
#include <string>

void bad_mysql_query(MYSQL* conn, const std::string& username) {
    std::string query = "SELECT * FROM users WHERE name='" + username + "'";
    // username may be ' OR '1'='1

    if (mysql_query(conn, query.c_str())) {
        fprintf(stderr, "%s\n", mysql_error(conn));
    }
}

// Dangerous case 2: SQLite string concatenation
#include <sqlite3.h>

void bad_sqlite_query(sqlite3* db, const char* email) {
    char sql[256];
    sprintf(sql, "DELETE FROM users WHERE email='%s'", email);
    // email may be ' OR '1'='1

    char* err_msg = nullptr;
    sqlite3_exec(db, sql, nullptr, nullptr, &err_msg);
}

// Dangerous case 3: building complex queries with sprintf
void bad_complex_query(MYSQL* conn, const char* table_name, int user_id) {
    char query[512];
    // table_name may contain injection: users; DROP TABLE users; --
    sprintf(query, "SELECT * FROM %s WHERE id=%d", table_name, user_id);
    mysql_query(conn, query);
}

// Safe case 1: MySQL Prepared Statement
void safe_mysql_query(MYSQL* conn, const std::string& username) {
    MYSQL_STMT* stmt = mysql_stmt_init(conn);
    const char* query = "SELECT * FROM users WHERE name=?";

    mysql_stmt_prepare(stmt, query, strlen(query));

    MYSQL_BIND bind[1];
    memset(bind, 0, sizeof(bind));

    unsigned long str_length = username.length();
    bind[0].buffer_type = MYSQL_TYPE_STRING;
    bind[0].buffer = (char*)username.c_str();
    bind[0].buffer_length = username.length();
    bind[0].length = &str_length;

    mysql_stmt_bind_param(stmt, bind);
    mysql_stmt_execute(stmt);

    // handle results...
    mysql_stmt_close(stmt);
}

// Safe case 2: SQLite parameter binding
void safe_sqlite_query(sqlite3* db, const char* email) {
    sqlite3_stmt* stmt;
    const char* sql = "DELETE FROM users WHERE email=?";

    sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr);
    sqlite3_bind_text(stmt, 1, email, -1, SQLITE_TRANSIENT);

    sqlite3_step(stmt);
    sqlite3_finalize(stmt);
}

// Safe case 3: using an ORM (SOCI example)
#include <soci/soci.h>

void safe_orm_query(soci::session& sql, const std::string& username) {
    std::string name;
    int id;

    // SOCI handles parameter binding automatically
    sql << "SELECT id, name FROM users WHERE name=:name",
        soci::use(username), soci::into(id), soci::into(name);
}

// Safe case 4: table name whitelist validation
bool is_valid_table_name(const std::string& table) {
    static const std::set<std::string> allowed_tables = {
        "users", "orders", "products", "sessions"
    };
    return allowed_tables.count(table) > 0;
}

void safe_dynamic_table(MYSQL* conn, const std::string& table_name, int user_id) {
    if (!is_valid_table_name(table_name)) {
        throw std::invalid_argument("Invalid table name");
    }

    // After the table name is validated, it can be concatenated safely (but user input still needs parameterization)
    std::string query = "SELECT * FROM " + table_name + " WHERE id=?";

    MYSQL_STMT* stmt = mysql_stmt_init(conn);
    mysql_stmt_prepare(stmt, query.c_str(), query.length());

    MYSQL_BIND bind[1];
    memset(bind, 0, sizeof(bind));
    bind[0].buffer_type = MYSQL_TYPE_LONG;
    bind[0].buffer = &user_id;

    mysql_stmt_bind_param(stmt, bind);
    mysql_stmt_execute(stmt);
    mysql_stmt_close(stmt);
}
```

**Protective measures**:
- **Mandatory**: always use Prepared Statement and parameter binding
- Use strict whitelists for dynamic SQL parts (table names, column names, sort fields)
- Use the parameterized query features of ORM frameworks
- Least-privilege database accounts (read-only, DROP/DELETE prohibited)
- Input validation: type checks, length limits, format validation
- Avoid concatenating dynamic SQL in stored procedures

---

### CWD-1114 Format String Vulnerability
Improper use of C++-specific formatting functions may lead to information leakage or code execution.

**C++-specific trigger conditions**:
- User input used directly as the format string of `printf()`-family functions
- User input used as the format argument when calling `syslog()`
- Custom logging systems not handling formatting correctly
- Improper use of `std::format` (C++20)

**Analysis method**:
1. Search for all formatted output functions: `printf`, `fprintf`, `sprintf`, `snprintf`, `syslog`
2. Check whether format string parameters can be controlled by users
3. Verify whether fixed format strings are used together with arguments
4. Identify format string attack vectors: `%s`, `%x`, `%n`

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: printf format string injection
#include <cstdio>
#include <syslog.h>

void bad_printf(const char* user_input) {
    printf(user_input);  // user_input may be %x%x%x%x or %s%s%s%n
    // %x can leak stack data, %n can write to memory addresses
}

// Dangerous case 2: syslog injection
void bad_syslog(const char* username) {
    syslog(LOG_INFO, username);  // username may contain %n causing memory corruption
}

// Dangerous case 3: sprintf buffer overflow + format injection
void bad_sprintf(const char* user_data) {
    char buffer[64];
    sprintf(buffer, user_data);  // buffer overflow + format injection
}

// Safe case 1: using a fixed format string
void safe_printf(const char* user_input) {
    printf("%s", user_input);  // format string is fixed, user input is an argument
}

void safe_syslog(const char* username) {
    syslog(LOG_INFO, "User login: %s", username);
}

// Safe case 2: use std::cout to avoid formatting
#include <iostream>

void safe_output(const std::string& user_input) {
    std::cout << "User input: " << user_input << std::endl;
    // std::cout has no format string issues
}

// Safe case 3: snprintf limits the buffer
void safe_snprintf(const char* user_data) {
    char buffer[64];
    snprintf(buffer, sizeof(buffer), "Data: %s", user_data);
    buffer[sizeof(buffer) - 1] = '\0';  // ensure null termination
}

// Safe case 4: C++20 std::format (type-safe)
#include <format>  // C++20

void safe_format(const std::string& user_input) {
    std::string result = std::format("User: {}", user_input);
    // std::format is type-safe and has no format string injection
}
```

**Protective measures**:
- **Never** pass user input as a format string argument
- Use fixed format strings together with arguments: `printf("%s", user_input)`
- Prefer type-safe APIs such as `std::cout` and `std::format` (C++20)
- Use `snprintf` instead of `sprintf` to limit the buffer size
- Enable `-Wformat -Wformat-security` warnings at compile time
- Harden with `-D_FORTIFY_SOURCE=2` at runtime

---

### CAT-0023 Resource Injection (Path Traversal)
The application allows user input to specify file paths without proper validation.

**C++-specific trigger conditions**:
- Using `fopen()` or `std::ifstream` to open user-specified files
- Concatenating paths with `std::filesystem::path` without validation
- File operation functions not checking path traversal: `../`, `..\\`, absolute paths
- Using `dlopen()` to load user-specified dynamic libraries

**Analysis method**:
1. Identify all file/resource open operations
2. Trace how path strings are built
3. Check whether path normalization is performed
4. Verify whether the path is within the allowed directory range

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: path traversal
#include <fstream>
#include <string>

void bad_read_file(const std::string& filename) {
    std::string path = "/var/www/uploads/" + filename;
    // filename may be ../../etc/passwd

    std::ifstream file(path);
    if (file.is_open()) {
        std::string content((std::istreambuf_iterator<char>(file)),
                            std::istreambuf_iterator<char>());
        // may read arbitrary files
    }
}

// Dangerous case 2: C-style file operations
void bad_fopen(const char* user_path) {
    FILE* file = fopen(user_path, "r");  // no validation at all
    if (file) {
        // process the file
        fclose(file);
    }
}

// Dangerous case 3: dynamic library loading
#include <dlfcn.h>

void bad_load_plugin(const char* plugin_name) {
    std::string path = "./plugins/" + std::string(plugin_name);
    // plugin_name may be ../../../lib/malicious.so

    void* handle = dlopen(path.c_str(), RTLD_LAZY);
    // loads a malicious dynamic library
}

// Safe case 1: path normalization and whitelist validation
#include <filesystem>
#include <stdexcept>

namespace fs = std::filesystem;

std::string safe_get_file_path(const std::string& filename,
                                const std::string& base_dir) {
    // 1. Build the full path
    fs::path full_path = fs::path(base_dir) / filename;

    // 2. Normalize the path (resolve . and ..)
    full_path = fs::canonical(full_path);

    // 3. Normalize the base directory
    fs::path canonical_base = fs::canonical(base_dir);

    // 4. Check whether the path is inside the base directory
    auto mismatch_pair = std::mismatch(
        canonical_base.begin(), canonical_base.end(),
        full_path.begin(), full_path.end()
    );

    if (mismatch_pair.first != canonical_base.end()) {
        throw std::runtime_error("Path traversal detected");
    }

    return full_path.string();
}

void safe_read_file(const std::string& filename) {
    try {
        std::string safe_path = safe_get_file_path(filename, "/var/www/uploads");
        std::ifstream file(safe_path);

        if (file.is_open()) {
            // safely read the file
        }
    } catch (const std::exception& e) {
        std::cerr << "Security error: " << e.what() << std::endl;
    }
}

// Safe case 2: file name whitelist
bool is_safe_filename(const std::string& filename) {
    // 1. Length limit
    if (filename.empty() || filename.length() > 255) {
        return false;
    }

    // 2. Path separators are not allowed
    if (filename.find('/') != std::string::npos ||
        filename.find('\\') != std::string::npos) {
        return false;
    }

    // 3. Special symbols are not allowed
    if (filename.find("..") != std::string::npos) {
        return false;
    }

    // 4. Character whitelist
    static const std::regex safe_pattern("^[a-zA-Z0-9_.-]+$");
    return std::regex_match(filename, safe_pattern);
}

// Safe case 3: realpath validation
#include <climits>
#include <cstdlib>

bool is_path_safe(const char* user_path, const char* base_dir) {
    char resolved_path[PATH_MAX];
    char resolved_base[PATH_MAX];

    if (!realpath(user_path, resolved_path) ||
        !realpath(base_dir, resolved_base)) {
        return false;
    }

    // Check whether the resolved path starts with base_dir
    return strncmp(resolved_path, resolved_base, strlen(resolved_base)) == 0;
}
```

**Protective measures**:
- Use `std::filesystem::canonical()` to normalize paths
- Verify that the normalized path is within the allowed directory range
- File name whitelist: allow only alphanumerics and a limited set of symbols
- Reject input containing `..`, `/`, `\`
- Use `realpath()` to obtain the absolute path and validate it
- Use chroot to restrict the file system access scope
- Use strict whitelists for dynamic library loading

---

### CWD-1086 CRLF Injection
The application uses user input in HTTP response headers or logs without filtering newline characters.

**C++-specific trigger conditions**:
- CGI/FastCGI programs building HTTP response headers manually
- Logging systems recording user input directly
- Email systems concatenating mail headers
- Using `std::cout` to output HTTP responses

**Analysis method**:
1. Identify all HTTP response header setting locations
2. Check how user input is handled in log output
3. Verify whether `\r\n` characters are filtered
4. Check how redirect URLs are built

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: HTTP response header injection
#include <iostream>

void bad_set_cookie(const std::string& session_id) {
    std::cout << "Content-Type: text/html\r\n";
    std::cout << "Set-Cookie: session=" << session_id << "\r\n";
    // session_id may be abc\r\nX-Injected-Header: evil
    std::cout << "\r\n";
}

// Dangerous case 2: log injection
#include <fstream>

void bad_log(const std::string& username) {
    std::ofstream log("/var/log/app.log", std::ios::app);
    log << "User logged in: " << username << std::endl;
    // username may be admin\n[ERROR] Fake error message
}

// Dangerous case 3: HTTP redirect injection
void bad_redirect(const std::string& target) {
    std::cout << "HTTP/1.1 302 Found\r\n";
    std::cout << "Location: " << target << "\r\n";
    // target may be /page\r\nContent-Length: 0\r\n\r\n<html>XSS</html>
    std::cout << "\r\n";
}

// Safe case 1: filter CRLF characters
std::string remove_crlf(const std::string& input) {
    std::string result;
    result.reserve(input.size());

    for (char c : input) {
        if (c != '\r' && c != '\n') {
            result += c;
        }
    }
    return result;
}

void safe_set_cookie(const std::string& session_id) {
    std::string safe_id = remove_crlf(session_id);

    std::cout << "Content-Type: text/html\r\n";
    std::cout << "Set-Cookie: session=" << safe_id << "\r\n";
    std::cout << "\r\n";
}

// Safe case 2: log escaping
std::string escape_log(const std::string& input) {
    std::string result;
    result.reserve(input.size() * 1.2);

    for (char c : input) {
        switch (c) {
            case '\r': result += "\\r"; break;
            case '\n': result += "\\n"; break;
            case '\t': result += "\\t"; break;
            case '\\': result += "\\\\"; break;
            default:   result += c; break;
        }
    }
    return result;
}

void safe_log(const std::string& username) {
    std::string safe_name = escape_log(username);
    std::ofstream log("/var/log/app.log", std::ios::app);
    log << "User logged in: " << safe_name << std::endl;
}

// Safe case 3: use the secure API of a web framework
#include "crow_all.h"

void safe_web_cookie(crow::response& res, const std::string& session_id) {
    // The Crow framework handles response header security automatically
    res.add_header("Set-Cookie", "session=" + session_id);
    // The framework validates and escapes internally
}

// Safe case 4: URL whitelist validation
bool is_safe_redirect_url(const std::string& url) {
    // Only allow relative paths or same-domain URLs
    if (url.empty()) return false;

    if (url[0] == '/') {
        // relative path: ensure it contains no CRLF
        return url.find('\r') == std::string::npos &&
               url.find('\n') == std::string::npos;
    }

    // absolute URL: whitelisted domains
    static const std::vector<std::string> allowed_domains = {
        "https://example.com",
        "https://www.example.com"
    };

    for (const auto& domain : allowed_domains) {
        if (url.substr(0, domain.length()) == domain) {
            return url.find('\r') == std::string::npos &&
                   url.find('\n') == std::string::npos;
        }
    }

    return false;
}
```

**Protective measures**:
- Remove or escape all `\r` (0x0D) and `\n` (0x0A) characters
- Use the response header APIs of web frameworks
- Escape log output or use structured logging (JSON)
- Use whitelist validation for URL redirects
- HTTP response header validation: values must not contain CRLF

---

### CWD-1089 Log Injection
The application records user input directly into logs, which may lead to log forgery.

**Typical vulnerability patterns**:
```cpp
// Dangerous case: log injection may lead to log forgery
#include <syslog.h>

void bad_auth_log(const char* username, bool success) {
    if (success) {
        syslog(LOG_INFO, "Login successful: %s", username);
        // username may be admin\n[ERROR] System compromised by admin
    } else {
        syslog(LOG_WARNING, "Login failed: %s", username);
    }
}

// Safe case: structured logging
#include "nlohmann/json.hpp"
#include <fstream>

using json = nlohmann::json;

void safe_structured_log(const std::string& username, bool success) {
    json log_entry = {
        {"timestamp", std::time(nullptr)},
        {"event", "login"},
        {"username", username},  // JSON escapes special characters automatically
        {"success", success}
    };

    std::ofstream log("/var/log/app.json", std::ios::app);
    log << log_entry.dump() << std::endl;
}
```

**Protective measures**:
- Use structured log formats (JSON, syslog format)
- Escape control characters: `\r\n\t`
- Mask sensitive information
- Use professional logging libraries (spdlog, glog)

---

### CAT-0022 Code Injection (C++-specific)
C++-specific code execution risks.

**C++-specific trigger conditions**:
- Using `dlopen()`/`LoadLibrary()` to load untrusted dynamic libraries
- JIT compiling and executing user-provided code
- Using script engines (embedded Lua, Python) to execute user input
- Executing untrusted code through function pointers

**Typical vulnerability patterns**:
```cpp
// Dangerous case 1: dynamic library loading
#include <dlfcn.h>

void bad_plugin_system(const std::string& plugin_path) {
    void* handle = dlopen(plugin_path.c_str(), RTLD_NOW);
    // plugin_path may point to a malicious .so file

    if (handle) {
        typedef void (*init_func)();
        init_func init = (init_func)dlsym(handle, "plugin_init");
        init();  // executes malicious code
    }
}

// Dangerous case 2: Lua script injection
#include <lua.hpp>

void bad_lua_eval(const char* user_script) {
    lua_State* L = luaL_newstate();
    luaL_openlibs(L);

    luaL_dostring(L, user_script);  // executes arbitrary Lua code
    // user_script may be os.execute("rm -rf /")

    lua_close(L);
}

// Safe case 1: plugin whitelist and signature verification
#include <openssl/evp.h>

bool verify_plugin_signature(const std::string& plugin_path) {
    // Verify the plugin's digital signature
    // implementation omitted...
    return true;
}

void safe_plugin_system(const std::string& plugin_name) {
    // 1. Whitelist validation
    static const std::set<std::string> allowed_plugins = {
        "safe_plugin1.so", "safe_plugin2.so"
    };

    if (allowed_plugins.count(plugin_name) == 0) {
        throw std::runtime_error("Plugin not in whitelist");
    }

    // 2. Build a safe path
    std::string plugin_path = "/usr/lib/app/plugins/" + plugin_name;

    // 3. Verify the signature
    if (!verify_plugin_signature(plugin_path)) {
        throw std::runtime_error("Invalid plugin signature");
    }

    // 4. Load the plugin
    void* handle = dlopen(plugin_path.c_str(), RTLD_NOW | RTLD_LOCAL);
    // handle the plugin...
}

// Safe case 2: Lua sandbox
void safe_lua_eval(const char* user_script) {
    lua_State* L = luaL_newstate();

    // Load only safe libraries
    luaL_requiref(L, "base", luaopen_base, 1);
    luaL_requiref(L, "table", luaopen_table, 1);
    luaL_requiref(L, "string", luaopen_string, 1);
    luaL_requiref(L, "math", luaopen_math, 1);

    // Remove dangerous functions
    lua_pushnil(L);
    lua_setglobal(L, "dofile");
    lua_pushnil(L);
    lua_setglobal(L, "loadfile");
    lua_pushnil(L);
    lua_setglobal(L, "require");

    // Sandboxed execution
    luaL_dostring(L, user_script);

    lua_close(L);
}
```

**Protective measures**:
- Dynamic library whitelists and digital signature verification
- Script engine sandbox configuration
- Disable dangerous library functions (the `os` and `io` libraries)
- Use safe execution environments (containers, virtual machines)

---

## Code Analysis Perspectives

### Taint Analysis
- **Taint marking**: mark all external inputs (argv, cin, socket recv, file reads)
- **Taint propagation**: trace the data flow of pointers/references/containers
- **Taint sinks**: identify dangerous function calls (system, mysql_query, printf formatting)
- **Taint sanitization**: identify validation/escaping/parameterization functions

### Memory Safety Analysis
- **Buffer boundaries**: check the use of strcpy, sprintf, gets
- **Pointer safety**: trace dangling pointers, wild pointers, double-free
- **Type safety**: check type conversions (reinterpret_cast, C-style casts)
- **RAII patterns**: verify resource management (smart pointers, destructors)

### Context Analysis
- **Execution context**: Shell commands, SQL queries, HTML output, log records
- **Encoding requirements**: HTML entities, SQL escaping, Shell escaping, URL encoding
- **API security**: distinguish safe APIs (execv) from dangerous APIs (system)

---

## Typical Trigger Conditions

| Injection type | High-frequency C++ trigger conditions |
|---------|----------------|
| Command injection | `system()` with concatenated input, unescaped `popen()` |
| SQL injection | SQL built with string concatenation, no Prepared Statement |
| Format string | User input as a printf format argument |
| XSS injection | CGI output with unescaped HTML |
| Path traversal | `fopen()` without path validation, missing `canonical()` check |
| CRLF injection | HTTP response headers without `\r\n` filtering |
| Log injection | User input recorded directly into logs |
| Code injection | `dlopen()` loading untrusted .so, Lua script execution |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + injection type]

## Injection Point and Data Flow
- Injection type: [command injection/SQL injection/format string, etc.]
- Injection location: [file:line] [function name]
- Input source: [argv/cin/socket/file/environment variable]
- Taint propagation path: [detailed data flow tracing, including pointer passing]

## C++-specific Risks
- Memory safety issues: [buffer overflow/UAF/double-free]
- Type safety issues: [unsafe type conversions]
- API usage issues: [using dangerous C APIs instead of safe C++ APIs]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and data flow
2. Taint tracing: how input is passed to the injection point
3. Vulnerability description: specific injection vulnerability
4. Reasoning: why it leads to injection attacks

## Real Trigger Conditions
Input conditions, data flow paths, exploitability assessment

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for attackers to control |
| Impact scope | High/Medium/Low | Code execution/memory corruption/data leakage |
| Business impact | High/Medium/Low | System availability/data integrity |

## Fix Suggestions
### Option 1: [Recommended] Use safe APIs
```cpp
// fix code example
```
Pros: XXX
Cons: XXX

### Option 2: Input validation and escaping
```cpp
// fix code example
```
Pros: XXX
Cons: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points
```

---

## C++-specific Protective Measures

### Compile-time Protection
```bash
# Compiler options
g++ -Wall -Wextra -Wformat -Wformat-security \
    -D_FORTIFY_SOURCE=2 \
    -fstack-protector-strong \
    -fPIE -pie \
    -Wl,-z,relro,-z,now \
    -o app app.cpp

# Use AddressSanitizer
g++ -fsanitize=address -g -o app app.cpp

# Use UndefinedBehaviorSanitizer
g++ -fsanitize=undefined -g -o app app.cpp
```

### Runtime Protection
- Use Valgrind to detect memory errors
- Enable ASLR (Address Space Layout Randomization)
- Use seccomp to restrict system calls
- Container isolation (Docker, LXC)

### Code Review Checklist
- [ ] All `system()`/`popen()` calls are parameterized
- [ ] SQL queries use Prepared Statement
- [ ] Formatting functions use fixed format strings
- [ ] File paths are validated with `canonical()`
- [ ] HTTP response headers filter CRLF
- [ ] Log output escapes control characters
- [ ] Smart pointers are used to manage memory
- [ ] Dangerous functions such as `strcpy`/`sprintf` are avoided
- [ ] All security options are enabled at compile time

---

## Typical False Positives

Should not be reported:
- SQL queries that correctly use Prepared Statement
- Formatting functions using fixed format strings
- File paths validated with `canonical()`
- Command execution using `execv()` with argument arrays
- Table/column names after whitelist validation
- Use of safe C++ APIs (`std::string`, `std::format`)
- Internal data flows that cannot be triggered externally
- Memory operations managed by smart pointers

---

**Document Version**: v1.0 | **Applicable Languages**: C/C++ | **Update Date**: 2026-01-27
