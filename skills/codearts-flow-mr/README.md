# Codearts Flow MR

MR phase skill; creates the MR, performs Committer review, and merges the MR.

## Overview

Creates the MR, performs Committer review, merges the MR, including document change descriptions.

## Trigger methods

- `/codearts-flow:mr`
- Invoked by the `codearts-flow` main flow

## Features

- Create a merge request
- Committer review
- MR merge
- Document change descriptions

## Usage

```bash
# Invoke independently
/codearts-flow:mr

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [mr-creator](../mr-creator/SKILL.md) - MR creation
- [committer-audit](../committer-audit/SKILL.md) - Committer review
- [mr-reviewer](../mr-reviewer/SKILL.md) - MR review
