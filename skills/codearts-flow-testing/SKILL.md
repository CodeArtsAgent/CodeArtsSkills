---
name: codearts-flow-testing
description: "[What it does] Write and execute unit tests, ensuring delta code coverage and functional correctness [When to use] Phase 5/B5 or when invoking testing independently [Key features] Multi-language test frameworks + incremental test generation + flowType adaptation + Gate Schema + mandatory test report generation + skill_calls support"
version: 2.0.0
---

# Codearts Flow Testing - Automated testing

## Trigger conditions

**Explicit triggers**: `/codearts-flow:testing`, `/hw-test`

**Implicit triggers**: automated testing, unit testing, UI testing, test report

---

## Constraint rules (referencing the centralized library)

**Key constraints**:
- TEST-01: Prohibited to skip the pre-check (RULE-2 pre-verification)
- TEST-02: Prohibited to mark complete without verifying artifacts (RULE-2 artifact verification)
- TEST-03: Prohibited to skip test-validation.yaml generation
- TEST-04: Prohibited to skip test report generation (test-report.md must exist)

**test_framework allowed values**:
| Value | Test command | Project type |
|-----|----------|----------|
| maven | `mvn test` | Java/Spring Boot |
| npm | `npm test` | TypeScript/React |
| pytest | `pytest` | Python |

**validation_result_status allowed values**:
| Value | Meaning |
|-----|------|
| Pass | All tests passed; can continue |
| Warning | Non-blocking warnings exist; can continue |
| Fail | Blocking failures exist; cannot continue |

**flowType allowed values**:
| Value | Validation artifact | Pre-artifact |
|-----|----------|----------|
| requirement_dev | test-validation.yaml | code-check-validation.yaml |
| bug_fix | fix-test-validation.yaml | fix-codecheck-validation.yaml |
| frontend_dev | test-validation.yaml | code-check-validation.yaml |
| quick_iteration | test-validation.yaml | dev-validation.yaml |
| emergency_fix | test-validation.yaml | dev-validation.yaml |

**workflow_type allowed values**:
| Value | Description |
|-----|------|
| requirement_dev | Requirement development flow (default) |
| bug_fix | Bug fix flow |
| frontend_dev | Frontend development flow |
| quick_iteration | Quick iteration flow |
| emergency_fix | Emergency fix flow |

---

## Steps

### Step 1: Pre-check (BLOCKING)

**Verification items**: currentPhaseName is 'testing' (read from state.yaml, do not hard-code a number), change_name exists, the test framework is available

**Gate Schema validation (RULE-2)**: read gate_schema.required_artifacts of the workflow template and verify that the files exist in codespec/changes/{change_name}/

**workflow_type adaptation**: read workflow_type; default to requirement_dev when missing

**Scripted execution (recommended)**: execute `bash scripts/testing-precheck.sh` to automatically complete the state.yaml validation, project type detection, and test framework availability detection

**Manual execution**:
1. Read state.yaml and verify that currentPhaseName is 'testing'
2. Read workflow_type to determine flowType (default requirement_dev when missing)
3. Execute Gate Schema validation: check the existence of required_artifacts files
4. Detect the project type and test framework availability (Java→mvn, TypeScript→npm, Python→pytest)

**Output**: Pre-Check complete, change_name, project type, test framework

**Gate conditions** (all must be satisfied to proceed to the next step):
- [ ] state.yaml exists and currentPhaseName is 'testing'
- [ ] The change_name field exists and is non-empty
- [ ] flowType identified (requirement_dev or bug_fix)
- [ ] All Gate Schema required_artifacts exist
- [ ] The test framework has been identified and is available

**Prohibited actions**:
- Must not skip state.yaml validation and execute tests directly
- Must not continue executing when change_name is missing
- Must not force-execute test commands when the test framework is unavailable
- Must not skip Gate Schema validation

---

### Step 2: Execute (execute tests, YOU MUST)

**2.1 Execute unit tests**

**2.1.1 Unit test generation (delta code coverage)**

1. Execute: detect the delta code files (Glob pattern detection of the changed file list under `codespec/changes/{change_name}/`)
2. Execute: invoke `skill(name="java-ut-generator")` to automatically complete unit tests for the delta code
3. Decision result: skill available → continue test execution; skill unavailable → skip and record to user_decisions; detect test files manually

**2.1.2 Test execution**

1. Execute: select the test command by test_framework:
   - **maven**: `mvn test`
   - **npm**: `npm test`
   - **pytest**: `pytest`
2. Decision result: tests pass → go to 2.1.3; tests fail → invoke `skill(name="unit-test-fixer")`
3. Decision result: retest after fixing → if passed, go to 2.1.3; still fails → ask the user whether to continue

**2.1.3 Boundary test analysis**

1. Execute: invoke `skill(name="test-edge-case-analyzer")` to identify missed boundary test scenarios
2. Decision result: missed scenarios found → add boundary test cases and rerun the tests; none missed → continue
3. Decision result: skill unavailable → skip and record to user_decisions

**2.2 Execute UI tests (conditionally triggered)**

1. Execute: check the `ui_test.enabled=true` configuration in hw-codearts-flow.yaml
2. Decision result: enabled=true → execute UI automation tests; enabled=false → skip and record to user_decisions
3. Decision result: UI test tool unavailable → skip UI tests and record to user_decisions

**2.3 Generate the test report (TEST-04 mandatory execution)**

1. Execute: invoke `skill(name="html-report-exporter")` to generate the test report
2. Decision result: skill available → generate test-report.md, test-report.html; skill unavailable → manually generate test-report.md
3. Execute: verify that the `codespec/changes/{change_name}/test-report.md` file exists
4. Decision result: file exists → continue; file does not exist → BLOCKING → the test report must be generated

**Manually generate test-report.md (degradation plan)**:
```markdown
# Test Report: {change_name}
## Summary
- Ticket: {ticket_no}
- Test Framework: {test_framework}
- Test Time: {timestamp}
## Results
- Unit Tests: {pass_count}/{total_count} passed
- Build: {build_status}
- Overall: {overall_status}
```

**Scripted execution (recommended)**: execute `bash scripts/testing-run.sh` to automatically chain the unit test execution, failure detection and fixing, and report generation

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] Unit test generation executed (java-ut-generator invoked or the skip reason recorded)
- [ ] Unit tests executed (success or failure handled)
- [ ] Boundary test analysis executed (test-edge-case-analyzer invoked or the skip reason recorded)
- [ ] UI test condition determination executed (triggered or skipped, recorded in user_decisions)
- [ ] Test report generated (the `codespec/changes/{change_name}/test-report.md` file actually exists, TEST-04)
- [ ] Test failures handled (unit-test-fixer invoked or the user confirmed skipping)

**Prohibited actions**:
- Must not skip unit test generation and execute tests directly (when java-ut-generator is available)
- Must not skip unit tests and generate the report directly
- Must not continue executing when test failures are unhandled
- Must not fail to record to user_decisions when UI tests are unavailable
- Must not skip boundary test analysis (when test-edge-case-analyzer is available)
- Must not skip test report generation (TEST-04)
- Must not enter Step 3 when test-report.md does not exist

---

### Step 2.1: Skill Calls execution (added in v5.1.0)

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
- Must not ignore the skill_calls passed by the orchestrator
- Must not skip skill_calls and proceed directly to the next step
- Must not block the main flow due to skill_calls execution failures

---

### Step 3: Post-verification (BLOCKING, YOU MUST execute)

**3.1 Generate test-validation.yaml**
   - Bug Fix → `codespec/changes/{change_name}/fix-test-validation.yaml`
   - Requirement Dev / frontend_dev / quick_iteration / emergency_fix → `codespec/changes/{change_name}/test-validation.yaml`
2. Execute: verify that the file has been generated and overall_status is Pass or Warning

**Gate conditions** (all must be satisfied to proceed to the next step; the files must actually exist):
- [ ] test-validation.yaml or fix-test-validation.yaml generated and overall_status is Pass or Warning
- [ ] The test-report.md file actually exists (TEST-04)

**Prohibited actions**:
- Must not skip test-validation.yaml generation (TEST-03)
- Must not update state.yaml to enter the next phase when overall_status=Fail
- Must not skip the test report generation verification (TEST-04)

---

### Step 4: Transition to subsequent phases

> **Important**: this step only confirms that this phase is complete; it is not a main-flow advancement signal. The next phase is dynamically determined by the main skill Step 6 from merged_phase_sequence (requirement development is usually Phase 6 create MR; Bug fix is usually B6).

**Gate conditions** (all must be satisfied to mark complete):
- [ ] Step 3 post-verification has all passed
- [ ] executionMode identified
- [ ] The transition information has been recorded in state.yaml

**Prohibited actions**:
- Must not perform the phase transition before Step 3 is complete
- Must not skip the executionMode determination

---

## State operations

**Read**: change_name, ticket_no, currentPhase, executionMode

**Write**: currentPhase, test_pass_rate, test_coverage, products

**history update (RULE-4)**: append {phase, phase_name, completed_at, products} to the history array

---

## Reused skills

- **java-ut-generator**: Java unit test generation (Step 2.1.1)
- **unit-test-fixer**: unit test fixing (Step 2.1.2)
- **test-edge-case-analyzer**: boundary test scenario analysis (Step 2.1.3)
- **UI test tool**: UI automation testing (Step 2.2; the user chooses the tool)
- **html-report-exporter**: test report generation (Step 2.3)

---

## Output artifacts (CodeSpec specification; the files must actually exist)

- **test-validation.yaml**: `codespec/changes/{change_name}/test-validation.yaml` - requirement development test validation result
- **fix-test-validation.yaml**: `codespec/changes/{change_name}/fix-test-validation.yaml` - Bug Fix test validation result
- **test-report.md**: `codespec/changes/{change_name}/test-report.md` - test report (mandatory per TEST-04)
- **test-report.html**: `docs/reports/test-report.html` - HTML test report (if html-report-exporter is available)

---

## Error handling

- **Unit test failure**: invoke unit-test-fixer
- **UI test failure**: generate a failure report and record it in user_decisions; ask the user whether to continue
- **Test framework not supported**: prompt the user to execute manually; record to user_decisions
- **html-report-exporter unavailable**: manually generate test-report.md (degradation plan)
- **State file update failure**: retry 3 times

---

## Anti-hallucination checklist

- "The tests should have passed" → must read test-validation.yaml to verify the result
- "Coverage is probably sufficient" → must obtain the actual coverage data from the test report
- "There should be no critical defects" → must tally the defect data

---

## Version History
- v2.0.0: Unified version
