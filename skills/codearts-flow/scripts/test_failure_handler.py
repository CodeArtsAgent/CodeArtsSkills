#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
Test failure handler
Analyzes test failure causes and generates fix suggestions
"""

import json
from pathlib import Path

def analyze_unit_test_failure(failure_info: dict) -> dict:
    """
    Analyze unit test failure causes
    Returns: {"root_cause": "...", "fix_suggestion": "...", "priority": "..."}
    """
    error_type = failure_info.get('error_type', 'unknown')

    analysis = {
        "test_name": failure_info.get('name'),
        "file": failure_info.get('file'),
        "line": failure_info.get('line'),
        "error_message": failure_info.get('error'),
    }

    # Analyze the error type
    if "AssertionError" in failure_info.get('error', ''):
        analysis['root_cause'] = "Assertion failure"
        analysis['fix_suggestion'] = "Check whether the expected and actual values match; you may need to adjust the assertion conditions or fix the implementation logic"
        analysis['priority'] = "high"

    elif "NullPointerException" in failure_info.get('error', '') or "NoneType" in failure_info.get('error', ''):
        analysis['root_cause'] = "Null pointer exception"
        analysis['fix_suggestion'] = "Check whether the object is initialized correctly and add null checks"
        analysis['priority'] = "critical"

    elif "TimeoutError" in failure_info.get('error', '') or "timeout" in failure_info.get('error', '').lower():
        analysis['root_cause'] = "Timeout error"
        analysis['fix_suggestion'] = "Check whether asynchronous operations are handled correctly; you may need to increase the timeout or optimize performance"
        analysis['priority'] = "medium"

    elif "ImportError" in failure_info.get('error', '') or "ModuleNotFoundError" in failure_info.get('error', ''):
        analysis['root_cause'] = "Import error"
        analysis['fix_suggestion'] = "Check whether the module path is correct and confirm that the dependencies are installed"
        analysis['priority'] = "high"

    elif "TypeError" in failure_info.get('error', ''):
        analysis['root_cause'] = "Type error"
        analysis['fix_suggestion'] = "Check whether the parameter types match; you may need to add type conversion"
        analysis['priority'] = "high"

    else:
        analysis['root_cause'] = "Unknown error"
        analysis['fix_suggestion'] = "Check the error details; you may need to debug the code"
        analysis['priority'] = "medium"

    return analysis

def analyze_ui_test_failure(failure_info: dict) -> dict:
    """
    Analyze UI test failure causes
    Returns: {"root_cause": "...", "fix_suggestion": "...", "priority": "..."}
    """
    analysis = {
        "scenario_name": failure_info.get('name'),
        "given": failure_info.get('given'),
        "when": failure_info.get('when'),
        "then": failure_info.get('then'),
        "error_message": failure_info.get('error'),
        "screenshot": failure_info.get('screenshot'),
    }

    # Analyze the error type
    if "element not found" in failure_info.get('error', '').lower():
        analysis['root_cause'] = "Element not found"
        analysis['fix_suggestion'] = "Check whether the page element exists; you may need to wait for the element to load or update the selector"
        analysis['priority'] = "high"

    elif "timeout" in failure_info.get('error', '').lower():
        analysis['root_cause'] = "Timeout error"
        analysis['fix_suggestion'] = "Check the page load time; you may need to increase the waiting time or optimize page performance"
        analysis['priority'] = "medium"

    elif "assertion" in failure_info.get('error', '').lower():
        analysis['root_cause'] = "Assertion failure"
        analysis['fix_suggestion'] = "Check whether the expected and actual results match; you may need to adjust the assertion conditions or fix the page logic"
        analysis['priority'] = "high"

    elif "network" in failure_info.get('error', '').lower():
        analysis['root_cause'] = "Network error"
        analysis['fix_suggestion'] = "Check the network connection; you may need to retry or handle network exceptions"
        analysis['priority'] = "medium"

    else:
        analysis['root_cause'] = "Unknown error"
        analysis['fix_suggestion'] = "Review the screenshot and error details; you may need to debug the page"
        analysis['priority'] = "medium"

    return analysis

def generate_failure_report(failures: list, output_path: str = "docs/reports/failure-analysis.md"):
    """
    Generate a failure analysis report
    """
    content = """# Test failure analysis report

---

## 1. Unit test failure analysis

"""

    unit_failures = [f for f in failures if f.get('type') == 'unit']
    for failure in unit_failures:
        analysis = analyze_unit_test_failure(failure)
        content += f"""
### {analysis['test_name']}

- **File**: {analysis['file']}
- **Line**: {analysis['line']}
- **Root cause**: {analysis['root_cause']}
- **Fix suggestion**: {analysis['fix_suggestion']}
- **Priority**: {analysis['priority']}
- **Error message**: {analysis['error_message']}

"""

    content += """
---

## 2. UI test failure analysis

"""

    ui_failures = [f for f in failures if f.get('type') == 'ui']
    for failure in ui_failures:
        analysis = analyze_ui_test_failure(failure)
        content += f"""
### {analysis['scenario_name']}

- **Given**: {analysis['given']}
- **When**: {analysis['when']}
- **Then**: {analysis['then']}
- **Root cause**: {analysis['root_cause']}
- **Fix suggestion**: {analysis['fix_suggestion']}
- **Priority**: {analysis['priority']}
- **Screenshot**: {analysis['screenshot']}
- **Error message**: {analysis['error_message']}

"""

    content += """
---

## 3. Fix priority ordering

"""

    # Sort by priority
    sorted_failures = sorted(failures, key=lambda x: {
        'critical': 0, 'high': 1, 'medium': 2, 'low': 3
    }.get(analyze_unit_test_failure(x).get('priority', 'medium') if x.get('type') == 'unit'
          else analyze_ui_test_failure(x).get('priority', 'medium'), 2))

    for i, failure in enumerate(sorted_failures):
        analysis = analyze_unit_test_failure(failure) if failure.get('type') == 'unit' else analyze_ui_test_failure(failure)
        content += f"{i+1}. {analysis.get('test_name') or analysis.get('scenario_name')} - {analysis['priority']}\n"

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(content)

    return output_path

if __name__ == "__main__":
    # Test
    failures = [
        {
            "type": "unit",
            "name": "test_login_with_invalid_password",
            "file": "tests/auth/test_login.py",
            "line": 42,
            "error": "AssertionError: Expected 'Login failed' but got 'Login succeeded'"
        },
        {
            "type": "ui",
            "name": "Normal login",
            "given": "The user is on the login page",
            "when": "Enter the correct account and password and click login",
            "then": "Redirect to the home page",
            "error": "element not found: #login-button",
            "screenshot": "screenshots/login-failure.png"
        }
    ]

    report_path = generate_failure_report(failures)
    print(f"Failure analysis report generated: {report_path}")
