---
title: SDD Enhancement Reference
version: 1.2.0
last_updated: 2026-06-23
---

# SDD enhancement capability description

## 1. Overview

SDD (Specification-Driven Development) provides enhancement capabilities through the `@cloud/sdd-codespec` npm package, layered on top of the existing codearts-flow architecture. Core principle: **enhancement, not replacement**; when SDD is not installed, codearts-flow functionality is completely unaffected.

## 2. Automatic detection logic

### 2.1 SDD Skill detection

**Execution instruction**: YOU MUST detect whether the SDD skills are installed according to the following numbered steps

1. Execute: define the skills directory path `${PROJECT_ROOT}/skills`
2. Execute: detect whether the `sdd-design-alpha` directory exists → set `SDD_ALPHA=true/false`
3. Execute: detect whether the `sdd-design-security` directory exists → set `SDD_SECURITY=true/false`
4. Execute: detect whether the `sdd-validate-code` directory exists → set `SDD_VALIDATE_CODE=true/false`
5. Execute: detect whether the `codehub-mr-refiner` directory exists → set `SDD_REFINER=true/false`

**Gate conditions**:
- [ ] The detection results of the four SDD skills have been determined (true/false)

**Prohibited actions**:
- ❌ Must not assume the SDD skills are installed without detection
- ❌ Must not take the enhancement path when the SDD skills are not installed

### 2.2 SDD CLI detection

1. Execute: run `codespec --version` to detect whether the CLI is available
2. Decision result: the command succeeds → continue to step 3; the command fails → use the original path
3. Execute: detect whether SDD-specific commands are available (such as `codespec workflow status --help`)
4. Decision result: the command exists → the SDD CLI has been upgraded; the command does not exist → use the original path

### 2.3 Applying the detection results

1. Decision result: SDD skills installed → take the enhancement path (invoke the SDD skills)
2. Decision result: SDD skills not installed → take the original path (zero impact)
3. Decision result: SDD CLI upgraded → use the new commands; not upgraded → use the original commands

---

## 3. Enhancement phase definitions

### Phase 2.5a: sdd-design-alpha

| Item | Description |
|------|------|
| **Trigger condition** | Phase 2 (design) completes + the `skills/sdd-design-alpha` directory exists |
| **Input** | delta-spec.md, delta-design.md, validation-design.md |
| **Output** | `delta-testcases.md` (located in `codespec/changes/{change_name}/`) |
| **Value** | TDD thinking; test requirements are clarified before coding |
| **Gate condition** | Pass/Warning → continue to Phase 3; Fail → return to Phase 2 |
| **Invocation method** | `skill(name="sdd-design-alpha")` |

### Phase 2.5b: sdd-design-security

| Item | Description |
|------|------|
| **Trigger condition** | Phase 2 (design) completes + the `skills/sdd-design-security` directory exists |
| **Input** | delta-spec.md, delta-design.md |
| **Output** | `assets.md`; updates delta-spec.md and delta-design.md |
| **Value** | Security requirements are integrated into the delta specification and design |
| **Gate condition** | Pass/Warning → continue to Phase 3 |
| **Invocation method** | `skill(name="sdd-design-security")` |

### Phase 4.5a: sdd-validate-code

| Item | Description |
|------|------|
| **Trigger condition** | Phase 4.5 (code-check) completes + the `skills/sdd-validate-code` directory exists |
| **Input** | tasks.md, code changes |
| **Output** | `validate-code.md` (located in `codespec/changes/{change_name}/`) |
| **Value** | Verifies the consistency between the code implementation and the specification |
| **Gate condition** | Pass/Warning → continue to Phase 5 |
| **Invocation method** | `skill(name="sdd-validate-code")` |

### Phase 5.5: codehub-mr-refiner

| Item | Description |
|------|------|
| **Trigger condition** | Phase 5 (review) completes + the `skills/codehub-mr-refiner` directory exists |
| **Input** | MR review comments |
| **Output** | Automatically fixed code changes |
| **Value** | Reduces the workload of manually handling review comments |
| **Gate condition** | Re-review after fixing |
| **Invocation method** | `skill(name="codehub-mr-refiner")` |

---

## 4. New SDD CLI commands

### 4.1 devops commands

| Command | Purpose | Call phase |
|------|------|----------|
| `codespec devops fetch <FE> --change <name>` | Fetch the Yunjie design desktop template and existing content | Phase 2 |
| `codespec devops fetch <FE> --change <name> --path <output>` | Specify the output path | Phase 2 |
| `codespec devops add-tag <FE> --tag-title <title>` | Add a label to a Yunjie work item | Phase 2 |
| `codespec devops wiki <wiki_id>` | Fetch a Yunjie document wiki and convert to md | Phase 2 |
| `codespec devops upload <FE> <md_file> --workspace <path>` | Upload the design document to the Yunjie master document | Phase 2 |
| `codespec devops wiki-export <wiki_sn_or_url>` | Export Wiki as a Markdown file | Phase 2 |
| `codespec devops feature-tree-export <domain_id>` | Export the feature tree as a Markdown file | Phase 2 |

### 4.2 workflow commands

| Command | Purpose | Call phase |
|------|------|----------|
| `codespec workflow status --change <name> --json` | Change status query | State management |
| `codespec workflow next <workflow> --schema sdd-single-repo --json` | Phase advancement suggestions | Orchestration logic |
| `codespec workflow list --json` | Workflow list | State management |
| `codespec workflow sequence <workflow> --json` | Workflow sequence | Orchestration logic |
| `codespec workflow add-skill` | Add a workflow (scan skill metadata) | Orchestration logic |
| `codespec workflow remove-skill` | Remove a workflow | Orchestration logic |

### 4.3 Other commands

| Command | Purpose | Call phase |
|------|------|----------|
| `codespec init` | Interactive initialization of the codespec directory | Phase 0 |
| `codespec status --change <name> --json` | Change status query | State management |
| `codespec list --json` | Change list query | State management |
| `codespec instructions <artifact> --change <name> --json` | Artifact guidance information | Each phase |
| `codespec guide` | Usage guidance | Phase 0 |
| `codespec auth devops` | CloudDevOps authentication | Phase 2 |
| `codespec auth codewiki` | CodeWiki authentication | Phase 0 |
| `codespec skill add <skillId>` | Download a skill from remote to the project | Phase 0 |
| `codespec knowledge copy` | Copy a knowledge base feature tree node | Phase 2 |
| `codespec telemetry track [event]` | Telemetry data reporting | Each phase |

---

## 5. Enhancement path execution logic

### 5.1 doc-init enhancement (Phase 0)

```
Detect whether codespec init is available
├─ Yes → use codespec init (supports both full and core modes)
│       keep the CodeWiki sync step
│       keep the dual-mode selection logic
└─ No → fall back to manually creating directories (existing logic unchanged)
```

### 5.2 design enhancement (Phase 2)

```
Current flow: generate delta-design.md → codespec devops upload
Enhanced flow: generate delta-design.md
          → [optional] codespec devops fetch (fetch the template, when the SDD CLI has been upgraded)
          → integrate into _standard.md → codespec devops upload <FE> <md_file> --workspace <path>
          → [optional] codespec devops add-tag <FE> --tag-title <title> (when the SDD CLI has been upgraded)
          → [optional] Phase 2.5a: sdd-design-alpha (when SDD_ALPHA=true)
          → [optional] Phase 2.5b: sdd-design-security (when SDD_SECURITY=true)
```

### 5.3 code-check enhancement (Phase 4.5)

```
Current validation: coding standards check + code-check-validation.yaml three-state
Enhanced validation: coding standards check + code-check-validation.yaml three-state
          + [optional] sdd-validate-code code-to-specification consistency (when SDD_VALIDATE_CODE=true)
```

### 5.4 review enhancement (Phase 5)

```
Current flow: review comment generation → submit to CodeHub
Enhanced flow: review comment generation → submit to CodeHub
          → [optional] codehub-mr-refiner automatic review comment fixing (when SDD_REFINER=true)
```

### 5.5 state enhancement

```
Current: read/write state.yaml + .codespec.yaml directly
Enhanced: read/write state.yaml + .codespec.yaml (unchanged)
      + [optional] invoke codespec workflow status to supplement state information (when the SDD CLI has been upgraded)
```

---

## 6. Gate Schema enhancement

### 6.1 Design validation enhancement

```
Current Gate Schema:
  - delta-spec.md exists?
  - delta-design.md exists?
  - validation-design.md exists?

SDD enhanced Gate Schema:
  - delta-spec.md exists?
  - delta-design.md exists?
  - validation-design.md exists?
  + [optional] sdd-validate-design consistency check passed? (already built into sdd-design-story; automatically executed when the SDD CLI has been upgraded)
```

### 6.2 Code validation enhancement

```
Current validation:
  - Coding standards check
  - code-check-validation.yaml three-state

SDD enhanced validation:
  - Coding standards check
  - code-check-validation.yaml three-state
  + [optional] sdd-validate-code code-to-specification consistency (when SDD_VALIDATE_CODE=true)
```

---

## 7. npm package upgrade

| Change item | Current | After upgrade |
|--------|------|--------|
| npm package name | `@cloud/codespec` | `@cloud/sdd-codespec` |
| CLI command name | `codespec` | `codespec` (unchanged) |
| Directory structure | `codespec/` | `codespec/` (unchanged) |

**Upgrade principle**: new installations use `@cloud/sdd-codespec`; the existing `@cloud/codespec` does not conflict, and both have the same CLI command name.

---

## Version History

| Version | Changes |
|------|------|
| v1.2.0 | Unified version upgrade to v2.0 |
| v1.1.0 | Adapted to sdd-codespec v1.2.2: add_tag→add-tag + removed --template-only + upload syntax fix (positional parameters + --workspace) + added the wiki-export/feature-tree-export/skill/knowledge/telemetry commands + workflow add→add-skill/remove→remove-skill + marked sdd-validate-design as built in |
| v1.0.0 | Initial version: SDD enhancement capability description, automatic detection logic, enhancement phase definitions, new CLI commands, enhancement path execution logic |
