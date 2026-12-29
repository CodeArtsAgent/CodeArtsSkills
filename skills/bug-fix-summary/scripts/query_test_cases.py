#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Query related test cases from an XLSX test case list by Chinese keywords.

Query scope:
- Feature name
- Case name

Returned fields:
- Case ID
- Feature name
- Case name
- Match score
"""

import argparse
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook


# Spreadsheet column headers (Chinese) that this script expects
CASE_ID_COLUMN = "\u7528\u4f8b\u7f16\u53f7"      # Case ID
FEATURE_COLUMN = "\u7279\u6027\u540d\u79f0"      # Feature name
CASE_NAME_COLUMN = "\u7528\u4f8b\u540d\u79f0"    # Case name

_MATCHED_COLUMN_FEATURE = "\u7279\u6027\u540d\u79f0"    # Feature name
_MATCHED_COLUMN_CASE = "\u7528\u4f8b\u540d\u79f0"       # Case name


def split_keywords(raw: str):
    """Split Chinese keywords by spaces, commas, and semicolons."""
    if not raw:
        return []

    keywords = re.split(r"[,\uff0c;\uff1b\s]+", raw.strip())
    return [kw.strip() for kw in keywords if kw.strip()]


def validate_chinese_keywords(keywords):
    """Require each keyword to contain at least one Chinese character."""
    invalid = [kw for kw in keywords if not re.search(r"[\u4e00-\u9fff]", kw)]
    if invalid:
        raise ValueError(f"Keywords must be in Chinese; invalid keywords: {invalid}")


def normalize(value):
    if value is None:
        return ""
    return str(value).strip()


def find_header(sheet):
    """Use the first row as the header by default."""
    header = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), None)
    if not header:
        raise ValueError("The sheet is empty; no header found")

    header_map = {}
    for idx, name in enumerate(header):
        name = normalize(name)
        if name:
            header_map[name] = idx

    return header_map


def get_column_index(header_map, column_name):
    if column_name not in header_map:
        raise ValueError(f"Required column not found: {column_name}")
    return header_map[column_name]


def match_score(text, keywords):
    """
    Simple keyword hit scoring:
    - Add 1 point for each keyword hit
    """
    score = 0
    matched = []

    for kw in keywords:
        if kw in text:
            score += 1
            matched.append(kw)

    return score, matched


def get_cell(row, idx):
    if idx < len(row):
        return normalize(row[idx])
    return ""


def query_cases(xlsx_path, keywords, sheet_name=None, top_k=20):
    workbook = load_workbook(xlsx_path, read_only=True, data_only=True)

    if sheet_name:
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Worksheet not found: {sheet_name}")
        sheet = workbook[sheet_name]
    else:
        sheet = workbook[workbook.sheetnames[0]]

    header_map = find_header(sheet)

    case_id_idx = get_column_index(header_map, CASE_ID_COLUMN)
    feature_idx = get_column_index(header_map, FEATURE_COLUMN)
    case_name_idx = get_column_index(header_map, CASE_NAME_COLUMN)

    results = []

    for row_number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
        case_id = get_cell(row, case_id_idx)
        feature_name = get_cell(row, feature_idx)
        case_name = get_cell(row, case_name_idx)

        feature_score, feature_matched = match_score(feature_name, keywords)
        case_score, case_matched = match_score(case_name, keywords)

        # Feature name and case name carry the same weight
        total_score = feature_score + case_score

        if total_score > 0:
            results.append(
                {
                    "row_number": row_number,
                    "case_id": case_id,
                    "feature_name": feature_name,
                    "case_name": case_name,
                    "score": total_score,
                    "matched_keywords": sorted(set(feature_matched + case_matched)),
                    "matched_columns": {
                        _MATCHED_COLUMN_FEATURE: feature_matched,
                        _MATCHED_COLUMN_CASE: case_matched,
                    },
                }
            )

    results.sort(key=lambda item: item["score"], reverse=True)

    return {
        "status": "OK",
        "file_path": str(Path(xlsx_path).resolve()),
        "sheet_name": sheet.title,
        "keywords": keywords,
        "result_count": len(results[:top_k]),
        "results": results[:top_k],
    }


def main():
    parser = argparse.ArgumentParser(description="Query an XLSX test case list by Chinese keywords")

    parser.add_argument(
        "--xlsx",
        required=True,
        help="Path to the XLSX test case list",
    )
    parser.add_argument(
        "--keywords",
        required=True,
        help="Chinese keywords, separated by spaces, commas, or semicolons, e.g.: \u7528\u6237 \u67e5\u8be2 \u7a7a\u7ed3\u679c",
    )
    parser.add_argument(
        "--sheet",
        default=None,
        help="Worksheet name; reads the first worksheet by default when not specified",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=20,
        help="Maximum number of results to return, default 20",
    )

    args = parser.parse_args()

    try:
        keywords = split_keywords(args.keywords)
        if not keywords:
            raise ValueError("No valid keywords provided")

        validate_chinese_keywords(keywords)

        result = query_cases(
            xlsx_path=args.xlsx,
            keywords=keywords,
            sheet_name=args.sheet,
            top_k=args.top_k,
        )

        print(json.dumps(result, ensure_ascii=False, indent=2))

    except Exception as exc:
        print(
            json.dumps(
                {
                    "status": "ERROR",
                    "message": str(exc),
                    "results": [],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
