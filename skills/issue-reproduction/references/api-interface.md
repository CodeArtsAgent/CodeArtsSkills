# API Interface Reproduction

This document defines how to derive and execute an **API-based reproducer**
for a defect-triggering interface classified as **API_INTERFACE**.

The goal is to construct a deterministic API reproduction program that calls
the backend service exactly as required by the issue, repository evidence,
prepared business context, and confirmed execution context.

---

## Authority & Evidence

* If `{{project_root_dir}}/codebase-structure.md` exists, you MUST load and treat it as the **primary hint source** for service structure, controller mappings, routes, request models, and candidate API entrypoints.

* You MUST load the issue analysis result:

```
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json
```

* You MUST load the prepared backend service invocation context:

```
{{reproduction_workspace}}/api_business_context.md
```

* API invocation knowledge MAY also be derived from:

  * issue description and logs recorded in `analysis_results.json`,
  * `api_business_context.md`,
  * request examples,
  * controller/router/resource definitions,
  * DTO/request/response models,
  * repository documentation,
  * OpenAPI/Swagger documents,
  * integration tests or API tests.

* You MUST NOT invent API endpoints, methods, request fields, headers, authentication values, tenant/domain values, or business parameters without evidence.

* Perform **evidence-driven minimal request hardening** to make the API request executable in the current running service environment.

---

## Configuration Loading

Before generating the API reproduction program, the agent MUST read:

```
{{project_root_dir}}/.bugfix/bugfix-config.yaml
```

The agent MUST resolve:

* `api_test.template_path`: absolute or project-resolvable path to the API reproduction template file.
* `api_test.runtime`: runtime command used to execute the generated API reproduction program.
* `api_test.example`: example showing how the API reproduction program should be executed.

If any required configuration value is missing, empty, unreadable, or invalid, this workflow MUST stop and report the missing configuration key as the blocking factor.

The agent MUST NOT:

* hard-code the API test template path;
* guess a fallback template path;
* modify the configured template file directly;
* ignore `api_test.example` when constructing the execution command.

---

## Execution Context Confirmation

Before generating the execution script, the following must be confirmed:

* `template_path`: path resolved from `api_test.template_path`.
* `runtime`: runtime resolved from `api_test.runtime`.
* `generated_api_repro_file`: generated API reproduction code file under `{{reproduction_workspace}}`.
* `run_cmd`: command that executes the generated API reproduction code.
* `service_base_url`: base URL, host, or service address used to call the running backend service.
* `api_calls`: one or more issue-related business API calls required to trigger the defect.

The execution context MUST be persisted as:

```
{{reproduction_workspace}}/execution_context.json
```

The file MUST conform to:

```
{{skill_root}}/schema/execution_context.schema.json
```

---

## Step: Generate API Reproduction Program from Template

### Goal

Generate a dedicated API reproduction program by filling the configured template according to the issue-specific API invocation evidence.

---

### Rules

You MUST read the template file resolved from:

```
api_test.template_path
```

The template is expected to contain:

* a `custom_api_call` function that demonstrates how to call a business API;
* a `main` function whose Step 2 is responsible for invoking the target business API logic.

The agent MUST generate a new filled reproduction code file under:

```
{{reproduction_workspace}}/api_repro.py
```

The agent MUST NOT modify the original template file.

---

### API Call Construction

Based on `analysis_results.json`, `api_business_context.md`, service health-check evidence, and repository evidence, construct one or more API call functions.

Each issue-related API call SHOULD correspond to one dedicated function in the generated reproduction code.

For example:

```python
def call_target_api_1(base_url: str):
    # constructed by mimicking the template's custom_api_call style
    ...

def call_target_api_2(base_url: str):
    # optional second API call when the issue requires a multi-step business flow
    ...
```

The generated functions MUST follow the invocation style demonstrated by the template's `custom_api_call` function, including its conventions for:

* request library usage;
* URL construction;
* headers;
* parameters;
* request body;
* timeout;
* response logging;
* error handling;
* return value format.

The generated reproduction code MUST modify only the copied/generated file under `{{reproduction_workspace}}`.

---

### Main Function Adaptation

In the generated reproduction code, the agent MUST adapt the `main` function so that its Step 2 calls the issue-related business API function(s).

If the issue requires one API call, Step 2 MUST call exactly that API function.

If the issue requires a multi-step API flow, Step 2 MUST call the API functions in the required business order.

The agent MUST NOT:

* leave the template's placeholder API call unchanged;
* call unrelated example APIs;
* add unrelated business flows;
* embed patch logic or root-cause localization logic.

---

## Step: Create Dedicated Execution Script

### Goal

Create a single deterministic execution entry that runs the generated API reproduction program.

---

### Rules

You MUST generate exactly one execution script:

```
{{reproduction_workspace}}/run_repro.sh
```

The script MUST:

* MATCH the content recorded in `execution_context.json`;
* execute the generated API reproduction file under `{{reproduction_workspace}}`;
* use `api_test.runtime`;
* follow the invocation pattern shown in `api_test.example` where applicable;
* operate using **absolute paths only**.

The script MUST NOT:

* modify the original template file;
* start the backend service;
* re-derive API calls;
* infer outcomes;
* embed verdict or correctness logic.

The script is responsible for **execution only**.

---

## Step: Execute and Collect Raw Evidence

### Goal

Execute the API reproduction deterministically and collect **raw, uninterpreted evidence**.

---

### Rules

You MUST execute the reproduction **exclusively via `run_repro.sh`**.

You MUST persist the following artifacts and any outputs of this execution under the reproduction workspace:

* `stdout.txt`
* `stderr.txt`
* `exit_code.txt`
* generated API reproduction code file, such as `api_repro.py`
* any response/output artifacts produced by the API reproduction program

You MUST NOT:

* assess reproduction correctness during raw evidence collection;
* infer success or failure during raw evidence collection;
* modify any artifact after execution.

All collected artifacts represent **raw execution evidence only**.

---

## Step: Assess Reproducer Correctness

Compare the execution evidence (`stdout.txt`, `stderr.txt`, `exit_code.txt`, response outputs, and any produced artifacts) against `analysis_results.json` and `api_business_context.md`, focusing on:

* defect preconditions;
* backend service readiness assumptions;
* target endpoint/method correctness;
* required request parameters, headers, body, authentication, tenant/domain fields, and business preconditions;
* API call ordering for multi-step business flows;
* observable bug signature, such as:

  * HTTP status code,
  * response body,
  * error code,
  * error message,
  * stacktrace,
  * timeout,
  * service-side exception,
  * incorrect returned data.

Confirm whether the reproducer:

1. encodes the required business/API preconditions described by the issue;
2. calls the intended backend service API rather than an unrelated endpoint;
3. sends the required parameters, headers, body, authentication, tenant/domain fields, and business context;
4. provides an issue-consistent observable signature that can be checked deterministically from collected evidence.

### Determination Rules

* If the evidence shows that the generated program did not call the intended API, mark as `REPRODUCER_INVALID`.
* If the API request failed because of missing or incorrect invocation context, such as missing header, tenant, auth token, domain, parameter, request body field, or wrong endpoint, mark as `REPRODUCER_INVALID`.
* If the API request reached the intended endpoint and the invocation context is correct, but the expected bug signature is absent, you MAY proceed with bounded refinement before considering `NOT_REPRODUCED`.
* If the backend service is unreachable, not started, or unhealthy, do NOT conclude `NOT_REPRODUCED`; mark the attempt as blocked by service readiness.
* If reproducer correctness is NOT confirmed:

  * mark the attempt as `REPRODUCER_INVALID`;
  * you MUST NOT conclude `NOT_REPRODUCED`;
  * proceed to iterative refinement.

---

## Step: Iterative Refinement

### Trigger

Iterative refinement is triggered when:

* the reproducer is marked as `REPRODUCER_INVALID`; or
* execution is blocked by concrete errors; or
* the generated API reproduction program fails before reaching the intended API; or
* the observed evidence indicates that the API request shape does not match the required business invocation.

### Refinement Order

The agent MUST follow this order:

#### 1. Service Readiness Check

If execution evidence shows connection refused, timeout, unreachable host, invalid base URL, unavailable port, or failed health check:

* do NOT attribute the failure to the issue itself before confirming service readiness;
* if service readiness is the blocker, stop and report the service readiness blocking factor.

#### 2. Execution Context Refinement

Modify `execution_context.json`, `run_repro.sh`, or generated API reproduction file ONLY when indicated by concrete evidence, such as:

* wrong runtime command;
* wrong generated file path;
* wrong service base URL;
* incorrect script invocation format;
* missing environment variable required by the template execution.

The agent MUST apply minimal local hardening only.

#### 3. API Invocation Context Refinement

Adjust the generated API call only when supported by issue evidence, `api_business_context.md`, repository evidence, or execution errors.

Permitted refinements include:

* correcting endpoint/path;
* correcting HTTP/RPC method;
* adding or correcting headers;
* adding or correcting query/path parameters;
* adding or correcting request body fields;
* adding or correcting authentication, tenant, domain, or environment fields;
* correcting multi-step API call order.

Every adjustment MUST be directly motivated by observed logs/errors or evidence.

#### 4. Template Adaptation Refinement

If the generated code does not follow the configured template's `custom_api_call` style or the `main` Step 2 invocation contract:

* regenerate the reproduction code under `{{reproduction_workspace}}`;
* preserve the original template file unchanged;
* keep changes minimal and limited to the generated reproduction code.

---

## Constraints

```
MAX_ATTEMPTS = 10
```

The agent MUST NOT:

* modify the original API test template file;
* modify source code;
* perform root-cause localization;
* generate a patch;
* execute unrelated API requests;
* invent missing business parameters;
* treat service startup failure as non-reproduction;
* conclude `NOT_REPRODUCED` before confirming that the intended API was reached with the correct invocation context.

---

## Completion Criteria

This workflow is complete only when:

1. `execution_context.json` exists under `{{reproduction_workspace}}`;
2. `execution_context.json` records `dti = API_INTERFACE`;
3. the generated API reproduction code exists under `{{reproduction_workspace}}`;
4. `run_repro.sh` exists under `{{reproduction_workspace}}`;
5. the reproduction has been executed exclusively via `run_repro.sh`;
6. raw evidence has been persisted as `stdout.txt`, `stderr.txt`, and `exit_code.txt`;
7. reproducer correctness has been assessed using evidence from execution output, issue analysis, and API business context;
8. unresolved blockers, if any, are explicitly recorded instead of being treated as non-reproduction.
