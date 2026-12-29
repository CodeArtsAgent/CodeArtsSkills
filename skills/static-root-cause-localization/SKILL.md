---
name: static-root-cause-localization
description: Performs knowledge-scoped static root cause localization by extracting evidence anchors, restricting analysis to documented module directories, and applying deterministic anchor-based search to identify high-confidence candidates.
---
# Static Root Cause Localization

**Goal:**
Use issue analysis, reproduction evidence, and project knowledge to perform fast, evidence-driven static root cause localization.

The agent MUST first build an evidence-oriented understanding of the defect from the canonical issue-analysis artifact, then choose an appropriate localization strategy based on the available evidence and repository context.

Preferred strategy:
- use CodeSemanticSearch tool when the defect is better expressed as a behavior, mechanism, or interaction pattern suitable for semantic retrieval;

Fallback strategy:
- use module-scoped structural retrieval (for example, grep/read within documented module directories) when semantic retrieval is ineffective, unstable, too broad, or when the issue already provides sufficiently concrete structural clues.

The agent MUST adapt the localization method to the problem, rather than forcing a single search mechanism in all cases.
All localization hypotheses MUST remain grounded in available evidence and retrieved code context.

## Inputs

* Issue analysis:
  `{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json`

* Reproduction artifacts:
  `{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/`

* Project knowledge, when needed:
  * `{{project_root_dir}}/codebase-structure.md`
  * `{{project_root_dir}}/codebase-docs/<MODULE_NAME>-structure.md`

* Bug Fix Agent configuration:
  `{{project_root_dir}}/.bugfix/bugfix-config.yaml`

## Runtime Log Configuration Rule

Before deciding whether to use runtime-log-assisted localization, the agent MUST read:

`{{project_root_dir}}/.bugfix/bugfix-config.yaml`

and resolve `runtime_log.enabled`, `runtime_log.log_path`, `runtime_log.tail_lines`, and `runtime_log.max_backward_rounds`.

The agent MUST skip runtime-log-assisted localization and continue with the normal retrieval-based workflow if:
- the configuration file is missing or invalid;
- `runtime_log.enabled` is false;
- `runtime_log.log_path` is missing, empty, unreadable, or invalid;
- reproduction evidence does not indicate an `API_INTERFACE` or backend-service-dependent reproduction.

Runtime-log-assisted localization is applicable only after both the configuration and the reproduction evidence confirm it.

## Critical Constraints

- Root cause MUST describe shared faulty logic, not a single failing instance.
- Claims MUST be grounded in execution evidence, runtime log evidence, retrieval evidence, or inspected source code.
- Runtime log evidence MUST NOT be treated as confirmed root cause without source-code inspection.
- A stack frame, response message, exception type, or error code alone MUST NOT determine the localization status.
- If runtime log evidence maps to source code, the agent MUST distinguish the failure observation point from the root-cause introduction point.
- MUST NOT defer localization to seek additional context beyond available evidence.

## Procedure


### Step 1: Backend Runtime Log-Assisted Localization

This step conditionally prepares runtime-log-based localization evidence for backend-service-dependent reproduction.

First, read:

```text
{{project_root_dir}}/.bugfix/bugfix-config.yaml
{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/
```

Resolve the following configuration values:

* `runtime_log.enabled`
* `runtime_log.log_path`
* `runtime_log.tail_lines`
* `runtime_log.max_backward_rounds`

Read and execute the runtime-log localization reference workflow only when all of the following conditions hold:

* `runtime_log.enabled` is true;
* `runtime_log.log_path` is present and readable;
* reproduction evidence indicates `API_INTERFACE` or backend-service-dependent reproduction;
* reproduction evidence shows that a backend service/API request was executed or produced service-side evidence.

Reference workflow:

```text
{{skill_root}}/references/runtime-log-localization.md
```

The reference workflow MUST produce or overwrite:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
```

If any condition is not satisfied, create `runtime_log_context.json` with a concise skip record, including:

```json
{
  "applicable": false,
  "reason": "",
  "failed_condition": ""
}
```

After this step completes:

* continue to Step 2;
* do not decide the localization strategy in this step;
* use `runtime_log_context.json` as an input for localization strategy selection.

### Step 2: Decide localization strategy (Mandatory)

Before localization strategy selection, read:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json
{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
````

Use issue analysis, reproduction artifacts, and `runtime_log_context.json` to choose exactly one localization strategy:

* `semantic_search`
* `scoped_structural_search`
* `direct_log_localization`

Choose `direct_log_localization` when:

* `runtime_log_context.json` records `direct_log_localization_available = true`;
* `runtime_log_context.json` records `direct_log_localization_sufficient = true`;
* mapped project-owned source locations have been inspected;
* runtime log evidence plus source-code inspection is sufficient to bound the likely faulty logic.

Choose `semantic_search` when:

* the defect is better described as a behavior, mechanism, or interaction pattern;
* runtime log evidence does not directly bound the likely faulty logic;
* and the CodeSemanticSearch tool is available.

Choose `scoped_structural_search` when:

* the issue, reproduction artifacts, or runtime log context already provide concrete structural clues; or
* runtime log evidence contains endpoint paths, project-owned stack frames, class/method names, error codes, response fields, request fields, diagnostic markers, or exception messages suitable for scoped lookup, but does not directly bound the likely faulty logic; or
* semantic retrieval is unlikely to be precise enough; or
* the CodeSemanticSearch tool is not available.

Persist to:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_context.json
```

```json
{
  "localization_strategy": "semantic_search|scoped_structural_search|direct_log_localization",
  "reason": "",
  "runtime_log_used": false,
  "direct_log_localization_used": false
}
```

Rules:

* `analysis_results.json`, reproduction artifacts, and `runtime_log_context.json` are the primary inputs for this step.
* `possible_root_cause` is only a hint, not a confirmed conclusion.
* The selected strategy is provisional and MAY be changed later if localization evidence is ineffective.
* Runtime log context is localization evidence, but it is not confirmed root-cause evidence by itself.
* `direct_log_localization` MUST be selected only when runtime log evidence and source-code inspection are sufficient to bound the likely faulty logic.

### Step 3: Execute the selected localization strategy (Mandatory)

Read:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_context.json
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
```

Based on `localization_strategy`, perform exactly one of the following:

#### A. semantic_search

Construct 2 to 4 English queries for CodeSemanticSearch based on issue analysis and reproduction artifacts.

Queries MUST describe likely code behavior, defect mechanism, or interaction pattern.
Queries SHOULD be phrased as natural-language descriptions of where or how the relevant logic may be implemented.
Do NOT use raw keywords, stack traces, or grep-style query strings.

If `runtime_log_context.json` contains useful runtime log anchors, the semantic queries SHOULD incorporate the observed behavior and log-indicated interaction path.

The queries MUST remain English natural-language descriptions and MUST NOT become raw grep-style queries, stacktrace strings, endpoint paths, or error-code-only strings.

Example query styles include:

* Functional localization

  * "Where do we handle user login and session management?"
  * "How is the payment processing flow implemented?"
  * "Where are API rate limits enforced?"

* Architecture understanding

  * "How are services registered and initialized?"
  * "What is the pattern used for dependency injection?"
  * "How does the error handling middleware work?"

* Debugging and investigation

  * "Where does the database connection get established?"
  * "What code runs when a webhook is received?"
  * "How are background jobs scheduled and executed?"

For defect localization, prefer queries that describe:

* the expected behavior that should hold,
* the faulty behavior observed during reproduction,
* the likely mechanism that could explain the mismatch,
* or the interaction path between the affected components.

Run CodeSemanticSearch with the constructed queries and collect the ranked results.

#### B. scoped_structural_search

Read:

```text
{{project_root_dir}}/codebase-structure.md
{{project_root_dir}}/codebase-docs/<module_name>-structure.md
```

Select the most relevant module and implementation directories based on issue analysis, reproduction artifacts, and runtime log context.

When `runtime_log_context.json` contains useful anchors, scoped structural retrieval MUST prioritize evidence-backed anchors in the following order:

1. project-owned stacktrace frames or mapped source locations;
2. diagnostic trace markers;
3. controller/router/API path mappings;
4. exception type and core error message;
5. business error code or response message;
6. request/response field names;
7. class, method, or package names extracted from logs.

The agent MUST map runtime log anchors to code locations using scoped search within the selected module and implementation directories.

Then perform scoped structural retrieval only within the selected scope using grep/read or equivalent structural search methods.

#### C. direct_log_localization

Do not run semantic or structural retrieval.

Use the project-owned stack frames, mapped source locations, and source-code inspection recorded in `runtime_log_context.json` as the primary localization evidence.

The agent MUST verify that:

* `direct_log_localization_available = true`;
* `direct_log_localization_sufficient = true`;
* mapped source locations have been inspected;
* the inspected code is sufficient to bound the likely faulty logic.

The agent MUST distinguish:

* the failure observation point;
* the root-cause introduction point.

#### Result Persistence

Persist or overwrite the current localization result to:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_result.json
```

The result MUST record:

* `localization_strategy`;
* whether runtime log evidence was used;
* whether semantic or structural retrieval was executed;
* query set or structural anchors used, if retrieval was executed;
* mapped source files/methods, if `direct_log_localization` was used;
* candidate files/ranges;
* why the selected strategy was sufficient or insufficient.

#### Rules

* MUST follow the localization strategy selected in Step 2.
* Semantic queries MUST be written in English.
* Scoped structural retrieval MUST stay within the selected module and implementation directories.
* This step performs localization evidence collection only; do NOT refine queries, switch strategy, or produce the final root-cause result in this step.
* If this step is re-executed after query refinement or strategy switching, it MUST overwrite `retrieval_result.json` with the latest localization evidence and record the revised strategy or query set used.
* If useful runtime log anchors exist, the selected strategy MUST either use them or explicitly record why they were not useful.
* Runtime log anchors MUST guide localization, but they MUST NOT be treated as confirmed root-cause evidence without source-code analysis.


### Step 4: Analyze the current localization evidence and determine whether another localization round is needed (Mandatory)

Use the current localization evidence to perform static root-cause analysis.

The current localization evidence may include:

- the latest localization result recorded in `retrieval_result.json`;
- source locations and inspected context mapped from backend runtime logs;
- runtime log anchors recorded in `runtime_log_context.json`;
- issue analysis and reproduction artifacts.

When analyzing the current evidence, focus on whether the retrieved or directly mapped code can explain the observed defect through concrete logic such as:

* validation
* branching
* state transformation
* exception handling
* return-value construction
* caller-callee interaction

The analysis MUST identify:

* the most likely defect-carrying files
* the most likely defect-carrying code ranges
* how the code could produce the observed actual behavior under the known trigger condition
* whether the defect is better explained by:
  * local implementation logic, or
  * context-dependent interaction logic

If runtime log evidence maps to source code, the analysis MUST distinguish:

* the failure observation point; and
* the root-cause introduction point.

A stack frame, response message, exception type, or error code MUST NOT be treated as root-cause evidence by itself. It becomes root-cause evidence only when source-code inspection shows how the mapped code can produce the observed defect.

Then determine whether the current analysis result is satisfactory.

A result is satisfactory only if the current evidence is sufficient to support bounded, evidence-based localization.

A result is not satisfactory if, for example:

* the retrieved or mapped code is too generic
* the retrieved or mapped code is weakly related to the observed defect
* the current candidates do not expose defect-carrying logic
* the current candidates are repetitive and do not improve localization
* the current analysis cannot bound a small set of plausible fault locations
* runtime log evidence identifies only an observation point, but not a plausible root-cause introduction point

If the result is not satisfactory, determine exactly one next action for the next localization execution:

* `refine_queries`
  - use only when the current strategy is `semantic_search` or `scoped_structural_search`, and the current queries, anchors, or structural search terms are too broad, too weak, too generic, or insufficiently diagnostic;

* `switch_strategy`
  - use when the current localization strategy is likely inappropriate for the defect, and another strategy is more suitable.

If the current strategy is `direct_log_localization` and the analysis is not satisfactory, the agent MUST select `switch_strategy` and switch to either `semantic_search` or `scoped_structural_search`, whichever is better supported by the available evidence.

If `refine_queries` is selected, revise the query set or structural anchors using the current strategy.

If `switch_strategy` is selected, switch to another localization strategy and construct the next execution input using the Step 3 rules for that strategy.

Rules:

* This step only performs analysis on the current localization evidence and determines the next localization input.
* Do NOT run retrieval or execute another localization strategy in this step.
* Do NOT describe how retrieval should be executed in this step.
* Root-cause analysis MUST be grounded in:
  * issue analysis,
  * reproduction artifacts,
  * runtime_log_context.json when available,
  * and the current retrieved or directly mapped source evidence.
* Do NOT rely on retrieval rank alone.
* Do NOT speculate beyond the retrieved or directly inspected code context and available evidence.
* If the next strategy is `semantic_search`, the revised queries MUST be written in English natural language.
* If the next strategy is `scoped_structural_search`, the revised anchors or search terms MUST strictly follow the Step 3 anchor-selection constraints.
* If the current strategy is `direct_log_localization`, `refine_queries` is not allowed.
* `switch_strategy` MUST be explicitly justified by the weakness of the current results and the suitability of the alternative strategy.


### Step 5: Perform final static root-cause analysis (Mandatory)

Use the final localization evidence to perform the final static root-cause analysis.

Read:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_result.json
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json
{{project_root_dir}}/.bugfix/{{issue_number}}/reproduction/
```

The final analysis MUST identify:

* the most likely defect-carrying files;
* the most likely defect-carrying code ranges;
* how the code could produce the observed actual behavior under the known trigger condition;
* whether the defect is better explained by local implementation logic or context-dependent interaction logic.

Select:

* Top 3 files;
* Up to 5 ranges total.

Update:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_result.json
```

with:

```json
{
  "localization_strategy": "semantic_search|scoped_structural_search|direct_log_localization|mixed",
  "runtime_log_used": false,
  "direct_log_localization_used": false,
  "results": [],
  "final_top_localization": {
    "top_files": [],
    "top_ranges": []
  }
}
```

Rules:

* This step only performs final analysis; do NOT execute another localization strategy.
* The analysis MUST be grounded in issue analysis, reproduction evidence, `retrieval_result.json`, `runtime_log_context.json`, and inspected source code.
* Runtime log evidence may support ranking, but a stack frame, response message, exception type, or error code alone is not root-cause evidence.
* If `direct_log_localization` is used, distinguish the failure observation point from the root-cause introduction point.
* Root cause MUST describe shared faulty logic, not a single failing instance.

### Step 6: Produce Final Root Cause Localization Result

- Load localization schema:

`{{skill_root}}/schema/root_cause_localization.schema.json`

- Read:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/retrieval_result.json
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/runtime_log_context.json
```

* Write the final localization result to:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/localization/root_cause_localization.json
```

* Determine localization status strictly as:

  * **confirmed**:

    * dynamic execution evidence directly supports the identified faulty logic;
    * inspected source code explains how the faulty logic produces the observed behavior.

  * **plausible**:

    * localization is supported by consistent static evidence;
    * dynamic evidence is unavailable, failed, or insufficient to directly confirm the faulty logic.

  * **inconclusive**:

    * evidence is insufficient to bound a single faulty logic.

Rules:

* The final result MUST conform to `{{skill_root}}/schema/root_cause_localization.schema.json`.
* The final result MUST be grounded in `retrieval_result.json`, `runtime_log_context.json`, issue analysis, and reproduction evidence.
* Runtime log evidence MAY support localization, but a stack frame, response message, exception type, or error code alone MUST NOT determine the localization status.
* Successful reproduction alone is not sufficient for `confirmed`.
* If `localization_strategy = direct_log_localization`, the final result MUST explain why the mapped source location is a plausible root-cause introduction point rather than only a failure observation point.


### Output Validation (Mandatory)

Verify:

* `retrieval_context.json` exists and records the selected `localization_strategy`.
* `retrieval_result.json` exists and contains `final_top_localization`.
* `root_cause_localization.json` exists and conforms to `<skill_root>/schema/root_cause_localization.schema.json`.
