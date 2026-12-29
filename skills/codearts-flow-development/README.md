# Codearts Flow Development

Development phase orchestrator; orchestrates codearts-flow-brainstorming → codearts-flow-write-plan → codearts-flow-exec-plan.

## Overview

Development phase orchestrator, responsible for orchestrating the Superpower sub-flows.

## Trigger methods

- `/codearts-flow:development`
- `/codearts-flow:dev`
- Invoked by the `codearts-flow` main flow

## Features

- Orchestrate brainstorming → write-plan → exec-plan
- TDD development workflow
- Git branch management
- Bug Fix flow support (skips brainstorming)

## Usage

```bash
# Invoke independently
/codearts-flow:development

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Internal call chain

```
codearts-flow-development →
    codearts-flow-brainstorming →
    codearts-flow-write-plan →
    codearts-flow-exec-plan →
    ask whether to continue to code check
```

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [codearts-flow-brainstorming](../codearts-flow-brainstorming/SKILL.md) - Requirement exploration
- [codearts-flow-write-plan](../codearts-flow-write-plan/SKILL.md) - Plan authoring
- [codearts-flow-exec-plan](../codearts-flow-exec-plan/SKILL.md) - Plan execution
