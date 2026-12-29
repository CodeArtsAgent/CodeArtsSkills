# Codearts Flow Exec Plan

Plan execution phase skill; executes TDD development.

## Overview

Executes the implementation plan in a TDD development loop, and asks about transitioning to subsequent phases when done.

## Trigger methods

- `/codearts-flow-exec-plan`
- Invoked by the `codearts-flow-development` orchestrator

## Features

- TDD development loop
- Git branch management
- Incremental commits
- Test failure fixing

## Usage

```bash
# Invoke independently
/codearts-flow-exec-plan

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [codearts-flow-write-plan](../codearts-flow-write-plan/SKILL.md) - Plan authoring
- [git-master](../git-master/SKILL.md) - Git operations
- [unit-test-fixer](../unit-test-fixer/SKILL.md) - Test fixing
