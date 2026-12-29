# CHANGELOG.md

## [1.0.0] - 2026-03-24

### Added
- **Initial release of the stack trace extractor skill**
  - Launched a log fault analysis skill for extracting and diagnosing exceptions, thread crashes, deadlocks, and other problems from log files.
  - **Core capabilities**:
    - **Event extraction**: Automatically identify Java and Python exceptions, thread crashes, and deadlock events in logs
    - **Multi-format support**: Support multiple log formats such as `.log / .txt / .json / .csv / .xlsx`
    - **Root cause analysis**: Output event summary, context log, raw stack trace, call chain, primary/secondary suspects, defect mechanism, fix recommendations, verification steps, and prevention recommendations
  - **Workflow**:
    - **Stage 1: Extraction**: Automatically identify exception blocks in logs, generate structured entries, and support deduplication and trimming
    - **Stage 2: Analysis**: Match defect types based on rules, scan high-risk signals, generate call chain tree diagrams, and localize primary/secondary suspects
  - **Analysis methods**:
    - **Match rules**: Determine the defect type based on `analysis-rules.md` (null handling / concurrency problem / boundary condition / state management / type error / IO exception)
    - **High-risk signal detection**: Annotate problems such as chained calls without null checks, reversed lock acquisition order (deadlock), recursion without a termination condition, and collections without bounds checking
    - **Troubleshooting strategies**: Provide strategies such as data flow tracing, binary search troubleshooting, hypothesis validation, and reduce reproduction
  - **Output templates**:
    - Exception summary table: Displays event type, defect type, exception message, thread, location, and count
    - Call chain tree diagram: Annotated hierarchical call relationships
    - Defect mechanism analysis: Expected behavior vs. actual behavior comparison
    - Fix recommendations: Provide Option 1 (recommended) + Option 2, with Before/After code examples
  - **Constraint rules**:
    - Prohibit reading log files directly; only pass the script path
    - Must fully output the three sections: context log, raw stack trace, and root cause analysis
    - Do not fabricate stack frames; the primary/secondary suspects must come from actual stack frames

### Coverage
- **Language scope**: Java, Python
- **Event scope**:
  - Exception / Error
  - Multithreaded crash (abnormal thread exit, thread pool task exception)
  - Deadlock (thread mutual locking, wait chain)

### Additional Resources
- `patterns.md`: Rules and regular expression definitions
- `analysis-rules.md`: Root cause knowledge base
- `scripts/extract_traces.py`: Log extraction script
