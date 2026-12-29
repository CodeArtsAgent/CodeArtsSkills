# Metamorphic Testing

## Purpose

Validate whether an existing baseline reproduction (P0) is **causal and stable** by applying **metamorphic testing (MT)**.

- This step **does NOT generate P0**. P0 MUST already exist and have been executed by the reproduction step.
- This step generates:
  1) exactly **one** Metamorphic Relation (MR),
  2) **multiple** mutated variants (P1, P2, ...),
  3) execution evidence for each run,
  4) a final MT judgement: `REPRODUCED / NOT_REPRODUCED / INCONCLUSIVE`.

All outputs MUST be persisted under the provided MT workspace.


## Critical Concepts (Must Understand)

### What is Metamorphic Testing (MT)?
Metamorphic Testing is a validation technique for systems where:
- the “correct output” is hard to assert directly,
- but **relations** between multiple executions **should hold** under correct behavior.

MT validates a system by checking whether these relations remain true when inputs are transformed.

### What is a Metamorphic Relation (MR)?
An MR defines:
- a **metric** extracted from execution results (v0 for baseline, vi for variant),
- a **transform plan** describing how to produce variants from P0,
- an `expected_relation(v0, vi)` describing correct behavior,
- and a `bug_signature(v0, vi)` describing defect behavior.

### What are `expected_relation` and `bug_signature`?
They are both **formal, evaluable relational predicates** over (v0, vi):

- **`expected_relation(v0, vi)`**:
  describes how the metric should relate between P0 and a variant Pi **when the system behaves correctly**.
  It must be **qualitative and relational** (invariant / monotonic / ordering / consistency), not absolute.

- **`bug_signature(v0, vi)`**:
  describes how the metric relates **when the defect is reproduced**, i.e., the relation pattern that indicates
  the reported incorrect behavior is triggered.

They must be **mutually distinguishable**:
- They CANNOT overlap or partially imply each other.
- They MUST NOT differ only by numeric thresholds or approximate comparisons.


## Inputs (Minimal, Strict)

Provide **only**:

- `issue_name`: the issue identifier used in the canonical workspace layout.

All other inputs MUST be resolved from the canonical issue workspace.


## Canonical Paths (Derived)

### Reproduction inputs (MUST exist)

- Issue analysis:
  `{{project_root_dir}}/.opencode/issues/{{issue_name}}/analysis_results.json`

- Reproduction result:
  `{{project_root_dir}}/.opencode/issues/{{issue_name}}/reproduction/reproduction_result.json`

- Reproduction workspace:
  `{{project_root_dir}}/.opencode/issues/{{issue_name}}/reproduction/`

The step MUST fail if `reproduction_result.json` is missing.

### MT workspace (MUST be created/ensured by this step)

- MT workspace root:
  `{{project_root_dir}}/.opencode/issues/{{issue_name}}/reproduction/mt/`


## Output Contract (Must Persist)

The following files MUST be written:

- `{{mt_workspace_dir}}/mr.json`
- `{{mt_workspace_dir}}/mt_result.json`

Additionally, the step MUST persist:
- `{{mt_workspace_dir}}/variants/` (mutated files)
- `{{mt_workspace_dir}}/runs/` (per-run evidence)

No free-form output is required beyond these artifacts.


## Workflow

### Step 11.0: Ensure MT Workspace Exists (MANDATORY)

- Ensure directory exists:
  `{{project_root_dir}}/.opencode/issues/{{issue_name}}/reproduction/mt/`
- Ensure subdirectories exist:
  - `variants/`
  - `runs/`
- If they exist, reuse them and do NOT delete prior artifacts.


### Step 11.1: Load Canonical Reproduction Baseline (P0) (MANDATORY)
- From `reproduction_result.json`, resolve:
  - baseline reproducer file path (P0 test artifact path),
  - baseline execution evidence location (stdout/stderr/exit_code and any result artifacts),
  - baseline execution method (the **dedicated script** or canonical run command produced by reproduction).

Hard constraints:
- The MT execution MUST reuse the same execution context as P0.
- If the reproduction step did not persist a runnable execution entry point for P0, this step MUST stop and report failure (cannot run MT without executable baseline).


### Step 11.2: Create Exactly One Metamorphic Relation (Schema-compliant)

Design **exactly one** MR by reasoning over:
- issue semantics (expected vs actual),
- P0 code/artifact,
- P0 observed execution evidence.

The MR MUST be materialized as JSON and saved to:
`{{mt_workspace_dir}}/mr.json`

#### 11.2.1 Identify the Defect Observation Metric
- Determine **one primary observable metric** that reflects the defect.
- The metric MUST be derivable from P0 and Pi evidence (e.g., finding count, presence/absence of diagnostic, rule-id stability, structural output property).
- The metric MUST be usable in a **relational** manner (v0 vs vi), not absolute.

#### 11.2.2 Determine Mutation Target Span(s)
- Inspect P0 and locate the **minimal region** that directly contributes to the defect trigger.
- Select one or more `target_span` line ranges **originating strictly from P0**.
- The target span(s) MUST:
  - influence the metric under mutation,
  - avoid unrelated surrounding code.

#### 11.2.3 Define Mutation Strategy
- Choose a single `transform.kind` representing the mutation class.
- In `transform.notes`, specify how to mutate to produce 2+ variants such that:
  - mutations are semantics-preserving under correct behavior,
  - mutations are sufficient to expose instability if defect exists.

#### 11.2.4 Define Expected Relation (Correct Behavior)
- Define a simple relational predicate string, e.g. `vi == v0`, `vi <= v0`, `vi >= v0`.
- MUST avoid numeric thresholds/tolerances and avoid hard-coded constants.

#### 11.2.5 Define Bug Signature (Defect Behavior)
- Define a relational predicate string indicating bug trigger, e.g. `vi != v0`, `vi > v0`.
- MUST be semantically distinguishable from `expected_relation` (not a thresholded/weakened version).

#### 11.2.6 Validate MR Soundness
- Check:
  - expected_relation and bug_signature are distinguishable,
  - they do not overlap or imply each other.
- If violated, revise MR until satisfied.

#### 11.2.7 Persist MR (Schema-Strict)

- Load and treat the following schema as the **only authoritative contract**:
  `{{project_root_dir}}/.opencode/skills/issue-reproduction/schema/mr.schema.json`

- Before writing `mr.json`, you MUST ensure that:
  - all required fields defined in the schema are present,
  - no additional or undefined fields are included,
  - field names, nesting, and data types exactly match the schema,
  - all enum and constraint requirements are satisfied.

- Write the MR as a **fully schema-compliant JSON instance** to:
  `{{mt_workspace_dir}}/mr.json`

- If the MR does NOT conform to the schema, you MUST revise it and repeat this step.
  Writing a non-compliant `mr.json` is not permitted.


(If your pipeline requires strict schema validation, load schema paths from canonical schema folder and ensure conformance.)


### Step 11.3: Generate 2+ Mutated Variants (Deterministic)

- Generate at least **2** variants (recommended 3–5).
- For each variant Pi:
  - Start from P0.
  - Modify **only** the MR-defined `target_span`.
  - Keep runnable under the same execution method as P0.

Mutation site annotation (required):
- Add a minimal inline comment adjacent to the mutation stating:
  - what mutation was applied,
  - why it validates the MR.

Persist variants deterministically:
- `{{mt_workspace_dir}}/variants/mt_test_1.<ext>`
- `{{mt_workspace_dir}}/variants/mt_test_2.<ext>`
- ...


### Step 11.4: Execute P0 and All Variants Using the Reproduction Execution Context

Execution constraints:
- MUST reuse the reproduction step’s execution entry point (script/command/context).
- MUST NOT invent a new execution method for MT.
- MUST run each variant in isolation, sequentially.

Evidence persistence (per run):
- Must create the corresponding directory first.
- For baseline:
  - `{{mt_workspace_dir}}/runs/p0/`
- For each Pi:
  - `{{mt_workspace_dir}}/runs/mt_test_{i}/`

Each run folder MUST contain:
- `stdout.txt`
- `stderr.txt`
- `exit_code.txt`
- any produced artifacts (and MUST inspect contents if present)


### Step 11.5: Evaluate and Write MT Result (Canonical JSON)

For each variant:
- Extract `v0` and `vi` according to `mr.metrics`.
- Evaluate:
  - if `bug_signature(v0, vi)` holds → variant = REPRODUCED
  - else if `expected_relation(v0, vi)` holds → variant = NOT_REPRODUCED
  - else → variant = INCONCLUSIVE

Aggregate final judgement:
- if any variant = REPRODUCED → final = REPRODUCED
- else if any variant = NOT_REPRODUCED → final = NOT_REPRODUCED
- else → final = INCONCLUSIVE

- Load and treat the following schema as the **only authoritative contract**:
  `{{project_root_dir}}/.opencode/schema/mt_result.schema.json`
- Write final result as a **fully schema-compliant JSON instance** to: `{{mt_workspace_dir}}/mt_result.json`


## Hard Prohibitions (Anti-laziness Rules)

- MUST NOT output a judgement without executing variants and persisting run evidence.
- MUST NOT skip MT because P0 “looks convincing”.
- MUST NOT substitute reasoning text for `mr.json` + `mt_result.json`.
- MUST NOT change execution context between P0 and Pi.
