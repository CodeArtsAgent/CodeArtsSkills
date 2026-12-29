# Codearts Flow Doc Init

Document initialization skill; initializes the project's base document structure.

## Overview

Initializes the project's base document structure. Generates a skeleton for empty projects, and fills it in from code analysis for legacy projects.

## Trigger methods

- `/codearts-flow-doc-init`
- `/codearts-flow:doc-init`

## Features

- Empty projects: generate a document skeleton
- Legacy projects: fill in from code analysis
- Supports multiple document types

## Usage

```bash
# Invoke independently
/codearts-flow-doc-init
```

## Output artifacts

- `docs/product/PRODUCT.md`
- `docs/product/PRODUCT_CHANGELOG.md`
- `docs/architecture/ARCHITECTURE.md`
- `docs/architecture/ARCHITECTURE_CHANGELOG.md`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
