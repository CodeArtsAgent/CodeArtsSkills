---
name: cross-repo-issue-relevance-analysis
description: Determine which repositories under a multi-repo root are relevant to an issue by selecting an appropriate cross-repo scoping strategy, then write a concise summary useful for reproduction, localization, and patch generation.
---

# Cross-Repo Issue Relevance Analysis

Use this skill to identify which repositories are relevant to an issue and collect the most useful cross-repo context for later phases.

This skill does **not** reproduce the issue, localize the root cause, or generate a patch.

This skill is only for:

1. selecting the correct cross-repo issue scoping strategy
2. identifying issue-relevant repositories
3. collecting concrete cross-repo call or mapping evidence
4. writing a practical summary for later reproduction, root cause localization, and patch generation

## Required Inputs

The caller must provide:

* `root_dir`

  * absolute path to the multi-repo root directory

* `issue_analysis_path`

  * absolute path to the issue-analysis result file

The following file is expected under `root_dir` unless the caller explicitly provides another absolute path:

* `group-codebase-structure.md`

Other files are strategy-specific and must be checked by the selected reference strategy.

## Output

Write one markdown summary to:

```text
{{root_dir}}/.bugfix/{{issue_number}}/issue_relevance_analysis.md
```

The summary MUST be under 300 words.

The summary MUST contain these sections:

1. `Selected Scoping Strategy`
2. `Issue-Relevant Entry Evidence`
3. `Related Backend APIs or Calls`
4. `Relevant Repositories`
5. `Third-Party Service Dependencies`
6. `Exploration Priority for Next Phases`

The summary must be concise, concrete, and directly useful for deciding repository exploration order before later reproduction and root cause localization.

Do not write generic prose.
Do not infer root causes, reproduction prerequisites, or patch ideas.

Prefer concrete repository names, frontend URLs, backend APIs, backend service calls, implementation classes, implementation methods, implementation file paths, and third-party dependency details.

If some information is missing, state that briefly.

## Strategy Selection

Before executing any repository relevance analysis, select exactly one scoping strategy.

### Strategy A: Frontend-to-Backend Mapping

Use this strategy when the issue-analysis result contains any frontend-facing clue, such as:

* frontend URL
* page name
* menu name
* button name
* user operation
* frontend module
* browser workflow
* UI-visible business operation

This strategy starts from frontend clues, finds issue-relevant frontend URLs, maps them to backend APIs, then identifies relevant backend repositories.

When selected, execute:

```text
{{SKILL_ROOT}}/references/frontend-to-backend-mapping.md
```

### Strategy B: Backend Service-Call Mapping

Use this strategy when the issue has no reliable frontend entry and is more likely triggered through backend-side behavior, such as:

* backend API called directly
* inter-service HTTP/RPC call
* scheduled job
* message consumer
* async task
* internal backend workflow
* backend log, stack trace, or service name without UI clues

This strategy should consider backend service-to-service calls and repository relationships.

When selected for now:

1. Set `Selected Scoping Strategy` to `Backend Service-Call Mapping`.
2. State that the backend-service-call strategy is required.
3. Do NOT run frontend URL search or frontend mapping commands.
4. Write a concise blocked summary explaining which evidence indicates a no-frontend backend scoping path.

When selected, execute:

```text
{{SKILL_ROOT}}/references/backend-service-call-mapping.md
```

## Entry Gate

Before execution, verify:

1. `{{root_dir}}` exists and is readable.
2. `{{issue_analysis_path}}` exists and is readable.
3. `{{root_dir}}/group-codebase-structure.md` exists and is readable.

If any condition fails:

* write `{{root_dir}}/.bugfix/{{issue_number}}/issue_relevance_analysis.md`
* set `Selected Scoping Strategy` to `Blocked`
* state exactly which required input is missing
* stop this skill

## Workflow

### Step 1: Read `group-codebase-structure.md`

Read:

```text
{{root_dir}}/group-codebase-structure.md
```

Extract only information that helps identify issue-relevant repositories, such as:

* repository names
* repository roles
* frontend/backend/gateway/shared-module relationships
* known cross-repository call paths
* known backend-to-backend service relationships
* any repository relationship that may affect later tracing

Do not write a broad project overview.

Keep only what is useful for later issue tracing.

### Step 2: Read the issue-analysis result

Read:

```text
{{issue_analysis_path}}
```

Extract only concrete clues that help select the scoping strategy, such as:

* frontend URL fragments
* page, menu, button, or workflow names
* user-facing business operations
* backend API paths
* service names
* controller, interface, RPC, client, consumer, job, or scheduler names
* request or response examples
* stack traces or runtime log clues

Do not infer root causes.

### Step 3: Select the scoping strategy

Select exactly one strategy:

* `Frontend-to-Backend Mapping`
* `Backend Service-Call Mapping`
* `Blocked`

Prefer `Frontend-to-Backend Mapping` only when frontend clues are concrete enough to search or map.

Do not force frontend mapping when the issue-analysis result lacks frontend evidence.

If both frontend clues and backend service-call clues exist, prefer the strategy that gives the most concrete repository-entry evidence.

### Step 4: Execute the selected strategy

If the selected strategy is `Frontend-to-Backend Mapping`, execute:

```text
{{SKILL_ROOT}}/references/frontend-to-backend-mapping.md
```

If the selected strategy is `Backend Service-Call Mapping`, execute:
```text
{{SKILL_ROOT}}/references/backend-service-call-mapping.md
```

### Step 5: Write the final summary

Write one markdown summary in under 300 words (MUST in Chinese).

The summary MUST use the following template:

```markdown
## Selected Scoping Strategy

Backend Service-Call Mapping

## Issue-Relevant Entry Evidence

- Keywords used:
- Backend clues extracted from issue analysis:

## Backend Link Evidence Matrix

| Edge | API | Matched Evidence | Match Type | Confidence | Strength | Keep/Drop Reason |
|---|---|---|---|---|---|---|

## Candidate Backend Paths

### Path 1

- Edges:
- Involved repositories:
- Strongest evidence:
- Uncertainty:
- Path rank:

### Path 2

...

## Repository Role Evidence

| Repository | Role or Responsibility from group-codebase-structure.md | Evidence Source | Interpretation |
|---|---|---|---|

## Relevant Repositories

...

## Third-Party Service Dependencies

Not checked by this strategy.

## Exploration Priority for Next Phases

- Primary Repo:
- Secondary Repos:
- Deferred Repos:
- Candidate Paths:
- Recommended Exploration Order:
- Reason:
```
## Rules

Only use information from:

* `group-codebase-structure.md`
* the issue-analysis result
* files required by the selected reference strategy

Do not speculate beyond the available evidence.

If evidence is incomplete:

* state exactly what is missing
* state how that limits later phases

Prefer concrete artifacts over abstraction:

* repository names
* frontend URLs
* backend APIs
* backend service calls
* class names
* method names
* implementation file paths
* third-party paths or call snippets

## Success Criteria

This skill is successful only if the final summary clearly identifies:

* the selected scoping strategy
* the concrete issue-entry evidence
* the most relevant backend APIs or backend calls available under that strategy
* the most relevant backend repositories
* any important third-party dependencies
* the most useful next-phase tracing clues for reproduction, localization, and patch generation
