<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: Code Smell Detector

[TOC]

## Overview
A code quality checking skill that detects Java code smells including overly long functions, deep nesting, magic hard-coded values, and other maintainability issues. Uses the fixbot-server-cli tool for comprehensive code quality inspection. This skill should be invoked when performing code quality checks or code reviews.

## Features
This skill provides comprehensive code quality analysis capabilities, including:

* Detection of magic hard-coded values (IP addresses, configuration values, etc.)
* Identification of overly long functions (default threshold: 50 lines)
* Detection of deep nesting levels (default threshold: 4 levels)
* High cyclomatic complexity analysis (default threshold: 20)
* Code duplication detection (default threshold: 10%)
* Comprehensive report generation with prioritized fix recommendations

## Prerequisites & Setup
Before this skill can be tested or deployed, ensure the following requirements are met:

* **Java Environment:** Requires Java runtime to execute fixbot-server-cli-1.0.jar
* **Python Environment:** Requires Python for cmetrics.py script execution
* **Required Files:**
  - `lib/fixbot-server-cli-1.0.jar` - Main code checking tool
  - `lib/cmetrics.py` - Complexity metrics script
  - `lib/checkAndFix.xml` - Log4j configuration file
  - `script/generate_report.py` - generate defect.md

If required files are missing, download them using:
```bash
# Supply approved local dependencies in lib/ before use.
```

## Local Testing & Usage
To run and test the skill locally without needing to spin up the full agent framework:

```bash
# Check hard-coded issues
java "-Dlog4j.configurationFile=lib/checkAndFix.xml" -jar lib/fixbot-server-cli-1.0.jar check --rules=AvoidUsingHardCodedIP -d <directory> -o output/checkAndFix.json

# Check complex metrics (long functions, deep nesting, etc.)
java -jar lib/fixbot-server-cli-1.0.jar cmetrics --cmetrics-home=lib --path=<directory> --output-file=output/cmetrics.json

# Or use Python script directly
python lib/cmetrics.py --file-paths <path> --output-file <output> --format json --detail all

# generate final defect report
python script/generate_report.py
```

## Trigger Prompts & User Scenarios

Examples of human prompts that should trigger the agent to invoke this skill.

- **Scenario 1: Basic Code Quality Check**
  - *User Prompt:* `check code quality`
  - *Expected Agent Behavior:* Agent executes both checkAndFix and cmetrics commands on the current directory and generates a comprehensive report.

Script Output (As intermediate process output for LLM reasoning):

```bash
==========
Executing code smell detection...
Check directory: <project_path>
Tools: fixbot-server-cli + cmetrics
==========
```

Skill Output (As final output for end user):

```markdown
## Code Smell Check Report

### Check Overview
- Check directory: <project_path>
- Files checked: <number>
- Tools: fixbot-server-cli + cmetrics

### Issue Category Statistics
| Issue Type | Count | Severity |
|---------|---------|---------|
| Magic Hardcoding | X | High/Medium/Low |
| Long Method | X | High/Medium/Low |
| Extremely Deep Nesting | X | High/Medium/Low |
| High Cyclomatic Complexity | X | High/Medium/Low |
| Code Duplication | X | High/Medium/Low |

### Detailed Issue List
[Detailed issue descriptions...]

### Fix Recommendations
[Prioritized fix recommendations...]
```

- **Scenario 2: Check Specific Directory**
  - *User Prompt:* `check code quality in src/main/java`
  - *Expected Agent Behavior:* Agent executes checks on the specified directory path.

- **Scenario 3: Check Specific File**
  - *User Prompt:* `check code quality for Example.java`
  - *Expected Agent Behavior:* Agent uses `-f` or `--file` parameter to check the specific file.

## Input & Output Specification

**Inputs (Arguments provided by the Agent)**

**Required:**

- `target` (string): The directory or file path to check (e.g., `"src/main/java"` or `"Example.java"`).

**Optional:**

- `rules` (array of strings): Specific checkAndFix rules to apply (default: `["AvoidUsingHardCodedIP"]`).
- `threshold` (number): cmetrics threshold value (6-30, higher is stricter, default: varies by metric).

**Outputs (Payload returned to the Agent)**

The skill returns a comprehensive code quality report including:

1. **Check Overview:**
   - Check directory/file path
   - Number of files checked
   - Tools used

2. **Issue Statistics Table:**
   | Issue Type | Count | Severity |
   |------------|-------|----------|
   | Magic Hard-coded Values | X | High/Medium/Low |
   | Overly Long Functions | X | High/Medium/Low |
   | Deep Nesting | X | High/Medium/Low |
   | High Cyclomatic Complexity | X | High/Medium/Low |
   | Code Duplication | X | High/Medium/Low |

3. **Detailed Issue List:** Grouped by issue type with file locations and line numbers

4. **Fix Recommendations:** Prioritized list of suggested improvements

## Detection Capabilities

| Issue Type | Detection Tool | Default Threshold |
|------------|---------------|-------------------|
| Magic Hard-coded Values | checkAndFix | N/A |
| Overly Long Functions | cmetrics | 50 lines |
| Deep Nesting | cmetrics | 4 levels |
| High Cyclomatic Complexity | cmetrics | 20 |
| Code Duplication | cmetrics | 10% |

## Best Practices

### Check Strategies
* **Full Check:** Execute complete check before each release
* **Incremental Check:** Only check changed files for faster feedback
* **CI Integration:** Integrate checks into build pipeline for automated quality gates

### Fix Priority Order
1. High cyclomatic complexity (affects maintainability)
2. Deep nesting (affects readability)
3. Overly long functions (violates single responsibility principle)
4. Magic hard-coded values (affects maintainability)
5. Code duplication (increases maintenance cost)

### Threshold Adjustment
Adjust thresholds based on project characteristics:
* **New Projects:** Use strict standards
* **Legacy Systems:** Appropriately relax thresholds
* **Core Modules:** Use stricter standards

## Limitations & Known Issues

* **Performance:** Large codebases may require significant time for complete analysis
* **False Positives:** Some detected issues may be intentional design patterns
* **Java Only:** Currently supports Java code analysis only

## Non-Functional Metrics

* **Average Latency:** Depends on codebase size (typically 10-60 seconds for medium projects)
* **Token Consumption:** Moderate; varies with number of detected issues
* **Memory Usage:** Requires sufficient JVM heap space for large projects

## Packaging Instructions

Ensure the following structure is maintained:
```
code-smell-detector/
├── SKILL.md
├── README.md
├── script/
│   └── generate_report.py
└── lib/
    ├── fixbot-server-cli-1.0.jar
    ├── cmetrics.py
    └── checkAndFix.xml
```

## Contributing

When contributing to this skill:
* Maintain compatibility with fixbot-server-cli tool versions
* Update threshold defaults based on industry best practices
* Add new detection rules with clear documentation
* Test on diverse codebases before releasing

## Reference
Code smells: https://docs.example.invalid

## License

This project is licensed, please see the [LICENSE](LICENSE.md) file for details.
