#!/usr/bin/env python3
"""
Document sync checker
Checks whether the code implementation is consistent with the document description
"""

import re
from pathlib import Path


class DocumentSyncChecker:
    def __init__(self, product_doc_path: str, architecture_doc_path: str):
        self.product_doc_path = Path(product_doc_path)
        self.architecture_doc_path = Path(architecture_doc_path)

    def check_api_consistency(self, code_dir: str) -> dict:
        """
        Check whether the APIs are consistent with the documents
        Returns: {"consistent": True/False, "issues": [...]}
        """
        issues = []

        # Extract API definitions from the documents
        doc_apis = self._extract_apis_from_doc()

        # Extract API implementations from the code
        code_apis = self._extract_apis_from_code(code_dir)

        # Compare the differences
        for doc_api in doc_apis:
            matching_code_api = None
            for code_api in code_apis:
                if (
                    doc_api["path"] == code_api["path"]
                    and doc_api["method"] == code_api["method"]
                ):
                    matching_code_api = code_api
                    break

            if not matching_code_api:
                issues.append(
                    {
                        "type": "missing_implementation",
                        "api": doc_api["path"],
                        "method": doc_api["method"],
                        "message": f"API {doc_api['method']} {doc_api['path']} is defined in the documents but not implemented in the code",
                    }
                )
            else:
                # Check parameter consistency
                param_diff = self._compare_params(
                    doc_api["params"], matching_code_api["params"]
                )
                if param_diff:
                    issues.append(
                        {
                            "type": "param_mismatch",
                            "api": doc_api["path"],
                            "method": doc_api["method"],
                            "message": f"API parameters are inconsistent: {param_diff}",
                        }
                    )

        return {"consistent": len(issues) == 0, "issues": issues}

    def check_scenario_coverage(self, test_dir: str) -> dict:
        """
        Check whether the tests cover all scenarios
        Returns: {"covered": True/False, "missing_scenarios": [...]}
        """
        missing_scenarios = []

        # Extract scenarios from the documents
        scenarios = self._extract_scenarios_from_doc()

        # Extract covered scenarios from the tests
        covered_scenarios = self._extract_scenarios_from_tests(test_dir)

        # Compare the differences
        for scenario in scenarios:
            if scenario["name"] not in covered_scenarios:
                missing_scenarios.append(scenario["name"])

        return {
            "covered": len(missing_scenarios) == 0,
            "missing_scenarios": missing_scenarios,
        }

    def _extract_apis_from_doc(self) -> list:
        """Extract API definitions from the documents"""
        apis = []

        if not self.product_doc_path.exists():
            return apis

        content = self.product_doc_path.read_text()

        # Match API table rows
        pattern = r"\| ([^\|]+) \| (/api[^\|]+) \| (GET|POST|PUT|DELETE) \| ([^\|]+) \|"
        matches = re.findall(pattern, content)

        for match in matches:
            apis.append(
                {
                    "name": match[0].strip(),
                    "path": match[1].strip(),
                    "method": match[2].strip(),
                    "description": match[3].strip(),
                    "params": self._extract_params_for_api(content, match[1].strip()),
                }
            )

        return apis

    def _extract_apis_from_code(self, code_dir: str) -> list:
        """Extract API implementations from the code"""
        apis = []

        # Traverse the code directory to find API definitions
        for file_path in Path(code_dir).rglob("*.py"):
            content = file_path.read_text()

            # Match Flask/FastAPI routes
            pattern = r'@app\.route\([\'"]([^\'"]+)[\'"], methods=\[([^\]]+)\]\)'
            matches = re.findall(pattern, content)

            for match in matches:
                methods = match[1].replace("'", "").replace('"', "").split(",")
                for method in methods:
                    apis.append(
                        {
                            "path": match[0].strip(),
                            "method": method.strip(),
                            "params": [],
                        }
                    )

        return apis

    def _extract_params_for_api(self, content: str, api_path: str) -> list:
        """Extract API parameters"""
        params = []

        # Match the parameter table
        pattern = r"\| ([^\|]+) \| ([^\|]+) \| ([^\|]+) \| ([^\|]+) \|"

        # Find the API details section
        api_section_pattern = rf"#### [^\n]+\n\n\*\*Request parameters\*\*:\n(?:\|[^\n]+\n)+"
        api_section = re.search(api_section_pattern, content)

        if api_section:
            matches = re.findall(pattern, api_section.group())
            for match in matches:
                params.append(
                    {
                        "name": match[0].strip(),
                        "type": match[1].strip(),
                        "required": match[2].strip() == "Yes",
                        "description": match[3].strip(),
                    }
                )

        return params

    def _extract_scenarios_from_doc(self) -> list:
        """Extract scenarios from the documents"""
        scenarios = []

        if not self.product_doc_path.exists():
            return scenarios

        content = self.product_doc_path.read_text()

        # Match Gherkin Scenarios
        pattern = (
            r"Scenario:\s*(.+?)\n\s*Given\s*(.+?)\n\s*When\s*(.+?)\n\s*Then\s*(.+?)"
        )
        matches = re.findall(pattern, content, re.DOTALL)

        for match in matches:
            scenarios.append(
                {
                    "name": match[0].strip(),
                    "given": match[1].strip(),
                    "when": match[2].strip(),
                    "then": match[3].strip(),
                }
            )

        return scenarios

    def _extract_scenarios_from_tests(self, test_dir: str) -> list:
        """Extract covered scenarios from the tests"""
        covered_scenarios = []

        for file_path in Path(test_dir).rglob("test_*.py"):
            content = file_path.read_text()

            # Match test function names
            pattern = r"def test_([^\(]+)\("
            matches = re.findall(pattern, content)

            for match in matches:
                covered_scenarios.append(match.strip())

        return covered_scenarios

    def _compare_params(self, doc_params: list, code_params: list) -> str:
        """Compare parameter differences"""
        differences = []

        for doc_param in doc_params:
            matching_code_param = None
            for code_param in code_params:
                if doc_param["name"] == code_param["name"]:
                    matching_code_param = code_param
                    break

            if not matching_code_param:
                differences.append(
                    f"Parameter {doc_param['name']} is defined in the documents but not implemented in the code"
                )

        return ", ".join(differences)

    def generate_sync_report(
        self, api_result: dict, scenario_result: dict, output_path: str
    ):
        """Generate a sync check report"""
        content = """# Document sync check report

---

## 1. API consistency check

"""

        if api_result["consistent"]:
            content += "✅ All APIs are consistent with the documents\n"
        else:
            content += f"⚠️ Found {len(api_result['issues'])} inconsistencies\n\n"
            for issue in api_result["issues"]:
                content += f"- [{issue['type']}] {issue['api']} ({issue['method']}): {issue['message']}\n"

        content += """
---

## 2. Scenario coverage check

"""

        if scenario_result["covered"]:
            content += "✅ All scenarios are covered\n"
        else:
            content += (
                f"⚠️ Found {len(scenario_result['missing_scenarios'])} uncovered scenarios\n\n"
            )
            for scenario in scenario_result["missing_scenarios"]:
                content += f"- {scenario}\n"

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(content)

        return output_path


if __name__ == "__main__":
    # Test
    checker = DocumentSyncChecker(
        "docs/product/PRODUCT.md", "docs/architecture/ARCHITECTURE.md"
    )

    api_result = checker.check_api_consistency("src")
    scenario_result = checker.check_scenario_coverage("tests")

    report_path = checker.generate_sync_report(
        api_result, scenario_result, "docs/reports/document-sync-report.md"
    )
    print(f"Sync report generated: {report_path}")
