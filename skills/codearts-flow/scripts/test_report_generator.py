#!/usr/bin/env python3
"""
Test report generator
Generates test reports in Markdown and HTML formats
"""

import json
from datetime import datetime
from pathlib import Path


def generate_test_report(
    unit_test_results: dict,
    ui_test_results: dict = None,
    coverage_report: dict = None,
    output_dir: str = "docs/reports",
):
    """
    Generate a test report
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    now = datetime.now()
    report_id = now.strftime("%Y%m%d-%H%M")

    # Generate the Markdown report
    md_content = generate_markdown_report(
        report_id, now, unit_test_results, ui_test_results, coverage_report
    )
    md_path = Path(output_dir) / "test-report.md"
    md_path.write_text(md_content)

    # Generate JSON data (used for the HTML report)
    json_data = {
        "report_id": report_id,
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "unit_test": unit_test_results,
        "ui_test": ui_test_results,
        "coverage": coverage_report,
    }
    json_path = Path(output_dir) / "test-report.json"
    json_path.write_text(json.dumps(json_data, indent=2))

    return md_path


def generate_markdown_report(
    report_id: str,
    timestamp: datetime,
    unit_test_results: dict,
    ui_test_results: dict = None,
    coverage_report: dict = None,
) -> str:
    """Generate the Markdown report"""

    content = f"""# Test Report

> **Report ID**: TR-{report_id}
> **Execution time**: {timestamp.strftime("%Y-%m-%d %H:%M")} ~ {timestamp.strftime("%H:%M")}
> **Related MR**: [MR link]

---

## 1. Test Overview

### 1.1 Test scope
| Test type | Execution status | Pass rate |
|----------|----------|--------|
| Unit tests | {unit_test_results.get("status", "✅")} | {unit_test_results.get("pass_rate", "N/A")} |
"""

    if ui_test_results:
        content += f"| UI tests | {ui_test_results.get('status', '✅')} | {ui_test_results.get('pass_rate', 'N/A')} |\n"

    content += """
---

## 2. Unit Test Results

"""

    content += f"""### 2.1 Test statistics
- Total test cases: {unit_test_results.get("total", "N/A")}
- Passed: {unit_test_results.get("passed", "N/A")}
- Failed: {unit_test_results.get("failed", "N/A")}
- Skipped: {unit_test_results.get("skipped", "N/A")}
- Execution time: {unit_test_results.get("duration", "N/A")}
"""

    if unit_test_results.get("failed_cases"):
        content += """
### 2.2 Failed cases
"""
        for case in unit_test_results["failed_cases"]:
            content += f"""
#### {case["name"]}
- Error message: {case["error"]}
- File: {case["file"]}
- Line: {case["line"]}
"""

    content += """
---

## 3. UI Test Results

"""

    if ui_test_results:
        content += f"""### 3.1 Test statistics
- Total scenarios: {ui_test_results.get("total", "N/A")}
- Passed: {ui_test_results.get("passed", "N/A")}
- Failed: {ui_test_results.get("failed", "N/A")}
- Execution time: {ui_test_results.get("duration", "N/A")}
"""

        if ui_test_results.get("failed_scenarios"):
            content += """
### 3.2 Failed scenarios
"""
            for scenario in ui_test_results["failed_scenarios"]:
                content += f"""
#### {scenario["name"]}
- Given: {scenario["given"]}
- When: {scenario["when"]}
- Then: {scenario["then"]}
- Error message: {scenario["error"]}
- Screenshot: {scenario["screenshot"]}
"""
    else:
        content += "UI tests were not executed or not configured.\n"

    content += """
---

## 4. Coverage Report

"""

    if coverage_report:
        content += f"""### 4.1 Coverage statistics
- Line coverage: {coverage_report.get("line_coverage", "N/A")}
- Branch coverage: {coverage_report.get("branch_coverage", "N/A")}
- Function coverage: {coverage_report.get("function_coverage", "N/A")}
"""
    else:
        content += "The coverage report was not generated.\n"

    content += """
---

## 5. Conclusion and Recommendations

"""

    # Give a conclusion based on the test results
    if unit_test_results.get("failed", 0) > 0:
        content += "⚠️ Unit tests contain failed cases; fix them before release.\n"
    else:
        content += "✅ All unit tests passed; the release can proceed.\n"

    if ui_test_results and ui_test_results.get("failed", 0) > 0:
        content += "⚠️ UI tests contain failed scenarios; they should be checked.\n"

    content += f"""
---

*Report generated at: {timestamp.strftime("%Y-%m-%d %H:%M:%S")}*
"""

    return content


if __name__ == "__main__":
    # Test
    unit_test_results = {
        "total": 25,
        "passed": 24,
        "failed": 1,
        "skipped": 0,
        "pass_rate": "96%",
        "duration": "2.5s",
        "status": "⚠️",
        "failed_cases": [
            {
                "name": "test_login_with_invalid_password",
                "error": "AssertionError: Expected 'Login failed' but got 'Login succeeded'",
                "file": "tests/auth/test_login.py",
                "line": 42,
            }
        ],
    }

    ui_test_results = {
        "total": 5,
        "passed": 5,
        "failed": 0,
        "pass_rate": "100%",
        "duration": "30s",
        "status": "✅",
    }

    coverage_report = {
        "line_coverage": "85%",
        "branch_coverage": "70%",
        "function_coverage": "90%",
    }

    report_path = generate_test_report(
        unit_test_results, ui_test_results, coverage_report
    )
    print(f"Test report generated: {report_path}")
