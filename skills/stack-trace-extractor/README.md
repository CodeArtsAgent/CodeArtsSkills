<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Skill Name: stack-trace-extractor

`stack-trace-extractor`: Used to extract and analyze the core stack traces of Java/Python exceptions, multithreaded crashes, and deadlocks from complex logs.

## Overview

In real production logs, exception information is usually drowned out by high-frequency business logs. This skill adopts a "two-stage" process: first, a script precisely extracts core stack trace events, then it analyzes the root cause based on a rules base and gives fix recommendations with confidence ratings, helping developers quickly localize problems and formulate handling plans.

It is especially suitable for the following scenarios:
- **Online incident response**: Quickly localize the crash root cause in complex log output and obtain an executable fix plan.
- **Multithreaded problem troubleshooting**: Automatically identify concurrency events such as deadlocks and thread crashes, and provide a thread wait relationship diagram.
- **Code quality retrospective**: Through high-risk signal annotation, identify potential structural risk points in the code and output prevention recommendations.

## Features

- Extract and identify mainstream exception stack traces, multithreaded crashes, and deadlock events in logs.
- Output the exception summary table and raw stack trace blocks, while performing root cause analysis and giving localization references.
- The defect mechanism output distinguishes expected behavior from actual behavior, clarifying the reason for the mismatch and the trigger condition.
- Each root cause analysis outputs prevention recommendations, providing actionable engineering practices.
- The call chain is displayed as a tree diagram with frame annotations, automatically collapsing non-business framework frames, including visualization of the Caused by wrapping chain, intuitively presenting the exception propagation path.
- Automatically extract the ERROR/WARN context logs preceding the exception, providing business-side evidence for root cause analysis and effectively improving confidence.

## Prerequisites & Setup

Before testing or deploying this skill, please ensure the following requirements are met:

- **Environment variables**: No external API keys are required; it works out of the box.
- **Runtime environment**: Python 3.8+, most formats rely only on the standard library, with no additional packages required.
- **Excel support**: To analyze `.xlsx` files, `openpyxl` must be installed; to analyze `.xls` files, `xlrd` must be installed: `pip install openpyxl xlrd`
- **Model Context Protocol (MCP)**: Ensure that the host Agent environment supports MCP so that file reading, shell command execution, and context sharing are handled correctly; Cursor has built-in support and requires no additional configuration.

## Local Testing & Usage

Without starting the full Agent framework, you can directly test the script's extraction results from the command line:

```bash
# Basic extraction (outputs JSON)
python scripts/extract_traces.py "<your_log_file>"

# Formatted output for easier manual reading
python scripts/extract_traces.py "<your_log_file>" --pretty

# Compact mode: omits raw_block, suitable for an initial summary of large files (saves context tokens)
python scripts/extract_traces.py "<your_log_file>" --compact --pretty

# Drill-down as needed: outputs only the complete content of the N-th event (including raw_block)
python scripts/extract_traces.py "<your_log_file>" --event 1 --pretty
```

## Usage Guidelines

### How to submit logs to the Agent

In the Agent chat box, simply write the **absolute path** of the log file into the message, with no special operation required:

```
Analyze the log D:\logs\app.log
```

```
Analyze the log D:\logs\log.txt and find all exceptions and deadlocks
```

After the Agent identifies the path, it will automatically call the extraction script; the log content is read locally by the script and **does not enter the chat context**.

> **Note**: Do not directly quote the log file in the chat.
> Direct quoting will inject the entire file text into the context; large files of thousands of lines or more will quickly fill up the Agent's input length, causing analysis failure or truncation.
> Only provide the path and let the script handle reading; the effect is equivalent, but the token consumption differs vastly.

## Trigger Prompts & User Scenarios

Typical prompts that can trigger this skill and the expected Agent behavior:

**Scenario 1: Online exception troubleshooting**
- User prompt: `"Analyze the exceptions in the log D:\logs\app.log"`
- Expected Agent behavior: Identify the path, invoke this skill, run the extraction script, and output the exception summary table + root cause analysis for each event (including confidence, primary/secondary suspects, and fix recommendations).

**Scenario 2: Multithreading and deadlock troubleshooting**
- User prompt: `"Analyze whether the log D:\logs\thread-dump.txt contains any deadlocks"`
- Expected Agent behavior: Focus on identifying deadlock and BLOCKED events, output the thread wait relationship text diagram, and give a locking order fix plan.

## Input & Output Specification

**Input:**
- File types:
  - `.log / .txt`: Pass directly to the extraction script
  - `.xlsx / .xls` (Excel): The script automatically reads the cell text of all Sheets and then processes it
  - `.json / .jsonl` (structured logs): The script extracts the `message / stack_trace / exception` fields and then processes them
  - `.csv` (exported logs): The script extracts the log column text and then processes it
  - Compressed formats (`.gz / .zip`): Please decompress manually first; the script does not support reading compressed files directly
- Encoding (text formats): `utf-8` is preferred, with automatic fallback to `utf-8-sig`, `gbk`, `gb18030`, `latin-1`
- Content: It is recommended to include a complete exception section (exception header + stack frames + Caused by / Traceback footer line)
- Note: For non-text formats, the script automatically completes the format conversion, with no manual preprocessing required from the user; the conversion process does not modify the original file

**Output:**
- `JSON` (script output):
  - `file`: Input file path
  - `total_events`: Total number of events
  - `events[]`: Event array (`kind / type / message / thread / location / raw_block / context_block / count`)
  - `--compact` mode omits `raw_block` and outputs only the summary fields
  - `--event N` mode outputs only the complete content of the specified event
- `Markdown` (Agent output):
  - Exception summary table (event type, defect type, location, count)
  - Context log section (shown when `context_block` is non-empty, presenting the ERROR/WARN business logs preceding the exception)
  - Raw stack trace block (output completely line by line, without truncation)
  - Root cause analysis: call chain tree diagram with frame annotations (including the Caused by wrapping chain), confidence rating, primary/secondary suspects, defect mechanism, fix recommendations (Before/After), verification steps, related problems, and prevention recommendations

## Limitations & Known Issues

1. **Language coverage**: Only targets mainstream Java/Python log formats; non-standard framework logs or custom formats may be missed.
2. **Large file performance**: Analysis of extremely large files (>50MB) takes longer; it is recommended to split them by time window before submitting.
3. **Mixed logs**: Multi-process/multi-language mixed logs may cause context breaks, and related events need manual review.
4. **Heuristic deadlock identification**: `deadlock_suspect` is heuristic and is not equivalent to the JVM's explicit deadlock conclusion; it is recommended to use it together with `jstack` output.
5. **Missing context**: The skill analyzes only based on text logs in the file system and cannot perceive runtime configuration, environment variables, or the actual behavior of external services; such analyses will be marked as "inferred" with reduced confidence.

## Non-Functional Metrics

- **Average latency**: The script extraction stage usually completes within a few seconds (depending on log file size and machine performance); the Agent analysis stage time depends on the number of events.
- **Token consumption**: Medium-high. The input is log fragments and script JSON, and the output is a Markdown report with code snippets; each execution is expected to consume ~2000-5000 tokens (depending on the number of events).
- **Reliability**: ~90% success rate. The main failure reasons are log encoding anomalies, non-existent file paths, or log format deviations that result in zero events extracted.
- **Memory characteristics**: Grows linearly with the number of log lines; it is recommended to avoid loading extremely large files all at once.
- **Accuracy**: Based on rules and regex matching, adhering to the constraint rule of "no inference without evidence", and not making root cause conclusions without log support.

## Contributing

- **Adding exception rules**: Synchronously update `analysis-rules.md` (root cause and fix recommendations) and `patterns.md` (identification regex), keeping the two consistent.
- **Adding language support**: Add the corresponding language's regex patterns in `scripts/extract_traces.py`, and add the rule block for that language in `analysis-rules.md`.
- **Testing standards**: When submitting new rules or language support, you must provide a minimized sample log (Fixture) containing the corresponding exception type under `demo/`, to verify that the script can correctly extract and output the expected events.
- **Documentation updates**: If the template structure of the output report is modified (such as adding fields or adjusting the format), please synchronously update the `Input & Output Specification` section of this README.

## Acknowledgments & References

Beyond the core extraction functionality, the design of this skill draws on the best practices of the following open-source Agent skills:

**Skills-4-SE/skills/bug-localization**
- Confidence rating (high/medium/low), primary/secondary suspect ranking, troubleshooting strategy system (data flow tracing, binary search troubleshooting, hypothesis validation)
- Call chain visualization approach (this skill upgrades it to a tree diagram with frame annotations, including the Caused by wrapping chain and framework frame collapsing)

**Skills-4-SE/skills/test-guided-bug-detector**
- High-risk signal classification and annotation system (high/medium priority code smells, `⚑ High-risk signal` format) and verification step output format

**Skills-4-SE/skills/error-explanation-generator**
- Expected/Actual behavior fields of the defect mechanism and Before/After fix code snippets + principle explanation format
- Prevention recommendations section, the constraint rule of "fix the root cause rather than masking the symptom", and the reduce reproduction (Simplify to Isolate) troubleshooting strategy

## License

This project is licensed; for details, please refer to the [LICENSE](LICENSE.md) file.
