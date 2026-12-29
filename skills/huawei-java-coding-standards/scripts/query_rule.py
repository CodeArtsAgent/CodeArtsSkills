#!/usr/bin/env python3
"""
Huawei Java coding standards PDF rule query script

Usage:
    python query_rule.py G.NAM.03
    python query_rule.py G.FMT.01 --verbose
    python query_rule.py --list-all
"""

import sys
import json
import argparse
from pathlib import Path
import io

# Set UTF-8 output encoding
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
except:
    pass

DEPENDENCY_ERROR_MSG = """
================================================================================
Error: Missing required Python dependencies
================================================================================

This script requires the following dependencies:
  - pdfplumber: PDF document parsing library

Installation:
  cd scripts
  pip install -r requirements.txt

Or install separately:
  pip install pdfplumber

================================================================================
"""

ENVIRONMENT_ERROR_MSG = """
================================================================================
Error: Python environment problem
================================================================================

A Python environment configuration problem was detected. Please ensure that:
1. Python 3.6 or higher is installed
2. Python has been added to the system PATH environment variable
3. You have sufficient permissions to install dependencies

Verify the Python environment:
  python --version
  pip --version

================================================================================
"""


def check_dependencies():
    """Check whether the required dependencies are installed"""
    try:
        import pdfplumber

        return True
    except ImportError:
        print(DEPENDENCY_ERROR_MSG)
        return False
    except Exception as e:
        print(f"Error while checking dependencies: {e}")
        print(ENVIRONMENT_ERROR_MSG)
        return False


if not check_dependencies():
    sys.exit(1)

import pdfplumber
import re


class HuaweiRuleQuery:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.pdf = None

    def open_pdf(self):
        if self.pdf is None:
            try:
                self.pdf = pdfplumber.open(self.pdf_path)
            except FileNotFoundError:
                print(f"""
================================================================================
Error: PDF file does not exist
================================================================================

The specified PDF file was not found:
  {self.pdf_path}

Please ensure that:
1. The PDF file exists in the correct location
2. The complete skill package has been downloaded from the skill release channel
3. The file path is correct (default: references/huawei_java_coding_standards_v5.4.pdf)

If the PDF file path has changed, use the --pdf argument to specify the new path:
  python query_rule.py G.NAM.03 --pdf /path/to/your/pdf

================================================================================
""")
                sys.exit(1)
            except Exception as e:
                print(f"Error while opening the PDF file: {e}")
                sys.exit(1)
        return self.pdf

    def close_pdf(self):
        if self.pdf:
            self.pdf.close()
            self.pdf = None

    def find_rule_in_page(self, page_text, rule_id):
        lines = page_text.split("\n")
        rule_start = -1

        for idx, line in enumerate(lines):
            if rule_id in line:
                rule_start = idx
                break

        if rule_start == -1:
            return None

        rule_content = []
        current_idx = rule_start

        while current_idx < len(lines):
            line = lines[current_idx]

            if line.strip() == "":
                break

            # Filter out interference content such as watermarks
            if any(
                skip in line
                for skip in ["\u534e\u0020\u4e3a", "\u8d44\u0020\u4eba", "\u4ea7\u0020\u4f7f", "\u7528\u0020\u4ec5", "\u4f9b d", "\u672c\u0020\u4eba"]  # watermark fragments to skip
            ):
                current_idx += 1
                continue

            if rule_id not in line and "\u3010" not in line:
                if current_idx > rule_start + 15:
                    break

            rule_content.append(line)
            current_idx += 1

            # Try to extract the code following the positive example
            if "\u3010\u6b63\u4f8b\u3011" in line:
                next_idx = current_idx
                while next_idx < len(lines) and next_idx < current_idx + 8:
                    if lines[next_idx].strip() and not any(
                        skip in lines[next_idx] for skip in ["\u534e\u0020\u4e3a", "\u8d44\u0020\u4eba"]
                    ):
                        rule_content.append(lines[next_idx])
                        if (
                            lines[next_idx].strip().startswith("2.")
                            or "\u3010" in lines[next_idx]
                        ):
                            break
                    next_idx += 1
                break

        return "\n".join(rule_content)

    def search_rule(self, rule_id, verbose=False):
        pdf = self.open_pdf()

        result = {
            "rule_id": rule_id,
            "found": False,
            "page_number": None,
            "content": None,
        }

        # First verify whether the rule ID format is correct
        if not re.match(r"G\.[A-Z]{3}\.\d{2}", rule_id):
            return result

        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text and rule_id in text:
                result["found"] = True
                result["page_number"] = page_num + 1

                if verbose:
                    result["content"] = self.find_rule_in_page(text, rule_id)
                else:
                    idx = text.find(rule_id)
                    result["content"] = text[idx : idx + 200].replace("\n", " ").strip()

                break

            # Limit the query range to avoid traversing too many pages
            if page_num > 50:
                break

        return result

    def list_all_rules(self):
        pdf = self.open_pdf()
        rules = []

        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                for line in text.split("\n"):
                    if "G." in line and len(line) > 5:
                        matches = re.findall(r"G\.[A-Z]{3}\.\d{2}", line)
                        for match in matches:
                            if match not in [r["rule_id"] for r in rules]:
                                rules.append({"rule_id": match, "page": page_num + 1})

        return rules

    def get_rules_by_category(self):
        all_rules = self.list_all_rules()
        categories = {}

        for rule in all_rules:
            category = rule["rule_id"].split(".")[1]
            if category not in categories:
                categories[category] = []
            categories[category].append(rule)

        return categories


def main():
    parser = argparse.ArgumentParser(
        description="Query rule details in the Huawei Java coding standards PDF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s G.NAM.03              # Query rule G.NAM.03
  %(prog)s G.NAM.03 --verbose    # Query the full rule content
  %(prog)s --list-all            # List all rules
  %(prog)s --by-category         # List rules by category

For more help see: scripts/README.md
        """,
    )

    parser.add_argument("rule_id", nargs="?", help="Rule number, e.g. G.NAM.03")
    parser.add_argument(
        "--pdf",
        default="../references/huawei_java_coding_standards_v5.4.pdf",
        help="PDF file path (default: ../references/huawei_java_coding_standards_v5.4.pdf)",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="Show the full rule content (including negative/positive examples)"
    )
    parser.add_argument("--list-all", action="store_true", help="List all rule numbers")
    parser.add_argument("--by-category", action="store_true", help="List rules by category")
    parser.add_argument("--output-json", action="store_true", help="Output in JSON format")

    args = parser.parse_args()

    script_dir = Path(__file__).parent
    pdf_path = script_dir / args.pdf

    query = HuaweiRuleQuery(str(pdf_path))

    try:
        if args.list_all:
            rules = query.list_all_rules()
            if args.output_json:
                print(json.dumps(rules, indent=2, ensure_ascii=False))
            else:
                print(f"Found {len(rules)} rules:\n")
                for rule in rules:
                    print(f"  {rule['rule_id']:15s} (page {rule['page']:3d})")

        elif args.by_category:
            categories = query.get_rules_by_category()
            if args.output_json:
                print(json.dumps(categories, indent=2, ensure_ascii=False))
            else:
                print("Rules by category:\n")
                for cat, rules in sorted(categories.items()):
                    print(f"{cat} ({len(rules):2d} rules):")
                    for rule in rules:
                        print(f"  {rule['rule_id']:15s} (page {rule['page']:3d})")
                    print()

        elif args.rule_id:
            result = query.search_rule(args.rule_id, args.verbose)

            if args.output_json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                if result["found"]:
                    print(f"✓ Found rule {args.rule_id} (page {result['page_number']})\n")
                    print("Rule content:")
                    print(result["content"])
                else:
                    print(f"✗ Rule {args.rule_id} not found")
                    print("\nHint: Please confirm the rule number is correct (e.g. G.NAM.03, not G.NAM.3)")
                    print("      Use --list-all to view all available rules")
        else:
            parser.print_help()

    finally:
        query.close_pdf()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation canceled")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error occurred: {e}")
        print("If the problem persists, please contact the skill developer")
        sys.exit(1)
