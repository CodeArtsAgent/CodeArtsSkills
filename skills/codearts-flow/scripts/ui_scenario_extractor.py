#!/usr/bin/env python3
# Public edition: local identifiers, paths or packaging details adapted for distribution.
"""
UI test scenario extractor
Extracts Gherkin-format user scenarios from PRODUCT.md
"""

import re
from pathlib import Path

def extract_ui_scenarios(product_doc_path: str) -> list:
    """
    Extract user scenarios from PRODUCT.md
    Returns: [{"name": "...", "given": "...", "when": "...", "then": "..."}]
    """
    scenarios = []

    if not Path(product_doc_path).exists():
        return scenarios

    content = Path(product_doc_path).read_text()

    # Match Gherkin Scenario blocks
    pattern = r'Scenario:\s*(.+?)\n\s*Given\s*(.+?)\n\s*When\s*(.+?)\n\s*Then\s*(.+?)'
    matches = re.findall(pattern, content, re.DOTALL)

    for match in matches:
        scenario = {
            "name": match[0].strip(),
            "given": match[1].strip(),
            "when": match[2].strip(),
            "then": match[3].strip()
        }
        scenarios.append(scenario)

    return scenarios

def extract_ui_scenarios_from_content(content: str) -> list:
    """
    Extract user scenarios from text content
    """
    scenarios = []

    # Match Gherkin Scenario blocks
    pattern = r'Scenario:\s*(.+?)\n\s*Given\s*(.+?)\n\s*When\s*(.+?)\n\s*Then\s*(.+?)'
    matches = re.findall(pattern, content, re.DOTALL)

    for match in matches:
        scenario = {
            "name": match[0].strip(),
            "given": match[1].strip(),
            "when": match[2].strip(),
            "then": match[3].strip()
        }
        scenarios.append(scenario)

    return scenarios

def print_scenarios(scenarios: list):
    """Print the scenario list"""
    print(f"Found {len(scenarios)} scenarios:")
    for s in scenarios:
        print(f"  - {s['name']}")
        print(f"    Given: {s['given']}")
        print(f"    When: {s['when']}")
        print(f"    Then: {s['then']}")

def generate_test_script(scenarios: list, output_path: str):
    """Generate the test script"""
    lines = ["#!/usr/bin/env python3", '"""UI automation test script"""', ""]
    lines.append("from playwright.sync_api import sync_playwright")
    lines.append("")
    lines.append("def test_scenarios():")
    lines.append("    with sync_playwright() as p:")
    lines.append("        browser = p.chromium.launch()")
    lines.append("        page = browser.new_page()")

    for s in scenarios:
        lines.append(f"        # Scenario: {s['name']}")
        lines.append(f"        # Given: {s['given']}")
        lines.append(f"        # When: {s['when']}")
        lines.append(f"        # Then: {s['then']}")
        lines.append("        # TODO: Implement test")

    lines.append("        browser.close()")
    lines.append("")
    lines.append('if __name__ == "__main__":')
    lines.append("    test_scenarios()")

    Path(output_path).write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    # Test
    scenarios = extract_ui_scenarios("docs/product/PRODUCT.md")
    print_scenarios(scenarios)

    if scenarios:
        generate_test_script(scenarios, "scripts/generated_ui_test.py")
