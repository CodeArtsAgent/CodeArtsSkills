# Codearts Flow Requirement

Requirement analysis phase skill; obtains requirement details, generates acceptance criteria, and updates the product document.

## Overview

Obtains requirement details from requirement-mcp-server, generates acceptance criteria, and updates the product document.

## Trigger methods

- `/codearts-flow:requirement`
- `/codearts-flow:req`
- Invoked by the `codearts-flow` main flow

## Features

- MCP integration to obtain requirement details
- Generate acceptance criteria
- Update the product document
- Support multiple ticket formats (SR/US/RR/FE/WI)

## Usage

```bash
# Invoke independently
/codearts-flow:requirement SRxxx

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- Acceptance criteria: `.codearts-flow/acceptance/YYYY-MM-DD/acceptance-{ticket_no}.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [acceptance-criteria-generator](../acceptance-criteria-generator/SKILL.md) - Acceptance criteria generation
- [codearts-flow-design](../codearts-flow-design/SKILL.md) - Design phase
