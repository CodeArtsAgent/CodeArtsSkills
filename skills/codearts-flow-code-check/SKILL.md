---
name: codearts-flow-code-check
description: "[What it does] Prefer CodeArts Check cloud checking for incremental code static check + fix, degrading to built-in standards + code smell detection [When to use] Phase 4/B3 or when invoking code check independently [Key features] CodeArtsCheck cloud checking + incremental scope + three-stage workflow + degradation fallback + Gate Schema + flowType adaptation + mandatory file existence verification + SDD enhancement + skill_calls support [Commercial edition 2026-10-26] The internal codecheck plugin has been replaced by hcloud CodeArtsCheck (note: internal rule sets such as G.CNS.02 are not equivalent)"
version: 2.3.0
---

# Codearts Flow Code Check - Code check

**Explicit triggers**: `/codearts-flow:code-check`, `/codearts-flow` (Phase 4/B3)

**Implicit triggers**: code check, standards check, code smell detection

---

## Constraint rules

**Key constraints**:
- CHK-01: ❌ Prohibited to skip Pre-Check (RULE-2 pre-verification)
- CHK-02: ❌ Prohibited to mark complete before code-check-validation.yaml is generated (RULE-2 artifact verification)
- CHK-03: ❌ Prohibited to skip the Post-Verify verification step (RULE-2 artifact verification)
- CHK-04: ❌ Prohibited to skip Git change detection (incremental checking requires determining the check scope)
- CHK-05: ❌ Prohibited to skip code check when codecheck is unavailable; you must degrade to the built-in check
- CHK-06: ❌ Prohibited to automatically install the codecheck plugin without the user's explicit consent
- CHK-07: ❌ Prohibited for the Bash command of codecheck pre-ai-fix to not set timeout=600000ms
- CHK-08: ❌ Prohibited to skip compile verification and go directly to code check (unless the project has no compilation requirement)
- CHK-09: ❌ Prohibited to use compile instead of install in multi-module Maven projects (downstream modules cannot find upstream artifacts)
- CHK-10: ❌ Prohibited to mark overall_status as Pass when compilation fails

**flowType allowed values**:
| Value | Validation artifact | Document sync check items |
|-----|----------|--------------|
| requirement_dev | code-check-validation.yaml | proposal.md, delta-design.md, Git commits |
| bug_fix | fix-codecheck-validation.yaml | bug-analysis.md, Git commits |
| frontend_dev | code-check-validation.yaml | proposal.md, ui-description.md, delta-design.md, Git commits |

**overall_status allowed values**:
| Value | Meaning |
|-----|------|
| Pass | All check items passed |
| Warning | Non-blocking warnings exist; can continue |
| Fail | Blocking failures exist; cannot continue |

**workflow_type allowed values**:
| Value | Description |
|-----|------|
| requirement_dev | Requirement development flow (default) |
| bug_fix | Bug fix flow |
| frontend_dev | Frontend development flow |
| quick_iteration | Quick iteration flow (usually skips code-check) |
| emergency_fix | Emergency fix flow (usually skips code-check) |

**Check engine degradation levels**:
| Level | Condition | Check engine | Validation artifact format |
|------|------|---------|----------------------|
| L0 | codecheck installed and available | codecheck full scan + fix | codecheck_engine + document_sync |
| L1 | codecheck installation failed | huawei-java-coding-standards + code-smell-detector | standards_check + code_smell + document_sync |
| L2 | User refused installation | Same as L1 | Same as L1 |

---

## Steps

### Step 1: Pre-check (BLOCKING - must execute)

**flowType determination**: read workflow_type; default to requirement_dev when missing

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**Execution**:
1. Read state.yaml and verify that currentPhaseName is 'code-check'
2. Read workflow_type to determine flowType (default requirement_dev when missing)
3. Execute Gate Schema validation: check the existence of required_artifacts files
4. Execute Git change detection to determine the incremental check scope:
   - Execute `git status --short` to check whether there are workspace changes
   - Note: codecheck incremental checking by default checks only committed or staged changes, and **does not check untracked new files (untracked)**
   - If there are untracked new files related to this requirement, you should first `git add` these files (add only the new files related to this requirement, not tool artifacts such as .cac/, .codecheckcli/), so that they are included in the incremental check scope
   - Has changes → record as "workspace change mode"; incremental checking does not pass commit range parameters (codecheck automatically detects Git changed files)
   - No changes → execute `git log -1 --format=%H` to obtain the most recent commit id, recorded as "commit mode"
   - When the user specifies a multi-commit range, execute `git log --format=%H` to obtain the start and end commit ids of the range

> [COMMERCIAL-2026-10-26] **commit range parameter description (commercial edition)**: the cloud check scope is determined by the repository branch bound to the CodeArts Check task; the incremental scope (workspace change/single commit/multi-commit range) is recorded in the compile_check.command and check scope fields of code-check-validation.yaml, for defect attribution and reporting. ~~The original internal codecheck CLI's --commitid/--range parameter-passing chain has been blocked along with the internal check product~~.

**Output**: Pre-Check complete, flowType identified, incremental check scope determined

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml exists and currentPhaseName is 'code-check'
- [ ] flowType has been identified (requirement_dev/bug_fix/frontend_dev)
- [ ] All Gate Schema required_artifacts exist
- [ ] Git change detection has been executed and the check scope determined (workspace change mode or commit mode)

**Prohibited actions**:
- ❌ Must not skip state.yaml validation and enter Step 2 directly
- ❌ Must not skip Git change detection (the incremental check scope depends on this result)
- ❌ Must not skip Gate Schema validation

---

### Step 1.5: Compile verification (BLOCKING - code that does not compile is not worth static checking)

**Checkpoint**: verify that the code compiles; code that does not compile does not enter static checking

**1.5.1 Obtain the build command**

Obtain the build command according to the following priority:

1. **Preferred path**: read the `build_command` field in `codebase-structure.md` in the project root
   - Exists and has build_command → use it directly

2. **Second choice path**: codebase-structure.md does not exist → invoke `skill(name="fix-build-command")` to generate and verify the build command
   - skill available → after generation, return to path 1 to use it
   - skill unavailable (not installed) → proceed to path 3 to infer it yourself

3. **Fallback path**: detect the project type yourself to infer the build command
   - Detected `pom.xml` exists → Maven project; further detect whether it is multi-module:
     - The root pom.xml's `<modules>` tag contains submodules → multi-module project; the command is `mvn clean install -Dmaven.skip.test=true`
     - No `<modules>` tag → single-module project; the command is `mvn clean compile`
     - If the project root has a `-s settings.xml` file, append `-s settings.xml` to the end of the command
   - Detected `package.json` exists and there is no pom.xml → frontend project; the command is `npm run build` (if package.json has no build script, use `npm run compile`)
   - Detected `setup.py` or `pyproject.toml` exists → Python project; skip compilation (no compilation step)
   - None of the above match → skip compile verification and record "the project has no compilation requirement"

Maven project build command rules (aligned with the fix-build-command skill):
- MUST use the global `mvn`; prohibited to use mvnw/mvnw.cmd
- Multi-module projects MUST use `mvn clean install -Dmaven.skip.test=true` (the base module must be installed to the local repository first so that service can compile)
- Single-module projects can use `mvn clean compile`
- If the project has `-s settings.xml`, MUST retain it

> ⚠️ **Prohibited to rely on previous compilation results**: even if compilation succeeded in the development phase or in previous operations, you must still actually execute the build command in this step to verify the exit code. The purpose of compile verification is to confirm that the **current code** compiles; previous compilation results cannot represent the current state.

**1.5.2 Execute compilation**

Execute the build command; **you must set timeout=600000ms** (compilation may take several minutes):
```
Bash: {build_command}
timeout: 600000
```

**1.5.3 Determine the compilation result**

| Compilation result | Meaning | Follow-up action |
|----------|------|----------|
| exit code = 0 | Compilation succeeded | Continue to Step 2 code check |
| exit code ≠ 0 | Compilation failed | BLOCKING → record the compilation error, ask the user to fix and retry / skip and continue checking |

**Compilation failure handling**:
1. Extract a compilation error summary (the first 20 lines of error information)
2. Ask the user: fix the compilation error and retry / skip compilation and continue checking (record a warning)
3. The user chooses to skip → record `compile_check: { status: Skipped }` in the validation artifact; overall_status is downgraded to Warning

**Project type adaptation**:
- Pure frontend project (has package.json but no pom.xml): execute `npm run build`
- Python project: skip (Python has no compilation step)
- Projects with no compilation requirement (pure document/configuration changes): skip and record "the project has no compilation requirement"

**Output**: Compile verification complete, compilation result (success/failure/skipped)

**Gate conditions** (all must be satisfied to enter Step 2):
- [ ] The build command has been obtained (from codebase-structure.md or the fix-build-command skill)
- [ ] Compilation has been executed (success or failure handled)
- [ ] Compilation succeeded or the user confirmed skipping

**Prohibited actions**:
- ❌ Must not skip compile verification and enter Step 2 directly (unless the project has no compilation requirement)
- ❌ Must not mark overall_status as Pass when compilation fails
- ❌ Must not use compile instead of install in multi-module Maven projects

---

### Step 2: Execute (BLOCKING - blocks follow-up)

**Checkpoint**: execute code check and generate the validation artifacts

**2.1 Flow type identification**

**flowType read**: requirement_dev/frontend_dev → code-check-validation.yaml, bug_fix → fix-codecheck-validation.yaml

**2.2 Code check execution (flowType adaptation)**

This step prefers the external codecheck plugin engine (L0), and degrades to built-in checking (L1/L2) when unavailable. Detection and result merging use the attached scripts to ensure determinism.

> ⚠️ The following 2.2.1 → 2.2.6 are the **mandatory flow**; they must be executed in order under all circumstances, and it is prohibited to skip any sub-step and choose the check method directly.

**2.2.1 hcloud CodeArtsCheck availability detection (must be executed first; do not skip) [commercial edition replaces the original codecheck plugin detection]**

Execute the detection command (deterministic):
```
Bash: hcloud CodeArtsCheck ShowRulesetInfo --cli-profile=default --cli-region=<region> --ruleset_id=<ruleset_id>
```
(or any CodeArtsCheck read-only API liveness probe)
Read the result:
- Returns normally (hcloud is authenticated and CodeArtsCheck is available) → enter the **L0 CodeArts Check cloud path**
- Errors such as APIGW.0301/401/network error → use AskUserQuestion to ask whether to configure hcloud authentication:
  - The user agrees to configure → guide them to execute `hcloud configure set` (AK/SK), then re-detect and confirm
    - Confirmation succeeds → enter the **L0 CodeArts Check cloud path**
    - Confirmation fails → enter the **L1 degradation path** (record a warning)
  - The user refuses → enter the **L2 degradation path** (record a warning)

> [COMMERCIAL-2026-10-26] Commercial edition responsibility layering: the L0 path performs cloud checking via hcloud CodeArtsCheck (the original internal codecheck plugin and its codecheckcli CLI are internal products and do not exist in the commercial environment). **Note that rule sets are not equivalent**: internal rules (such as G.CNS.02) may yield different conclusions from the CodeArts public cloud rule sets, and the rule set difference must be noted in the check report.

**2.2.2 L0 codecheck path — three-stage workflow orchestration**

`{skillDir}` is the absolute path of the codecheck skill directory returned by the detection script. `{projectRoot}` is the root directory of the project being checked (i.e. cwd).

`{checkArgs}` are the incremental check scope parameters, determined by the Git change detection result in Step 1:
- Workspace change mode (uncommitted changes) → `{checkArgs}` is empty (codecheck automatically detects Git changed files)
- commit mode (single commit) → `{checkArgs}` is `--commitid {commitid}`
- commit mode (multi-commit range) → `{checkArgs}` is `--commitid {from_commitid},{to_commitid}`

> [COMMERCIAL-2026-10-26] If the cloud check results are abnormal (e.g. 0 alerts but there are actually changed files), the agent should verify the scan scope and trigger branch of the check task via the CodeArts console, then re-run RunTask to verify after confirmation.

**Stage 1: pre-ai-fix (before AI fix: cloud check + quick fix) [commercial edition: the original internal three-stage scripts have been replaced]**

```
Bash: hcloud CodeArtsCheck RunTask --cli-profile=default --cli-region=<region> --task_id=<task_id>
Bash: hcloud CodeArtsCheck ShowTaskInfo --cli-profile=default --cli-region=<region> --task_id=<task_id>
Bash: hcloud CodeArtsCheck ListTaskDefects --cli-profile=default --cli-region=<region> --task_id=<task_id>
```
(The check task is created via the CodeArts console or CreateTask and bound to a repository branch; the incremental scope = the commit range determined by the Git change detection result)
- **Must set timeout=600000ms** (CHK-07; cloud checking may take several minutes)
- After execution, read the status returned by the task details and branch by status (corresponding to the original workflow-state.json semantics):

| status | reason | Meaning | Next step |
|--------|--------|------|--------|
| `completed` | `zero_defect` | First check reported 0 alerts | Skip stages 2 and 3 and go directly to 2.2.5 result merging |
| `completed` | `zero_defect_after_quickfix` | 0 alerts after quick fix | Skip stages 2 and 3 and go directly to 2.2.5 result merging |
| `skip_quickfix` | `no_quick_fixable` | Alerts exist but none are quick-fixable | Enter stage 2 |
| `ready_for_aifix` | `normal` | Remaining alerts after the quick fix | Enter stage 2 |

**Stage 2: ai-fix (AI intelligent fix)** — executed only when the status of pre-ai-fix is not completed

Read and execute all stages of `{skillDir}/references/ai-fix-task.md` (blacklist filtering → split defect report → parallel sub-agent fix → acceptance).
- ❌ **Prohibited** to trigger this stage via `skill(name="codecheck-for-cleancode")` (codecheck ai-fix-task.md explicitly prohibits this to avoid circular calls)
- ✅ Correct method: use the Read tool to read `{skillDir}/references/ai-fix-task.md` and execute according to its instructions
- ai-fix-task.md internally fixes in parallel via sub-agents (Task tool), with a 1:1 mapping; prohibited to merge sub-reports
- After the AI fix completes, proceed to stage 3

**Stage 3: post-ai-fix (after AI fix: re-check + render report)** — executed only when stage 2 was executed

```
Bash: hcloud CodeArtsCheck RunTask --cli-profile=default --cli-region=<region> --task_id=<task_id>
Bash: hcloud CodeArtsCheck ListTaskDefects --cli-profile=default --cli-region=<region> --task_id=<task_id>
```
(After the AI fix, re-execute the cloud check task and query the defect convergence)
- **Must set timeout=600000ms**
- Render the report (optional; generate an HTML report):
```
Bash: python {skillDir}/scripts/report-renderer.py --working-dir {projectRoot} --check-prefix .codecheckcli/prefix-codecheck-result.json --check-postfix .codecheckcli/codecheck-result.json --quick-fix .codecheckcli/fix-defect-info.json --ai-fix .codecheckcli/ai-fix-result.json
```

**2.2.3 L1/L2 degradation path — built-in checking**

Execute the original built-in check logic:
- **Programming Standards Check**: invoke `skill(name="huawei-java-coding-standards")`; on non-blocking failure, record a warning and continue
- **Code Smell Detection**: invoke `skill(name="code-smell-detector")`; on non-blocking failure, record a warning and continue

**2.2.4 Document Sync Check** (flowType adaptation — codearts-specific, executed on all paths)

- requirement_dev: verify the artifacts proposal.md, delta-design.md, Git commits
- bug_fix: verify the artifacts bug-analysis.md, Git commits
- frontend_dev: verify the artifacts proposal.md, ui-description.md, delta-design.md, Git commits

**2.2.5 Result merging + generate validation artifacts**

**L0 codecheck path**:
```
Bash: node $HOME/.cac/plugins/marketplaces/aimarket/codearts-halo-engine/skills/codearts-flow-code-check/scripts/merge-codecheck-result.js --working-dir {projectRoot}
```
- Read the `codecheck_engine` YAML fragment from stdout (the script deterministically computes the severity distribution and status)
- Combined with the Document Sync Check results, generate code-check-validation.yaml:
  - `overall_status` + `compile_check` + `codecheck_engine` + `document_sync`
- overall_status determination (compilation result participates):
  - compile_check=Fail → **Fail** (failure to compile is judged as failed directly)
  - compile_check=Pass/Skipped and codecheck_engine.remaining=0 and document_sync passes → Pass
  - compile_check=Pass/Skipped and remaining>0 with only suggestion/info level, or document_sync warnings → Warning
  - codecheck_engine has unfixed critical/major → Fail
- compile_check field format: `compile_check: { status: Pass|Fail|Skipped, command: "{build_command}" }`

**L1/L2 degradation path**:
- Keep the original 3-item format: `overall_status` + `standards_check` + `code_smell` + `document_sync`

**Generate validation result** (flowType adaptation):
- requirement_dev/frontend_dev: `{runtimeDir}/codespec/changes/{change_name}/code-check-validation.yaml`
- bug_fix: `{runtimeDir}/codespec/changes/{change_name}/fix-codecheck-validation.yaml`

**2.2.6 Generate code-check-report.md**

Summarize the check results into `{runtimeDir}/codespec/changes/{change_name}/code-check-report.md` (meeting the workflow.yaml verify artifact requirement):
- L0 path: contains the codecheck engine check results (total_defects, severity distribution, fix status) and the Document Sync Check results
- L1/L2 path: contains the standards check results, code smell detection results, and Document Sync Check results
- **Must contain the "Check Results" keyword** (workflow.yaml content_rule requirement)

**SDD enhancement — code-to-specification consistency verification (optional)**:

1. Execute: detect whether the `skills/sdd-validate-code` directory exists
2. Decision result: exists → execute Phase 4.5a: `skill(name="sdd-validate-code")` and generate `validate-code.md`
3. Decision result: does not exist → skip
4. Decision result: SDD verification fails → record a warning and continue (non-blocking principle)

**Execution**:
1. Execute codecheck plugin detection (2.2.1)
2. Execute the check engine according to the L0 or L1/L2 path (2.2.2 / 2.2.3)
3. Execute Document Sync Check (check items adapted by flowType) and record the results (2.2.4)
4. Merge the results to generate code-check-validation.yaml or fix-codecheck-validation.yaml (2.2.5)
5. Generate code-check-report.md (2.2.6)

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] codecheck plugin detection has been executed (the L0/L1/L2 path has been determined)
- [ ] The check engine has been executed (L0: three-stage workflow complete; L1/L2: standards check + code smell detection complete)
- [ ] Document Sync Check has been executed (results recorded)
- [ ] The code-check-validation.yaml or fix-codecheck-validation.yaml file actually exists (under `{runtimeDir}/codespec/changes/{change_name}/`)
- [ ] The code-check-report.md file actually exists and contains the "Check Results" keyword

**Prohibited actions**:
- ❌ Must not skip codecheck plugin detection and use the degradation path directly (unless detection fails)
- ❌ Must not skip the L0 path and use the degradation path when codecheck is available
- ❌ Must not generate validation artifacts when the 3 check items are not all complete
- ❌ Must not continue to Step 3 when overall_status=Fail is generated
- ❌ Must not trigger the ai-fix stage via skill(name="codecheck-for-cleancode") (to avoid circular calls)

---

### Step 2.1: Skill Calls execution (added in v4.2.0)

**Execution timing**: after Step 2 finishes executing, execute the skill_calls passed by the orchestrator

1. Execute: check whether the context passed by the orchestrator contains skill_calls
2. Decision result: no skill_calls → skip this step and continue to the next step
3. Decision result: has skill_calls → extract the skill_calls list corresponding to the current step
4. Execute: execute grouped by position:
   - `after` group: invoke `skill(name="$skill_name")` in sequence in skill_calls list order
5. Execute: for each skill_call of type after, invoke `skill(name="$skill_name")`
6. Decision result: skill invocation succeeds → record the artifact and continue to the next one
7. Decision result: skill invocation fails → record a warning and continue non-blocking

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] The skill_calls list has been checked (execute if it exists, skip if not)
- [ ] All after-type skill_calls have been invoked in order
- [ ] Failures in skill_calls execution have been recorded as warnings (non-blocking)

**Prohibited actions**:
- ❌ Must not ignore the skill_calls passed by the orchestrator
- ❌ Must not skip skill_calls and proceed directly to the next step
- ❌ Must not block the main flow due to skill_calls execution failures

---

### Step 3: Post-verification (BLOCKING - must execute)

**3.1 Verify artifact completeness**
**Requirement development flow**: the code-check-validation.yaml file actually exists + overall_status=Pass/Warning
**Bug Fix flow**: the fix-codecheck-validation.yaml file actually exists + overall_status=Pass/Warning

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] The validation artifact file actually exists and overall_status is Pass or Warning

**Prohibited actions**:
- ❌ Must not skip the validation artifact completeness check
- ❌ Must not update state.yaml to enter the next phase when overall_status=Fail

---

### Step 4: Transition to subsequent phases

> **⚠️ Important**: this step only confirms that this phase is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (requirement development is usually Phase 5 testing; Bug fix is usually B4).

**Gate conditions** (all must be satisfied to mark complete):
- [ ] executionMode has been identified
- [ ] The transition information has been recorded in state.yaml

**Prohibited actions**:
- ❌ Must not perform the phase transition before Step 3 is complete
- ❌ Must not skip the executionMode determination

---

## State operations

**Read**: flowId, change_name, currentPhase, executionMode, flowType
**Write**: currentPhase, products.code-check-validation.yaml/fix-codecheck-validation.yaml, products.code-check-report.md
**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## Skill Integration

- **codecheck-for-cleancode**: codecheck CLI full scan + quick fix + AI fix (Step 2.2 L0 PRIMARY; detects at runtime whether the plugin is installed; if not, asks the user before installing or degrading)
- **huawei-java-coding-standards**: Huawei DKBA standards check (Step 2.2 L1/L2 degradation fallback)
- **code-smell-detector**: code smell detection (Step 2.2 L1/L2 degradation fallback)

---

## Output artifacts (CodeSpec specification)

- **code-check-validation.yaml**: `{runtimeDir}/codespec/changes/{change_name}/code-check-validation.yaml` - requirement development code check validation result
- **fix-codecheck-validation.yaml**: `{runtimeDir}/codespec/changes/{change_name}/fix-codecheck-validation.yaml` - Bug Fix code check validation result
- **code-check-report.md**: `{runtimeDir}/codespec/changes/{change_name}/code-check-report.md` - code check report (workflow.yaml verify artifact)

---

## Error handling

- **Phase mismatch**: return to orchestrator
- **No Git changes**: when there are no workspace changes and no commit records, prompt the user that there is no code to check
- **Build command missing**: codebase-structure.md has no build_command → invoke the fix-build-command skill to generate it
- **Compilation timeout**: still not complete after timeout=600000ms → ask the user whether to increase the timeout or skip
- **Compilation failure**: record the error summary, set overall_status=Fail, and ask the user to fix/skip
- **codecheck plugin not installed**: ask the user whether to install it; if refused or failed, degrade to built-in checking
- **codecheck pre-ai-fix timeout/failure**: degrade to built-in checking and record a warning
- **codecheck artifacts missing**: the merge script returns Fail status; record a warning
- **Standards check failure**: record a warning and continue (non-blocking)
- **Document missing**: ask the user to sync
- **State update failure**: retry 3 times

---

## Anti-hallucination checklist

- ❌ "The check should have passed" → must read the check report to verify the result
- ❌ "There are probably no fatal issues" → must compute fatal_count from the report
- ❌ "The code quality should be fine" → must verify that the check report file exists and its content is complete
- ❌ "codecheck should be installed" → must execute the detection script and read the JSON result to confirm the installed field
- ❌ "codecheck executed successfully" → must read workflow-state.json to confirm the status field
- ❌ "Compilation should pass" → must actually execute the build command to verify the exit code
- ❌ "mvn compile is equivalent to mvn install" → multi-module projects must use install (downstream modules cannot find upstream compile artifacts)
