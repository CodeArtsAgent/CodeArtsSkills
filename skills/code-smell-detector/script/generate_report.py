#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert checkAndFix.json and cmetrics.json into a full defect report in markdown format
"""

import json
import os
import sys
from pathlib import Path

def load_json(filepath):
    """Load a JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def parse_checkandfix(filepath):
    """Parse the checkAndFix JSON report"""
    data = load_json(filepath)
    defects = []

    for file_path, issues in data.items():
        for issue in issues:
            defects.append({
                'file': file_path,
                'line': issue.get('mainBuggyLine', 0),
                'type': issue.get('defectType', 'Unknown'),
                'description': issue.get('description', ''),
                'code': issue.get('mainBuggyCode', '').strip()[:200]
            })

    return defects

def analyze_java_files_for_method_details(base_dir):
    """Directly analyze Java files to obtain method-level detailed metrics"""
    import re

    long_methods = []
    deep_nesting = []
    high_complexity = []

    threshold = {
        'huge_method': 50,
        'huge_depth': 4,
        'huge_cyclomatic_complexity': 20
    }

    java_files = []
    exclude_dirs = ['target', '.git', '.idea', 'node_modules', 'lib', 'bin', 'build', '.codemate']
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for f in files:
            if f.endswith('.java') and not f.startswith('.'):
                java_files.append(os.path.join(root, f))

    method_pattern = re.compile(r'(public|private|protected)?\s*(static)?\s*(final)?\s*[\w<>\[\],\s]+\s+(\w+)\s*\([^)]*\)\s*(\{|[^;])')
    cc_pattern = re.compile(r'\b(if|else\s+if|else|for|foreach|while|catch|case|default|switch|\?\??)\b')
    depth_pattern = re.compile(r'^\s*(if|for|while|catch|try|else|switch)\b|\b(try|catch|finally)\b|\{')

    for file_path in java_files:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.splitlines()

            in_method = False
            method_start = 0
            method_name = ''
            brace_count = 0
            current_depth = 0
            max_depth_in_method = 0
            cc_count = 1

            for i, line in enumerate(lines):
                stripped = line.strip()

                if not in_method and method_pattern.match(stripped):
                    in_method = True
                    method_start = i
                    match = method_pattern.match(stripped)
                    method_name = match.group(4) if match else 'unknown'
                    cc_count = 1
                    max_depth_in_method = 0
                    brace_count = 0

                if in_method:
                    cc_count += len(cc_pattern.findall(stripped))

                    open_braces = line.count('{')
                    close_braces = line.count('}')
                    brace_count += open_braces - close_braces

                    current_depth += open_braces - close_braces
                    if current_depth > max_depth_in_method:
                        max_depth_in_method = current_depth

                    if brace_count <= 0 and '}' in line:
                        method_lines = i - method_start + 1
                        if method_lines > 5:
                            method_info = {
                                'file_path': file_path,
                                'method_name': method_name,
                                'lines': method_lines,
                                'cyclomatic_complexity': cc_count,
                                'max_nesting_depth': max_depth_in_method + 1
                            }

                            if method_lines >= threshold['huge_method']:
                                long_methods.append(method_info)
                            if max_depth_in_method + 1 >= threshold['huge_depth']:
                                deep_nesting.append(method_info)
                            if cc_count >= threshold['huge_cyclomatic_complexity']:
                                high_complexity.append(method_info)

                        in_method = False
                        method_name = ''
                        brace_count = 0
                        current_depth = 0

        except Exception as e:
            continue

    long_methods.sort(key=lambda x: x['lines'], reverse=True)
    deep_nesting.sort(key=lambda x: x['max_nesting_depth'], reverse=True)
    high_complexity.sort(key=lambda x: x['cyclomatic_complexity'], reverse=True)

    return long_methods, deep_nesting, high_complexity

def parse_cmetrics(filepath, base_dir):
    """Parse the cmetrics JSON report"""
    data = load_json(filepath)
    summary = data.get('summary_metrics', {})
    detail = data.get('detail_metrics', {})

    result = {
        'summary': summary,
        'detail': detail,
        'files_total': summary.get('files_total', 0),
        'methods_total': summary.get('methods_total', 0),
        'code_size': summary.get('code_size', 0),
        'raw_lines': summary.get('raw_lines', 0),
        'maximum_cyclomatic_complexity': summary.get('maximum_cyclomatic_complexity', 0),
        'huge_cyclomatic_complexity_total': summary.get('huge_cyclomatic_complexity_total', 0),
        'huge_cyclomatic_complexity_ratio': summary.get('huge_cyclomatic_complexity_ratio', 0),
        'maximum_depth': summary.get('maximum_depth', 0),
        'huge_depth_total': summary.get('huge_depth_total', 0),
        'huge_depth_ratio': summary.get('huge_depth_ratio', 0),
        'huge_method_total': summary.get('huge_method_total', 0),
        'huge_method_ratio': summary.get('huge_method_ratio', 0),
        'lines_per_method': summary.get('lines_per_method', 0),
        'code_duplication_ratio': summary.get('code_duplication_ratio', 0),
        'code_duplication_total': summary.get('code_duplication_total', 0),
        'file_duplication_ratio': summary.get('file_duplication_ratio', 0),
        'redundant_code_total': summary.get('redundant_code_total', 0),
        'languages': summary.get('language', []),
        'threshold': summary.get('metrics_threshold', {})
    }

    threshold = result['threshold']

    print("Analyzing Java files to obtain method detailed metrics...")
    long_methods, deep_nesting, high_complexity = analyze_java_files_for_method_details(base_dir)

    result['long_methods'] = long_methods
    result['deep_nesting'] = deep_nesting
    result['high_complexity'] = high_complexity

    duplication_codes = detail.get('duplication_codes', [])
    result['duplication_codes'] = duplication_codes[:20] if isinstance(duplication_codes, list) else []

    redundant_codes = detail.get('redundant_codes', [])
    result['redundant_codes'] = redundant_codes[:20] if isinstance(redundant_codes, list) else []

    return result

def generate_markdown_report(checkandfix_defects, cmetrics_data, output_path):
    """Generate the report in markdown format"""

    summary = cmetrics_data['summary']
    threshold = cmetrics_data['threshold']

    md_content = []
    md_content.append("# Code Quality Defect Inspection Report\n")
    md_content.append("## 1. Inspection Overview\n")
    md_content.append(f"| Item | Value |\n")
    md_content.append(f"|------|------|\n")
    md_content.append(f"| Files Inspected | {cmetrics_data['files_total']} |\n")
    md_content.append(f"| Total Methods | {cmetrics_data['methods_total']} |\n")
    md_content.append(f"| Code Lines | {cmetrics_data['raw_lines']} |\n")
    md_content.append(f"| Code Size (KLOC) | {cmetrics_data['code_size']/1000:.2f} |\n")
    md_content.append(f"| Languages Inspected | {', '.join(cmetrics_data['languages'])} |\n")
    md_content.append("\n")

    # Problem statistics table
    md_content.append("## 2. Problem Category Statistics\n")
    md_content.append("| Problem Type | Count | Ratio | Severity |\n")
    md_content.append("|---------|---------|------|---------|\n")
    md_content.append(f"| Magic Hardcoding | {len(checkandfix_defects)} | - | High |\n")
    md_content.append(f"| Long Method (50+ lines) | {cmetrics_data['huge_method_total']} | {cmetrics_data['huge_method_ratio']:.2f}% | Medium |\n")
    md_content.append(f"| Deep Nesting (4+ levels) | {cmetrics_data['huge_depth_total']} | {cmetrics_data['huge_depth_ratio']:.2f}% | High |\n")
    md_content.append(f"| High Cyclomatic Complexity (20+) | {cmetrics_data['huge_cyclomatic_complexity_total']} | {cmetrics_data['huge_cyclomatic_complexity_ratio']:.2f}% | High |\n")
    md_content.append(f"| Code Duplication | {cmetrics_data['code_duplication_total']} lines | {cmetrics_data['code_duplication_ratio']:.2f}% | Critical |\n")
    md_content.append("\n")

    # Threshold comparison
    md_content.append("## 3. Metric Threshold Comparison\n")
    md_content.append("| Metric | Threshold | Actual Value | Status |\n")
    md_content.append("|------|------|--------|------|\n")
    method_status = '❌Exceeded' if cmetrics_data['huge_method_total'] > 0 else '✅Normal'
    complexity_status = '❌Exceeded' if cmetrics_data['huge_cyclomatic_complexity_total'] > 0 else '✅Normal'
    depth_status = '❌Exceeded' if cmetrics_data['huge_depth_total'] > 0 else '✅Normal'
    dup_status = '❌Exceeded' if cmetrics_data['code_duplication_ratio'] > threshold.get('duplication_code', 10) else '✅Normal'
    md_content.append(f"| Method Lines | {threshold.get('huge_method', 50)} | {cmetrics_data['lines_per_method']:.2f}(average) | {method_status} |\n")
    md_content.append(f"| Cyclomatic Complexity | {threshold.get('huge_cyclomatic_complexity', 20)} | {cmetrics_data['maximum_cyclomatic_complexity']}(max) | {complexity_status} |\n")
    md_content.append(f"| Nesting Depth | {threshold.get('huge_depth', 4)} | {cmetrics_data['maximum_depth']}(max) | {depth_status} |\n")
    md_content.append(f"| Code Duplication Rate | {threshold.get('duplication_code', 10)}% | {cmetrics_data['code_duplication_ratio']:.2f}% | {dup_status} |\n")
    md_content.append("\n")

    # Magic hardcoding details
    if checkandfix_defects:
        md_content.append("## 4. Magic Hardcoding Problems\n")
        md_content.append(f"**Count**: {len(checkandfix_defects)} occurrences\n\n")

        # Group by file
        defects_by_file = {}
        for d in checkandfix_defects:
            file_name = os.path.basename(d['file'])
            if file_name not in defects_by_file:
                defects_by_file[file_name] = []
            defects_by_file[file_name].append(d)

        for file_name, defects in defects_by_file.items():
            md_content.append(f"### 4.{list(defects_by_file.keys()).index(file_name)+1} {file_name}\n")
            md_content.append("| Line | Problem Type | Description |\n")
            md_content.append("|------|----------|------|\n")
            for d in defects:
                desc = d['description'][:80] + '...' if len(d['description']) > 80 else d['description']
                md_content.append(f"| {d['line']} | {d['type']} | {desc} |\n")
            md_content.append("\n")

        md_content.append("**Fix Suggestion**: Replace hardcoded values with configuration files or environment variables\n\n")

    # Long method details
    if cmetrics_data['long_methods']:
        md_content.append("## 5. Long Method Problems\n")
        md_content.append(f"**Count**: {len(cmetrics_data['long_methods'])}\n\n")
        md_content.append("| Method | File | Lines | Cyclomatic Complexity |\n")
        md_content.append("|------|------|------|----------|\n")
        for m in cmetrics_data['long_methods']:
            file_name = os.path.basename(m.get('file_path', 'unknown'))
            method_name = m.get('method_name', 'unknown')[:30]
            lines = m.get('lines', 0)
            complexity = m.get('cyclomatic_complexity', 0)
            md_content.append(f"| {method_name} | {file_name} | {lines} | {complexity} |\n")
        md_content.append("\n")

    # Deep nesting details
    if cmetrics_data['deep_nesting']:
        md_content.append("## 6. Deep Nesting Problems\n")
        md_content.append(f"**Count**: {len(cmetrics_data['deep_nesting'])}\n\n")
        md_content.append("| Method | File | Nesting Depth | Cyclomatic Complexity |\n")
        md_content.append("|------|------|----------|----------|\n")
        for m in cmetrics_data['deep_nesting']:
            file_name = os.path.basename(m.get('file_path', 'unknown'))
            method_name = m.get('method_name', 'unknown')[:30]
            depth = m.get('max_nesting_depth', 0)
            complexity = m.get('cyclomatic_complexity', 0)
            md_content.append(f"| {method_name} | {file_name} | {depth} | {complexity} |\n")
        md_content.append("\n")

    # High cyclomatic complexity details
    if cmetrics_data['high_complexity']:
        md_content.append("## 7. High Cyclomatic Complexity Problems\n")
        md_content.append(f"**Count**: {len(cmetrics_data['high_complexity'])}\n\n")
        md_content.append("| Method | File | Cyclomatic Complexity | Lines |\n")
        md_content.append("|------|------|----------|------|\n")
        for m in cmetrics_data['high_complexity']:
            file_name = os.path.basename(m.get('file_path', 'unknown'))
            method_name = m.get('method_name', 'unknown')[:30]
            complexity = m.get('cyclomatic_complexity', 0)
            lines = m.get('lines', 0)
            md_content.append(f"| {method_name} | {file_name} | {complexity} | {lines} |\n")
        md_content.append("\n")

    # Fix suggestions
    md_content.append("## 8. Fix Suggestions\n")
    md_content.append("### Priority P0 - Urgent\n")
    md_content.append("1. **Code Duplication**: duplication rate as high as {:.2f}%\n".format(cmetrics_data['code_duplication_ratio']))
    md_content.append("   - Use Extract Method to extract duplicate code\n")
    md_content.append("   - Establish common utility classes\n")
    md_content.append("   - Consider using the Template Method pattern\n\n")

    md_content.append("2. **Magic Hardcoding**: {} occurrences found\n".format(len(checkandfix_defects)))
    md_content.append("   - Remove all hardcoded IP/port/URL\n")
    md_content.append("   - Use configuration files or environment variables\n")
    md_content.append("   - Establish configuration management classes\n\n")

    md_content.append("### Priority P1 - High\n")
    md_content.append("3. **High Cyclomatic Complexity**: {} methods\n".format(cmetrics_data['huge_cyclomatic_complexity_total']))
    md_content.append("   - Refactor complex switch/if-else chains\n")
    md_content.append("   - Use the Strategy pattern or State pattern\n")
    md_content.append("   - Split giant methods\n\n")

    md_content.append("4. **Deep Nesting**: {} methods\n".format(cmetrics_data['huge_depth_total']))
    md_content.append("   - Use Guard Clause for early return\n")
    md_content.append("   - Extract nested logic into separate methods\n")
    md_content.append("   - Simplify with ternary operators\n\n")

    md_content.append("### Priority P2 - Medium\n")
    md_content.append("5. **Long Method**: {} methods\n".format(cmetrics_data['huge_method_total']))
    md_content.append("   - Follow the Single Responsibility Principle\n")
    md_content.append("   - Keep each method within 30 lines\n")
    md_content.append("   - A method should do only one thing\n\n")

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(''.join(md_content))

    print(f"Report generated: {output_path}")
    return output_path

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(os.path.dirname(script_dir), "output")
    lib_dir = os.path.join(os.path.dirname(script_dir), "lib")

    print(f"Working directory: {output_dir}")
    print(f"lib directory: {lib_dir}")

    sys.path.insert(0, lib_dir)

    project_base_dir = r"D:\CodeCheck Skiils-incubation\testProject\ide_testcode\ide_testcode"

    checkandfix_json = os.path.join(output_dir, "checkAndFix.json")
    cmetrics_json = os.path.join(output_dir, "cmetrics.json")
    output_md = os.path.join(output_dir, "report.md")

    print("Parsing checkAndFix report...")
    checkandfix_defects = parse_checkandfix(checkandfix_json)
    print(f"Found {len(checkandfix_defects)} defects")

    print("Parsing cmetrics report...")
    cmetrics_data = parse_cmetrics(cmetrics_json, project_base_dir)
    print(f"Code size: {cmetrics_data['code_size']} lines")
    print(f"Long methods: {len(cmetrics_data['long_methods'])}")
    print(f"Deep nesting: {len(cmetrics_data['deep_nesting'])}")
    print(f"High cyclomatic complexity: {len(cmetrics_data['high_complexity'])}")

    print("Generating markdown report...")
    generate_markdown_report(checkandfix_defects, cmetrics_data, output_md)
    print("Done!")

if __name__ == "__main__":
    main()
