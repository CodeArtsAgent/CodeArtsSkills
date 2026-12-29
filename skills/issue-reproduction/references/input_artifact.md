### Step 4: Confirm Input Artifact Specification and Consumption Context (INPUT_ARTIFACT)

#### Goal

Confirm the **type, minimal structure, and consumption mode** of the input artifact required to trigger the defect, and derive a **repo-hardened execution context** that consumes the artifact through the selected DTI (**INPUT_ARTIFACT**).

---
#### Authority & evidence

- If `{{project_root_dir}}/codebase-structure.md` exists, MUST load and treat it as the **primary hint source** for candidate commands / entrypoints that **consume external artifacts**.
- You MUST NOT invent commands without repository evidence.
- However, you MAY perform **evidence-driven, minimal command hardening** to make candidate commands runnable in this repo.


#### Step 4.1: Confirm Input Artifact Type and Minimal Structure

- Based on `analysis_results.json` and repository evidence, you MUST confirm:

    - the input artifact **type** (e.g., JSON/YAML/XML/binary/directory),
    - the **minimal required structure** (fields, hierarchy, presence constraints),
    - any required **format-level constraints** (schema, version, magic header, file extension).
- You MUST derive this information **only from repository evidence**, including:

    - sample inputs / fixtures,
    - documented input formats,
    - input parsing code or configuration.
- You MUST NOT determine or assume **concrete content values** in this step.

---

#### Step 4.2: Confirm Artifact Consumption Mode (Mandatory)

- You MUST identify **how the SUT consumes the input artifact**, choosing exactly one supported mode:

    - CLI argument (e.g., `--input <path>`),
    - stdin redirection,
    - configuration reference (config file / config key),
    - fixture or directory discovery mechanism.
- The chosen consumption mode MUST be supported by **explicit repository evidence**, such as:

    - CLI usage documentation,
    - CI scripts,
    - sample commands,
    - code-level readers/loaders.
- You MUST record the selected consumption mode and its evidence.

---

#### Step 4.3: Confirm Input Entry Point and Execution Context

- Based on the confirmed consumption mode, you MUST identify:

    - the **input entry point** (reader/loader/command/subcommand) responsible for consuming the artifact,
    - the corresponding **execution entry** (command or program) that activates this path.
- You MUST derive candidate `build_cmd` / `run_cmd` from:

    - `codebase-structure.md` (if present),
    - repository documentation,
    - CI configurations.
- You MUST NOT invent commands without repository evidence.

---

#### Step 4.4: Repo-Local Execution Hardening (Config Discovery)

Before finalizing `build_cmd` / `run_cmd`, you MUST search the repository for **repo-local execution constraints**, including:

- tool wrappers (wrapper scripts/binaries),
- build-tool configuration directories,
- files defining registries / mirrors / proxies / repositories,
- CI configs exporting env vars or passing config flags,
- repository docs describing internal mirrors or toolchain setup.

You MUST:

- record all discovered configurations as evidence,
- select the **most repo-local** applicable configuration(s),
- apply them using **minimal command rewrites only** (no target or build-system changes).

---

#### Step 4.5: Persist Execution Context (MANDATORY)

- You MUST persist the confirmed execution context as:

```
{{reproduction_workspace}}/execution_context.json
```

- The generated file MUST conform to:

```
{{project_root_dir}}/.opencode/schema/execution_context.schema.json
```
- The path of generated input artifact MUST be in `{{reproduction_workspace}}`.
---

### Step 5: Generate Exactly One Minimal Input Artifact

#### Goal

Generate **exactly one** input artifact that conforms to the confirmed specification and is consumable by the SUT via the confirmed execution context.

---

#### Rules

- The artifact MUST:

    - match the confirmed type and minimal structure from Step 4.1,
    - correspond exactly to the consumption mode confirmed in Step 4.2,
    - represent **exactly one defect-triggering scenario**.
- Every byte/line MUST directly contribute to triggering or observing the defect.
- No randomness, no external inputs, no network access unless explicitly required.
- Artifact paths MUST be absolute and MUST match those referenced in `execution_context.json`.

You MUST persist all generated artifact files under the reproduction workspace.

---

### Step 6: Create Dedicated Execution Script (Single Entry Point)

#### Goal

Create a single, deterministic execution entry that runs the reproduction exactly as specified.

---

#### Rules

- You MUST generate exactly one execution script:

```
{{reproduction_workspace}}/run_repro.sh
```

- The script MUST:

    - execute `build_cmd` (if non-empty),
    - execute `run_cmd` to consume the generated input artifact,
    - operate using **absolute paths only**.
- The script MUST NOT:

    - re-derive commands,
    - infer outcomes,
    - embed verdict or correctness logic.

The script is responsible for **execution only**.

---

### Step 7: Execute and Collect Raw Evidence

#### Goal

Execute the reproduction deterministically and collect **raw, uninterpreted evidence**.

---

#### Rules

- You MUST execute the reproduction **exclusively via `run_repro.sh`**.
- You MUST persist the following artifacts and any outputs of this execution under the reproduction workspace:
    - `stdout.txt`
    - `stderr.txt`
    - `exit_code.txt`
    - any output results of SUT

- You MUST NOT:

    - assess reproduction correctness,
    - infer success or failure,
    - modify any artifact after execution.

---


### Step 8: Assess Reproducer Correctness (INPUT_ARTIFACT, Mandatory)

* Compare the execution evidence (`stdout.txt`, `stderr.txt`, `exit_code.txt`, and any produced artifacts) against `analysis_results.json`, focusing on:

    * defect preconditions (environment/config assumptions relevant to artifact consumption),
    * **input artifact structural requirements** (type/format/schema/version/required fields),
    * **artifact consumption mode** and binding (CLI arg/stdin/config/fixture discovery),
    * observable bug signature (error message pattern, crash type, incorrect output signature, etc.).

* Confirm whether the reproducer:

    1. **encodes required preconditions** for artifact consumption (as described in the issue),
    2. **ensures the SUT actually consumes** the artifact generated in Step 5 via the declared `run_cmd`,
    3. provides an **issue-consistent observable signature** that can be checked deterministically from collected evidence.

* Determination rules (Mandatory, evidence-driven):

    * If the evidence does NOT show that the artifact was consumed (e.g., tool reports missing/ignored input, wrong mode, wrong path),
      mark as `REPRODUCER_INVALID` (do NOT conclude `NOT_REPRODUCED`).
    * If the artifact consumption is correct but the artifact **does not satisfy format/structure constraints** implied by the issue/repo evidence,
      mark as `REPRODUCER_INVALID`.
    * If artifact consumption and structure are correct but the expected bug signature is absent,
      you MAY proceed with bounded refinement (Step 9) before considering `NOT_REPRODUCED`.

* If reproducer correctness is NOT confirmed:

    * mark the attempt as `REPRODUCER_INVALID`,
    * you MUST NOT conclude `NOT_REPRODUCED`,
    * proceed to Step 9 to refine.

---

### Step 9: Iterative Refinement (INPUT_ARTIFACT, Bounded)

Trigger:

* Reproducer marked as `REPRODUCER_INVALID`, or
* execution blocked by concrete errors.

Refinement order (MUST follow):

1. **Artifact Specification / Consumption Refinement (Highest Priority)**

* Adjust the reproduction to ensure the SUT consumes the artifact as intended:

    * fix `run_cmd` binding to the artifact path(s),
    * switch consumption mode ONLY if supported by repo evidence (CLI arg ↔ stdin ↔ config_ref ↔ fixture discovery),
    * align with repo-local documented conventions (subcommand/flag name/expected directory layout).
* Evidence gate:

    * every adjustment MUST be directly motivated by observed logs/errors or repo evidence.

2. **Input Artifact Content Refinement (Second Priority)**

* Adjust the generated artifact instance to better satisfy:

    * required schema/version/extension,
    * required fields and minimal structure,
    * the issue-implied triggering characteristics.
* Constraints:

    * keep exactly one scenario,
    * minimal change per iteration,
    * no unrelated content.

3. **Execution Context Refinement (Only if Evidence Requires)**

* Modify build/run context ONLY when indicated by errors:

    * dependency resolution failures,
    * missing tool wrapper/config,
    * symbol resolution/build failures,
    * missing resources required for artifact consumption.
* You MUST apply minimal repo-local hardening only (wrapper/config/env from repo evidence).

4. **Issue-Fixed Hypothesis (Last Resort)**

* Allowed ONLY if:

    * artifact consumption correctness has been confirmed,
    * input artifact satisfies the confirmed structure constraints,
    * execution context is correct,
    * repeated executions yield stable non-reproduction with consistent evidence.

Constraints:
* `MAX_ATTEMPTS = 10`
---
