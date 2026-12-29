# Runtime Log Localization

This reference workflow extracts localization evidence from backend runtime logs after backend-service-dependent reproduction.

It is responsible only for preparing runtime-log-based localization evidence for the parent static localization skill.

It MUST produce or overwrite:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
```

It MUST NOT:

* decide the final localization strategy;
* produce `root_cause_localization.json`;
* modify source code;
* generate patches.

---

## Inputs

Before executing this workflow, the parent skill has already confirmed that runtime-log-assisted localization is applicable.

Read:

```text
{{project_root_dir}}/.bugfix/bugfix-config.yaml
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json
{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/
```

Use the following configuration values:

* `runtime_log.log_path`
* `runtime_log.tail_lines`
* `runtime_log.max_backward_rounds`

Use reproduction evidence to identify the reproduced backend/API request, including when available:

* DTI type;
* API endpoint/path;
* HTTP method;
* request payload;
* response status/body;
* request ID, trace ID, or correlation ID;
* diagnostic trace markers;
* observed error message or exception signature.

---

## Step 1: Scan Runtime Log Backward

Read the runtime log from `runtime_log.log_path` using bounded backward scanning.

Scanning rule:

1. Read the latest `runtime_log.tail_lines` lines.
2. If no issue-related log evidence is found, read the previous block of `runtime_log.tail_lines` lines.
3. Repeat until issue-related log evidence is found or `runtime_log.max_backward_rounds` is reached.
4. Do not read the full log unless the log is smaller than the configured scan window.

Issue-related log evidence may include:

* API path, HTTP method, request ID, trace ID, or correlation ID related to the reproduction;
* request or response content matching the reproduction evidence;
* business error code or response message;
* exception type or core error message;
* diagnostic trace markers generated during reproduction;
* stack traces temporally or semantically related to the reproduced request.

---

## Step 2: Extract Runtime Log Anchors

From the scanned log block(s), extract evidence anchors that can guide localization.

Extract when available:

* API/request anchors:

  * endpoint/path;
  * HTTP method;
  * request ID, trace ID, or correlation ID;
  * request parameters or request body fields;
  * response status, response fields, error code, or message.

* Exception anchors:

  * exception type;
  * core exception message;
  * project-owned stack frames;
  * framework/library stack frames needed to understand the call path.

* Diagnostic anchors:

  * diagnostic trace markers;
  * project class, method, package, module, or component names appearing in logs.

The agent MUST distinguish:

* project-owned stack frames;
* framework/library stack frames;
* generic log text that is not useful for code localization.

---

## Step 3: Map Project-Owned Stack Frames to Source Code

If issue-related stack traces contain project-owned frames, map them to concrete source files and methods.

For each mapped source location, directly read:

* the mapped method or code range;
* the immediate caller/callee context when available;
* adjacent branching, validation, exception handling, state transformation, and return-value construction logic.

For each mapped location, record whether it appears to be:

* a failure observation point;
* a plausible root-cause introduction point;
* both;
* or only a pass-through/framework-adjacent location.

The agent MUST NOT treat a stack frame as root cause without source-code inspection.

---

## Step 4: Persist Runtime Log Context

Write the runtime log localization context to:

`{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json`

The file MUST conform to:

`{{skill_root}}/schema/runtime_log_context.schema.json`

The agent MUST populate fields according to the actual scan and source-inspection result.

Field rules:

- Set `issue_related_log_found = true` only when scanned logs contain evidence related to the reproduced request, such as endpoint, HTTP method, trace ID, request/response content, diagnostic marker, exception signature, or related stack trace.
- Set `direct_log_localization_available = true` only when issue-related logs contain project-owned stack frames or source locations that can be mapped to code.
- Set `direct_log_localization_sufficient = true` only when runtime log evidence plus source-code inspection is sufficient to bound the likely faulty logic.
- Put useful log evidence into `anchors`, including endpoints, methods, trace IDs, error codes, exception messages, response fields, class/method names, and diagnostic markers.
- Put mapped project-owned source locations into `mapped_source_locations`.
- Use `analysis_summary` to briefly explain whether mapped code is a failure observation point, a plausible root-cause introduction point, or only a pass-through location.
- If direct-log localization is insufficient, set `fallback_reason` to explain why later `semantic_search` or `scoped_structural_search` is needed.

The agent MUST NOT copy boolean values from examples. Boolean fields MUST reflect the actual runtime-log scan and source-code inspection result.

After writing `runtime_log_context.json`, return control to the parent static localization skill.

---

## Rules

* Runtime log evidence is localization evidence, not a confirmed root cause by itself.
* Framework-only stack traces MUST NOT be treated as direct root-cause locations.
* Response code, response message, exception type, or error code alone MUST NOT determine root cause.
* `direct_log_localization_available` is true only when issue-related runtime logs contain project-owned stack frames or source locations that can be mapped to code.
* `direct_log_localization_sufficient` is true only when mapped source code has been inspected and the runtime log evidence plus source-code inspection can bound the likely faulty logic.
* If direct-log localization is insufficient, preserve extracted anchors for `semantic_search` or `scoped_structural_search`.
* This workflow MUST return control to the parent static localization skill after writing `runtime_log_context.json`.
