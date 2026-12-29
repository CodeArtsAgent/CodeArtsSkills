# Codearts Flow Design

Design phase skill; analyzes the existing architecture, generates the technical solution, and updates the architecture document.

## Overview

Analyzes the existing architecture, generates the technical solution, and updates the architecture document.

## Trigger methods

- `/codearts-flow:design`
- Invoked by the `codearts-flow` main flow

## Features

- Analyze the existing architecture
- Generate the technical solution
- Update the architecture document
- Create HLD/LLD design documents

## Usage

```bash
# Invoke independently
/codearts-flow:design

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- HLD: `.codearts-flow/hld/YYYY-MM-DD/hld-{ticket_no}.md`
- LLD: `.codearts-flow/lld/YYYY-MM-DD/lld-{ticket_no}.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [codearts-flow-requirement](../codearts-flow-requirement/SKILL.md) - Requirement analysis
- [codearts-flow-development](../codearts-flow-development/SKILL.md) - Development orchestration
