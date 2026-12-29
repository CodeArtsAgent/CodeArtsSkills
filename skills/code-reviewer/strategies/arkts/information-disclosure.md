<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# ArkTS Sensitive Information Analysis Guide

## Capability Goal

Based on sensitive information lifecycle and data-flow analysis, determine real information disclosure risks, identify reachable disclosure points, and distinguish legitimate data processing from malicious disclosure.

---

## Prerequisites

Obtain:
- Sensitive information types: password/secret/token/personal information/configuration information/debug information/HarmonyOS-specific sensitive data
- Data storage locations: memory/Preferences/RelationalStore/distributed data/logs/configuration files
- Transmission methods: HTTP/HTTPS/DataAbility/IPC/FA communication/Stage model communication
- Lifecycle: creation/use/storage/transmission/destruction
- Access control: permissions/encryption/masking/audit logs
- Data-flow paths: the complete chain from generation to destruction

---

## Analysis Process

### Step 1 — Identify Sensitive Information Generation Points
Locate the generation and storage of sensitive information:
- User input: passwords, mobile phone numbers, ID card numbers, device information
- Configuration information: AppKey, AppSecret, OAuth tokens, API keys
- System information: UDID, IMEI, MAC address, location information
- Debug information: hilog output, exception details, internal state
- Temporary data: buffers, caches, intermediate computation results
- HarmonyOS-specific: distributed device ID, Ability context information

### Step 2 — Trace Sensitive Information Data Flows
- Forward tracing: from sensitive information generation to all possible output locations
- Backward tracing: from logs/error messages/responses back to data sources
- Cross-boundary tracing: identify data passing across Ability, across FA/Stage, and across devices
- Transformation point tracing: record data format conversion, encoding, and decoding nodes

### Step 3 — Verify Protection Mechanisms
- Encryption protection: network transmission encryption, storage encryption (HUKS)
- Masking: log masking, response masking, display masking
- Access control: permission verification, principle of least privilege
- Cleanup mechanisms: memory zeroing, Preferences cleanup, database cleanup
- Security configuration: no password echo, hidden sensitive configuration

### Step 4 — Determine Real Disclosure Risk
- Reachability: whether the disclosure point can be accessed externally
- Exposure scope: the completeness and sensitivity of the disclosed data
- Exploitability: whether an attacker can obtain the disclosed information
- Impact assessment: the potential harm after disclosure

---

## Risk Pattern Classification

### CWD-1275 Sensitive Information in Error Messages
The application exposes sensitive information in error messages, such as debug information, internal paths, and database details.

**Trigger conditions**:
- Exception stack traces are returned directly to the user
- Error messages contain file paths, line numbers, or system information
- RelationalStore error messages expose table structures and field names
- System error messages contain device information and version numbers
- Error handling does not distinguish between development and production environments

**Analysis method**:
1. Identify all exception handling and error response locations
2. Check whether exception information is output directly to the user interface
3. Verify whether an error message masking mechanism exists
4. Distinguish error handling logic between development and production environments

**Typical vulnerability patterns**:
```typescript
// Dangerous: exposing the exception stack directly to the user
import promptAction from '@ohos.promptAction';

try {
  // database operation
  rdbStore.executeSql(sql);
} catch (err) {
  // display the full error information directly
  promptAction.showToast({
    message: `Error: ${err.message}\nStack: ${err.stack}`
  });
}

// Dangerous: network request errors expose detailed information
httpRequest.request(url, (err, data) => {
  if (err) {
    // exposes internal URL, parameters, etc.
    console.error(`Request failed: ${url}, error: ${JSON.stringify(err)}`);
    this.errorMsg = `Network error: ${err.code} - ${err.data}`;
  }
});

// Safe: unified error handling
class ErrorHandler {
  static handle(err: BusinessError, context: string): string {
    // log details to a file
    hilog.error(0x0000, 'ErrorHandler', `${context}: ${err.message}`);

    // return a user-friendly generic message
    return 'Operation failed, please try again later';
  }
}

try {
  rdbStore.executeSql(sql);
} catch (err) {
  let userMsg = ErrorHandler.handle(err as BusinessError, 'database operation');
  promptAction.showToast({ message: userMsg });
}
```

**Protective measures**:
- Implement a unified exception handling mechanism that does not expose internal information to users
- Disable detailed error output in production and log it to hilog
- Use generic error messages and record specific information only in log files
- Classify error messages to distinguish user errors from system errors
- Implement error message masking rules

---

### CWD-1276 Sensitive Information Inserted in Debug Code
Sensitive information is hard-coded in debug or test code, leading to information disclosure.

**Trigger conditions**:
- AppKey, AppSecret, or OAuth tokens are hard-coded in source code
- Comments contain test account passwords
- hilog output contains sensitive data
- Test data uses real credentials
- config.json or module.json5 contains sensitive configuration

**Analysis method**:
1. Search for common sensitive information keywords: password, secret, token, appKey, appSecret
2. Check whether string constants in the code contain sensitive information
3. Verify whether debug code has not been removed
4. Check configuration files and test files

**Typical vulnerability patterns**:
```typescript
// Dangerous: hard-coded AppKey and AppSecret
export class ApiConfig {
  static readonly APP_KEY = 'a1b2c3d4e5f6g7h8';
  static readonly APP_SECRET = 'sk_live_1234567890abcdef';
  static readonly API_URL = 'https://api.example.com';
}

// Dangerous: sensitive information in comments
// TODO: test account user: admin, pass: admin@123
// production AppSecret: sk_prod_xyz789abc456def

// Dangerous: hilog output of sensitive information
hilog.info(0x0000, 'Login', `User login: ${username}, password: ${password}`);
hilog.debug(0x0000, 'API', `Request Token: ${authToken}`);

// Dangerous: hard-coded key in Preferences
const preferences = await dataPreferences.getPreferences(context, 'myStore');
await preferences.put('encryption_key', 'hardcoded_key_12345');

// Safe: use environment variables or encrypted storage
import { EnvironmentVariable } from '@ohos.application.EnvironmentVariable';

export class ApiConfig {
  static getAppKey(): string {
    return EnvironmentVariable.getSync('APP_KEY') || '';
  }

  static getAppSecret(): string {
    // get the key from HUKS
    return HuksManager.getSecret('APP_SECRET');
  }
}

// Safe: do not log sensitive information
hilog.info(0x0000, 'Login', `User ${username} logged in successfully`);
// passwords are not logged

// Safe: use HUKS to store keys
import huks from '@ohos.security.huks';

async function storeSecretKey(alias: string, key: Uint8Array) {
  const options = {
    properties: [
      { tag: huks.HuksTag.HUKS_TAG_ALGORITHM, value: huks.HuksKeyAlg.HUKS_ALG_AES },
      { tag: huks.HuksTag.HUKS_TAG_KEY_SIZE, value: huks.HuksKeySize.HUKS_AES_KEY_SIZE_256 }
    ],
    inData: key
  };
  await huks.importKeyItem(alias, options);
}
```

**Protective measures**:
- Store sensitive information using environment variables or a HUKS key management system
- Use .gitignore to exclude files containing sensitive information
- Implement pre-commit checks to block sensitive information from being committed
- Use secret scanning tools to detect sensitive information in code
- Use placeholders or sample data instead of real credentials
- Periodically audit hilog log output

---

### CWD-1277 Sensitive Information in Serializable Classes
Serializable classes contain sensitive fields, causing sensitive information to be serialized for transmission or storage.

**Trigger conditions**:
- Serialized objects contain passwords, keys, or tokens
- Preferences store objects containing sensitive information
- Sensitive data is passed between FAs
- Distributed data synchronization contains sensitive information
- Want parameters contain unencrypted sensitive data

**Analysis method**:
1. Identify all serialized objects and data passing
2. Check whether fields in classes contain sensitive information
3. Verify how serialized data is stored and transmitted
4. Check data carriers such as Want and AbilityResult

**Typical vulnerability patterns**:
```typescript
// Dangerous: user object containing sensitive information serialized directly
interface User {
  username: string;
  password: string;      // sensitive information
  creditCard: string;    // sensitive information
  sessionToken: string;  // sensitive information
}

// stored directly to Preferences
const user: User = {
  username: 'john',
  password: 'password123',
  creditCard: '1234-5678-9012-3456',
  sessionToken: 'token_abc123'
};
await preferences.put('current_user', JSON.stringify(user));

// Dangerous: passing sensitive information via Want
let want: Want = {
  bundleName: 'com.example.app',
  abilityName: 'MainAbility',
  parameters: {
    password: userPassword,
    apiKey: 'sk-1234567890'
  }
};
await context.startAbility(want);

// Dangerous: distributed data containing sensitive information
const kvStore = await distributedKVStore.getKVStore('user_store', {
  createIfMissing: true,
  encrypt: false,  // unencrypted
  autoSync: true   // automatically synced to other devices
});
await kvStore.put('user_credentials', JSON.stringify({
  username: 'admin',
  password: 'admin123'
}));

// Safe: separate sensitive and non-sensitive data
interface UserPublic {
  username: string;
  nickname: string;
  avatar: string;
}

interface UserPrivate {
  passwordHash: string;  // store the hash instead of plaintext
  sessionToken: string;
}

// store only public information to Preferences
await preferences.put('user_public', JSON.stringify(userPublic));

// store sensitive information after encryption
const encryptedPrivate = await encryptData(JSON.stringify(userPrivate));
await preferences.put('user_private_encrypted', encryptedPrivate);

// Safe: use encryption or tokens when passing via Want
let want: Want = {
  bundleName: 'com.example.app',
  abilityName: 'MainAbility',
  parameters: {
    userToken: generateTempToken(),  // temporary token
    timestamp: Date.now()
  }
};

// Safe: distributed data encryption
const kvStore = await distributedKVStore.getKVStore('user_store', {
  createIfMissing: true,
  encrypt: true,  // enable encryption
  autoSync: false // sensitive data is not synchronized automatically
});
```

**Protective measures**:
- Separate sensitive and non-sensitive data to avoid mixed storage
- Encrypt sensitive data before serialization
- Use HUKS for key management and data encryption
- Avoid passing sensitive raw data in FA/Ability communication
- Enable encryption for distributed data and do not auto-sync sensitive data
- Use temporary tokens instead of long-term credentials

---

### CWD-1278 Sensitive Information in Caches
The caching mechanism stores sensitive information, creating information disclosure risk.

**Trigger conditions**:
- HTTP response headers cache sensitive information
- The Image component caches sensitive images
- The Web component caches pages containing sensitive data
- Preferences cache unencrypted sensitive information
- In-memory caches contain user credentials

**Analysis method**:
1. Identify all caching mechanisms: Preferences, file cache, in-memory cache, Web cache
2. Check whether cached data content contains sensitive information
3. Verify whether cached data is encrypted
4. Check the cache cleanup mechanism

**Typical vulnerability patterns**:
```typescript
// Dangerous: sensitive information cached to Preferences
import dataPreferences from '@ohos.data.preferences';

const preferences = await dataPreferences.getPreferences(context, 'userCache');
await preferences.put('user_password', password);
await preferences.put('credit_card', cardNumber);

// Dangerous: Web component caches sensitive pages
@Component
struct WebPage {
  controller: WebviewController = new webview.WebviewController();

  build() {
    Web({
      src: 'https://bank.example.com/account',
      controller: this.controller
    })
    .cacheMode(CacheMode.Default) // default cache, may cache sensitive information
  }
}

// Dangerous: Image caches sensitive images
Image('https://api.example.com/user/id-card.jpg')
  .syncLoad(false)  // will be cached locally

// Dangerous: global variables cache sensitive information
class GlobalCache {
  static userPassword: string = '';
  static apiToken: string = '';
  static sessionData: object = {};
}

// Safe: cache sensitive information after encryption
import cryptoFramework from '@ohos.security.cryptoFramework';

class SecureCache {
  private static async encrypt(data: string): Promise<string> {
    // encrypt using a HUKS key
    const cipher = cryptoFramework.createCipher('AES256|GCM|PKCS7');
    // ... encryption implementation
    return encryptedData;
  }

  static async put(key: string, value: string) {
    const encrypted = await this.encrypt(value);
    await preferences.put(key, encrypted);
  }
}

// Safe: disable caching of sensitive pages in the Web component
@Component
struct SecureWebPage {
  controller: WebviewController = new webview.WebviewController();

  build() {
    Web({
      src: 'https://bank.example.com/account',
      controller: this.controller
    })
    .cacheMode(CacheMode.None)  // disable caching
    .javaScriptAccess(false)    // restrict JS access
  }
}

// Safe: do not cache sensitive images
Image('https://api.example.com/user/id-card.jpg')
  .syncLoad(true)   // load synchronously
  .objectFit(ImageFit.Cover)
  // clean up promptly after use

// Safe: use an encrypted in-memory cache
class SecureMemoryCache {
  private cache: Map<string, Uint8Array> = new Map();

  set(key: string, value: string) {
    const encrypted = this.encryptInMemory(value);
    this.cache.set(key, encrypted);
  }

  clear() {
    this.cache.clear();
  }
}
```

**Protective measures**:
- Encrypt sensitive information before caching
- Disable caching of sensitive pages in the Web component
- Transmit sensitive images encrypted and do not cache them locally
- Implement cache expiration and cleanup mechanisms
- Clean up all sensitive caches when the application exits
- Avoid storing sensitive information in global variables

---

### CWD-1280 Sensitive Information in Logs
Sensitive information is recorded in log files, leading to information disclosure.

**Trigger conditions**:
- hilog records user input without filtering
- Logs record request parameters (such as the password field)
- Logs contain complete HTTP requests/responses
- Logs record device information, UDID, and location information
- Log file permissions are too broad and allow unauthorized access

**Analysis method**:
1. Identify all hilog calls
2. Check whether log content contains user input or sensitive data
3. Verify the access permissions of log files
4. Check log configuration in different environments

**Typical vulnerability patterns**:
```typescript
import hilog from '@ohos.hilog';

// Dangerous: logging all request parameters directly
hilog.info(0x0000, 'Network', `Request: ${JSON.stringify(requestParams)}`);

// Dangerous: logging the password field
hilog.info(0x0000, 'Login',
  `User login: username=${username}, password=${password}`);

// Dangerous: logging authentication tokens
hilog.debug(0x0000, 'Auth',
  `Authorization: Bearer ${accessToken}`);

// Dangerous: logging sensitive device information
import deviceInfo from '@ohos.deviceInfo';
hilog.info(0x0000, 'Device',
  `Device info: UDID=${deviceInfo.udid}, Serial=${deviceInfo.serial}`);

// Dangerous: logging the complete exception stack
try {
  await rdbStore.executeSql(sql);
} catch (err) {
  hilog.error(0x0000, 'Database',
    `SQL error: ${sql}\n${err.stack}`); // may expose the table structure
}

// Safe: implement log masking
class SecureLogger {
  private static sensitiveFields = ['password', 'token', 'secret', 'key', 'card'];

  static sanitize(obj: any): any {
    if (typeof obj !== 'object') return obj;

    const sanitized = { ...obj };
    for (const field of this.sensitiveFields) {
      if (sanitized[field]) {
        sanitized[field] = '***REDACTED***';
      }
    }
    return sanitized;
  }

  static info(domain: number, tag: string, data: any) {
    const sanitized = this.sanitize(data);
    hilog.info(domain, tag, JSON.stringify(sanitized));
  }
}

// use masked logging
SecureLogger.info(0x0000, 'Login', {
  username: username,
  password: password,  // will be masked automatically
  timestamp: Date.now()
});

// Safe: log only the necessary information
hilog.info(0x0000, 'Login', `User ${username} logged in successfully`);
// do not log passwords

// Safe: sanitize exception handling
try {
  await rdbStore.executeSql(sql);
} catch (err) {
  hilog.error(0x0000, 'Database',
    `Database operation failed: error code ${err.code}`);
  // detailed stacks are logged only in the development environment
  if (__DEV__) {
    hilog.debug(0x0000, 'Database', err.stack);
  }
}

// Safe: conditional logging
const LOG_LEVEL = AppStorage.Get('logLevel') || 'INFO';

function logDebug(tag: string, message: string) {
  if (LOG_LEVEL === 'DEBUG' && __DEV__) {
    hilog.debug(0x0000, tag, message);
  }
}
```

**Protective measures**:
- Implement a log masking strategy to filter sensitive fields
- Use an allowlist rather than a blocklist for logged fields
- Lower the log level in production to avoid DEBUG logs
- Periodically clean up log files
- Use audit logs instead of ordinary logs for sensitive operations
- Implement a unified logging framework to centrally manage masking rules

---

### CWD-1281 Sensitive Information in Source Code
Sensitive information is hard-coded or present in comments within source code files.

**Trigger conditions**:
- Database connection strings are hard-coded in source code
- config.json or module.json5 contains AppKey
- Comments contain test accounts or internal information
- API endpoints and keys are hard-coded in ArkTS files
- Resource files (rawfile) contain sensitive configuration

**Analysis method**:
1. Scan string constants in ArkTS source code
2. Check sensitive fields in configuration files
3. Search for common sensitive information patterns
4. Verify the content of resource files

**Typical vulnerability patterns**:
```typescript
// Dangerous: hard-coded database configuration
export const DB_CONFIG = {
  host: '192.0.2.100',
  port: 3306,
  database: 'production_db',
  user: 'admin',
  password: 'P@ssw0rd123!'
};

// Dangerous: config.json contains sensitive information
{
  "app": {
    "bundleName": "com.example.app",
    "vendor": "example",
    "version": {
      "code": 1000000,
      "name": "1.0.0"
    }
  },
  "apiConfig": {
    "appKey": "1234567890abcdef",
    "appSecret": "secret_key_xyz789",
    "baseUrl": "https://api.example.com"
  }
}

// Dangerous: sensitive information in comments
/**
 * API configuration
 * test environment: https://test-api.example.com
 * test account: test@example.com / Test@123
 * production AppSecret: sk_live_abcdef123456
 */
export class ApiService {
  // ...
}

// Dangerous: configuration file in rawfile
// resources/rawfile/config.json
{
  "server": {
    "url": "https://api.example.com",
    "apiKey": "ak-1234567890",
    "apiSecret": "as-abcdefghijk"
  }
}

// Safe: use environment variables
import { EnvironmentVariable } from '@ohos.app.ability.EnvironmentVariable';

export class Config {
  static getDbConfig() {
    return {
      host: EnvironmentVariable.getSync('DB_HOST'),
      port: parseInt(EnvironmentVariable.getSync('DB_PORT') || '3306'),
      user: EnvironmentVariable.getSync('DB_USER'),
      password: EnvironmentVariable.getSync('DB_PASSWORD')
    };
  }
}

// Safe: configuration files use placeholders
// config.json
{
  "app": {
    "bundleName": "com.example.app"
  }
}

// actual configuration is fetched from the server at runtime or stored using HUKS
export class ApiConfig {
  private static config: any = null;

  static async load() {
    // load configuration from secure storage
    this.config = await loadFromSecureStorage();
  }

  static getAppKey(): string {
    return this.config?.appKey || '';
  }
}

// Safe: sample configuration file
// config.example.json
{
  "server": {
    "url": "YOUR_API_URL",
    "apiKey": "YOUR_API_KEY",
    "apiSecret": "YOUR_API_SECRET"
  }
}

// .gitignore
config.json
resources/rawfile/config.json
```

**Protective measures**:
- Use environment variables or runtime configuration
- Provide sample configuration files and exclude actual configuration
- Use .gitignore to exclude sensitive files
- Use HUKS or encrypted Preferences to store keys
- Fetch configuration dynamically from the server
- Implement code review to check for hard-coded sensitive information

---

### CWD-1288 Improper Handling of Sensitive Information Before Storage or Transmission
Sensitive information is not properly encrypted, encoded, or masked before storage or transmission.

**Trigger conditions**:
- Passwords are stored in plaintext in Preferences
- Sensitive information is transmitted without encryption (HTTP instead of HTTPS)
- Weak encryption algorithms or deprecated methods are used
- RelationalStore stores plaintext passwords
- Encryption is not enabled for distributed data

**Analysis method**:
1. Identify all storage and transmission points of sensitive information
2. Check whether storage uses encryption or hashing
3. Verify whether transmission uses HTTPS
4. Check encryption algorithms and key management
5. Verify whether HUKS is used for key management

**Typical vulnerability patterns**:
```typescript
import dataPreferences from '@ohos.data.preferences';
import relationalStore from '@ohos.data.relationalStore';
import http from '@ohos.net.http';

// Dangerous: password stored in plaintext in Preferences
const preferences = await dataPreferences.getPreferences(context, 'user');
await preferences.put('password', userPassword);

// Dangerous: plaintext transmission of sensitive information
const httpRequest = http.createHttp();
httpRequest.request('http://api.example.com/user', {
  method: http.RequestMethod.POST,
  extraData: {
    username: username,
    password: password,  // HTTP plaintext transmission
    creditCard: cardNumber
  }
});

// Dangerous: database stores plaintext passwords
const store = await relationalStore.getRdbStore(context, {
  name: 'user.db',
  securityLevel: relationalStore.SecurityLevel.S1
});

const values = {
  username: username,
  password: password,  // plaintext storage
  email: email
};
await store.insert('users', values);

// Dangerous: use of weak encryption
import cryptoFramework from '@ohos.security.cryptoFramework';

// MD5 is no longer secure
function weakHash(data: string): string {
  const md = cryptoFramework.createMd('MD5');
  // ...
  return md.digest();
}

// Safe: store passwords using hashing
import cryptoFramework from '@ohos.security.cryptoFramework';

async function hashPassword(password: string, salt: string): Promise<string> {
  const pbkdf2 = cryptoFramework.createKdf('PBKDF2|SHA256');
  const spec: cryptoFramework.PBKDF2Spec = {
    algName: 'PBKDF2',
    password: new Uint8Array(Buffer.from(password)),
    salt: new Uint8Array(Buffer.from(salt)),
    iterations: 10000,
    keySize: 32
  };
  const key = await pbkdf2.generateSecret(spec);
  return Buffer.from(key.data).toString('hex');
}

// store the hashed password
const salt = generateSalt();
const passwordHash = await hashPassword(password, salt);
await preferences.put('password_hash', passwordHash);
await preferences.put('salt', salt);

// Safe: transmit sensitive information over HTTPS
const httpRequest = http.createHttp();
httpRequest.request('https://api.example.com/user', {  // HTTPS
  method: http.RequestMethod.POST,
  extraData: {
    username: username,
    passwordHash: passwordHash  // transmit the hash instead of plaintext
  }
});

// Safe: encrypted storage using HUKS
import huks from '@ohos.security.huks';

async function encryptWithHuks(alias: string, plaintext: Uint8Array): Promise<Uint8Array> {
  const encryptOptions: huks.HuksOptions = {
    properties: [
      { tag: huks.HuksTag.HUKS_TAG_ALGORITHM, value: huks.HuksKeyAlg.HUKS_ALG_AES },
      { tag: huks.HuksTag.HUKS_TAG_PURPOSE, value: huks.HuksKeyPurpose.HUKS_KEY_PURPOSE_ENCRYPT },
      { tag: huks.HuksTag.HUKS_TAG_KEY_SIZE, value: huks.HuksKeySize.HUKS_AES_KEY_SIZE_256 },
      { tag: huks.HuksTag.HUKS_TAG_PADDING, value: huks.HuksKeyPadding.HUKS_PADDING_PKCS7 },
      { tag: huks.HuksTag.HUKS_TAG_BLOCK_MODE, value: huks.HuksCipherMode.HUKS_MODE_GCM }
    ],
    inData: plaintext
  };

  const result = await huks.initSession(alias, encryptOptions);
  const encrypted = await huks.finishSession(result.handle, encryptOptions);
  return encrypted.outData;
}

// store after encrypting with HUKS
const sensitiveData = new Uint8Array(Buffer.from(JSON.stringify(userData)));
const encrypted = await encryptWithHuks('user_data_key', sensitiveData);
await preferences.put('user_data', Buffer.from(encrypted).toString('base64'));
```

**Protective measures**:
- Store passwords using strong hash algorithms (PBKDF2, Argon2)
- Encrypt sensitive information for storage using HUKS
- Use HTTPS for transmission
- Disable weak encryption algorithms (MD5, DES)
- Use strong encryption algorithms such as AES-256-GCM
- Rotate encryption keys periodically

---

### CWD-1289 Sensitive Information Not Cleared After Use
Sensitive information remains in memory longer than necessary, posing disclosure risk.

**Trigger conditions**:
- Password strings are not cleared after use
- Sensitive buffers are not cleared before reuse
- Sensitive state is not cleared when the page is destroyed
- Caches are not cleared when the Ability is destroyed
- Sensitive information in global variables is not cleared

**Analysis method**:
1. Identify all in-memory usages of sensitive information
2. Check cleanup operations in the component lifecycle
3. Verify cleanup in the Ability lifecycle
4. Trace the release paths of sensitive data

**Typical vulnerability patterns**:
```typescript
// Dangerous: sensitive information in page state not cleared
@Entry
@Component
struct LoginPage {
  @State username: string = '';
  @State password: string = '';  // sensitive information
  @State token: string = '';     // sensitive information

  async login() {
    this.token = await authService.login(this.username, this.password);
    router.pushUrl({ url: 'pages/Home' });
    // password and token are still in memory
  }

  build() {
    // ...
  }
}

// Dangerous: global storage not cleared
class GlobalState {
  static currentUser: any = null;
  static authToken: string = '';
  static sessionData: any = {};
}

// Dangerous: sensitive data in the Ability not cleared
export default class EntryAbility extends UIAbility {
  private userPassword: string = '';
  private apiKeys: string[] = [];

  onDestroy() {
    // sensitive data not cleared
    hilog.info(0x0000, 'Ability', 'Ability destroyed');
  }
}

// Safe: clear sensitive information when the component is destroyed
@Entry
@Component
struct SecureLoginPage {
  @State username: string = '';
  @State password: string = '';
  @State token: string = '';

  async login() {
    try {
      this.token = await authService.login(this.username, this.password);
      // clear the password immediately
      this.password = '';

      // store the token in a secure location
      await SecureStorage.setToken(this.token);

      // clear the token from memory
      this.token = '';

      router.pushUrl({ url: 'pages/Home' });
    } catch (err) {
      this.password = '';  // also clear on failure
    }
  }

  aboutToDisappear() {
    // ensure cleanup when the page is destroyed
    this.password = '';
    this.token = '';
  }

  build() {
    // ...
  }
}

// Safe: provide cleanup methods
class SecureGlobalState {
  private static data: Map<string, any> = new Map();

  static set(key: string, value: any) {
    this.data.set(key, value);
  }

  static get(key: string): any {
    return this.data.get(key);
  }

  static clear() {
    this.data.clear();
  }

  static clearSensitive() {
    const sensitiveKeys = ['token', 'password', 'secret'];
    for (const key of sensitiveKeys) {
      this.data.delete(key);
    }
  }
}

// Safe: Ability cleans up sensitive data
export default class SecureAbility extends UIAbility {
  private sensitiveData: Map<string, any> = new Map();

  onDestroy() {
    // clean up all sensitive data
    this.sensitiveData.clear();
    SecureGlobalState.clear();

    // clean up temporary data in Preferences
    this.clearPreferences();

    hilog.info(0x0000, 'Ability', 'Ability destroyed, sensitive data cleared');
  }

  private async clearPreferences() {
    const preferences = await dataPreferences.getPreferences(this.context, 'temp');
    await preferences.clear();
    await preferences.flush();
  }
}
```

**Protective measures**:
- Clean up sensitive information immediately after use
- Clean up sensitive state in the component's aboutToDisappear()
- Clean up all sensitive data in the Ability's onDestroy()
- Clear sensitive information in global variables after use
- Implement a unified sensitive data management class
- Periodically check for residual sensitive information in memory

---

### CWD-1286 Sensitive Information in Persistent Storage
Sensitive information is stored long-term in Preferences or databases, increasing information disclosure risk.

**Trigger conditions**:
- Preferences contain plaintext passwords or tokens
- Long-term tokens without an expiration time
- Databases store complete credit card numbers
- Distributed data contains sensitive information and is synchronized automatically
- Backup files contain sensitive data

**Analysis method**:
1. Identify all persistent storage operations
2. Check whether the stored content contains sensitive information
3. Verify the storage's security properties and encryption
4. Check data lifecycle management

**Typical vulnerability patterns**:
```typescript
import dataPreferences from '@ohos.data.preferences';
import relationalStore from '@ohos.data.relationalStore';

// Dangerous: Preferences store plaintext sensitive information
const preferences = await dataPreferences.getPreferences(context, 'userInfo');
await preferences.put('user_password', password);
await preferences.put('credit_card', '1234-5678-9012-3456');
await preferences.put('api_token', longLivedToken);

// Dangerous: database stores complete sensitive information
const store = await relationalStore.getRdbStore(context, {
  name: 'payment.db',
  securityLevel: relationalStore.SecurityLevel.S1
});

await store.insert('cards', {
  cardNumber: '1234567890123456',  // complete card number
  cvv: '123',                       // CVV
  expiryDate: '12/25'
});

// Dangerous: distributed data automatically synchronizes sensitive information
const kvStore = await distributedKVStore.getKVStore('user_data', {
  createIfMissing: true,
  encrypt: false,
  autoSync: true,  // automatically synced to other devices
  kvStoreType: distributedKVStore.KVStoreType.DEVICE_COLLABORATION
});

await kvStore.put('user_credentials', JSON.stringify({
  username: 'admin',
  password: 'password123',
  token: 'long_lived_token'
}));

// Safe: encrypted storage using HUKS
class SecurePreferences {
  private static async encrypt(data: string): Promise<string> {
    const plainData = new Uint8Array(Buffer.from(data));
    const encrypted = await encryptWithHuks('app_data_key', plainData);
    return Buffer.from(encrypted).toString('base64');
  }

  private static async decrypt(encrypted: string): Promise<string> {
    const encryptedData = new Uint8Array(Buffer.from(encrypted, 'base64'));
    const decrypted = await decryptWithHuks('app_data_key', encryptedData);
    return Buffer.from(decrypted).toString('utf8');
  }

  static async putSecure(preferences: dataPreferences.Preferences,
                         key: string, value: string) {
    const encrypted = await this.encrypt(value);
    await preferences.put(key, encrypted);
  }

  static async getSecure(preferences: dataPreferences.Preferences,
                         key: string): Promise<string> {
    const encrypted = await preferences.get(key, '');
    if (!encrypted) return '';
    return await this.decrypt(encrypted as string);
  }
}

// use encrypted storage
await SecurePreferences.putSecure(preferences, 'api_token', token);

// Safe: database stores tokenized sensitive information
const tokenizedCard = await tokenizeCardNumber(cardNumber);
await store.insert('cards', {
  cardToken: tokenizedCard,  // token instead of the original card number
  lastFourDigits: cardNumber.slice(-4),
  expiryDate: expiryDate
});

// Safe: sensitive data is not synchronized automatically
const kvStore = await distributedKVStore.getKVStore('user_data', {
  createIfMissing: true,
  encrypt: true,     // enable encryption
  autoSync: false,   // disable automatic synchronization
  backup: false      // disable backup
});

// further encrypt when storing
const encryptedData = await encryptSensitiveData(userData);
await kvStore.put('user_data', encryptedData);

// Safe: use short-term tokens
interface TokenInfo {
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
}

class TokenManager {
  static async saveToken(token: TokenInfo) {
    // store only the encrypted short-term token
    const encrypted = await this.encrypt(JSON.stringify(token));
    await preferences.put('token_data', encrypted);
  }

  static async getToken(): Promise<TokenInfo | null> {
    const encrypted = await preferences.get('token_data', '');
    if (!encrypted) return null;

    const tokenInfo = JSON.parse(await this.decrypt(encrypted as string));

    // check whether it has expired
    if (Date.now() > tokenInfo.expiresAt) {
      await this.clearToken();
      return null;
    }

    return tokenInfo;
  }

  static async clearToken() {
    await preferences.delete('token_data');
  }
}
```

**Protective measures**:
- Store only encrypted sensitive information in Preferences
- Use HUKS to manage encryption keys
- Use tokenization for sensitive data in the database
- Set reasonable data expiration times
- Disable automatic synchronization for distributed sensitive data
- Periodically clean up expired sensitive data
- Exclude sensitive information from backups

---

## HarmonyOS-Specific Risks

### Distributed Data Disclosure
HarmonyOS distributed capabilities may cause sensitive data to be synchronized to other devices unintentionally.

**Protective measures**:
- Disable distributed synchronization for sensitive data
- Use device authentication and data encryption
- Restrict cross-device data access permissions

### Data Disclosure in Inter-Ability Passing
Passing data between Abilities in the FA or Stage model may disclose sensitive information.

**Protective measures**:
- Avoid passing sensitive raw data in Want parameters
- Use temporary tokens or encrypted data
- Verify the trustworthiness of the target Ability

### Web Component Security Risks
The Web component may cache or expose sensitive information.

**Protective measures**:
- Disable caching for sensitive pages
- Restrict JavaScript access permissions
- Use secure communication channels

---

## Code Analysis Perspectives

### Data-Flow Analysis
- **Sensitive source identification**: user input, device information, Preferences, database
- **Taint tracing**: from sensitive sources to hilog, network, storage, and cross-Ability passing
- **Sink analysis**: hilog, HTTP requests, Want parameters, Preferences, database
- **Cleanup verification**: cleanup operations in aboutToDisappear, onDestroy

### Lifecycle Analysis
- **Ability lifecycle**: sensitive data handling in onCreate, onDestroy
- **Component lifecycle**: data cleanup in aboutToAppear, aboutToDisappear
- **Data persistence**: encryption and cleanup of Preferences and databases
- **Distributed synchronization**: security of cross-device data transmission

### Security Control Analysis
- **HUKS usage**: key management and data encryption
- **Permission control**: request and use of sensitive permissions
- **Network security**: HTTPS usage and certificate verification
- **Log masking**: filtering sensitive information from hilog output

---

## Typical Trigger Conditions

| Disclosure Type | High-Frequency Trigger Conditions |
|---------|-------------|
| Error message disclosure | Exceptions displayed directly to the user, hilog recording complete stacks |
| Debug code disclosure | Hard-coded AppKey, hilog output of sensitive data |
| Serialization disclosure | Want passing plaintext passwords, distributed synchronization of sensitive data |
| Cache disclosure | Plaintext storage in Preferences, Web component caching sensitive pages |
| Log disclosure | hilog recording passwords, device UDID, etc. |
| Source code disclosure | Hard-coded configuration, credentials in comments |
| Improper storage/transmission | Plaintext storage in Preferences, HTTP transmission |
| Sensitive information not cleared | Page destruction without state cleanup, Ability destruction without data cleanup |
| Persistent storage disclosure | Long-term storage of plaintext tokens, distributed automatic synchronization |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + disclosure type]

## Sensitive Information and Disclosure Point
- Sensitive information type: [password/key/personal information/device information, etc.]
- Generation location: [file:line number] [component/Ability name]
- Disclosure point: [hilog/network request/Preferences/distributed data, etc.]
- Data-flow path: [detailed data-flow tracing]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines and sensitive information
2. Data-flow tracing: the complete path from generation to disclosure
3. Vulnerability description: the specific information disclosure risk
4. Reasoning: why it leads to information disclosure

## Real Trigger Conditions
Input conditions, data-flow path, exploitability assessment

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for an attacker to obtain |
| Information sensitivity | High/Medium/Low | Degree of data sensitivity |
| Scope of impact | High/Medium/Low | Account takeover/data leak/device control |
| Compliance impact | High/Medium/Low | Personal Information Protection Law/Data Security Law |

## Fix Suggestions
### Option 1: Encrypted storage using HUKS
```typescript
// code example
```
Pros: high security, standard key management
Cons: relatively high implementation complexity

### Option 2: Implement log masking
```typescript
// code example
```
Pros: simple to implement, takes effect immediately
Cons: requires maintaining masking rules

Recommendation: Option 1 (long-term) + Option 2 (short-term)

## Boundaries and Uncertainties
- Confirmed facts: [confirmed issues]
- Uncertain assumptions: [points that need verification]
- Suggested investigation points: [places that need further inspection]
```

---

## Not "Execution Logic"

This document is only a knowledge reference and structured guide. It does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in combination with specific business scenarios, not perform mechanical matching.

---

## Typical False Positive Scenarios

Should not report:
- Correct implementations using HUKS or encrypted Preferences
- Configuration files that are excluded or use placeholders
- hilog with masking filters implemented
- Distributed data with encryption enabled and automatic synchronization disabled
- Network requests using HTTPS and certificate verification
- Correct implementations using strong hashing (PBKDF2, Argon2)
- Components and Abilities that correctly clean up sensitive data in their lifecycles
- Data sharing only within a trusted internal environment
- Masked sample or test data
- Compliant handling consistent with the Personal Information Protection Law

---

## ArkTS Sensitive Information Identification Patterns

### Common Sensitive Information Types
- **Credential types**: password, secret, token, appKey, appSecret, accessToken, apiKey
- **Connection information**: serverUrl, apiEndpoint, databaseUrl
- **Device information**: udid, imei, serialNumber, deviceId, mac
- **Personal information**: idCard, phone, email, address, creditCard, bankAccount
- **Location information**: longitude, latitude, location, gps
- **Biometrics**: fingerprint, faceId, biometric

### Sensitive Information Locations
- String constants in ArkTS source code
- config.json, module.json5 configuration files
- resources/rawfile resource files
- Preferences data storage
- RelationalStore database
- hilog log output
- Want parameter passing
- Distributed KVStore

---

**Document Version**: v1.0 | **Applicable Language**: ArkTS (HarmonyOS)
