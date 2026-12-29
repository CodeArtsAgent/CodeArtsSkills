<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Review Results Templates for Code Reviewer Skill

This document contains the output templates used by the Code Reviewer Skill when generating review results.

## Console Output Format

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Issue List                                                                   │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Issue [1]                                                                   │
│ ─────────────────────────────────────────────────────────────────────────   │
│ Title:     {Brief problem description}                                     │
│ Category:  {memory/injection/concurrency/resource/information}             │
│ Severity:  {HIGH/MEDIUM}                                                     │
│ Confidence: {7-10}/10                                                       │
│ Location:  {file_path:line_range}                                          │
│                                                                              │
│ Evidence:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ {Specific code snippet or evidence details}                              │ │
│ │ {Analysis rationale explaining high confidence}                         │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
│ Issue [2]                                                                   │
│ ...                                                                          │
│                                                                              │
└────────────────────────────────────────────────────────────────────────────┘

                    📊 Review Summary
================================================================================

Risk Distribution:
• Memory:      {count}
• Injection:   {count}
• Concurrency: {count}
• Resource:    {count}
• Information: {count}

Total Issues: {count}
High Confidence Issues (≥7): {count}

Review Notes:
- Filtered low confidence risks (<7)
- Only output issues with clear code evidence
- All issues can be verified directly through code
```

### Console Output Example (English)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Issue List                                                                   │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Issue [1]                                                                   │
│ ─────────────────────────────────────────────────────────────────────────   │
│ Title:     Potential null pointer dereference                              │
│ Category:  memory                                                           │
│ Severity:  HIGH                                                             │
│ Confidence: 8/10                                                            │
│ Location:  src/main.cpp:45-50                                               │
│                                                                              │
│ Evidence:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Line 45: `user->name` dereferencing without null check                  │ │
│ │ Line 42: `user` parameter comes from external input                      │ │
│ │ High confidence: Direct evidence shows missing null guard before use    │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
│ Issue [2]                                                                   │
│ ─────────────────────────────────────────────────────────────────────────   │
│ Title:     Potential SQL injection vulnerability                           │
│ Category:  injection                                                         │
│ Severity:  HIGH                                                             │
│ Confidence: 9/10                                                            │
│ Location:  src/auth.py:78-82                                                 │
│                                                                              │
│ Evidence:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Line 80: `query = f"SELECT * FROM users WHERE id = {user_id}"`           │ │
│ │ Line 78: `user_id` from request parameter without sanitization           │ │
│ │ High confidence: Direct string concatenation without parameterization   │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
└────────────────────────────────────────────────────────────────────────────┘

                    📊 Review Summary
================================================================================

Risk Distribution:
• Memory:      1
• Injection:   1
• Concurrency: 0
• Resource:    0
• Information: 0

Total Issues: 2
High Confidence Issues (≥7): 2

Review Notes:
- Filtered low confidence risks (<7)
- Only output issues with clear code evidence
- All issues can be verified directly through code
```

### Console Output Example (Second Sample)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Issue List                                                                   │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Issue [1]                                                                   │
│ ─────────────────────────────────────────────────────────────────────────   │
│ Title:     Potential null pointer dereference                              │
│ Category:  memory                                                           │
│ Severity:  HIGH                                                             │
│ Confidence: 8/10                                                            │
│ Location:  src/main.cpp:45-50                                               │
│                                                                              │
│ Evidence:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Line 45: `user->name` dereferencing without null check                  │ │
│ │ Line 42: `user` parameter comes from external input                      │ │
│ │ High confidence: Direct evidence shows missing null guard before use    │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
│ Issue [2]                                                                   │
│ ─────────────────────────────────────────────────────────────────────────   │
│ Title:     Potential SQL injection vulnerability                           │
│ Category:  injection                                                         │
│ Severity:  HIGH                                                             │
│ Confidence: 9/10                                                            │
│ Location:  src/auth.py:78-82                                                 │
│                                                                              │
│ Evidence:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │ Line 80: `query = f"SELECT * FROM users WHERE id = {user_id}"`           │ │
│ │ Line 78: `user_id` from request parameter without sanitization           │ │
│ │ High confidence: Direct string concatenation without parameterization   │ │
│ └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
└────────────────────────────────────────────────────────────────────────────┘

                    📊 Review Summary
================================================================================

Risk Distribution:
• Memory:      1
• Injection:   1
• Concurrency: 0
• Resource:    0
• Information: 0

Total Issues: 2
High Confidence Issues (≥7): 2

Review Notes:
- Filtered low confidence risks (<7)
- Only output issues with clear code evidence
- All issues can be verified directly through code
```

## JSON Output Format

### JSON Output Example (English)

```json
{
  "reviews": [
    {
      "file_path": "src/main.cpp",
      "line": 45,
      "severity": "major",
      "category": "memory",
      "body": "Potential buffer overflow in strcpy without bounds checking",
      "suggestion": "Use strncpy or strcpy_s with size limit",
      "confidence": 8,
      "evidence": "strcpy uses unbounded string copy at line 45 without size check"
    },
    {
      "file_path": "src/auth.py",
      "line": 80,
      "severity": "major",
      "category": "injection",
      "body": "SQL injection vulnerability through string concatenation",
      "suggestion": "Use parameterized queries",
      "confidence": 9,
      "evidence": "Direct string interpolation with user_id parameter without sanitization"
    }
  ],
  "summary": {
    "total": 2,
    "by_severity": {"major": 2, "minor": 0},
    "by_category": {"memory": 1, "injection": 1, "concurrency": 0, "resource": 0, "information": 0}
  }
}
```

### JSON Output Example (Second Sample)

```json
{
  "reviews": [
    {
      "file_path": "src/main.cpp",
      "line": 45,
      "severity": "major",
      "category": "memory",
      "body": "strcpy call lacking bounds checking may cause buffer overflow",
      "suggestion": "Use strncpy or strcpy_s and limit the size",
      "confidence": 8,
      "evidence": "Line 45 uses unbounded string copy strcpy without any size check"
    },
    {
      "file_path": "src/auth.py",
      "line": 80,
      "severity": "major",
      "category": "injection",
      "body": "SQL injection vulnerability caused by string concatenation",
      "suggestion": "Use parameterized queries",
      "confidence": 9,
      "evidence": "Direct string interpolation handles the user_id parameter without sanitization"
    }
  ],
  "summary": {
    "total": 2,
    "by_severity": {"major": 2, "minor": 0},
    "by_category": {"memory": 1, "injection": 1, "concurrency": 0, "resource": 0, "information": 0}
  }
}
```

### JSON Output Fields

| Field | Type | Description |
|-------|------|-------------|
| `reviews` | Array | Array of review findings |
| `reviews[].file_path` | String | Path to the file containing the issue |
| `reviews[].line` | Number | Line number where the issue is located |
| `reviews[].severity` | String | Issue severity: "major" or "minor" |
| `reviews[].category` | String | Risk category: "memory", "injection", "concurrency", "resource", or "information" |
| `reviews[].body` | String | Issue description |
| `reviews[].suggestion` | String | Recommended fix suggestion |
| `reviews[].confidence` | Number | Confidence score (0-10, only >=7 included in output) |
| `reviews[].evidence` | String | Code evidence supporting the finding |
| `summary.total` | Number | Total number of issues found |
| `summary.by_severity` | Object | Count of issues by severity |
| `summary.by_category` | Object | Count of issues by category |

## Severity Mapping

### External Output Format (JSON)
- `major`: HIGH severity issues
- `minor`: MEDIUM severity issues

### Internal Processing Format
- `HIGH`: Critical issues that should be fixed immediately
- `MEDIUM`: Issues that should be addressed in the next iteration
- `LOW`: Minor issues that are filtered out in final output

## Filtering Rules

The code-reviewer skill only outputs findings that meet both criteria:
1. **Severity**: HIGH or MEDIUM (LOW severity issues are filtered out)
2. **Confidence**: >= 7 on a 0-10 scale (findings with lower confidence are filtered out)

This ensures high-quality, actionable review results with minimal false positives.
