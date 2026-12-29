# Codearts Flow Brainstorming

Requirement exploration phase skill, used for interactive requirement exploration and technical solution design.

## Overview

Deepen requirement understanding, propose technical solution details, and generate design documents.

## Trigger methods

- `/codearts-flow-brainstorming`
- Invoked by the `codearts-flow-development` orchestrator

## Features

- Interactive Q&A requirement exploration
- Propose technical solution suggestions
- Generate design documents
- Automatically transition to `codearts-flow-write-plan`

## Usage

```bash
# Invoke independently
/codearts-flow-brainstorming

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- Design document: `docs/superpowers/specs/YYYY-MM-DD-xxx-design.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [codearts-flow-write-plan](../codearts-flow-write-plan/SKILL.md) - Plan authoring
- [codearts-flow-exec-plan](../codearts-flow-exec-plan/SKILL.md) - Plan execution
