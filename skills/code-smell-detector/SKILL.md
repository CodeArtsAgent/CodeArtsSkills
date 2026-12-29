---
name: code-smell-detector
description: "Detects code quality issues in Java code such as long methods, extremely deep nesting, and magic hardcoding. Use this Skill when you need to perform code quality checks or code review on a project or file. Automatic trigger keywords: check code quality, check code problems, code review, code smell"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
language: java
metadata:
   version: 1.0.0
---

<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Code Smell Detector

Detect Java code smells, including long methods, extremely deep nesting, magic hardcoding, and other issues.

**Automatic trigger**: when the user's task contains keywords such as "check code quality", "check code problems", "code review", or "code smell", this skill will be automatically invoked.

## Prohibitions
1. It is prohibited to read the report without performing the check first
2. It is prohibited to perform a detailed analysis of the project

## Workflow

**First, record the current skill's directory as {{CWD}}, and make {{CWD}} explicit**

### Step 1. Check dependencies
Check whether the following files exist; download them if they do not

**jar package**: {{CWD}}/lib/fixbot-server-cli-1.0.jar
**cmetrics script**: {{CWD}}/lib/cmetrics.py

[COMMERCIAL-2026-10-26] The commercial edition disables downloading from the intranet artifact source:
```
(The original download source example.invalid is the Huawei intranet artifactory, unreachable by commercial customers; it has been disabled.)
```
- Commercial alternative: when there are no tools locally in lib/, obtain cmetrics measurements (cyclomatic complexity/duplication rate) instead through the CodeArts Check cloud gate metrics: `hcloud CodeArtsCheck ShowRulesetInfo / gate metric query` (the codearts-check-assistant subagent can orchestrate the full gate evaluation)
- The fixbot quick-fix pipeline is unavailable in the commercial environment → this skill degrades to a pure rule-scanning mode (based on the local rules in lib/configs/huawei.json), and fix suggestions are generated inline by the agent

### Step 2. Determine the input directory
The user needs to explicitly specify and confirm the input directory to check; prioritize extracting the file path from the task description:

1. **If the task already specifies a file path** (e.g., "check xxx file"), use that path directly
2. **If the task specifies a directory** (e.g., "check code quality"), use the directory specified by the user or the current working directory
3. **If the task does not explicitly specify one**, ask the user which directory/file to check

After determining the directory, check whether the necessary dependency files exist under that directory (Step 1); if not, download them.


### Step 3. Execute the check

Execute the checks in the following order:

1. **Use the checkAndFix command to check hardcoding issues**
   ```bash
   java "-Dlog4j.configurationFile={{CWD}}/lib/checkAndFix.xml" -jar {{CWD}}/lib/fixbot-server-cli-1.0.jar check --rules=AvoidUsingHardCodedIP -d <directory> -o {{CWD}}/output/checkAndFix.json
   ```

2. **Use the cmetrics command to check long methods and extremely deep nesting**
   ```bash
   java -jar {{CWD}}/lib/fixbot-server-cli-1.0.jar cmetrics --cmetrics-home=lib --path=<directory> --output-file={{CWD}}/output/cmetrics.json
   ```

3. **Merge and output the report**
   - Parse both check results
   - Generate a comprehensive report {{CWD}}/output/report.md

## Check command details

check command

**Common parameters**:
- `-d, --directory=<dirs>`: the directory path to check
- `-f, --file=<files>`: the file path to check
- `-o, --output-file=<outputFile>`: output file path, json format
- `-x, --max-round=<maxRound>`: maximum number of check rounds (default 10)
- `--rules=<rules>`: specify the check rules

cmetrics command

**Common parameters**:
- `--cmetrics-home=<cmetricsHome>`: the directory where cmetrics.py is located
- `-p, --path=<path>`: the file or directory path to check
- `-o, --output-file=<outputFile>`: output file path, json format

**Or use the Python script directly**:
```bash
python {{CWD}}/lib/cmetrics.py --file-paths <path> --output-file <output> --format json --detail all
```

## Detection content

| Issue type | Detection tool | Default threshold |
|---------|---------|---------|
| Magic hardcoding | checkAndFix | - |
| Long method | cmetrics | 50 lines |
| Extremely deep nesting | cmetrics | 4 levels |
| High cyclomatic complexity | cmetrics | 20 |
| Code duplication | cmetrics | 10% |

### Step 4. Generate the report
Use this command directly to generate the report
```bash
python {{CWD}}/script/generate_report.py
```



## Best practices

### Check strategies
- **Full check**: perform a complete check before each release
- **Incremental check**: only check changed files
- **CI integration**: integrate the check into the build pipeline

### Issue fix priority
1. High cyclomatic complexity (affects maintainability)
2. Extremely deep nesting (affects readability)
3. Long methods (violates single responsibility)
4. Magic hardcoding (affects maintainability)
5. Code duplication (increases maintenance cost)

### Threshold adjustment
Adjust according to project characteristics:
- New projects: use strict standards
- Legacy systems: appropriately relax the thresholds
- Core modules: use stricter standards

## FAQ

**Q: How do I check only specific types of issues?**
A: For check, use the `--rules` parameter to specify rules; for cmetrics, use the `--detail` parameter.

**Q: What should I do if the check is slow?**
A: Reduce the check scope, use incremental checks, and limit the concurrency.

**Q: How do I integrate into CI/CD?**
A: Execute the check in the build script, check the exit code and the report, and fail the build if it does not pass.

**Q: How do I customize the threshold?**
A: cmetrics uses the `--threshold` parameter (6-30); the larger the value, the stricter the standard.
