# Frontend Interface Reproduction

## Mission

Generate and execute exactly one minimal, runnable, repository-native frontend reproducer.

This skill is responsible only for reproduction.

It MUST NOT perform root-cause localization, source-code diagnosis, patch planning, patch generation, or suspicious-code confirmation.

Default strategy:

```text
Playwright seed harness first.
Repository-native unit-level fallback second.
Service-backed browser execution last and rarely allowed.
```

The reproducer MUST execute only through:

```text
{{reproduction_workspace}}/run_repro.sh
```

The reproducer MUST use the original project-owned behavior owner as the behavior under test and remain patch-sensitive.

---

## Required Artifacts

Read:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis_results.json
{{project_root_dir}}/codebase-structure.md
```

Read when available:

```text
{{project_root_dir}}/codebase-docs/<module_name>-structure.md
{{project_root_dir}}/.bugfix/bugfix-config.yaml
```

Create or update:

```text
{{reproduction_workspace}}/repro_context.json
{{reproduction_workspace}}/execution_context.json
{{reproduction_workspace}}/run_repro.sh
{{reproduction_workspace}}/stdout.txt
{{reproduction_workspace}}/stderr.txt
{{reproduction_workspace}}/exit_code.txt
```

Create only when required by the selected reproducer or validity assessment:

```text
{{reproduction_workspace}}/diagnostic_instrumentation.json
{{reproduction_workspace}}/screenshots/
{{reproduction_workspace}}/trace/
{{reproduction_workspace}}/playwright-report/
{{reproduction_workspace}}/test-results/
{{reproduction_workspace}}/style_evidence.json
```

Do not create empty, unused, or unrelated evidence artifacts.

---

## Schema Gate

The Agent MUST read and obey schemas under `<skill_root>/schema/`.

Artifact mapping:

```text
{{reproduction_workspace}}/repro_context.json -> <skill_root>/schema/repro_context.schema.json
{{reproduction_workspace}}/execution_context.json -> <skill_root>/schema/execution_context.schema.json
{{reproduction_workspace}}/diagnostic_instrumentation.json -> <skill_root>/schema/diagnostic_instrumentation.schema.json
```

The Agent MUST write only schema-allowed fields.

Any JSON artifact created or updated by this skill MUST conform to its schema before the workflow continues.

Schema-invalid artifacts MUST be corrected immediately.

---

## Hard Gates

### Reproduction Before Root Cause

Before a reproducer has been generated, executed through `run_repro.sh`, and assessed against `analysis_results.json`, the Agent MUST NOT:

* determine, confirm, or report root cause;
* inspect source code to decide why the bug happens;
* select a suspicious file as the reproduction target;
* create a reproducer that validates the Agent's own implementation hypothesis;
* generate reproduction results from analysis only;
* advance to localization.

Any root-cause-driven attempt is invalid and MUST restart from Step 1.

### Source Reading Gate

Source code MUST NOT be read before the behavior contract is written.

After the behavior contract exists, source code may be read only to:

* find the frontend artifact that owns the observable behavior;
* determine how to expose that artifact through a Playwright seed harness or unit-level reproducer;
* wire the reproducer to repository-native execution.

Source reading MUST NOT be used to explain the defect before reproduction is complete.

### Original Behavior Owner Gate

The reproducer MUST use the original project-owned behavior owner as the behavior under test.

Allowed support code is limited to minimal repository-native:

* seed harnesses;
* wrappers;
* routes;
* providers;
* fixtures;
* mocks;
* input data;
* external dependency stubs;
* unit test harness code.

Support code MUST NOT replace, copy, paste, or reimplement the behavior under test.

### Patch Sensitivity Gate

The reproducer MUST be patch-sensitive:

```text
A correct patch to the original behavior owner MUST be able to change the reproducer result.
```

If the result would not change after patching the original behavior owner, the reproducer is invalid.

### Lightweight Execution Gate

The Agent MUST NOT start a dev server, backend service, production host, IDE/plugin host, shell container, broad E2E environment, or full application stack by default.

The Agent MUST prefer:

* Playwright component or DOM seed harness over full page E2E;
* Playwright network mocking over backend service startup;
* host-boundary harness over real production host startup;
* repository-native unit-level reproducer over service-backed browser execution;
* service-backed browser execution only as the last resort.

The Agent MUST NOT declare Playwright infeasible merely because the issue is visual/style-related or because the production runtime is an IDE WebView, plugin host, Space mode, embedded shell, native bridge, iframe, micro-frontend, or similar host environment.

The Agent MUST NOT run package installation, dependency installation, browser installation, or environment repair commands by default, including:

```text
npm install
pnpm install
yarn install
npx playwright install
npx playwright install chromium
```

These commands may be used only after the generated reproducer fails with explicit missing-dependency or missing-browser evidence.

Browser download, browser cache mismatch, install timeout, proxy failure, port conflict, or service startup failure is environment setup failure, not issue reproduction evidence.

### Manual Operation Ban

The reproducer MUST NOT rely on Playwright IDE extension UI, `npx playwright test --ui`, manual browser operation, manual screenshot judgment, or manual trace inspection.

---

## Reproducer Strategy

The Agent MUST choose exactly one final reproducer strategy.

Preferred order:

1. `PLAYWRIGHT_SEED_HARNESS`
2. `UNIT_LEVEL_FALLBACK`
3. `SERVICE_BACKED_BROWSER_CHECK`

### `PLAYWRIGHT_SEED_HARNESS`

Use by default.

Allowed forms:

* component or DOM harness;
* minimal page harness;
* browser interaction with mocks;
* host-boundary harness;
* mocked runtime or mocked API boundary.

Use this when the issue-level mismatch can be reproduced by exposing the original behavior owner through Playwright without starting the full production environment.

### `UNIT_LEVEL_FALLBACK`

Use when a Playwright seed harness cannot reach the original behavior owner or cannot preserve patch sensitivity, and the issue-level mismatch can be represented by repository-native unit-level execution.

Allowed forms:

* component unit test;
* store, hook, composable, getter, selector, reducer, or command-source test;
* route, menu, schema, config, i18n, resource, or data-adapter test;
* pure DOM output test using repository-native test utilities;
* static assertion test only when it directly checks the issue-level expected/actual mismatch.

The fallback MUST still use the original behavior owner as the behavior under test.

### `SERVICE_BACKED_BROWSER_CHECK`

Use only when both `PLAYWRIGHT_SEED_HARNESS` and `UNIT_LEVEL_FALLBACK` cannot remain patch-sensitive, and the behavior contract strictly requires real browser-host-service integration.

This strategy is exceptional.

It MUST NOT be selected from speculation, host complexity, UI/style complexity, or source-code understanding alone.

---

## Host Boundary Rule

Host-dependent frontend behavior is not a reason to reject lightweight reproduction.

When the frontend normally runs inside a host container, shell, runtime, iframe, plugin, extension, native bridge, micro-frontend platform, IDE WebView, Space mode, or embedded Web environment, the Agent MUST treat the host as an external boundary.

The harness MAY mock only external boundaries, such as:

* host-to-frontend messages;
* frontend-to-host messages;
* `postMessage`;
* global host APIs;
* native bridge APIs;
* shell-provided props or context;
* route, storage, config, feature flags, or initial state;
* backend, extension, platform, or runtime API responses;
* platform container events.

The harness MUST NOT copy, paste, reimplement, or replace the original rendering, interaction, state update, data mapping, style logic, or behavior under test.

---

## Workflow

### Step 1: Build Behavior Contract

Read only:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis/analysis_results.json
```

Create or update:

```text
{{reproduction_workspace}}/repro_context.json
```

Record the behavior contract using only schema-allowed fields.

Capture issue-level facts only:

* frontend-observable wrong behavior;
* issue-indicated trigger or check;
* expected behavior;
* actual behavior;
* visible anchors, such as UI text, route, component name, field, button, menu, modal, table, form, API field, response field, resource name, or i18n key;
* code-checkable signal for the expected/actual mismatch;
* assertion intent that does not rely on suspected implementation.

For visual, layout, or style issues, also record when schema fields allow:

* user-visible symptom category;
* required rendered evidence, such as screenshot, computed style, bounding box, client size, scroll size, visibility state, or viewport size.

The behavior contract is invalid if it requires naming a suspected root cause, faulty method, suspicious selector, suspicious style rule, or suspicious implementation detail.

Validate `repro_context.json` before continuing.

---

### Step 2: Determine Search Scope

Read:

```text
{{project_root_dir}}/codebase-structure.md
```

Use only Step 1 behavior anchors to identify the relevant frontend module.

Read when available:

```text
{{project_root_dir}}/codebase-docs/<module_name>-structure.md
```

Set `search_root` to the module root.

All searches MUST be scoped to `search_root` or a narrower directory unless the module structure document is missing or unusable.

---

### Step 3: Select Original Behavior Owner

Using only the behavior contract and scoped search, identify the original project-owned artifact that renders, receives, computes, styles, configures, maps, or directly controls the observable behavior.

Valid behavior owners include:

* page or component;
* hook, composable, store, getter, selector, reducer, or command source;
* route, menu, schema, or config;
* style, class-binding, theme, token, or resource artifact;
* i18n or resource artifact;
* frontend data-rendering adapter;
* API response adapter or field-mapping artifact.

Record in `repro_context.json`, using only schema-allowed fields:

* behavior owner path;
* behavior anchor connecting the owner to the issue;
* why the owner controls the observable behavior;
* why a patch to the owner can affect the reproducer result.

Do not record root-cause claims or suspicious-code reasoning.

Validate `repro_context.json` before continuing.

---

### Step 4: Build Playwright Seed Harness

First attempt `PLAYWRIGHT_SEED_HARNESS`.

The seed harness MUST define:

* original behavior owner to expose;
* minimal wrapper, provider, route, fixture, or mock boundary needed;
* issue-level input, event, state, message, API response, config, or feature flag;
* external boundaries to mock;
* assertion signal.

Use Playwright network mocking for issue-level API responses instead of starting backend services.

Use host-boundary harness when the frontend depends on an external host, container, shell, runtime, iframe, plugin, extension, native bridge, micro-frontend platform, or embedded environment.

The seed harness is valid only if:

* it reaches the original behavior owner;
* it represents the issue trigger or check;
* it asserts the issue-level expected/actual mismatch;
* it is patch-sensitive;
* it mocks only external boundaries;
* it does not test mocked behavior instead of original behavior.

If the seed harness cannot satisfy these conditions, record the schema-allowed reason and proceed to Step 5.

Validate `repro_context.json` and `execution_context.json` before continuing.

---

### Step 5: Decide Final Reproducer Strategy

Choose exactly one final strategy:

```text
PLAYWRIGHT_SEED_HARNESS
UNIT_LEVEL_FALLBACK
SERVICE_BACKED_BROWSER_CHECK
```

Choose `PLAYWRIGHT_SEED_HARNESS` when Step 4 produced a patch-sensitive seed harness.

Choose `UNIT_LEVEL_FALLBACK` when the issue-level mismatch can be checked through the original behavior owner using repository-native unit-level execution.

Choose `SERVICE_BACKED_BROWSER_CHECK` only when:

* the seed harness cannot reach the original owner or cannot preserve patch sensitivity;
* unit-level fallback cannot represent the issue-level mismatch;
* the behavior contract strictly requires real browser-host-service integration.

Record in `execution_context.json`, using only schema-allowed fields:

* selected strategy;
* generated reproducer path;
* working directory;
* `build_cmd`;
* `run_cmd`;
* required support artifacts;
* rejected lighter strategy and reason, only when escalation is used;
* optional evidence paths.

Set `build_cmd` to an empty string unless the selected strategy strictly requires a build.

Validate `repro_context.json` and `execution_context.json` before continuing.

---

### Step 6: Generate Exactly One Reproducer

Generate exactly one reproducer using the selected strategy.

The reproducer MUST:

* execute the Step 1 behavior contract;
* use the Step 3 original behavior owner as the behavior under test;
* assert the issue-level expected/actual mismatch;
* target exactly one frontend behavior;
* produce raw textual evidence;
* write machine-readable evidence only when useful for assessment;
* be executable through repository-native commands from `run_repro.sh`.

For `PLAYWRIGHT_SEED_HARNESS`, generate exactly one Playwright test.

For `UNIT_LEVEL_FALLBACK`, generate exactly one repository-native unit-level test or static assertion test.

For visual, layout, or style issues, collect rendered evidence only when applicable:

* screenshot;
* computed style;
* bounding box;
* client size;
* scroll size;
* visibility state;
* viewport size;
* trace.

The reproducer MUST NOT:

* be derived from suspected root cause;
* manually paste project implementation logic;
* replace the behavior owner with copied source;
* reimplement the behavior under test;
* assert copied behavior instead of issue expected/actual behavior;
* test broad happy paths or unrelated UI flows;
* assert only that a page loads;
* assert only that a screenshot file exists;
* select locators or inputs from suspicious implementation details;
* use screenshot, trace, computed style, or unit assertion to explain root cause before reproduction is complete;
* start a dev server when a seed harness or unit-level fallback is sufficient;
* start backend services when network mocks or unit inputs are sufficient;
* require the real production host when a host-boundary harness or unit-level reproducer can expose the original owner;
* retry service startup when failure is unrelated to issue behavior.

---

### Step 7: Create `run_repro.sh`

Generate exactly one execution script:

```text
{{reproduction_workspace}}/run_repro.sh
```

The script MUST:

* use absolute paths;
* run from the recorded working directory;
* execute `build_cmd` only when non-empty;
* execute `run_cmd` exactly once;
* preserve the command sequence recorded in `execution_context.json`.

Preferred `run_cmd` forms:

```text
npx playwright test <generated_reproducer>
npm test -- <generated_reproducer>
npm run playwright -- <generated_reproducer>
npm run test:ct -- <generated_reproducer>
npm run test:unit -- <generated_reproducer>
npm run vitest -- <generated_reproducer>
npm run jest -- <generated_reproducer>
```

Avoid unless `SERVICE_BACKED_BROWSER_CHECK` is selected for schema-recorded reasons:

```text
npm run test:e2e -- <generated_reproducer>
npm run dev
npm run start
npm run preview
```

The script MUST NOT use:

```text
npx playwright test --ui
```

`run_repro.sh` MUST start no service by default.

If a service is strictly required, start only the minimal required process, wait only for the required readiness signal, execute `run_cmd` exactly once, stop the process when possible, and fail fast on startup failure.

The script MUST NOT retry service startup in a loop, start unrelated services, or start the full application stack.

---

### Step 8: Execute and Collect Evidence

Execute only:

```text
{{reproduction_workspace}}/run_repro.sh
```

Persist:

```text
{{reproduction_workspace}}/stdout.txt
{{reproduction_workspace}}/stderr.txt
{{reproduction_workspace}}/exit_code.txt
```

Persist optional evidence only when required to assess the behavior contract:

```text
{{reproduction_workspace}}/playwright-report/
{{reproduction_workspace}}/test-results/
{{reproduction_workspace}}/screenshots/
{{reproduction_workspace}}/trace/
{{reproduction_workspace}}/style_evidence.json
```

Do not create optional evidence artifacts unless they are used by the validity assessment.

`style_evidence.json`, when created, MUST contain reproduction evidence only and MUST NOT contain root-cause claims, suspicious file claims, faulty selector claims, faulty style rule claims, or patch suggestions.

If diagnostic instrumentation, trace, or additional runtime evidence is used, create or update:

```text
{{reproduction_workspace}}/diagnostic_instrumentation.json
```

Validate it against:

```text
<skill_root>/schema/diagnostic_instrumentation.schema.json
```

Diagnostic instrumentation may prove reachability, interaction sequence, rendered state, or evidence collection status.

Diagnostic instrumentation MUST NOT define the reproduction target, trigger, assertion, root cause, suspicious file, suspicious selector, faulty style rule, or patch suggestion.

---

### Step 9: Assess Reproducer Validity

Compare evidence against:

```text
{{project_root_dir}}/.bugfix/{{issue_number}}/analysis/analysis_results.json
```

The reproducer is valid only if it:

* is behavior-first;
* executes through `run_repro.sh`;
* uses the original behavior owner as the behavior under test;
* uses only minimal support code to expose the original owner;
* encodes issue preconditions;
* reaches the original behavior owner;
* executes the selected strategy;
* asserts the issue-level expected/actual mismatch;
* produces raw textual evidence;
* matches the issue-indicated failure mode;
* is patch-sensitive.

For visual, layout, or style issues, rendered evidence is valid only when connected to the behavior contract.

Mark the attempt as `REPRODUCER_INVALID` when:

* the attempt is root-cause-driven;
* target selection came from suspicious-code reasoning;
* copied implementation logic is tested;
* the harness or unit test replaces or reimplements the behavior under test;
* the original behavior owner is not reached;
* the result would not change after patching the original owner;
* failure is caused by Playwright setup, browser installation, unit runner setup, service startup, routing, selector instability, aliases, loaders, mocks, wiring, or environment setup rather than issue behavior;
* screenshot, computed style, trace, or unit assertion evidence is not connected to the behavior contract;
* observed behavior differs materially from the issue;
* the behavior under test is mocked instead of only external boundaries;
* the Agent declares reproduction infeasible because full runtime, IDE, WebView, Space mode, plugin host, or production host is unavailable.

If invalid because it was root-cause-driven, restart from Step 1.

Validate all JSON artifacts updated during assessment before continuing.

---

### Step 10: Bounded Refinement

Read when available:

```text
{{project_root_dir}}/.bugfix/bugfix-config.yaml
```

Set:

```text
MAX_ATTEMPTS = reproduction_settings.iteration_count
```

If missing or invalid:

```text
MAX_ATTEMPTS = 5
```

Each refinement MUST preserve:

* behavior-first reproduction;
* exactly one reproducer;
* execution through `run_repro.sh`;
* original behavior owner as the behavior under test;
* patch sensitivity;
* repository-native execution;
* schema-valid JSON artifacts;
* evidence-based validity assessment.

Preferred refinement order:

1. behavior contract;
2. behavior owner;
3. Playwright seed harness;
4. host or API boundary mock;
5. unit-level fallback;
6. trigger or action;
7. locator, input, or behavior anchor;
8. assertion;
9. wrapper, provider, route, fixture, or input data;
10. rendered evidence collection;
11. async handling;
12. execution command.

After any service-startup, host-startup, backend-startup, port, readiness, install, or environment failure, the Agent MUST NOT retry the same heavy setup.

The next refinement MUST improve the seed harness, switch to unit-level fallback, or mark the attempt as `REPRODUCER_INVALID`.

Stop after `MAX_ATTEMPTS`.

Do not continue by weakening the behavior contract, copying implementation logic, switching to root-cause-driven reproduction, or jumping to localization.
