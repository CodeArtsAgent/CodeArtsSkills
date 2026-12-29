---
title: CodeSpec Sync Mechanism (SDD-v1.0)
version: 1.2.0
last_updated: 2026-06-12
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# CodeSpec sync mechanism (SDD-v1.0)

> **Purpose**: delta→full merge, archive log, validation status, directory structure

---

## 1. Delta → Full Merge Mechanism

### 1.1 Merge Trigger

**Timing**: codearts-flow-archive phase

**Preconditions**:
- All phases complete (test-validation.yaml/fix-test-validation.yaml exists)
- Change directory verification passed (all artifacts exist)
- .codespec.yaml status = "completed"

### 1.2 Merge Process

| Step | Action | Source → Target |
|------|--------|-----------------|
| 1 | Read delta documents | `changes/{change-name}/delta-*.md` → memory |
| 2 | Read full documents | `specs/*.md` → memory |
| 3 | Merge delta → full | Append sections → `specs/*.md` |
| 4 | Verify merge | Check completeness |
| 5 | Archive change | Move → `archive/` |

### 1.3 Merge Rules (Append-only)

**Spec Merge** (delta-spec.md → spec.md):
```markdown
## {Existing Section}
{Existing content}

## {New Section from delta-spec.md}
{Delta content}

<!-- Merge timestamp: 2026-06-03T22:00:00 -->
<!-- Source: 20260603-SR2000010100001 -->
```

**Design Merge** (delta-design.md → design.md): same format as above

### 1.4 Merge Validation

- Full doc contains all delta sections
- Merge timestamp added
- Section order preserved

---

## 2. Archive Merge Log Format

### 2.1 Log Structure

**Location**: `codespec/archive/{YYYY-MM-DD}-{change-name}/merge-log.md`

**Format**:
```markdown
# Merge Log: {change-name}

## Merge Summary
- Change: {change_name}
- Ticket: {ticket_no}
- Merge Time: {timestamp}

## Documents Merged
- delta-spec.md → spec.md: {sections} sections, Success
- delta-design.md → design.md: {sections} sections, Success

## Validation Results
- Overall: Pass
- Tests: Pass
- Review: Pass
```

### 2.2 Session Summary Fields

| Field | Type | Description |
|-------|------|-------------|
| flowId | string | Session identifier |
| start_time | datetime | ISO 8601 format |
| end_time | datetime | ISO 8601 format |
| result | string | success / test_failed / abandoned |

---

## 3. Validation Products Three-State

### 3.1 Three-State Definition

| State | Meaning | Action |
|-------|---------|--------|
| **Pass** | All checks passed | Continue to archive |
| **Warning** | Non-critical issues | Archive with notes |
| **Fail** | Critical issues | Return to fix phase |

### 3.2 YAML Structure

**Location**: `codespec/changes/{change-name}/test-validation.yaml` (produced by the testing phase; other phases produce dev-validation.yaml / code-check-validation.yaml)

```yaml
change_name: "20260603-SR2000010100001"
ticket_no: "SR2000010100001"
validation_time: "2026-06-03T22:00:00"
overall_status: "Pass"  # Pass | Warning | Fail

checks:
  requirement: { status: "Pass", details: "All acceptance criteria met" }
  design: { status: "Pass", details: "Design validated" }
  code: { status: "Warning", details: "Minor code smell (line 45)" }
  test: { status: "Pass", details: "All tests passed (coverage 85%)" }
  review: { status: "Pass", details: "Review approved" }

warnings:
  - { check: "code", severity: "minor", description: "Magic number at line 45" }

errors: []
```

### 3.3 Archive Decision Matrix

| overall_status | Archive Allowed | Notes Required |
|----------------|-----------------|----------------|
| Pass | Yes | No |
| Warning | Yes | Yes |
| Fail | No | N/A |

---

## 4. CodeSpec Directory Structure

### 4.1 Full Structure

```
codespec/
├── changes/{change-name}/      # Incremental documents
│   ├── proposal.md             # Phase 1: Requirement proposal
│   ├── delta-spec.md           # Phase 2: Incremental spec
│   ├── delta-design.md         # Phase 2: Incremental design
│   ├── validation-design.md    # Phase 2: Design validation
│   ├── validation-task.md      # Phase 3: Task validation
│   ├── tasks.md                # Phase 3: Task list
│   ├── dev-validation.yaml     # Phase 3: Dev validation
│   ├── code-check-validation.yaml # Phase 4: Code check validation
│   ├── code-check-report.md    # Phase 4: Code check report
│   ├── test-report.md          # Phase 5: Test report
│   ├── test-validation.yaml    # Phase 5: Test validation
│   ├── mr-summary.md           # Phase 6: MR summary
│   ├── review-report.md        # Phase 7: Review report
│   ├── bug-analysis.md         # Phase B1/E1: Bug analysis
│   ├── fix-codecheck-validation.yaml # Phase B3: Bug fix code check validation
│   └── fix-test-validation.yaml # Phase B5: Bug fix test validation
│
├── specs/                      # Full documents
│   ├── spec.md                 # Full specification
│   ├── design.md               # Full design
│   └── bug-history.md          # Bug history (Bug Fix archive merge)
│
├── archive/{YYYY-MM-DD}-{change-name}/
│   ├── merge-log.md            # Merge history
│   ├── test-validation.yaml    # Final validation (archived copy)
│   └── fix-summary.md          # Bug Fix archive summary
│
└── .codespec.yaml              # Change metadata
```

### 4.2 Directory Naming Rules

| Type | Pattern | Example |
|------|---------|---------|
| Change directory | `{YYYYMMDD}-{ticket_no}` | `20260603-SR2000010100001` |
| Change directory (no ticket) | `{YYYYMMDD}-{keyword}` | `20260603-user-auth-refactor` |
| Archive directory | `{YYYY-MM-DD}-{change-name}` | `2026-06-03-20260603-SR...` |

### 4.3 File Lifecycle

| Phase | Created Files | Location |
|-------|---------------|----------|
| Requirement | proposal.md | `changes/{change-name}/` |
| Design | delta-spec.md, delta-design.md, validation-design.md | `changes/{change-name}/` |
| Development | tasks.md, dev-validation.yaml | `changes/{change-name}/` |
| Code Check | code-check-report.md, code-check-validation.yaml | `changes/{change-name}/` |
| Testing | test-report.md, test-validation.yaml | `changes/{change-name}/` |
| MR Create | mr-summary.md | `changes/{change-name}/` |
| Review | review-report.md | `changes/{change-name}/` |
| Archive | merge-log.md, archived files | `archive/{YYYY-MM-DD}-{change-name}/` |

---

## 5. .codespec.yaml Metadata

### 5.1 Required Fields

```yaml
change_name: "20260603-SR2000010100001"  # Required
ticket_no: "SR2000010100001"              # Optional
status: "in_progress"                      # Required (not_started/in_progress/completed/archived)

phases:
  requirement: "completed"
  design: "completed"
  development: "in_progress"
  code_check: "not_started"
  review: "not_started"
  testing: "not_started"
  mr: "not_started"

sessions_summary:
  - flowId: "flow-20260603-1430"
    start_time: "2026-06-03T14:30:00"
    end_time: "2026-06-03T18:00:00"
    result: "test_failed"
```

---

## 6. Merge Verification Checklist

### 6.1 Pre-Merge Checks

- .codespec.yaml status = "completed"
- test-validation.yaml exists
- overall_status = Pass or Warning
- All delta documents present
- Full documents exist (spec.md, design.md)

### 6.2 Post-Merge Checks

- Full docs contain all delta sections
- Merge timestamps added
- Archive directory created
- merge-log.md generated
- .codespec.yaml updated to "archived"
- Change directory moved to archive

---

## 7. Error Handling

| Error | Cause | Recovery |
|-------|-------|----------|
| Delta incomplete | Missing delta files | Return to create phase |
| Full doc missing | specs/ empty | Initialize with template |
| Merge conflict | Duplicate sections | Manual merge decision |
| Validation Fail | overall_status = Fail | Return to fix phase |

---

## 8. Integration Points

| Phase | CodeSpec Action |
|-------|-----------------|
| Requirement | Create proposal.md |
| Design | Create delta documents |
| Development | Create tasks.md |
| Code Check | Create code-check-validation.yaml |
| Archive | Execute delta→full merge |

---

## 9. tasks.md Template

### 9.1 Template Structure

**Location**: `codespec/changes/{change-name}/tasks.md`

**Format**:
```markdown
# Tasks — {change_name}

| # | Module | Task | Status | Notes |
|---|--------|------|--------|-------|
| 1 | {module} | {task description} | pending | |
```

### 9.2 Generation Rules

- **Group by module**: tasks of the same module are grouped together
- **Task fields**: module name, task description, status (pending/in_progress/completed/failed)
- **Automatic breakdown**: automatically break down tasks from the change modules in delta-design.md
- **State transition**: pending → in_progress → completed/failed

### 9.3 Lifecycle

| Phase | Action |
|-------|--------|
| Development (write-plan) | Create tasks.md and break down tasks by module |
| Development (exec-plan) | Execute task by task and update the status column |
| Archive | Archive together with the change directory |
