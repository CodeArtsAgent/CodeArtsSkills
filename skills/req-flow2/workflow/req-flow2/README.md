# req-flow2

Halo Engine - req-flow2 streamlined requirement development workflow

## Overview

A 5-phase requirement development process streamlined from requirement-dev, skipping the code check / testing / review / archive stages. Suitable for fast-iteration feature development.

## Flow

1. **requirement** — Requirement analysis (requirement background, change scope, boundaries); after analysis completes, ask whether to push the Story to CodeArts Req (optional, `story_push_step`)
2. **design** — Spec design (technical design + validation plan)
3. **development** — Development implementation (task breakdown + automated validation)
4. **mr-create** — Create MR
5. **mr-merge** — Merge MR

## Phase Transitions

| Phase | flow_type |
|------|-----------|
| Requirement analysis (requirement) | ask_confirm |
| Design (design) | ask_confirm |
| Development (development) | auto_continue |
| Create MR (mr-create) | auto_continue |
| Merge MR (mr-merge) | ask_confirm |

## Trigger Conditions

- Keywords: req-flow2 / reqflow2
- Alias: req2
- Or explicitly `--workflow-type req-flow2`

## Installation

```bash
npx @codearts-flow/req-flow2 install --dir <engine-workflow-dir>
```

## Variables

| Variable | Type | Required | Description |
|------|------|------|------|
| `change_name` | string | Yes | Change name, format YYYYMMDD-identifier |

## Shortcut Entry

`/req-flow2` — Run this workflow through the codearts-halo-engine with `--workflow-type req-flow2`.
