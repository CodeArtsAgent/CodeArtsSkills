<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Regex Patterns (Java / Python)

This file is used as a reference for manual matching when the script is unavailable.

## Java

- Exception header (including thread name)
  `^(?:Exception in thread "(?P<thread>[^"]+)"\s+)?(?P<etype>(?:[\w$]+\.)*[\w$]*(?:Exception|Error))(?::\s*(?P<msg>.*))?$`
- Root cause chain
  `^Caused by:\s+(?P<etype>(?:[\w$]+\.)*[\w$]*(?:Exception|Error))(?::\s*(?P<msg>.*))?$`
- Stack frame
  `^\s*at\s+(?P<frame>(?:[\w$]+\.)+[\w$<>]+)\((?P<file>[^:()]+)(?::(?P<line>\d+))?\)`
- Deadlock header
  `Found (?:one|a) Java-level deadlock`
- BLOCKED state
  `java\.lang\.Thread\.State:\s+BLOCKED`
- Thread name line (Thread Dump)
  `^"(?P<thread>[^"]+)"`

## Python

- Traceback header
  `^Traceback \(most recent call last\):$`
- Stack frame
  `^\s*File "(?P<file>.+?)", line (?P<line>\d+), in (?P<func>.+)$`
- Exception last line
  `^(?P<etype>[A-Za-z_][\w.]*(?:Error|Exception|Warning|Exit))(?::\s*(?P<msg>.*))?$`
- Thread exception header
  `^Exception in thread (?P<thread>[^:]+):`

## Hand Parsing Priority

1. Java deadlock headers take priority over ordinary exceptions.
2. In Java exceptions, prioritize the innermost `Caused by` as the root cause type.
3. For Python, take the exception type on the last line of the `Traceback` block as the primary.
4. Merge and count repeated exceptions by `kind+type+thread+location+message`.
