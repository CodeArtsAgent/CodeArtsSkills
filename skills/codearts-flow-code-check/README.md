# Codearts Flow Code Check

Code check phase skill; executes coding standards check, code smell detection, and document sync check.

## Overview

Executes Huawei coding standards check, code smell detection, and document sync check.

## Trigger methods

- `/codearts-flow:code-check`
- `/codearts-flow:check`
- Invoked by the `codearts-flow` main flow

## Features

- **codecheck engine integration** (v2.1.0+): prefer the external codecheck plugin for full static scan + quick fix + AI intelligent fix
- **Runtime plugin detection**: automatically detect whether the codecheck plugin is installed; if not, ask the user and install it with one click
- **Degradation fallback**: when codecheck is unavailable, degrade to the Huawei coding standards check + code smell detection
- **Deterministic scripts**: plugin detection and result merging use the attached scripts to ensure deterministic behavior
- Document sync verification
- Generate the check report and validation artifacts

## Usage

```bash
# Invoke independently
/codearts-flow:code-check

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- codecheck-for-cleancode (external codecheck plugin) - codecheck CLI full scan + fix (PRIMARY, runtime detection)
- [huawei-java-coding-standards](../huawei-java-coding-standards/SKILL.md) - Huawei standards check (degradation fallback)
- [code-smell-detector](../code-smell-detector/SKILL.md) - Code smell detection (degradation fallback)

## Attached scripts

- `scripts/detect-codecheck-plugin.js` - codecheck plugin detection, returning structured JSON
- `scripts/merge-codecheck-result.js` - codecheck result merging, generating the codecheck_engine fragment of code-check-validation.yaml
