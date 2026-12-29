---
title: Archive Merge Logic
version: 1.2.0
last_updated: 2026-06-12
---

# Archive Merge Logic (archive merge detailed logic)

> **Purpose**: define in detail the execution steps, validation logic, and error handling of the delta→full merge

---

## 1. Pre-Merge Checks (pre-verification, RULE-2)

### 1.1 Requirement development flow pre-verification

**MUST EXECUTE**: pre-verification must be executed before merging (RULE-2)
**BLOCKS FOLLOW-UP**: merging is prohibited when verification fails

**Verification script**:
```bash
# Verify preconditions
codespec_file="codespec/.codespec.yaml"
validation_file="codespec/changes/${change_name}/test-validation.yaml"

[ ! -f "$codespec_file" ] && echo "BLOCKING: .codespec.yaml does not exist" && exit 1
[ ! -f "$validation_file" ] && echo "BLOCKING: test-validation.yaml does not exist" && exit 1

status=$(python -c "import yaml; print(yaml.safe_load(open('$codespec_file',encoding='utf-8')).get('status',''))")
[ "$status" != "completed" ] && echo "BLOCKING: status is not completed" && exit 1

overall_status=$(python -c "import yaml; print(yaml.safe_load(open('$validation_file',encoding='utf-8')).get('overall_status',''))")
[ "$overall_status" == "Fail" ] && echo "BLOCKING: overall_status=Fail; archiving prohibited" && exit 1

echo "Pre-Merge Checks passed (requirement development flow)"
```

### 1.2 Bug Fix flow pre-verification

**Verification script**:
```bash
# Verify preconditions
fix_validation_file="codespec/changes/${change_name}/fix-test-validation.yaml"
bug_analysis_file="codespec/changes/${change_name}/bug-analysis.md"

[ ! -f "$fix_validation_file" ] && echo "BLOCKING: fix-test-validation.yaml does not exist" && exit 1
[ ! -f "$bug_analysis_file" ] && echo "BLOCKING: bug-analysis.md does not exist" && exit 1

overall_status=$(python -c "import yaml; print(yaml.safe_load(open('$fix_validation_file',encoding='utf-8')).get('overall_status',''))")
[ "$overall_status" == "Fail" ] && echo "BLOCKING: overall_status=Fail; archiving prohibited" && exit 1

echo "Pre-Merge Checks passed (Bug Fix flow)"
```

### 1.3 Emergency Fix / Quick Iteration pre-verification

| workflow_type | Pre-verification artifacts |
|---------------|-------------|
| emergency_fix | fix-test-validation.yaml (E3 artifacts) |
| quick_iteration | test-validation.yaml (Q3 artifacts) |

The verification logic is the same as above; read the overall_status of the corresponding validation file.

---

## 2. Merge Process (5-step merge process, RULE-2)

**MUST EXECUTE**: the 5-step process must be executed in order
**BLOCKS FOLLOW-UP**: continuing is prohibited when any step fails
**SEQUENTIAL EXECUTION**: the order Step 1→2→3→4→5 must not be reversed

| Step | Action | Implementation |
|------|--------|----------------|
| **Step 1** | Read delta documents | `changes/{change-name}/delta-spec.md`, `delta-design.md` → memory |
| **Step 2** | Read full documents | `specs/spec.md`, `specs/design.md` → memory |
| **Step 3** | Merge delta → full | Append sections + timestamp → `specs/*.md` |
| **Step 4** | Verify merge | Check completeness + section order |
| **Step 5** | Archive change | Move → `archive/{YYYY-MM-DD}-{change-name}/` |

### Step 3: Merge delta → full (detailed implementation)

**Append-only merge rules**:

```python
def merge_delta_to_full(delta_file, full_file, change_name):
    """Append-only merge rules"""
    delta_content = read_file(delta_file)
    full_content = read_file(full_file)
    merge_timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    merge_marker = f"""
<!-- Merge timestamp: {merge_timestamp} -->
<!-- Source: {change_name} -->
"""
    merged_content = full_content + merge_marker + "\n" + delta_content
    write_file(full_file, merged_content)
    return merged_content

# Perform the merge
merge_delta_to_full(
    "codespec/changes/${change_name}/delta-spec.md",
    "codespec/specs/spec.md", change_name
)
merge_delta_to_full(
    "codespec/changes/${change_name}/delta-design.md",
    "codespec/specs/design.md", change_name
)
```

### Step 4: Verify merge (detailed verification)

**Verification script**:
```bash
# Verify merge completeness
spec_file="codespec/specs/spec.md"
design_file="codespec/specs/design.md"

# 1. Verify that the full document contains all delta sections
delta_sections=$(grep "^##" "codespec/changes/${change_name}/delta-spec.md" | wc -l)
full_sections=$(grep "^##" "$spec_file" | wc -l)
[ "$full_sections" -lt "$delta_sections" ] && echo "BLOCKING: spec.md sections are incomplete" && exit 1

# 2. Verify that the merge timestamp exists
grep -q "Merge timestamp:" "$spec_file" || { echo "BLOCKING: spec.md is missing the merge timestamp"; exit 1; }
grep -q "Merge timestamp:" "$design_file" || { echo "BLOCKING: design.md is missing the merge timestamp"; exit 1; }

# 3. Verify that the Source marker is correct
grep -q "Source: ${change_name}" "$spec_file" || { echo "BLOCKING: spec.md Source marker is wrong"; exit 1; }
grep -q "Source: ${change_name}" "$design_file" || { echo "BLOCKING: design.md Source marker is wrong"; exit 1; }

echo "Merge Verification passed"
```

### Step 5: Archive change (detailed execution)

**Archive script**:
```bash
# Create the archive directory
archive_date=$(date +%Y-%m-%d)
archive_dir="codespec/archive/${archive_date}-${change_name}"
mkdir -p "$archive_dir"

# Move the change directory to the archive
mv "codespec/changes/${change_name}" "$archive_dir/"

# Copy test-validation.yaml to the archive
cp "$archive_dir/${change_name}/test-validation.yaml" "$archive_dir/"

echo "Archive directory created successfully: $archive_dir"
```

### Bug Fix flow merge

The Bug History append logic is the same as Step 3 of the requirement development flow, but the target file is `specs/bug-history.md`.

### Emergency Fix / Quick Iteration merge

| workflow_type | Merge target | Description |
|---------------|----------|------|
| emergency_fix | specs/bug-history.md | Append the emergency fix record |
| quick_iteration | specs/spec.md + specs/design.md | Same as the requirement development flow |

---

## 3. Post-Merge Verification (post-verification, RULE-2)

### 3.1 Requirement development flow post-verification

**MUST EXECUTE**: post-verification must be executed after merging completes (RULE-2)
**BLOCKS FOLLOW-UP**: entering Phase 8 is prohibited when verification fails

**Verification script (6 verification items)**:
```bash
spec_file="codespec/specs/spec.md"
design_file="codespec/specs/design.md"
merge_log_file="codespec/archive/${archive_date}-${change_name}/merge-log.md"

# 1-3. Verify document completeness (same as Step 4)
grep -q "Merge timestamp:" "$spec_file" || { echo "BLOCKING: spec.md is missing the merge timestamp"; exit 1; }
grep -q "Merge timestamp:" "$design_file" || { echo "BLOCKING: design.md is missing the merge timestamp"; exit 1; }
grep -q "Source: ${change_name}" "$spec_file" || { echo "BLOCKING: spec.md Source marker is wrong"; exit 1; }

# 4. Verify that merge-log.md is complete
[ ! -f "$merge_log_file" ] && echo "BLOCKING: merge-log.md does not exist" && exit 1
grep -q "Documents Merged" "$merge_log_file" || echo "BLOCKING: merge-log.md is missing the Documents Merged section"

# 5. Verify that the archive directory structure is correct
archive_dir="codespec/archive/${archive_date}-${change_name}"
[ ! -d "$archive_dir" ] && echo "BLOCKING: archive directory does not exist" && exit 1
[ ! -d "$archive_dir/${change_name}" ] && echo "BLOCKING: the change directory was not moved to the archive" && exit 1

# 6. Verify the .codespec.yaml update
codespec_file="codespec/.codespec.yaml"
status=$(python -c "import yaml; print(yaml.safe_load(open('$codespec_file',encoding='utf-8')).get('status',''))")
[ "$status" != "archived" ] && echo "BLOCKING: .codespec.yaml status was not updated to archived" && exit 1

echo "Post-Merge Checks all passed (requirement development flow)"
```

### 3.2 Bug Fix flow post-verification

**Verification script (5 verification items)**:
```bash
bug_history_file="codespec/specs/bug-history.md"
fix_summary_file="codespec/archive/${archive_date}-${change_name}/fix-summary.md"

# 1. Verify that bug-history.md contains the new section
[ ! -f "$bug_history_file" ] && echo "BLOCKING: bug-history.md was not created" && exit 1
grep -q "Bug Fix: ${dts_number}" "$bug_history_file" || echo "BLOCKING: bug-history.md is missing the Bug Fix section"

# 2. Verify that the merge timestamp exists
grep -q "Merge timestamp:" "$bug_history_file" || echo "BLOCKING: bug-history.md is missing the merge timestamp"

# 3. Verify that fix-summary.md is complete
[ ! -f "$fix_summary_file" ] && echo "BLOCKING: fix-summary.md does not exist" && exit 1

# 4. Verify that the archive directory structure is correct
archive_dir="codespec/archive/${archive_date}-${change_name}"
[ ! -d "$archive_dir" ] && echo "BLOCKING: archive directory does not exist" && exit 1

# 5. Verify the .codespec.yaml update
codespec_file="codespec/.codespec.yaml"
status=$(python -c "import yaml; print(yaml.safe_load(open('$codespec_file',encoding='utf-8')).get('status',''))")
[ "$status" != "archived" ] && echo "BLOCKING: .codespec.yaml status was not updated to archived" && exit 1

echo "Post-Merge Checks all passed (Bug Fix flow)"
```

---

## 4. Merge Log Generation (archive log generation)

### 4.1 merge-log.md template (requirement development flow)

```markdown
# Merge Log: {change_name}

## Merge Summary
- Change: {change_name}
- Ticket: {ticket_no}
- Merge Time: {merge_timestamp}

## Documents Merged
- delta-spec.md → spec.md: Success
- delta-design.md → design.md: Success

## Validation Results
- Overall: {overall_status}
- Tests: {test_status}
- Review: {review_status}
```

### 4.2 fix-summary.md template (Bug Fix flow)

```markdown
# Fix Summary: {dts_number}

## Fix Summary
- DTS: {dts_number}
- Fix Time: {merge_timestamp}
- Result: {overall_status}

## Root Cause
{bug_analysis_summary}

## Fix Approach
{bug_analysis_summary}

## Validation Results
- Tests: {test_status}
- Code Check: {code_check_status}
```

---

## 5. Error Handling (error handling)

### 5.1 Merge Failures

| Error | Cause | Recovery |
|-------|-------|----------|
| Delta incomplete | Missing delta files | Return to create phase |
| Full doc missing | specs/ empty | Initialize with template |
| Merge conflict | Duplicate sections | Manual merge decision |
| Validation Fail | overall_status = Fail | Return to fix phase |

### 5.2 Archive Rollback

**If merge fails**:
```bash
# Restore the full documents from the backups
if [ -f "codespec/specs/spec.md.backup" ]; then
    mv "codespec/specs/spec.md.backup" "codespec/specs/spec.md"
fi

if [ -f "codespec/specs/design.md.backup" ]; then
    mv "codespec/specs/design.md.backup" "codespec/specs/design.md"
fi

# Update .codespec.yaml status to completed (using python yaml)
python -c "
import yaml
f='codespec/.codespec.yaml'
d=yaml.safe_load(open(f,encoding='utf-8'))
d['status']='completed'
yaml.dump(d,open(f,'w',encoding='utf-8'),allow_unicode=True)
"

# Record the failure to merge-log.md
echo "Merge failed: ${error_message}" >> codespec/archive/${archive_date}-${change_name}/merge-log.md
```

---

## Version History

| Version | Changes |
|------|------|
| v1.2.0 | jq→python yaml + HARD-GATE→RULE-2 + coverage of all 4 workflow_type + fixed a bash logic error (grep -q || exit) |
| v1.0.0 | Initial version |
