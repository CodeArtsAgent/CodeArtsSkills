# Codearts Flow Write Plan

Plan authoring phase skill; creates the implementation plan and breaks down tasks.

## Overview

Creates a bite-sized task plan and breaks down the implementation steps.

## Trigger methods

- `/codearts-flow-write-plan`
- Invoked by the `codearts-flow-development` orchestrator

## Features

- Read design documents
- Break down bite-sized tasks
- Generate the implementation plan
- Automatically transition to `codearts-flow-exec-plan`

## Usage

```bash
# Invoke independently
/codearts-flow-write-plan

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- Implementation plan: `docs/plans/YYYY-MM-DD-xxx-impl.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [codearts-flow-brainstorming](../codearts-flow-brainstorming/SKILL.md) - Requirement exploration
- [codearts-flow-exec-plan](../codearts-flow-exec-plan/SKILL.md) - Plan execution
