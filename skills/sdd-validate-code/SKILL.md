---
name: sdd-validate-code
description: Used to validate whether the code implementation conforms to the specification, checking for missing requirements, extra work, or misunderstandings
license: MIT
compatibility: Requires codespec CLI with SDD schema.
metadata:
  author: codespec
  version: "1.0"
---

# SDD Validate Code

## Workflow Overview
```
Consistency validation → Difference analysis → Validation conclusion → Synchronized modification
(validate) (analyze) (conclusion) (sync)
```

**Upstream and downstream stages**:
- Input: delta-spec.md, delta-design.md, tasks.md, code implementation (from sdd-code)
- Output: validation-code.md
- Downstream: sdd-archive (when Pass/Warning)

## Core Responsibilities
Validate the consistency between the code implementation and the design documents, identify design deviations and supplementary features, and provide difference analysis and synchronized modification recommendations.

## Execution Steps

### Step 1: Code Change Analysis

**Goal**: Analyze the actual changes in the code repository

**Analyze items**:
- Obtain the list of changed files
- Identify added/modified/deleted files
- Parse data model changes in the code
- Parse interface changes in the code
- Identify business logic changes

**Result**: Generate a code change list

### Step 2: Consistency Validation

**Validation dimensions**:
| Dimension | Validation item | Check method |
|------|--------|----------|
| Data model | Whether field names, types, and constraints are consistent | Compare the design document with the entity/model code |
| Interface definition | Whether routes, parameters, and return values are consistent | Compare the design document with the API/Controller code |
| Business rules | Whether validation logic and state machines are consistent | Compare the design document with the Service/logic code |
| Configuration items | Whether configuration items are synchronized | Compare the design document with the configuration files |
| Dependencies | Whether module dependencies are consistent | Compare the design document with the import statements |

**Result**: Generate a consistency validation report

### Step 3: Supplementary Feature Identification

**Identify items**:
- Features implemented in code but not mentioned in the design document
- Utility methods/helper classes added in the code
- Configuration items added in the code
- Dependencies added in the code

**Classification**:
- **Necessary supplement**: Required for implementation but missing from the design document
- **Optimization supplement**: Improvements that enhance code quality
- **Redundant supplement**: Unnecessary code

**Result**: Generate a supplementary feature list

### Step 4: Difference Analysis and Rating

**Difference rating**:
| Level | Description | Handling |
|------|------|----------|
| P0-Critical | Core designed features missing or severely deviated | Must fix |
| P1-Major | Designed features partially deviated | Recommended to fix |
| P2-Minor | Detail differences or optimization improvements | Optional to fix |
| P3-Info | Supplementary features need synchronized documentation | Recommended to sync |

**Result**: Generate a difference analysis report

### Step 5: Generate the Validation Document

```bash
codespec instructions validation-code --change <name> --json
```

**Process**:
1. Call the CLI to obtain the template
2. Aggregate the validation results from Steps 1-5
3. Generate validation-code.md

### Step 6: Synchronized Modification Recommendations

**Scenario handling**:
| Scenario | Handling |
|------|----------|
| Code implementation correct, design document correct | No fix needed |
| Code implementation correct, design document outdated | Update the design document |
| Design document correct, code implementation wrong | Fix the code |
| Both have problems | Update the design document and fix the code |
| Supplementary features need to be incorporated into the design | Update the design document |

**Process**:
1. **Ask the user**:
  - Based on the five scenarios above, provide the corresponding options for the user to choose from

2. **Fix**:
  - Perform the corresponding fix based on the user's choice in the previous step
  - For scenarios that require document updates, delta-spec.md, delta-design.md, and tasks.md need to be updated synchronously

3. **Continue the process**:
  - Normally hand over to sdd-archive for archiving

## Validation Logic
### Pass conditions
- All necessary features have been implemented
- Data models are consistent
- Interface definitions are consistent
- Business rules are consistent
- No P0/P1 level differences

### Warning conditions
- P2 level differences exist
- Supplementary features not synchronized to the documentation exist
- Optimizable items exist

### Fail conditions
- P0 level differences exist
- Core features not implemented
- Severe deviation from the design

## CLI Command Integration
```bash
# Obtain the validation template
codespec instructions validation-code --change <name> --json
```

## Execution Rules
- **Pass** → Can proceed to sdd-archive after user confirmation
- **Warning** → Recommend synchronized modification; can proceed to sdd-archive after user confirmation
- **Fail** → Must be fixed and re-validated

## Completion Criteria
✅ validation-code.md has been generated
✅ All design elements have been extracted and validated
✅ The difference analysis report is complete
✅ The synchronized modification recommendations are clear
✅ The conclusion is Pass or Warning (can continue after user confirmation)

## Relationship with Other Skills
```
sdd-code (code implementation)
    ↓
sdd-validate-code (design-code consistency validation)
    ↓
sdd-archive (archive)
```
After completion, it can be handed over to the `sdd-archive` skill for archiving.
