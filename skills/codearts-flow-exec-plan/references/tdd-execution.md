# TDD execution detailed logic

## Overview

Defines the detailed execution flow of the TDD (test-driven development) loop, invoked by Step 2.2 of the codearts-flow-exec-plan skill.

## TDD loop flow

Each task is executed in the following order:

1. **Write Test** - Write test cases for the task
2. **Run Test (Expect Fail)** - Run the tests, expecting failure
3. **Write Code** - Write the implementation code
4. **Run Test (Expect Pass)** - Run the tests, expecting success
5. **Refactor (Optional)** - Refactor the code
6. **Verify** - Verify code quality

## Failure handling

- Single task failure: record the error and continue to the next task
- All tasks fail: mark validation-status as Fail
- Some tasks have warnings: mark validation-status as Warning
- All pass: mark validation-status as Pass
