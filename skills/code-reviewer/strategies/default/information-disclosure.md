<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# General Sensitive Information Disclosure Analysis Guide (Language-Agnostic)

> Purpose: Provide a unified framework and evidence template for judging sensitive information disclosure in static/code audits or manual reviews for any programming language. **For analysis and determination guidance only; contains no fix or mitigation suggestions.**

---

## Capability Goals

* Based on the sensitive information lifecycle and data flow, determine whether a real disclosure risk exists and locate reachable disclosure points.
* Provide a reproducible evidence chain (code/text location → data flow → exposure surface → exploitability).
* Distinguish reasonable/compliant data handling from disclosure caused by possible abuse or misuse.
* Adapt to different languages and runtimes (without relying on language features for judgment).

---

## Prerequisite Collection Items (must be confirmed first)

* **Sensitive information types**: Credentials (password/secret/token), keys, personal information (PII), configuration/connection information, debug/stack trace information, payment information, etc.
* **Generation/source points**: User input, configuration files, environment variables, third-party responses, test data, build/CI output, etc.
* **Storage locations**: File system (persistent/temporary), database, cache, logs, memory, snapshots/backups, cloud storage, commit history.
* **Transmission channels**: HTTP/HTTPS/Socket/message queue/command line/environment variables/IPC/external process invocation.
* **Lifecycle stages**: Generation → use → transformation (encoding/serialization) → storage/transmission → cleanup/deletion.
* **Access control and visibility**: Who can access (local users, remote users, third-party services, operations staff), audit/permission settings.
* **Context environment**: Development/test/production, CI/CD, containerization, cloud hosting, backup strategy.

---

## Analysis Process (General Steps)

1. **Identify sensitive sources (Sources)**

   * List all locations that may generate or contain sensitive data (configuration, input, third-party responses, files, environment, etc.).

2. **Static fingerprint search**

   * Search for sensitive keywords and patterns (e.g. `password`, `secret`, `api_key`, long base64/jwt-like strings, credit card regex, etc.), and record the text context and location (file/line/resource).

3. **Forward data flow tracing (from source to sink)**

   * Trace all paths from sensitive sources to outputs (logs, network, files, external commands, UI, third parties), annotating intermediate serialization/encoding/formatting nodes.

4. **Backward tracing (from suspicious output back to source)**

   * From log entries, error responses, and external records (access logs, monitoring, backup samples), trace back to possible sources, and verify whether they match the code location.

5. **Cross-boundary/cross-system tracing**

   * Identify whether the data crosses processes, containers, or networks, or is propagated by third-party libraries/services; annotate boundaries (IPC, command line, environment variables, HTTP, message queues).

6. **Transformation and persistence analysis**

   * Record all transformations of sensitive data (concatenation, formatting, serialization, encoding, logging), and assess whether the transformed data still contains identifiable/exploitable information.

7. **Reachability and exploitability assessment**

   * Determine whether the exposure point can be accessed by attackers/unauthorized parties, and whether attackers can exploit that exposure point to obtain useful information (the evidence must clearly state "how to obtain/where it is visible").

8. **Evidence chain construction**

   * Form a clear chain from "code location/text fragment → data flow path → exposure point (where/how visible) → exploitation scenario (briefly explain how the attacker obtains it)".

9. **Uncertainty and assumption annotation**

   * Clarify which judgments are based on observable facts and which rely on assumptions (e.g. "assuming deployment in production and logs are not masked"), and list the additional verification points needed (e.g. runtime configuration, log permissions, network reachability).

---

## Risk Pattern Classification (General entries + lightweight case descriptions)

> Each category provides trigger conditions and a short example (examples are text/configuration/log fragments, avoiding language binding).

### A. Error/exception information contains sensitive information

**Trigger conditions**: Error or exception messages contain connection strings, stack traces, internal paths, or plaintext credentials, and these outputs are visible externally or written to logs.
**Example (log/console)**:

```
Error: DB connect failed: postgresql://admin:passw0rd@db.example.invalid:5432/appdb
Stack: NullPointer at com.example.Service.process(...)
```

### B. Debug/test leftover credentials or output

**Trigger conditions**: Credentials are hardcoded during development/testing, real keys are included in comments, or test output prints real credentials and is committed to the version repository or package.
**Example (configuration/comments)**:

```
# TODO remove before release: api_key=sk_live_ABCDEF123456
```

### C. Log records contain sensitive fields or full request bodies

**Trigger conditions**: Logs record unmasked requests/responses or user input (including password, token, card_number, etc.).
**Example (log line)**:

```
INFO Received request: {"user":"alice","password":"P@ssw0rd!"}
```

### D. Sensitive information hardcoded or committed in source code/repository

**Trigger conditions**: Configuration files, examples, or constants contain real credentials, or credentials appear in commit history/PRs.
**Example (.env / config)**:

```
API_KEY=live_sk_9f3a... (committed in repo)
```

### E. Not properly handled before storage or transmission (plaintext/reversible encoding)

**Trigger conditions**: Sensitive information is stored in plaintext or only reversibly encoded (e.g. Base64), or transmitted over unencrypted channels.
**Example (network/storage)**:

```
Request POST http://api.example.com/pay with body: {"card":"4111111111111111"}
```

### F. Not cleaned up after use (memory/temp files/cache/backup)

**Trigger conditions**: Sensitive data persists in memory, temp files, cache, or backups, can be accessed, or is included in core dumps/snapshots.
**Example (system observation)**:

* `/tmp/payment.tmp` contains plaintext card numbers.
* The backup file `backup.sql` contains `INSERT INTO users (username,password) VALUES ('u','plainpass')`.

### G. Disclosure through processes/command line/environment variables

**Trigger conditions**: Credentials are passed to child processes/external tools through command-line arguments or environment variables and may appear in process lists or environment snapshots.
**Example (command/ps output)**:

```
mysqldump -u root -pMySecretPass ...   # Can be seen via ps
```

### H. Third-party libraries/services accidentally log or pass through sensitive data

**Trigger conditions**: Dependent components log requests/responses or internal state to their own logs or send it back to third parties, including sensitive fields.
**Example (third-party logs)**:

```
3rd-party-lib: outgoing request body {"token":"eyJhbGciOi..."} logged
```

### I. URL/Referer/Query contains credentials or tokens

**Trigger conditions**: Sensitive tokens are placed in the query string, Referer, or addresses that can be logged.
**Example (access logs)**:

```
GET /callback?token=eyJhbGciOiJI...  — logged in access.log
```

### J. Media/screenshots/monitoring expose sensitive information

**Trigger conditions**: UI screenshots, surveillance footage, presentation materials, or error screenshots contain sensitive values and are shared.
**Example**: A screenshot shared in a meeting shows `api_key=...` in the developer console.

---

## Analysis Perspectives and Checkpoints (General)

* **Data flow analysis**: Source → intermediate processing → output (step by step list the processing function/module/service and data format transformation at each step).
* **Reachability check**: Who/what process/network path can see this output (local operations staff, remote attackers, third-party services).
* **Exploitability assessment**: Whether attackers can exploit the exposed information (short-term/long-term validity, whether it can be chained for exploitation).
* **Persistence and residue**: Whether it is written to disk, backups, cache, logs, snapshots, or commit history.
* **Runtime differences**: Development vs. production differences (configuration, log level, debug switches).
* **Minimum necessity**: Whether the logged output exceeds what is necessary for debugging or business (whether the recorded fields are reasonable).
* **Complex transformation identification**: Encoding (Base64, Hex), compression, encryption (determine whether truly encrypted or only encoded), serialization (whether sensitive fields are included in readable text).
* **Third-party links**: Identify all content sent to third parties and the logging policy.
* **Evidence completeness**: Preserve reproducible fragments (file name/line number/log timestamp/request id, etc.).

---

## Key Points for Severity Determination (for labeling High/Medium/Low)

* **High**: Sensitive information is exposed in plaintext or directly identifiable form at externally accessible locations (public logs, access logs, backups, command line, error responses, etc.).
* **Medium**: Sensitive information is exposed in internal systems or restricted locations, but can be accessed through common operations or privilege escalation.
* **Low**: Sensitive information exists only in controlled/restricted environments and has clear protection or short-term validity; however, the risk from misconfiguration or permission changes still needs attention.

(When making a severity judgment, you must list the impact surface, exploitation path, and assumptions in the conclusion.)

---

## Evidence Chain and Conclusion Template (for filling in)

```
## Conclusion
[Issue exists/Issue uncertain/Not found] + Severity: High/Medium/Low

## Sensitive Information and Disclosure Points
- Sensitive information type: [...]
- Generation location: [file/path:line number] / [service/module]
- Disclosure point: [log/network/file/command line/third party/...]
- Visibility: [who can see/access conditions]
- Lifecycle location: [transmission/storage/residue, etc.]

## Evidence Chain and Reasoning
1. Code/text evidence: excerpt (file:line number) or log fragment (including timestamp/request id)
2. Data flow tracing: source → intermediate node (formatting/serialization) → output location (line number/log/file)
3. Reachability proof: explain how to access this output (local/remote/third party)
4. Exploitation feasibility: briefly describe how an attacker could obtain and use this information (explain the chain only, no remediation)
5. Assumptions and uncertainty: list items not verified but affecting the judgment (e.g. "assuming debug logging is enabled in production")
```

---

## Typical False Positives (scenarios that should not be reported as vulnerabilities)

* Use of a managed key management system/secret store, with proof that access control and auditing exist.
* Configuration files contain only placeholders or examples (clearly marked as example/placeholder).
* Log entries have been masked/redacted (e.g. `password=***`), with proof that the masking rules are effective.
* Use of one-time/revoked/test credentials, with proof of no production impact.
* Sensitive fields appear only in the local development environment and are not externally accessible (and the log level/configuration is clearly distinguished).
* Clearly justified business sharing (supported by compliance proof or contract/audit records).

---

## Detection/Alert Dictionary (for rule-ization)

> Keywords/patterns that can be prioritized for sampling during audits (for location only, not absolute determination)

* Keywords: `password`, `passwd`, `pwd`, `secret`, `token`, `api_key`, `access_key`, `private_key`, `client_secret`, `ssn`, `credit_card`, `card_number`, `cvv`
* Patterns: long Base64/JWT-like strings (`^[A-Za-z0-9-_]{80,}$` similar), connection string patterns (`://.*:.*@`), simple credit card number regex (watch for false positives)
* Output carriers: `Set-Cookie:`, `Authorization:`, `Bearer `, `password=`, `pwd=`, `key=`, `token=`

---

## Non-"Execution Logic" (Statement)

This document provides only structured guidance for analysis and determination; **it does not contain automated scanning scripts, fix plans, or any form of executable operation**. The model/auditor should further verify in combination with runtime configuration and the organizational environment.

---

## Suggested Audit Deliverables (brief list, for output reports)

* Evidence list (file/line/timestamp/log fragment)
* Data flow diagram or step-by-step description (source → output)
* Severity assessment and the assumptions it is based on (e.g. production configuration/log policy)
* Runtime items requiring further verification (labeled as "verification points")

---

## Closing Notes

When using this guide as a "fallback" template, always **preserve all original evidence fragments** during the audit and clearly state assumptions in the conclusion (which are verified and which require runtime confirmation). If you want me to convert this template into an audit checklist or a lightweight expression for automated rules (YAML/JSON-style trigger conditions), I can generate it directly.
