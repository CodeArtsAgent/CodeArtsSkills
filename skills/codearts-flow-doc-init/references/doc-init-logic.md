---
title: Doc Init Logic
version: 1.2.0
last_updated: 2026-06-12
---

# Document initialization logic detailed steps

## Step 1.5: Ask the user to choose

> [COMMERCIAL-2026-10-26] CodeWiki sync is blocked (internal Wiki product with no commercial counterpart, (removed in the commercial edition) removed in 1.0.8).

**User options**: Generate skeleton directly | Cancel initialization

**workflow_type adaptation**:
- `requirement_dev`/`bug_fix`: full flow (CodeWiki sync or skeleton generation)
- `quick_iteration`: simplified flow (skip CodeWiki sync; generate the skeleton directly)
- `emergency_fix`: minimal flow (skip CodeWiki sync and full documents; create only the necessary delta artifacts)

---

## Step 1.6: CodeWiki authentication check (blocked in the commercial edition)

> This step is skipped entirely: the commercial edition has no CodeWiki sync capability.

---

## Step 1.7: Execute CodeWiki sync (blocked in the commercial edition)

> This step is skipped entirely: the commercial edition has no CodeWiki sync capability; go directly to Step 2 skeleton generation.

---

## Step 2: Skeleton generation mode

### 2.1 Create the CodeSpec directory structure

| Directory | Purpose | Artifacts |
|------|------|------|
| `codespec/changes/` | Change directory | Delta artifacts (6) |
| `codespec/specs/` | Full document directory | Full documents (2) |
| `archive/` | Archive directory | Archive artifacts |

### 2.2 Generate full documents (2 core artifacts)

**Detailed logic**: see [code-spec-sync.md](code-spec-sync.md#4)

**Artifacts**: spec.md (full specification), design.md (full design)

### 2.3 Create the change directory templates (6 delta artifacts)

**Delta artifacts**: proposal.md, delta-spec.md, delta-design.md, validation-design.md, validation-task.md, tasks.md

**Detailed templates**: see [code-spec-sync.md](code-spec-sync.md#4.1)

### 2.4 Create the archive directory

**Naming rule**: `archive/{YYYY-MM-DD}-{change-name}/`

### 2.5 Create the state file

**Artifact**: .codespec.yaml (change metadata)

---

## Step 3: Post-verification (RULE-2)

**Detailed logic**: see [state-validation.md](state-validation.md)

**Verification items**:
- 3.1 Verify the directory structure: changes, specs, archive (3 directories)
- 3.2 Verify the full documents: spec.md, design.md (2 files)
- 3.3 Verify the delta artifacts: completeness verification of 6 files
- 3.4 Verify the archive directory: completeness of 1 directory
- 3.5 Verify the state file: .codespec.yaml completeness

**Total artifacts**: 3 directories + 2 full documents + 6 delta artifacts + 1 archive directory + 1 state file = 13 items

> Note: the count of "9 core artifacts" in SKILL.md is computed as: 6 delta + 2 full + 1 archive directory = 9 core (excluding the 3 directories and 1 state file)

---

## Step 4: Output the initialization report

**Detailed logic**: see [code-spec-sync.md](code-spec-sync.md#4.3)

---

## Error handling

| Error scenario | Handling method | Reference |
|----------|---------|------|
| Pre-Check fails | Stop execution and prompt the user to fix | state-validation.md |
| Directory creation fails | Prompt the user to create it manually | - |
| Artifacts already exist | Ask the user whether to overwrite | - |
| Post-Verify fails | Output the list of missing artifacts | state-validation.md |

---

## CLI Commands

**Initialization commands**: `/codearts-flow-doc-init`, `/codearts-flow-doc-init --new`, `/codearts-flow-doc-init --existing`, `/codearts-flow-doc-init --change {change-name}`
