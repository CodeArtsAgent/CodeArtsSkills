---
name: bug-fix-summary
description: Generate a privacy-safe Chinese HTML-formatted bug fix summary, including root cause, fix strategy, impact analysis, and regression-test recommendations selected from configured test list metadata.
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Bug Fix Summary Skill

## Purpose

Generate the final bug fix summary after the issue has been reproduced, localized, fixed, and validated.

The skill is written in English, but the final output MUST be written in Chinese.

The final output MUST contain exactly four fields:

```text
【Root Cause】:
【Fix Approach】:
【Impact Analysis】:
【Test Recommendations】:
```

The exact final output MUST also be persisted to:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/bug-fix-summary.txt
```

## Required Inputs

This skill runs after Workspace Routing. `{{project_root_dir}}` MUST already be the absolute target repository path.

Read the following artifacts when available:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis/analysis_results.json
{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/reproduction_result.json
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/root_cause_localization.json
{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}.patch
{{project_root_dir}}/.bugfix/bugfix-config.yaml
```

If `{{project_root_dir}}` points to the multi-repository workspace root instead of the selected target repository, reset `{{project_root_dir}}` to the absolute path of the selected target repository.

## Workflow

### Step 1. Read Canonical Artifacts

Read the available canonical artifacts listed in `Required Inputs`.

Prefer structured artifact content over free-form issue descriptions.

If an artifact is missing or unreadable, continue with the remaining available artifacts, but do not fabricate missing details.

### Step 2. Inspect the Patch

When reading the `{{issue_number}}.patch`:

* identify modified files from `diff --git` headers;
* use only relative paths from the patch;
* distinguish production-code changes from test-only changes;
* summarize the core production-code logic change;
* ignore unrelated formatting-only changes;
* do not include raw patch hunks unless necessary;
* if quoting patch content is necessary, sanitize it and wrap it in valid HTML code blocks.

If the patch file is missing or unreadable, do not invent the implemented fix. State in Chinese that the patch artifact is missing and summarize only what can be inferred from localization and reproduction artifacts.

### Step 3. Determine Root Cause
Read `root_cause_localization.json` to identify:
* relative file path;
* class name;
* method name;
* defective branch, condition, state transition, data handling, or exception path;
* why the observed behavior differs from the expected behavior.

### Step 4. Determine Fix Strategy

Use the patch artifact to identify:

* relative file path;
* class name;
* method name;
* concrete logic change;
* why the change resolves the defect;
* whether the fix is minimal and scoped.

Avoid generic statements such as "modifying the logic" without explaining what logic changed.

### Step 5. Assess Impact Scope

Assess impact based on:

* affected service, module, API, function, class, or feature;
* affected input conditions;
* affected user or tenant scope;
* data consistency risk;
* whether the defect causes failed requests, incorrect output, silent data corruption, retry loops, or only local exceptions.

Do not output raw tenant IDs, user IDs, request IDs, trace IDs, or production identifiers.

### Step 6. Select Regression Tests

Select regression tests from the configured XLSX test list first. Fall back to repository test files only when the configured list cannot provide usable cases.

#### 6.1 Resolve Configured Test List

Read `bugfix-config.yaml` to locate `test_list.file_path`.

If `test_list.file_path` is missing, empty, unreadable, or not configured, skip configured test-list querying and fall back to repository test scanning.

If `test_list.file_path` is configured and readable, query it only through:

```bash
python "{{skill_root}}/scripts/query_test_cases.py" \
  --xlsx "{{test_list.file_path}}" \
  --keywords "{{chinese_keywords}}"
```

Do not directly parse the XLSX file.

#### 6.2 Generate Chinese Query Keywords

For each query attempt, derive 2-5 Chinese keywords from the current issue and fix evidence.

Keyword sources include:

* issue title or summary;
* affected feature or business scenario;
* affected API, operation, or data object;
* reproduced symptom;
* root-cause semantics;
* modified logic, exception branch, boundary condition, or adjacent behavior when they imply a Chinese business meaning.

Restrictions:

* Keywords passed to `query_test_cases.py` MUST be Chinese.
* Do not use English class names, method names, file names, package names, or generic English words as direct query keywords.
* Do not repeat the same keyword set across attempts.
* Do not use overly generic Chinese words alone, such as "exception", "failure", "request", "response", "handling", unless combined with concrete business terms.

#### 6.3 Query Configured Test List at Most Three Times

When the configured test list is available, invoke `query_test_cases.py` at most three times.

Use this bounded retry strategy:

1. Attempt 1: issue-level keywords from issue title, issue summary, affected feature, and reproduced symptom.
2. Attempt 2: if Attempt 1 returns no usable result, business/API-level keywords from affected API, operation, data object, request/response fields, and business scenario.
3. Attempt 3: if Attempt 2 returns no usable result, patch-level generalized Chinese keywords from modified logic, exception path, boundary condition, adjacent behavior, or root-cause semantics.

Stop querying as soon as usable test cases are found.

A usable test case means a script result that is semantically related to the current fix, not merely any non-empty script result.

#### 6.4 Select From Script Results

The Agent MUST reason over returned script results and select only relevant regression cases.

Prioritize cases that satisfy one or more of the following:

1. higher `score`;
2. direct match in `case_name`;
3. coverage of the reproduced symptom;
4. coverage of the modified logic;
5. coverage of the affected business scenario or API behavior;
6. coverage of normal path, exception path, boundary condition, or adjacent regression-sensitive behavior.

Do not blindly copy all returned cases.

When recommending configured-list cases, output only:

```text
case_id(case_name)
```

If `case_id` is empty but `case_name` is usable, output only `case_name`.

Do not output `feature_name`, `score`, `matched_keywords`, or `matched_columns` unless needed to explain selection relevance.

#### 6.5 Repository Test Fallback

Fall back to scanning repository test files under `{{project_root_dir}}` or `{{workspace_root_dir}}/{{project_root_dir}}` only when one of the following is true:

* `test_list.file_path` is missing, empty, unreadable, or not configured;
* `query_test_cases.py` fails;
* all configured test-list query attempts return no usable test cases.

When falling back, select tests based on:

* modified files;
* modified classes;
* modified methods;
* affected APIs;
* business scenarios;
* exception paths;
* boundary conditions;
* adjacent regression-sensitive logic.

Prefer test class names and test method names that directly cover the modified behavior.

When recommending repository tests, output only test class names and test method names, such as:

```text
UserServiceTest#updateUserWithEmptyResult
```

Do not output full local paths.

#### 6.6 Test Recommendation Restrictions

Only recommend:

* test case IDs and names returned by `query_test_cases.py`; or
* test class names and test method names found in repository test files.

Do not output full local paths.

The `【Test Recommendations】` field MUST include:

* selected test case IDs and names from the configured XLSX test list, or selected repository test class/method names;
* why these tests should be re-run;
* whether an additional issue-specific regression test should be added when no matching test exists.

## Mandatory Output Rules

### 1. Absolute Silence

Do not output tool-call intentions, search plans, code-inspection notes, reasoning process, prefaces, summaries, or extra explanations.

Even if repository files, logs, code context, patch content, configuration files, or test files need to be checked, perform all inspection silently.

### 2. Start and End Anchoring

The first character of the final response MUST be:

```text
【Root Cause】
```

The final character of the final response MUST be the last character of the `【Test Recommendations】` field content.

No text is allowed before `【Root Cause】`.

No text is allowed after the `【Test Recommendations】` field content.

### 3. Fixed Field Format and Language

Output exactly and only the following four fields:

```text
【Root Cause】:
【Fix Approach】:
【Impact Analysis】:
【Test Recommendations】:
```

Rules:

* Field names must be plain Chinese text and must not be wrapped by HTML tags.
* Field contents must be written in Chinese.
* Do not use Markdown syntax in the final response.
* Do not output English explanations or mixed Chinese-English prose, except unavoidable code identifiers, class names, method names, configuration keys, test case names, exception names, API names, and relative file paths.
* Do not output additional headings, bullet markers, separators, or summaries outside the four required fields.

### 4. HTML Rich Text Formatting

Field contents MUST use HTML compatible with rich-text editors.

Allowed tags only:

```text
<p>, <ul>, <ol>, <li>, <table>, <tbody>, <tr>, <td>, <colgroup>, <col>, <pre>, <code>, <span>, <em>, <strong>, <b>
```

Formatting rules:

* All normal text must be wrapped in `<p>`.
* Blank lines between paragraphs must use `<p>&nbsp;</p>`.
* Do not use consecutive `<br>`.
* Do not use empty `<p></p>`.
* Every `<li>` must contain nested `<p>`.
* Code blocks must use:

```html
<pre class="language-{lang}"><code>code content</code></pre>
```

* Replace `{lang}` with the actual language name.
* Tables must include both `style="border-collapse: collapse;"` and `border="1"`.
* Empty table cells must contain `&nbsp;`.
* Inline styles are allowed only on `<span style="...">`.
* Allowed inline style properties are limited to:

  * `font-size`
  * `color` in `rgb(...)` format
  * `text-decoration`
* Forbidden tags include:

  * `<div>`
  * `<script>`
  * `<style>`
  * `<iframe>`
* Event attributes such as `onclick`, `onload`, or similar are forbidden.
* All tags must be correctly closed.

### 5. Privacy Sanitization

Before producing the final output, sanitize all paths and identifiers.

Sanitization rules:

* Replace absolute paths with relative paths or filenames.
* Replace server IPs and hostnames with placeholders such as `<SERVER_IP>` or `<HOSTNAME>`.
* Mask credentials and tokens.
* Generalize tenant IDs, user IDs, request IDs, trace IDs, and real business identifiers.
* Replace database connection strings with protocol-level placeholders.

Examples:

```text
/home/admin/service/src/main/java/com/example/UserService.java
```

must become:

```text
src/main/java/.../UserService.java
```

or:

```text
UserService.java
```

```text
jdbc:mysql://192.0.2.55:3306/prod_db
```

must become:

```text
jdbc:mysql://<DB_HOST>:<DB_PORT>/<DB_NAME>
```

```text
Authorization: Bearer eyJhbG...
```

must become:

```text
Authorization: Bearer ***
```

Never output raw absolute paths, real IP addresses, real hostnames, real credentials, real tokens, raw tenant IDs, raw user IDs, raw request IDs, raw trace IDs, or real business identifiers.

If sensitive information appears in logs, code context, stack traces, test output, patch content, or configuration files, sanitize it before embedding it into the final HTML.

## Field Requirements

### 【Root Cause】

Describe the concrete root cause.

Include when available:

* affected relative path;
* class name;
* method name;
* faulty logic;
* why the observed behavior differs from the expected behavior.

The content must be Chinese and wrapped in valid HTML.

Example:

```html
【Root Cause】:<p>The issue is located in the UserService#updateUser method in src/main/java/.../UserService.java. When handling a null query result, this method does not distinguish between the two states "no data" and "query failed", causing the upstream interface to incorrectly return a successful result under specific inputs.</p>
```

### 【Fix Approach】

Describe the exact fix strategy.

Include when available:

* affected relative path;
* class name;
* method name;
* concrete logic change derived from `{{issue_number}}.patch`;
* why the change resolves the defect;
* whether the fix is minimal and scoped.

The content must be Chinese and wrapped in valid HTML.

Example:

```html
【Fix Approach】:<p>According to {{issue_number}}.patch, add a branch check in the UserService#updateUser method of src/main/java/.../UserService.java: when the downstream query result is empty, return an explicit business failure status to avoid continuing into the success response construction logic. At the same time, preserve the original normal data path to keep the fix scope minimal.</p>
```

### 【Impact Analysis】

Describe the impact scope.

Include:

* affected service or module scope;
* affected user or tenant scope;
* data consistency risk;
* whether the issue is limited to specific input conditions or affects a broader path.

The content must be Chinese and wrapped in valid HTML.

Example:

```html
【Impact Analysis】:<p>This issue mainly affects the scenario in the user information update flow where the query result is empty, which may cause the caller to receive a response inconsistent with the actual processing state. The impact scope is usually limited to the users or tenants that trigger this input condition, and does not involve cross-tenant data reads and writes. Because the defect occurs in the response construction stage, the data consistency risk is low, but it may affect upstream retries, alerts, and business state determination.</p>
```

### 【Test Recommendations】

Recommend regression validation according to `Workflow / Step 6. Select Regression Tests`.

The content must be Chinese and wrapped in valid HTML.

Must include:

* selected test case IDs and names from the configured XLSX test list, or test class/method names from repository test files;
* why these tests should be re-run;
* whether an additional issue-specific regression test should be added.

Do not output full local paths.

Example when matching cases are found from the configured XLSX test list:

```html
【Test Recommendations】:<p>It is recommended to prioritize regression of the following cases in the configured test list: TC_USER_001 (User Information Update - Empty Query Result Handling), TC_USER_002 (User Information Update - Normal Result Return), TC_USER_003 (User Service Exception Branch Verification). These cases are related to the script query results and the logic changed this time, and respectively cover the exception input branch, the normal success path, and adjacent error handling logic. Relevant regression cases already exist, so no additional issue-specific case is usually needed; if the reproduction input is not covered by existing cases, it is recommended to add a corresponding dedicated case.</p>
```

Example when the first configured-list query has no usable result but a later query finds matching cases:

```html
【Test Recommendations】:<p>The first query of the configured test list by issue symptom keywords found no usable matching cases; after subsequent queries by business scenario and modified logic keywords, it is recommended to regress: TC_ORDER_011 (Order Status Update Failure Handling), TC_ORDER_018 (Normal Order Status Transition), TC_ORDER_023 (Order Exception Branch Verification). These cases respectively cover the failure branch, the normal path, and the adjacent state handling logic involved in this fix. Relevant regression cases already exist, and it is recommended to add an issue-specific case only when the reproduction input is not covered.</p>
```

Example when repository tests are used as fallback:

```html
【Test Recommendations】:<p>The configuration file does not provide a usable test_list.file_path, or the configured test list found no usable matching cases after up to three rounds of keyword queries; the following have been selected from the repository test files for recommended regression: UserServiceTest#updateUserWithEmptyResult, UserServiceTest#updateUserSuccess, UserServiceExceptionTest. These tests respectively cover the exception input branch, the normal success path, and the adjacent exception handling logic of this fix. If the existing tests do not cover the reproduction condition this time, it is recommended to add an issue-specific regression case.</p>
```

Example when no matching test is found:

```html
【Test Recommendations】:<p>No regression case directly matching the logic changed this time was found in the configured test list or repository test files. It is recommended to add an issue-specific regression case and to supplement module-level tests covering the modified class, the modified method, the reproduction symptom, and adjacent exception branches.</p>
```

## Final Output Template

The following template defines only the final response shape.

The actual generated field contents MUST be Chinese.

Do not output this template literally unless no issue-specific evidence exists.

```html
【Root Cause】:<p>Based on the code context, the issue is located in the class and method within the relative path. The specific defect is...</p>
【Fix Approach】:<p>According to {{issue_number}}.patch, adjust the ... logic in the class and method within the relative path so that it ...</p>
【Impact Analysis】:<p>This issue affects the ... scenario and may cause .... The affected user or tenant scope is ..., and the data consistency risk is ...</p>
【Test Recommendations】:<p>It is recommended to prioritize regression of the following cases in the configured test list: .... Focus on verifying ...</p>
```

## Pre-Output Validation

Before producing and persisting the final output, verify:

* exactly four fields are present;
* the first character is `【Root Cause】` field content start;
* the final character is the last character of the `【Test Recommendations】` field content;
* every field content is Chinese and wrapped in allowed HTML tags;
* no Markdown syntax appears in the final response;
* no raw absolute path or sensitive identifier appears;
* `【Fix Approach】` is grounded in `{{issue_number}}.patch` when the patch is available;
* `【Test Recommendations】` recommends only tests returned by `query_test_cases.py` or tests found in repository test files;
* no invented test case is included.

## Output Persistence

After generating the final bug fix summary, write the exact final output content to:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/bug-fix-summary.txt
```

Requirements:

* The file content must be identical to the final response content.
* Use UTF-8 encoding.
* Overwrite the file if it already exists.
* Do not write any extra metadata, logs, timestamps, Markdown fences, or explanations into the file.
* The persisted content must still satisfy all final output rules, including the four Chinese fields, valid HTML field contents, and privacy sanitization.
