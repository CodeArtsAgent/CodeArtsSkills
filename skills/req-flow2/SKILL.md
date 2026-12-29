---
name: req-flow2
description: "Streamlined 5-phase requirement development workflow (requirement analysis → design → development → create MR → merge MR). Runs workflow-type=req-flow2 based on the codearts-halo-engine. Trigger words: /req-flow2"
metadata:
  version: 1.0.0
  last_updated: 2026-11-26
  engine: codearts-halo-engine
  workflow_type: req-flow2
---

# Req-Flow2 — Streamlined 5-Phase Requirement Development Workflow

## Trigger Conditions

- Explicit: `/req-flow2`, `/req-flow2 --resume`
- Implicit: requirement development that needs a streamlined workflow

## Execution Mode

This skill is the shortcut entry point for the `req-flow2` workflow in codearts-halo-engine. When executing, run the engine's run command and force `--workflow-type req-flow2`.

## Phase Resume Rules (applies to all phases)

When the workflow resumes execution from a certain phase, the following pre-checks must be performed first:

1. **Artifact integrity check**: Check whether the upstream artifact files required by the current phase exist under the current change_name directory. If the `codespec/changes/{change_name}/` directory does not exist, create it.
2. **Pull back missing artifacts**: If upstream artifacts are found to be missing, search CodeArts Req for the corresponding attachment by Story number, download it, and restore it to the local directory. If it cannot be found, you may ask the user which project and which requirement it is under.
3. **Execute only after confirming upstream completeness**: Ensure all upstream artifacts are present, then start the next phase of work based on the historical run_id.

Specific operations:
- Use `hcloud projectman ShowIssueV4` to query Story details and obtain the attachment list
- Use `hcloud projectman DownloadAttachment` to download missing artifact files
- Restore files to the `codespec/changes/{change_name}/` directory

### Steps

1. Dynamically locate the engine root directory: scan all version subdirectories under `$USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/` (use `$HOME` on macOS/Linux), and take the latest (the last one when sorted by name) as `<ENGINE_ROOT>` (currently `1.0.8`).
2. Extract the input parameter from the user's requirement description, or directly use the timestamp as the input parameter, then execute the engine (create new / auto resume):
   ```bash
   node "<ENGINE_ROOT>/engine/index.js" run \
     --plugin-root "<ENGINE_ROOT>" \
     --project-root . \
     --workflow-type req-flow2 \
     --input "<user requirement description>"
   ```
   If `${CODEAGENT3_SESSION_ID}` exists in the environment, append `--session-id "${CODEAGENT3_SESSION_ID}"`.
3. If the user explicitly requests "restore / continue / resume", use instead:
   ```bash
   node "<ENGINE_ROOT>/engine/index.js" resume --plugin-root "<ENGINE_ROOT>" --project-root .
   ```
4. The engine returns JSON containing `dispatch` (execution instruction) and `runtime_context` (artifacts_dir / state_path). Execute directly according to dispatch; the Stop Hook automatically advances the state.

## 5-Phase Overview

| # | Phase | flow_type |
|---|------|-----------|
| 1 | Requirement analysis | ask_confirm |
| 2 | Design | ask_confirm |
| 3 | Development | auto_continue |
| 4 | Create MR | auto_continue |
| 5 | Merge MR | ask_confirm |

## Difference from /req-flow

- `/req-flow`: Based on the qingzhu-pro-flow engine + the project's `.qingzhu-pro-flow` custom template (6 phases).
- `/req-flow2`: Based on the `req-flow2` QWP workflow package of the codearts-halo-engine (5 phases).
