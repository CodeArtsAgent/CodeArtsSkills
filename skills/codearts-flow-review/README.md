# Codearts Flow Review

Review phase skill; executes code review and submits review comments.

## Overview

Executes code review, submits review comments to CodeHub, and checks document sync.

## Trigger methods

- `/codearts-flow:review`
- Invoked by the `codearts-flow` main flow

## Features

- Code review execution
- Review comment submission
- Document sync verification
- CodeHub MCP integration

## Usage

```bash
# Invoke independently
/codearts-flow:review

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- Review result: `.codearts-flow/review/YYYY-MM-DD/review-result-{ticket_no}.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [mr-reviewer](../mr-reviewer/SKILL.md) - MR review
- [code-reviewer](../code-reviewer/SKILL.md) - Code review
