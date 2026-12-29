# Codearts Flow Testing

Automated testing phase skill; executes unit tests, interface tests, and UI tests.

## Overview

Executes unit tests, interface tests, and UI tests, and generates the test report.

## Trigger methods

- `/codearts-flow:testing`
- `/codearts-flow:test`
- Invoked by the `codearts-flow` main flow

## Features

- Unit test execution
- Interface test execution
- UI testing (Playwright)
- Test report generation

## Usage

```bash
# Invoke independently
/codearts-flow:testing

# Invoke through the main flow (automatic trigger)
/codearts-flow SRxxx
```

## Output artifacts

- Test report: `.codearts-flow/test/YYYY-MM-DD/test-report-{ticket_no}.md`
- HTML report: `docs/reports/test-report.html`

## Related Skills

- [codearts-flow](../codearts-flow/SKILL.md) - Main flow
- [playwright](../playwright/SKILL.md) - UI testing
- [html-report-exporter](../html-report-exporter/SKILL.md) - Report export
