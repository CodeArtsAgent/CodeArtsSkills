<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# C++ Sensitive Information Disclosure Analysis Guidance

## Capability Goals

Based on the sensitive information lifecycle and data flow analysis, determine the real information disclosure risks, identify reachable disclosure points, and distinguish legitimate data processing from malicious disclosure. Perform dedicated analysis for C++ features (such as memory management, pointers, buffers, smart pointers, etc.).

---

## Prerequisite Assessment

Obtain:
- Sensitive information types: passwords/keys/tokens/personal information/configuration information/debug information
- Data storage locations: stack memory/heap memory/static storage/temporary files/log files/configuration files
- Transmission methods: HTTP/HTTPS/Socket/pipes/command-line arguments/environment variables
- Lifecycle: allocate/use/transmit/store/zeroize/release
- Access control: permissions/encryption/masking/audit logs
- Data flow paths: the complete propagation chain from allocation to release
- C++ features: raw pointers/smart pointers/references/move semantics/copy constructors/destructors

---

## Analysis Process

### Step 1 — Identify Sensitive Information Generation Points
Locate where sensitive information is generated and stored:
- User input: passwords, credit card numbers, personally identifiable information
- Configuration information: API keys, database credentials, access tokens
- System information: file paths, environment variables, internal IP addresses
- Debug information: stack traces, exception details, internal state
- Temporary data: stack buffers, heap allocations, string objects, STL containers

### Step 2 — Trace the Sensitive Information Data Flow
- Forward tracing: from sensitive information generation to all possible output locations
- Backward tracing: retroactively determine data sources from logs/error messages/responses
- Cross-boundary tracing: identify data passing across processes, networks, and modules
- Transformation point tracing: record data format conversion, encoding, and decoding nodes
- Memory tracing: trace pointer passing, copy construction, and move semantics
- Destructor tracing: verify whether destructors correctly clean up sensitive data

### Step 3 — Verify Protection Mechanisms
- Encryption protection: transport encryption (SSL/TLS), storage encryption
- Masking: log masking, response masking, display masking
- Access control: permission validation, principle of least privilege
- Cleanup mechanism: memory zeroization (memset/SecureZeroMemory), smart pointer custom deleters
- Secure configuration: no password echo, hide sensitive configuration
- RAII guarantee: use RAII to ensure resource cleanup

### Step 4 — Determine the Real Disclosure Risk
- Reachability: whether the disclosure point can be accessed externally
- Exposure scope: the completeness and sensitivity of the disclosed data
- Exploitability: whether an attacker can obtain the disclosed information
- Impact assessment: the potential harm after disclosure
- Memory residue: whether data remains in memory for a long time

---

## Risk Pattern Classification

### CWD-1275 Sensitive Information in Error Messages
The application exposes sensitive information in error messages, such as debug information, internal paths, and exception details.

**Trigger conditions**:
- Exception stack traces output directly to standard output/standard error
- Error messages containing file paths, line numbers, or system information
- Database error messages exposing connection strings and table structures
- System error messages containing internal IPs and version numbers
- Error handling not distinguishing internal from external environments
- C++ exception objects containing sensitive information and being serialized

**Analysis method**:
1. Identify all exception handling and error response locations
2. Check whether exception information is output directly to users
3. Verify whether error message masking mechanisms exist
4. Distinguish error handling logic for development and production environments
5. Check for sensitive information in std::exception-derived classes

**Typical vulnerability patterns**:
```cpp
// Dangerous: exposing exception details directly
try {
    database.connect(connectionString);
} catch (const std::exception& e) {
    // may expose: Connection failed: mysql://admin:password123@db.example.invalid:3306/mydb
    std::cout << "Error: " << e.what() << std::endl;
    // dangerous: output the full call stack
    std::cerr << "Stack trace: " << boost::stacktrace::stacktrace() << std::endl;
}

// Dangerous: file system errors expose internal paths
try {
    std::ifstream file("/var/secrets/api_keys.txt");
    if (!file) {
        throw std::runtime_error("Failed to open /var/secrets/api_keys.txt");
    }
} catch (const std::exception& e) {
    // exposes internal file paths
    sendErrorResponse(e.what());
}

// Dangerous: database exceptions expose detailed information
try {
    executeSql("SELECT * FROM users WHERE password = '" + userInput + "'");
} catch (const pqxx::sql_error& e) {
    // may expose: syntax error at or near "'" in query: SELECT * FROM users WHERE password = ''OR'1'='1'
    logError(e.what());
    std::cout << "Database error: " << e.what() << std::endl;
}

// Safe: unified error handling, logged only
try {
    database.connect(connectionString);
} catch (const std::exception& e) {
    // detailed information is logged to the secure log
    logger.error("Database connection failed", e);
    // users see only a generic message
    std::cout << "Service temporarily unavailable. Please try again later." << std::endl;
}

// Safe: layered error handling
class SecureException : public std::exception {
private:
    std::string internalMsg;  // detailed information, for logging only
    std::string publicMsg;    // user-visible message
public:
    SecureException(const std::string& internal, const std::string& public_)
        : internalMsg(internal), publicMsg(public_) {}

    const char* what() const noexcept override { return publicMsg.c_str(); }
    const std::string& getInternalMessage() const { return internalMsg; }
};

try {
    connectToDatabase();
} catch (const SecureException& e) {
    logger.error(e.getInternalMessage());  // log the detailed information
    std::cout << e.what() << std::endl;     // show only the generic message
}
```

**Protective measures**:
- Implement a unified exception handling mechanism that does not expose internal information to users
- Disable detailed error output in production and log it to the server log
- Use generic error messages; log specific information only to the secure log
- Classify error messages, distinguishing user errors from system errors
- Custom exception classes that separate internal and public information
- Prohibit stacktrace output in production

---

### CWD-1276 Sensitive Information Inserted in Debug Code
Sensitive information hardcoded in debug or test code leading to information disclosure.

**Trigger conditions**:
- Passwords, keys, tokens hardcoded in source code
- Sensitive information in comments
- Debug output (std::cout/std::cerr/printf) containing sensitive data
- Test data using real credentials
- Configuration files committed to version control containing keys
- Preprocessor macro definitions containing sensitive information

**Analysis method**:
1. Search for common sensitive information keywords: password, secret, token, key, api_key
2. Check string constants and macro definitions in the code
3. Verify whether debug code (#ifdef DEBUG) has not been cleaned up
4. Check configuration files and test files
5. Search for debug output such as std::cout, printf, LOG

**Typical vulnerability patterns**:
```cpp
// Dangerous: hardcoded password
const char* DB_PASSWORD = "admin123";
const std::string API_KEY = "EXAMPLE_REDACTED_KEY";

// Dangerous: sensitive information in macro definitions
#define SECRET_KEY "my_secret_key_12345"
#define DB_CONN_STRING "postgresql://admin:password@localhost/mydb"

// Dangerous: sensitive information in comments
// TODO: Remove this key before release - prod key: EXAMPLE_REDACTED_KEY
// Default password for testing: admin/Admin123!

// Dangerous: debug output containing sensitive information
void login(const std::string& username, const std::string& password) {
    std::cout << "Login attempt: " << username << " / " << password << std::endl;
    #ifdef DEBUG
    std::cerr << "API Token: " << getApiToken() << std::endl;
    #endif
    // database connection logic
}

// Dangerous: string literal arrays
const char* credentials[] = {
    "admin",
    "password123",
    "api_key_xyz"
};

// Dangerous: sensitive information in constexpr
constexpr const char* MASTER_KEY = "0123456789ABCDEF";

// Safe: using environment variables
std::string getDbPassword() {
    const char* password = std::getenv("DB_PASSWORD");
    if (!password) {
        throw std::runtime_error("DB_PASSWORD environment variable not set");
    }
    return std::string(password);
}

// Safe: using configuration files (not committed to version control)
class SecureConfig {
    std::map<std::string, std::string> secrets;
public:
    void loadFromFile(const std::string& filepath) {
        std::ifstream file(filepath);
        // parse configuration file (add to .gitignore)
    }
    std::string get(const std::string& key) const {
        auto it = secrets.find(key);
        if (it != secrets.end()) return it->second;
        throw std::runtime_error("Secret not found: " + key);
    }
};

// Safe: using a key management system
class KeyVault {
public:
    static std::string getSecret(const std::string& secretName) {
        // obtain from an external key management system
        // for example: AWS Secrets Manager, HashiCorp Vault
        return fetchFromVault(secretName);
    }
};

// Safe: conditional compilation only for the development environment
#ifdef PRODUCTION
    #define DEBUG_LOG(msg)  // no-op
#else
    #define DEBUG_LOG(msg) std::cout << "[DEBUG] " << msg << std::endl
#endif
```

**Protective measures**:
- Use environment variables, configuration files, or key management systems to store sensitive information
- Use .gitignore to exclude files containing sensitive information
- Implement pre-commit hooks to check for sensitive information
- Use secret scanning tools to detect sensitive information in code
- Use placeholders or example data instead of real credentials
- Distinguish development and production environments via compile-time macros
- Prohibit including debug output in production builds

---

### CWD-1280 Sensitive Information in Logs
Log files record sensitive information, leading to information disclosure.

**Trigger conditions**:
- Logs record user input directly without filtering
- Logs record request parameters (such as the password field)
- Logs contain complete request/response data
- Logs record internal system information, credentials, and tokens
- Log file permissions are too broad, allowing unauthorized access
- Using std::cout/std::cerr to output sensitive information

**Analysis method**:
1. Identify all log recording calls (LOG, std::cout, spdlog, etc.)
2. Check whether log content contains user input or internal data
3. Verify the access permissions of log files
4. Check whether log transmission and storage are encrypted
5. Trace stream output operator overloads

**Typical vulnerability patterns**:
```cpp
// Dangerous: recording all request data directly
void handleRequest(const HttpRequest& req) {
    logger.info("Received request: " + req.toString());
    // toString() may contain the password field
}

// Dangerous: logging the password field
void authenticateUser(const std::string& username, const std::string& password) {
    std::cout << "User login: " << username << ", password: " << password << std::endl;
    // password logged in plaintext
}

// Dangerous: logging authentication tokens
void processRequest(const std::string& authToken) {
    LOG(INFO) << "Processing request with token: " << authToken;
}

// Dangerous: exception logs containing sensitive information
try {
    db.connect("postgresql://user:pass@host/db");
} catch (const std::exception& e) {
    // may expose the connection string
    logger.error("Database error: " + std::string(e.what()));
}

// Dangerous: debug logs not removed
#ifdef DEBUG
    std::cerr << "Credit card: " << creditCardNumber << std::endl;
#endif

// Dangerous: overloaded operators exposing sensitive information
struct User {
    std::string username;
    std::string password;

    friend std::ostream& operator<<(std::ostream& os, const User& u) {
        os << "User{username=" << u.username << ", password=" << u.password << "}";
        return os;  // the password will be output
    }
};

// Safe: implementing log masking
class SensitiveDataFilter {
public:
    static std::string sanitize(const std::string& data) {
        std::string result = data;
        // remove or mask sensitive fields
        result = std::regex_replace(result, std::regex("password=\\w+"), "password=***");
        result = std::regex_replace(result, std::regex("token=\\S+"), "token=***");
        result = std::regex_replace(result, std::regex("\\d{16}"), "****-****-****-****");
        return result;
    }
};

void handleRequest(const HttpRequest& req) {
    logger.info("Request: " + SensitiveDataFilter::sanitize(req.toString()));
}

// Safe: logging only necessary fields
void authenticateUser(const std::string& username, const std::string& password) {
    logger.info("User login attempt: " + username);
    // password is not logged
}

// Safe: whitelist-based logging
class SafeLogger {
    std::set<std::string> allowedFields{"username", "action", "timestamp", "status"};
public:
    void logRequest(const std::map<std::string, std::string>& params) {
        std::ostringstream oss;
        for (const auto& [key, value] : params) {
            if (allowedFields.count(key)) {
                oss << key << "=" << value << " ";
            }
        }
        logger.info(oss.str());
    }
};

// Safe: excluding sensitive fields when overloading the operator
struct User {
    std::string username;
    std::string password;  // not output

    friend std::ostream& operator<<(std::ostream& os, const User& u) {
        os << "User{username=" << u.username << "}";
        return os;  // output only non-sensitive fields
    }
};

// Safe: using RAII to ensure temporary log file cleanup
class SecureLogFile {
    std::ofstream file;
    std::string filepath;
public:
    SecureLogFile(const std::string& path) : filepath(path) {
        file.open(path, std::ios::out | std::ios::app);
        // set file permissions to owner read/write only
        #ifndef _WIN32
        chmod(path.c_str(), S_IRUSR | S_IWUSR);
        #endif
    }

    ~SecureLogFile() {
        file.close();
        // optional: clean up the sensitive log file
        // std::remove(filepath.c_str());
    }

    template<typename T>
    SecureLogFile& operator<<(const T& data) {
        file << data;
        return *this;
    }
};
```

**Protective measures**:
- Implement a log masking policy to filter sensitive fields
- Use whitelists rather than blacklists for logging fields
- Set appropriate log file permissions to restrict access (chmod 600)
- Rotate and clean up log files periodically
- Disable detailed logging for sensitive systems; log only necessary information
- Use structured log formats to facilitate filtering and review
- Disable debug logs in production

---

### CWD-1281 Sensitive Information in Source Code
Sensitive information hardcoded or in comments within source code files.

**Trigger conditions**:
- Database connection strings hardcoded in source code
- Configuration header files containing API keys or access tokens
- Comments containing test credentials or internal information
- Sensitive data hardcoded in SQL statements
- Static constants containing keys or tokens

**Analysis method**:
1. Scan for string constants in the source code
2. Check for sensitive fields in header files and configuration files
3. Search for common sensitive information patterns: passwords, keys, tokens, credentials
4. Verify whether development or test environment configuration has been committed
5. Check for sensitive information in constexpr, const, and #define

**Typical vulnerability patterns**:
```cpp
// Dangerous: hardcoded database connection string
const std::string DB_CONN_STRING =
    "postgresql://admin:secretpass@db.example.invalid:5432/production";

// Dangerous: hardcoded API key in a header file
// config.h
#ifndef CONFIG_H
#define CONFIG_H
const char* API_KEY = "EXAMPLE_REDACTED_KEY";
const char* SECRET_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...";
#endif

// Dangerous: sensitive information in comments
// Production credentials:
// Username: admin
// Password: P@ssw0rd123!
// API Key: live_sk_9876543210

// Dangerous: encryption key in constexpr
constexpr uint8_t AES_KEY[32] = {
    0x2b, 0x7e, 0x15, 0x16, 0x28, 0xae, 0xd2, 0xa6,
    0xab, 0xf7, 0x15, 0x88, 0x09, 0xcf, 0x4f, 0x3c,
    // ... actual key bytes
};

// Dangerous: sensitive constants in a namespace
namespace secrets {
    const std::string STRIPE_SECRET = "sk_live_abcdef123456";
    const std::string AWS_ACCESS_KEY = "EXAMPLE_REDACTED_KEY";
    const std::string AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";
}

// Dangerous: static member variables
class DatabaseConfig {
public:
    static constexpr const char* DB_USER = "admin";
    static constexpr const char* DB_PASS = "admin123";
};

// Safe: using environment variables
std::string getConnectionString() {
    std::ostringstream oss;
    oss << "postgresql://"
        << std::getenv("DB_USER") << ":"
        << std::getenv("DB_PASS") << "@"
        << std::getenv("DB_HOST") << ":"
        << std::getenv("DB_PORT") << "/"
        << std::getenv("DB_NAME");
    return oss.str();
}

// Safe: using configuration files (excluded from version control)
// config.example.h - committed to version control
#ifndef CONFIG_H
#define CONFIG_H
// Set these environment variables or create config.h from this template
// #define API_KEY "your_api_key_here"
// #define SECRET_TOKEN "your_secret_token_here"
#endif

// config.h - added to .gitignore
#ifndef CONFIG_H
#define CONFIG_H
#define API_KEY "actual_key_value"  // actual value, not committed
#define SECRET_TOKEN "actual_token"
#endif

// Safe: using a configuration class to load from external sources
class ConfigLoader {
    std::map<std::string, std::string> config;
public:
    void loadFromFile(const std::string& filename) {
        std::ifstream file(filename);
        std::string line;
        while (std::getline(file, line)) {
            auto pos = line.find('=');
            if (pos != std::string::npos) {
                std::string key = line.substr(0, pos);
                std::string value = line.substr(pos + 1);
                config[key] = value;
            }
        }
    }

    std::string get(const std::string& key) const {
        auto it = config.find(key);
        if (it != config.end()) return it->second;
        throw std::runtime_error("Config key not found: " + key);
    }
};

// Safe: using a key derivation function (KDF)
class SecureKeyManager {
public:
    // derive a key from the master password, which is obtained from an environment variable
    static std::vector<uint8_t> deriveKey(const std::string& purpose) {
        const char* masterPassword = std::getenv("MASTER_PASSWORD");
        if (!masterPassword) {
            throw std::runtime_error("MASTER_PASSWORD not set");
        }
        // derive the key using PBKDF2, scrypt, or Argon2
        return pbkdf2(masterPassword, purpose, 100000);
    }
};
```

**Protective measures**:
- Use environment variables or configuration management systems to store sensitive information
- Provide example configuration files (.example) and exclude actual configuration
- Use .gitignore to exclude sensitive files
- Implement pre-commit checks to prevent sensitive information from being committed
- Use secret management services (such as AWS Secrets Manager, HashiCorp Vault)
- Rotate keys and tokens periodically
- Use key derivation functions instead of hardcoded keys

---

### CWD-1288 Sensitive Information Improperly Handled Before Storage or Transmission
Sensitive information is not subject to proper encryption, encoding, or masking before storage or transmission.

**Trigger conditions**:
- Passwords stored in plaintext
- Sensitive information transmitted without encryption (HTTP instead of HTTPS)
- Sensitive fields using reversible encoding (Base64) instead of encryption
- Encryption using weak keys or deprecated algorithms (DES, MD5)
- Credit card numbers not stored in accordance with PCI-DSS requirements
- Using ECB mode encryption

**Analysis method**:
1. Identify all storage and transmission points of sensitive information
2. Check whether storage uses encryption or hashing
3. Verify whether transmission uses TLS/SSL
4. Check encryption algorithms and key management
5. Verify compliance with industry standards (such as PCI-DSS)
6. Check whether a secure random number generator is used

**Typical vulnerability patterns**:
```cpp
// Dangerous: password stored in plaintext
void saveUser(const std::string& username, const std::string& password) {
    std::ofstream file("users.txt", std::ios::app);
    file << username << ":" << password << std::endl;
    // password stored in plaintext
}

// Dangerous: using a weak hash algorithm (MD5)
std::string hashPassword(const std::string& password) {
    unsigned char digest[MD5_DIGEST_LENGTH];
    MD5(reinterpret_cast<const unsigned char*>(password.c_str()),
        password.length(), digest);
    // MD5 has been broken and is insecure
    return toHexString(digest, MD5_DIGEST_LENGTH);
}

// Dangerous: using Base64 encoding instead of encryption
std::string "encryptPassword"(const std::string& password) {
    return base64_encode(password);  // Base64 is encoding, not encryption!
}

// Dangerous: ECB mode encryption (insecure)
std::vector<uint8_t> encryptData(const std::vector<uint8_t>& data,
                                  const uint8_t* key) {
    AES_KEY aesKey;
    AES_set_encrypt_key(key, 128, &aesKey);

    std::vector<uint8_t> encrypted(data.size());
    // ECB mode: identical plaintext produces identical ciphertext, insecure
    for (size_t i = 0; i < data.size(); i += AES_BLOCK_SIZE) {
        AES_encrypt(&data[i], &encrypted[i], &aesKey);
    }
    return encrypted;
}

// Dangerous: using a weak random number generator
int generateSessionId() {
    srand(time(nullptr));  // insecure random number generator
    return rand();
}

// Dangerous: transmitting sensitive information in plaintext
void sendCreditCard(const std::string& cardNumber) {
    // sent over HTTP
    httpClient.post("http://api.example.com/payment", cardNumber);
}

// Safe: storing passwords with a strong hash algorithm (bcrypt)
#include <bcrypt/BCrypt.hpp>

void saveUser(const std::string& username, const std::string& password) {
    // hash the password using bcrypt
    std::string hashedPassword = BCrypt::generateHash(password);

    std::ofstream file("users.txt", std::ios::app);
    file << username << ":" << hashedPassword << std::endl;
}

bool verifyPassword(const std::string& password,
                   const std::string& hashedPassword) {
    return BCrypt::validatePassword(password, hashedPassword);
}

// Safe: encrypting with AES-GCM mode
#include <openssl/evp.h>

std::vector<uint8_t> encryptAES_GCM(const std::vector<uint8_t>& plaintext,
                                     const uint8_t* key,
                                     const uint8_t* iv) {
    EVP_CIPHER_CTX* ctx = EVP_CIPHER_CTX_new();
    std::vector<uint8_t> ciphertext(plaintext.size() + EVP_MAX_BLOCK_LENGTH);
    std::vector<uint8_t> tag(16);

    int len, ciphertext_len;

    // initialize the encryption operation (AES-256-GCM)
    EVP_EncryptInit_ex(ctx, EVP_aes_256_gcm(), nullptr, key, iv);

    // encrypt the data
    EVP_EncryptUpdate(ctx, ciphertext.data(), &len,
                     plaintext.data(), plaintext.size());
    ciphertext_len = len;

    // finalize encryption
    EVP_EncryptFinal_ex(ctx, ciphertext.data() + len, &len);
    ciphertext_len += len;

    // obtain the authentication tag
    EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_GET_TAG, 16, tag.data());

    EVP_CIPHER_CTX_free(ctx);

    ciphertext.resize(ciphertext_len);
    // append the authentication tag
    ciphertext.insert(ciphertext.end(), tag.begin(), tag.end());

    return ciphertext;
}

// Safe: using a cryptographic random number generator
#include <random>

std::string generateSecureSessionId() {
    std::random_device rd;
    std::mt19937_64 gen(rd());
    std::uniform_int_distribution<uint64_t> dis;

    uint64_t sessionId = dis(gen);
    return std::to_string(sessionId);
}

// Safer: using the random number generation of a crypto library
std::vector<uint8_t> generateSecureRandom(size_t length) {
    std::vector<uint8_t> buffer(length);
    if (RAND_bytes(buffer.data(), length) != 1) {
        throw std::runtime_error("Failed to generate secure random");
    }
    return buffer;
}

// Safe: transmitting sensitive information over HTTPS
void sendCreditCard(const std::string& cardNumber) {
    // use HTTPS and certificate validation
    httpsClient.setVerifyPeer(true);
    httpsClient.setCACertPath("/etc/ssl/certs/ca-bundle.crt");
    httpsClient.post("https://api.example.com/payment", cardNumber);
}

// Safe: tokenizing credit card numbers
class PaymentTokenizer {
public:
    std::string tokenize(const std::string& cardNumber) {
        // send the card number to the tokenization service
        // return an irreversible token
        std::string token = tokenizationService.createToken(cardNumber);

        // store the token rather than the actual card number
        database.execute("INSERT INTO payments (card_token) VALUES (?)", token);

        return token;
    }
};
```

**Protective measures**:
- Store passwords using strong hash algorithms (BCrypt, Argon2, scrypt)
- Store sensitive information using strong encryption algorithms (AES-256-GCM)
- Use TLS 1.2+ for transmission
- Comply with industry security standards (GDPR, PCI-DSS, HIPAA)
- Implement a key management system (KMS)
- Rotate encryption keys periodically
- Use a cryptographic random number generator
- Avoid ECB mode; prefer GCM or CBC mode

---

### CWD-1289 Sensitive Information Not Cleaned Up After Use
Sensitive information remains in memory longer than necessary, posing a disclosure risk. This is a high-risk issue specific to C++.

**Trigger conditions**:
- Password strings not zeroized after use
- Sensitive buffers not cleaned before reuse
- Temporary files containing sensitive information not deleted
- Core dumps containing sensitive memory data
- Allocated sensitive memory not released and zeroized in a timely manner
- std::string destruction does not guarantee zeroization
- Compiler optimizations may remove memset zeroization

**Analysis method**:
1. Identify all memory usage of sensitive information
2. Check the cleanup operations after sensitive data use
3. Verify the lifecycle management of temporary files
4. Check for memory dump risks
5. Trace the release and cleanup paths of sensitive data
6. Verify whether memset/SecureZeroMemory is removed by compiler optimization

**Typical vulnerability patterns**:
```cpp
// Dangerous: std::string passwords cannot be securely cleaned
void authenticate(const std::string& password) {
    bool authenticated = checkPassword(password);
    // when the password string is destroyed, the data may still be on the heap
    // and std::string does not guarantee memory zeroization
}

// Dangerous: character arrays not zeroized after use
void processPassword(const char* password) {
    char buffer[256];
    strcpy(buffer, password);

    // process the password...
    authenticate(buffer);

    // buffer is not zeroized; the password remains on the stack
}

// Dangerous: dynamic allocation not zeroized
void processCreditCard(const std::string& cardNumber) {
    char* card = new char[cardNumber.size() + 1];
    strcpy(card, cardNumber.c_str());

    // process the credit card number...

    delete[] card;  // memory released but not zeroized
}

// Dangerous: memset may be removed by compiler optimization
void insecureClear(char* buffer, size_t size) {
    // process sensitive data...

    memset(buffer, 0, size);  // the compiler may optimize this line away
    // because buffer is not read afterward
}

// Dangerous: temporary file not deleted
void processSensitiveData(const std::string& data) {
    std::ofstream tmpFile("/tmp/sensitive_data.txt");
    tmpFile << data;
    tmpFile.close();
    // temporary file not deleted; sensitive information remains
}

// Dangerous: core dump containing sensitive information
void handleCrash() {
    char apiKey[128];
    loadApiKey(apiKey);

    // when the program crashes, apiKey will be in the core dump
}

// Safe: using a SecureString class for automatic cleanup
class SecureString {
private:
    char* data;
    size_t length;

public:
    SecureString(const std::string& str) {
        length = str.length();
        data = new char[length + 1];
        memcpy(data, str.c_str(), length + 1);
    }

    ~SecureString() {
        // explicitly zeroize memory
        #ifdef _WIN32
        SecureZeroMemory(data, length);
        #else
        explicit_bzero(data, length);  // will not be optimized away
        #endif
        delete[] data;
    }

    // copying is prohibited
    SecureString(const SecureString&) = delete;
    SecureString& operator=(const SecureString&) = delete;

    const char* c_str() const { return data; }
    size_t size() const { return length; }
};

// Safe: using RAII and explicit_bzero
void authenticate(const std::string& password) {
    SecureString securePass(password);
    bool authenticated = checkPassword(securePass.c_str());
    // securePass is automatically zeroized on destruction
}

// Safe: manually zeroizing the stack buffer
void processPassword(const char* password) {
    char buffer[256];
    strcpy(buffer, password);

    // process the password...
    authenticate(buffer);

    // explicit zeroization (will not be optimized away)
    #ifdef _WIN32
    SecureZeroMemory(buffer, sizeof(buffer));
    #else
    explicit_bzero(buffer, sizeof(buffer));
    #endif
}

// Safe: using smart pointers and custom deleters
void processCreditCard(const std::string& cardNumber) {
    auto deleter = [](char* p) {
        if (p) {
            size_t len = strlen(p);
            explicit_bzero(p, len);
            delete[] p;
        }
    };

    std::unique_ptr<char[], decltype(deleter)> card(
        new char[cardNumber.size() + 1], deleter);
    strcpy(card.get(), cardNumber.c_str());

    // process the credit card number...

    // card is automatically zeroized and released on destruction
}

// Safe: using volatile to prevent optimization
void secureClear(volatile char* buffer, size_t size) {
    volatile char* p = buffer;
    while (size--) {
        *p++ = 0;
    }
}

// Or use C11's memset_s (if available)
void secureClearC11(char* buffer, size_t size) {
    #ifdef __STDC_LIB_EXT1__
    memset_s(buffer, size, 0, size);
    #else
    explicit_bzero(buffer, size);
    #endif
}

// Safe: RAII automatic temporary file deletion
class SecureTempFile {
    std::string filepath;
    std::ofstream file;
public:
    SecureTempFile(const std::string& path) : filepath(path) {
        file.open(path, std::ios::binary | std::ios::out);
        // set file permissions
        #ifndef _WIN32
        chmod(path.c_str(), S_IRUSR | S_IWUSR);
        #endif
    }

    ~SecureTempFile() {
        file.close();
        // overwrite the file contents, then delete
        overwriteFile(filepath);
        std::remove(filepath.c_str());
    }

    std::ofstream& get() { return file; }

private:
    void overwriteFile(const std::string& path) {
        std::ofstream f(path, std::ios::binary | std::ios::out);
        f.seekp(0, std::ios::end);
        size_t fileSize = f.tellp();
        f.seekp(0);

        std::vector<char> zeros(fileSize, 0);
        f.write(zeros.data(), fileSize);
    }
};

// Safe: disabling core dumps
void disableCoreDump() {
    #ifndef _WIN32
    struct rlimit rl;
    rl.rlim_cur = 0;
    rl.rlim_max = 0;
    setrlimit(RLIMIT_CORE, &rl);
    #endif
}

// Safe: using mlock to prevent sensitive memory from being swapped to disk
class SecureMemory {
    void* ptr;
    size_t size;
public:
    SecureMemory(size_t s) : size(s) {
        ptr = malloc(size);
        if (!ptr) throw std::bad_alloc();

        #ifndef _WIN32
        // lock the memory to prevent swapping to disk
        if (mlock(ptr, size) != 0) {
            free(ptr);
            throw std::runtime_error("Failed to lock memory");
        }
        #else
        VirtualLock(ptr, size);
        #endif
    }

    ~SecureMemory() {
        // zeroize memory
        explicit_bzero(ptr, size);

        #ifndef _WIN32
        munlock(ptr, size);
        #else
        VirtualUnlock(ptr, size);
        #endif

        free(ptr);
    }

    void* get() { return ptr; }
};
```

**Protective measures**:
- Use a SecureString or custom RAII class to manage sensitive data
- Use explicit_bzero/SecureZeroMemory instead of memset for zeroization
- Use smart pointers with custom deleters for automatic zeroization
- Clean up sensitive data immediately when it is no longer used
- Use RAII for automatic deletion of temporary files
- Use mlock to prevent sensitive memory from being swapped to disk
- Disable core dumps or encrypt core dumps
- Avoid using std::string to store passwords; use char[] or SecureString
- Use volatile or compiler-specific functions to prevent optimization from removing zeroization

---

### CWD-1292 File Descriptor and Resource Leaks
Resources such as file descriptors and Socket handles are not properly closed, which may lead to information disclosure.

**Trigger conditions**:
- Files not closed after opening
- Socket connections not closed in a timely manner
- Temporary file descriptor leaks
- Resources not cleaned up on error paths
- Exceptions causing resources not to be closed
- RAII not used to manage resources

**Analysis method**:
1. Identify all file and Socket operations
2. Trace the pairing of resource allocation and release
3. Check resource cleanup on all execution paths
4. Verify resource release during exception handling
5. Check whether resource leak monitoring exists
6. Verify whether RAII patterns are used

**Typical vulnerability patterns**:
```cpp
// Dangerous: file not closed
void readSensitiveFile(const char* path) {
    FILE* file = fopen(path, "r");
    char buffer[1024];
    fread(buffer, 1, sizeof(buffer), file);

    processData(buffer);
    // file is not closed; the file descriptor leaks
}

// Dangerous: exception causing resource leaks
void processFile(const std::string& path) {
    std::ifstream file(path);
    std::string data;
    file >> data;

    parseData(data);  // may throw an exception

    file.close();  // not executed on exception
}

// Dangerous: Socket not closed
void sendData(const std::string& data) {
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    connect(sock, ...);
    send(sock, data.c_str(), data.length(), 0);
    // sock is not closed
}

// Dangerous: early return causing resource leaks
void authenticateUser(const std::string& username, const std::string& password) {
    FILE* credFile = fopen("/etc/credentials", "r");

    char storedUser[256], storedPass[256];
    fscanf(credFile, "%s %s", storedUser, storedPass);

    if (strcmp(username.c_str(), storedUser) != 0) {
        return;  // credFile is not closed
    }

    // verify the password...
    fclose(credFile);
}

// Dangerous: conditional branches causing resource leaks
void processRequest(bool condition) {
    int* buffer = new int[1024];

    if (condition) {
        // processing logic...
        return;  // buffer is not released
    }

    delete[] buffer;
}

// Safe: using RAII (std::ifstream closes automatically)
void readSensitiveFile(const std::string& path) {
    std::ifstream file(path);
    if (!file) {
        throw std::runtime_error("Failed to open file");
    }

    std::string data;
    std::getline(file, data);

    processData(data);
    // file is automatically closed on destruction
}

// Safe: using unique_ptr to manage FILE*
struct FileCloser {
    void operator()(FILE* f) const {
        if (f) fclose(f);
    }
};

void readFile(const char* path) {
    std::unique_ptr<FILE, FileCloser> file(fopen(path, "r"));
    if (!file) {
        throw std::runtime_error("Failed to open file");
    }

    char buffer[1024];
    fread(buffer, 1, sizeof(buffer), file.get());

    processData(buffer);
    // file is automatically closed
}

// Safe: Socket RAII wrapper
class Socket {
    int fd;
public:
    Socket(int domain, int type, int protocol) {
        fd = socket(domain, type, protocol);
        if (fd < 0) {
            throw std::runtime_error("Failed to create socket");
        }
    }

    ~Socket() {
        if (fd >= 0) {
            close(fd);
        }
    }

    // copying is prohibited
    Socket(const Socket&) = delete;
    Socket& operator=(const Socket&) = delete;

    // move is supported
    Socket(Socket&& other) noexcept : fd(other.fd) {
        other.fd = -1;
    }

    int get() const { return fd; }
};

void sendData(const std::string& data) {
    Socket sock(AF_INET, SOCK_STREAM, 0);

    // connect and send...
    connect(sock.get(), ...);
    send(sock.get(), data.c_str(), data.length(), 0);

    // sock is automatically closed on destruction
}

// Safe: using shared_ptr to manage dynamic memory
void processRequest(bool condition) {
    auto buffer = std::make_unique<int[]>(1024);

    if (condition) {
        // processing logic...
        return;  // buffer is automatically released
    }

    // buffer is automatically released
}

// Safe: using std::vector instead of raw arrays
void processData() {
    std::vector<int> buffer(1024);

    // use buffer...

    // memory is automatically managed
}

// Safe: complex resources use an RAII class
class DatabaseConnection {
    void* conn;
public:
    DatabaseConnection(const std::string& connString) {
        conn = connectToDatabase(connString);
        if (!conn) {
            throw std::runtime_error("Failed to connect");
        }
    }

    ~DatabaseConnection() {
        if (conn) {
            disconnectDatabase(conn);
            clearSensitiveData();
        }
    }

    void execute(const std::string& query) {
        executeQuery(conn, query);
    }

private:
    void clearSensitiveData() {
        // clean up sensitive information in the connection
    }
};
```

**Protective measures**:
- Always use RAII to manage resources (files, Sockets, memory)
- Use std::ifstream/ofstream instead of FILE*
- Use std::unique_ptr/shared_ptr to manage dynamic memory
- Use std::vector instead of raw arrays
- Create RAII wrapper classes for non-standard resources
- Implement resource leak detection tools (Valgrind, AddressSanitizer)
- Limit the number of file descriptors open simultaneously
- Audit resource management in the code periodically

---

### CWD-1286 Sensitive Information in Persistent Cookies
(This part is related to web applications; C++ backends should take note)

**Trigger conditions**:
- Set-Cookie in HTTP response headers containing passwords or credentials
- Cookies containing session tokens without HttpOnly and Secure set
- Cookies set with excessively long expiration times
- Cookies without the SameSite attribute set

**Typical vulnerability patterns**:
```cpp
// Dangerous: Cookie containing sensitive information
void setCookie(HttpResponse& response, const std::string& username,
               const std::string& password) {
    std::ostringstream cookie;
    cookie << "Set-Cookie: user=" << username << ":" << password
           << "; Max-Age=86400";
    response.addHeader(cookie.str());
}

// Dangerous: Cookie without secure attributes
void setSessionCookie(HttpResponse& response, const std::string& sessionId) {
    response.addHeader("Set-Cookie: SESSIONID=" + sessionId);
    // missing HttpOnly, Secure, SameSite
}

// Safe: storing only the session ID, with secure attributes set
void setSecureCookie(HttpResponse& response, const std::string& sessionId) {
    std::ostringstream cookie;
    cookie << "Set-Cookie: SESSIONID=" << sessionId
           << "; HttpOnly; Secure; SameSite=Strict; Max-Age=3600; Path=/";
    response.addHeader(cookie.str());
}
```

**Protective measures**:
- Store only the session identifier in the Cookie, not sensitive information
- Set HttpOnly to prevent XSS from accessing the Cookie
- Set Secure to ensure the Cookie is transmitted only over HTTPS
- Set SameSite to prevent CSRF attacks
- Set a reasonable expiration time to avoid permanent cookies
- Rotate session tokens periodically

---

### CWD-1279 Sensitive Information Exposed Through Process Invocation
When invoking external processes, sensitive information is leaked through command-line arguments or environment variables.

**Trigger conditions**:
- Passwords passed through command-line arguments
- Sensitive information passed to untrusted processes through environment variables
- Command-line arguments visible in process information (such as /proc)
- Using system() to execute commands containing sensitive information

**Typical vulnerability patterns**:
```cpp
// Dangerous: password in command-line arguments
void backupDatabase(const std::string& password) {
    std::string cmd = "mysqldump -u root -p" + password + " mydb > backup.sql";
    system(cmd.c_str());
    // ps aux can see the full command line, including the password
}

// Dangerous: passing API keys through environment variables
void callExternalService(const std::string& apiKey) {
    setenv("API_KEY", apiKey.c_str(), 1);
    system("./external_script.sh");
    // other processes may read the environment variable
}

// Dangerous: command injection and sensitive information disclosure
void processFile(const std::string& filename, const std::string& secret) {
    std::string cmd = "convert " + filename + " -watermark " + secret + " output.jpg";
    system(cmd.c_str());  // command injection risk + sensitive information exposure
}

// Safe: passing the password through a pipe
void backupDatabase(const std::string& password) {
    FILE* pipe = popen("mysqldump -u root -p mydb", "w");
    if (pipe) {
        fprintf(pipe, "%s\n", password.c_str());
        pclose(pipe);
    }
}

// Safe: using a configuration file instead of command-line arguments
void backupDatabase(const std::string& password) {
    // create a temporary configuration file
    SecureTempFile configFile("/tmp/.mysql_config");
    configFile.get() << "[client]\n";
    configFile.get() << "password=" << password << "\n";
    configFile.get().close();

    // use the configuration file
    std::string cmd = "mysqldump --defaults-file=/tmp/.mysql_config mydb > backup.sql";
    system(cmd.c_str());

    // configFile is automatically deleted on destruction
}

// Safe: using fork/exec instead of system
void executeSecurely(const std::vector<std::string>& args) {
    pid_t pid = fork();
    if (pid == 0) {
        // child process
        std::vector<char*> argv;
        for (const auto& arg : args) {
            argv.push_back(const_cast<char*>(arg.c_str()));
        }
        argv.push_back(nullptr);

        execvp(argv[0], argv.data());
        exit(1);
    } else if (pid > 0) {
        // parent process
        int status;
        waitpid(pid, &status, 0);
    }
}

// Safe: cleaning up environment variables
void callExternalService(const std::string& apiKey) {
    setenv("API_KEY", apiKey.c_str(), 1);
    system("./external_script.sh");
    unsetenv("API_KEY");  // clean up immediately
}

// Safe: using inter-process communication instead of environment variables
void secureIPC(const std::string& secret) {
    int pipefd[2];
    pipe(pipefd);

    pid_t pid = fork();
    if (pid == 0) {
        // child process
        close(pipefd[1]);  // close the write end

        char buffer[256];
        read(pipefd[0], buffer, sizeof(buffer));

        // use secret...
        explicit_bzero(buffer, sizeof(buffer));

        close(pipefd[0]);
        exit(0);
    } else {
        // parent process
        close(pipefd[0]);  // close the read end

        write(pipefd[1], secret.c_str(), secret.length());
        close(pipefd[1]);

        waitpid(pid, nullptr, 0);
    }
}
```

**Protective measures**:
- Avoid passing sensitive information through command-line arguments
- Use pipes, named pipes, or Unix domain sockets to pass sensitive data
- Clean up sensitive information in environment variables immediately after the process starts
- Use fork/exec instead of system to avoid shell injection
- Use temporary configuration files (deleted after use)
- Restrict access to process information

---

## Code Analysis Perspectives

### Data Flow Analysis
- **Sensitive source identification**: identify all locations where sensitive information is generated (cin, getenv, file reads)
- **Taint tracing**: trace from sensitive sources to all possible disclosure points
- **Sink analysis**: identify output sinks such as cout, file output, and network sends
- **Cleanup verification**: verify whether sensitive data is correctly cleaned up after use (explicit_bzero)
- **Pointer propagation**: trace the passing paths of pointers and references
- **Copy analysis**: identify data copies caused by copy construction and assignment operations

### Lifecycle Analysis
- **Allocation stage**: how sensitive information is allocated (stack/heap/static)
- **Usage stage**: how sensitive information flows through and is processed in the system
- **Storage stage**: how sensitive information is stored (memory/files/database)
- **Transmission stage**: how sensitive information is transmitted between different components
- **Destruction stage**: how sensitive information is zeroized and released
- **Exception paths**: resource cleanup under exceptional conditions

### Memory Safety Analysis
- **Stack overflow**: check the boundaries of fixed-size buffers
- **Heap overflow**: check the boundary checks of dynamic allocations
- **UAF**: check for use-after-free
- **Memory leak**: check for unreleased sensitive memory
- **Double free**: check for issues caused by repeated release

### Security Control Analysis
- **Encryption protection**: verify storage and transmission encryption
- **Masking**: verify log and response masking
- **Access control**: verify access permissions for sensitive information
- **Cleanup mechanism**: verify resource release and data cleanup
- **RAII guarantee**: verify that RAII is used to ensure resource cleanup

---

## Typical Trigger Conditions

| Disclosure type | High-frequency trigger conditions |
|---------|-------------|
| Error message disclosure | Exceptions output to cout/cerr, stack traces printed |
| Debug code disclosure | Hardcoded keys, credentials in #define, DEBUG macros |
| Log disclosure | User input output directly, logs containing credentials |
| Source code disclosure | Hardcoded connection strings, header files not excluded |
| Improper storage/transmission | Passwords stored in plaintext, HTTP transmission, ECB mode encryption |
| Sensitive information not cleaned up | std::string passwords, memset removed by optimization, temporary files not deleted |
| Resource leaks | Files not closed, exceptions not handled, RAII not used |
| Process invocation disclosure | system() containing passwords, environment variable leaks |
| Memory residue | Core dumps, memory not locked, destructors not zeroizing |

---

## C++-specific Risk Points

### Memory Management Risks
- std::string does not guarantee zeroization of sensitive data on destruction
- Stack buffers not zeroized causing data residue
- Heap memory not zeroized after release
- Compiler optimizations may remove memset zeroization
- Core dumps may contain sensitive memory

### Compiler and Optimization
- -O2/-O3 optimizations may remove "useless" memset
- Inlining may cause sensitive data to propagate across functions
- RVO (return value optimization) may change the object lifecycle
- Register allocation may keep sensitive data in registers

### STL Container Risks
- Destruction of std::string and std::vector does not guarantee zeroization
- Old memory not zeroized when containers reallocate
- Shared pointers extend object lifecycles
- Iterator invalidation may lead to sensitive data access

### Multithreading Risks
- Sensitive data in thread-local storage
- Sensitive data shared between threads without protection
- Race conditions leading to sensitive data disclosure

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + disclosure type]

## Sensitive Information and Disclosure Points
- Sensitive information type: [password/key/personal information, etc.]
- Generation location: [file:line] [function name]
- Disclosure point: [cout/log/file/network, etc.]
- Data flow path: [detailed data flow tracing]
- Memory state: [stack/heap/static] [zeroized or not]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and sensitive information
2. Data flow tracing: the complete path from allocation to disclosure
3. Memory analysis: the residue of sensitive data in memory
4. Vulnerability description: specific information disclosure risk
5. Reasoning: why it leads to information disclosure

## Real Trigger Conditions
Input conditions, data flow paths, exploitability assessment, memory residue duration

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for attackers to obtain |
| Information sensitivity | High/Medium/Low | Degree of data sensitivity |
| Impact scope | High/Medium/Low | Account takeover/data breach/system intrusion |
| Compliance impact | High/Medium/Low | GDPR/PCI-DSS, etc. |
| Memory residue risk | High/Medium/Low | Core dump/memory scan risk |

## Fix Suggestions
Option 1 + code example + pros and cons
Recommendation: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points
```

---

## Not an "Execution Logic"

This document is for knowledge reference and structured guidance only; it does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in the context of specific business scenarios rather than perform mechanical matching.

---

## Typical False Positives

Should not be reported:
- Correct implementations using environment variables or key management systems
- Configuration files already excluded via .gitignore
- Logs with masking filtering implemented
- Sensitive data correctly cleaned up using SecureString or RAII
- Zeroization operations using explicit_bzero/SecureZeroMemory
- Cookies with HttpOnly and Secure attributes set
- Correct hash implementations using bcrypt/Argon2
- Correct encryption implementations using AES-GCM
- Correct implementations using smart pointers with custom deleters
- Information sharing only with trusted internal systems
- Masked example or test data
- Compliant data anonymization processing
- Sensitive memory locked with mlock
- Secure configurations with core dumps disabled

---

## Sensitive Information Identification Patterns

### Common Sensitive Information Types
- **Credentials**: password, passwd, pwd, secret, apiKey, accessToken, token, credential
- **Connection information**: connection_string, db_url, conn_str
- **Encryption keys**: private_key, public_key, signing_key, encryption_key, secret_key, aes_key
- **Personal information**: ssn, credit_card, passport, bank_account, email, phone, address
- **Configuration information**: config, setting, environment, db_host, db_user, db_pass
- **IP addresses**: ip, hostname, server, endpoint, url

### Sensitive Information Locations (C++-specific)
- String literals in source code
- const/constexpr constants in header files
- Preprocessor macro definitions (#define)
- Configuration files (.ini, .conf, .yaml)
- Environment variables
- Command-line arguments
- Log files
- Memory (stack, heap, static storage area)
- Core dump files
- Version control history

### C++-specific Detection Points
- std::string objects (insecure cleanup)
- char arrays (not zeroized)
- Dynamically allocated memory (new/delete)
- STL containers (vector, map, etc.)
- Smart pointers (shared_ptr, unique_ptr)
- Global/static variables
- Thread-local storage
- Lambda captures
- Function parameters (pass by value, pass by reference)
- Return values (RVO/NRVO)

---

## C++ Secure Coding Best Practices

### 1. Prefer RAII
```cpp
// Good: automatically manage resources
std::ifstream file("sensitive.dat");
SecureString password = getPassword();
```

### 2. Use Smart Pointers
```cpp
// Good: automatically release memory
auto data = std::make_unique<SensitiveData>();
```

### 3. Explicitly Zeroize Sensitive Data
```cpp
// Good: will not be optimized away
explicit_bzero(buffer, size);
SecureZeroMemory(buffer, size);
```

### 4. Avoid Using std::string to Store Passwords
```cpp
// Not good
std::string password = getUserPassword();

// Good
SecureString password = getUserPassword();
```

### 5. Use mlock to Lock Sensitive Memory
```cpp
char sensitiveData[256];
mlock(sensitiveData, sizeof(sensitiveData));
// use...
explicit_bzero(sensitiveData, sizeof(sensitiveData));
munlock(sensitiveData, sizeof(sensitiveData));
```

### 6. Disable Core Dumps
```cpp
struct rlimit rl;
rl.rlim_cur = 0;
rl.rlim_max = 0;
setrlimit(RLIMIT_CORE, &rl);
```

### 7. Use Compile Flags
```bash
# Enable security checks
g++ -D_FORTIFY_SOURCE=2 -fstack-protector-strong -pie -fPIE
# Enable the address sanitizer
g++ -fsanitize=address -g
```

---

**Document Version**: v1.0 | **Applicable Language**: C++ (C++11 and above)
