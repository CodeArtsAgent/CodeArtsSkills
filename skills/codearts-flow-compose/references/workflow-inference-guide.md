---
title: Workflow Inference Guide
version: 1.2.0
last_updated: 2026-06-29
---

# Workflow Inference Guide

> Used by the bootstrap skill (codearts-flow-compose); guides how to infer workflow_type and generate the configuration.

## Project type detection

| Detection file | Inferred project_type | Default workflow_type |
|----------|-------------------|-------------------|
| package.json exists | frontend | requirement_dev |
| pom.xml exists | java_backend | requirement_dev |
| go.mod exists | go_backend | requirement_dev |
| requirements.txt exists | python_backend | requirement_dev |
| None exist | generic | requirement_dev |

> Note: project type detection is only used for the intelligent inference of mode A and does not affect the final configuration — the user can modify it during confirmation.

## workflow_type inference logic

| User input feature | Inferred workflow_type | Description |
|-------------|-------------------|------|
| SR/US/FE ticket | requirement_dev | Requirement development flow |
| DTS/BUG ticket | bug_fix | Bug fix flow |
| "emergency fix"/"emergency release"/"hotfix" | emergency_fix | Emergency fix flow |
| "quick iteration"/"small change"/"quick" | quick_iteration | Quick iteration flow |
| No clear feature | requirement_dev | Default requirement development flow |

## Phase sequences of the 4 workflow_type values

| workflow_type | Phase sequence | Total phases |
|---------------|----------|---------|
| requirement_dev | 1→2→3→4→5→6→7→8 | 8 |
| bug_fix | B1→B2→B3→B4→B5→B6→B7 | 7 |
| emergency_fix | E1→E2→E3 | 3 |
| quick_iteration | Q1→Q2→Q3→Q4 | 4 |

## Configuration generation flow

### Mode A (one-click, recommended)

1. Use the Glob tool to detect the project type (check package.json/pom.xml/go.mod/requirements.txt)
2. Analyze the user input to infer workflow_type (check the ticket prefix/keywords)
3. Use the Read tool to read `templates/workflow-templates/{workflow_type}.yaml`
4. Use the Write tool to write `.codearts-flow-workflow.yaml` (copied from the template)
5. AskUserQuestion lets the user confirm or modify

### Mode B (interactive)

1. AskUserQuestion asks about workflow_type (showing the list of 4 templates)
2. Show a preview of the phase sequence (show phase_sequence after reading the template)
3. AskUserQuestion asks about execution_mode
4. Use the Write tool to write `.codearts-flow-workflow.yaml`

## Error handling

| Error scenario | Handling strategy |
|----------|----------|
| templates directory does not exist | Use hardcoded default phase combinations |
| Template file does not exist | Report an error and exit the bootstrap flow |
| User cancels | Do not generate the configuration file |

---

## Version History

| Version | Changes |
|------|------|
| v1.3.0 | Removed frontend_dev inference + frontend framework detection + fe_spec configuration generation |
| v1.2.0 | 4 workflow_type inference + phase sequence table + ticket prefix detection |
| v1.0.0 | Initial version |
