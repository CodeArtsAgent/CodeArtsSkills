#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple, TextIO


DEFAULT_MERGE_GAP = 20
DEFAULT_EXPAND_UP = 15
DEFAULT_EXPAND_DOWN = 30
DEFAULT_MAX_RANGES = 5

CANDIDATE_ENCODINGS = [
    "utf-8",
    "utf-8-sig",
    "gb18030",
    "latin-1",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Retrieve issue-relevant log line ranges using exactly 5 unique keywords."
    )
    parser.add_argument(
        "--log-path",
        required=True,
        help="Absolute path to the target log file.",
    )
    parser.add_argument(
        "--keywords",
        nargs=5,
        required=True,
        help="Exactly 5 issue-derived retrieval keywords.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Absolute path to the retrieval result JSON.",
    )
    parser.add_argument(
        "--merge-gap",
        type=int,
        default=DEFAULT_MERGE_GAP,
        help=f"Merge hit groups separated by at most this many lines. Default: {DEFAULT_MERGE_GAP}",
    )
    parser.add_argument(
        "--expand-up",
        type=int,
        default=DEFAULT_EXPAND_UP,
        help=f"Expand each range upward by this many lines. Default: {DEFAULT_EXPAND_UP}",
    )
    parser.add_argument(
        "--expand-down",
        type=int,
        default=DEFAULT_EXPAND_DOWN,
        help=f"Expand each range downward by this many lines. Default: {DEFAULT_EXPAND_DOWN}",
    )
    parser.add_argument(
        "--max-ranges",
        type=int,
        default=DEFAULT_MAX_RANGES,
        help=f"Maximum number of matched ranges to return. Default: {DEFAULT_MAX_RANGES}",
    )
    parser.add_argument(
        "--ignore-case",
        action="store_true",
        help="Use case-insensitive substring matching.",
    )
    return parser.parse_args()


def validate_absolute_path(path_str: str, arg_name: str) -> Path:
    path = Path(path_str)
    if not path.is_absolute():
        raise ValueError(f"{arg_name} must be an absolute path: {path_str}")
    return path


def normalize_keywords(keywords: List[str], ignore_case: bool) -> List[str]:
    if len(keywords) != 5:
        raise ValueError("Exactly 5 keywords are required.")

    normalized = [kw.strip() for kw in keywords]

    if any(not kw for kw in normalized):
        raise ValueError("All 5 keywords must be non-empty after trimming whitespace.")

    seen = set()
    deduped: List[str] = []

    for kw in normalized:
        key = kw.lower() if ignore_case else kw
        if key in seen:
            raise ValueError("All 5 keywords must be unique after trimming whitespace.")
        seen.add(key)
        deduped.append(kw)

    if len(deduped) != 5:
        raise ValueError("Exactly 5 unique keywords are required.")

    return deduped


def line_matches(line: str, keywords: List[str], ignore_case: bool) -> List[str]:
    matched: List[str] = []
    haystack = line.lower() if ignore_case else line

    for kw in keywords:
        needle = kw.lower() if ignore_case else kw
        if needle in haystack:
            matched.append(kw)

    return matched


def try_open_with_fallback(log_path: Path) -> Tuple[TextIO, str]:
    last_error: Exception | None = None

    for encoding in CANDIDATE_ENCODINGS:
        try:
            f = log_path.open("r", encoding=encoding, errors="strict")
            # Force a small read to validate decoding early.
            f.read(1)
            f.seek(0)
            return f, encoding
        except UnicodeDecodeError as e:
            last_error = e
            try:
                f.close()  # type: ignore[name-defined]
            except Exception:
                pass
        except Exception as e:
            last_error = e
            break

    if last_error is not None:
        raise ValueError(
            f"Failed to decode log file with supported encodings {CANDIDATE_ENCODINGS}: {last_error}"
        )

    raise ValueError("Failed to open log file for an unknown reason.")


def collect_hits(
    log_path: Path,
    keywords: List[str],
    ignore_case: bool,
) -> tuple[List[Dict[str, Any]], int, str]:
    hits: List[Dict[str, Any]] = []
    total_lines = 0

    f, used_encoding = try_open_with_fallback(log_path)
    with f:
        for idx, raw_line in enumerate(f, start=1):
            total_lines = idx
            matched_keywords = line_matches(raw_line, keywords, ignore_case)
            if matched_keywords:
                hits.append(
                    {
                        "line_no": idx,
                        "matched_keywords": matched_keywords,
                    }
                )

    return hits, total_lines, used_encoding


def merge_hits_into_ranges(
    hits: List[Dict[str, Any]],
    merge_gap: int,
) -> List[Dict[str, Any]]:
    if not hits:
        return []

    merged: List[Dict[str, Any]] = []
    current_start = hits[0]["line_no"]
    current_end = hits[0]["line_no"]
    current_keywords = set(hits[0]["matched_keywords"])
    current_hit_count = 1

    for hit in hits[1:]:
        line_no = hit["line_no"]
        hit_keywords = set(hit["matched_keywords"])

        if line_no - current_end <= merge_gap:
            current_end = line_no
            current_keywords.update(hit_keywords)
            current_hit_count += 1
        else:
            merged.append(
                {
                    "raw_start_line": current_start,
                    "raw_end_line": current_end,
                    "matched_keywords": sorted(current_keywords),
                    "hit_count": current_hit_count,
                }
            )
            current_start = line_no
            current_end = line_no
            current_keywords = set(hit["matched_keywords"])
            current_hit_count = 1

    merged.append(
        {
            "raw_start_line": current_start,
            "raw_end_line": current_end,
            "matched_keywords": sorted(current_keywords),
            "hit_count": current_hit_count,
        }
    )

    return merged


def expand_ranges(
    merged_ranges: List[Dict[str, Any]],
    total_lines: int,
    expand_up: int,
    expand_down: int,
) -> List[Dict[str, Any]]:
    expanded: List[Dict[str, Any]] = []

    for item in merged_ranges:
        start_line = max(1, item["raw_start_line"] - expand_up)
        end_line = min(total_lines, item["raw_end_line"] + expand_down)

        expanded.append(
            {
                "start_line": start_line,
                "end_line": end_line,
                "matched_keywords": item["matched_keywords"],
                "hit_count": item["hit_count"],
            }
        )

    return expanded


def rank_ranges(ranges: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    def score(item: Dict[str, Any]) -> tuple[int, int, int]:
        keyword_count = len(item["matched_keywords"])
        hit_count = item["hit_count"]
        span = item["end_line"] - item["start_line"] + 1
        return (keyword_count, hit_count, -span)

    return sorted(ranges, key=score, reverse=True)


def trim_ranges(ranges: List[Dict[str, Any]], max_ranges: int) -> List[Dict[str, Any]]:
    if max_ranges <= 0:
        raise ValueError("--max-ranges must be a positive integer.")
    return ranges[:max_ranges]


def build_result(
    log_path: Path,
    keywords: List[str],
    used_encoding: str | None,
    ranked_ranges: List[Dict[str, Any]],
) -> Dict[str, Any]:
    result_ranges: List[Dict[str, Any]] = []
    for item in ranked_ranges:
        result_ranges.append(
            {
                "start_line": item["start_line"],
                "end_line": item["end_line"],
                "matched_keywords": item["matched_keywords"],
            }
        )

    return {
        "log_path": str(log_path),
        "keywords": keywords,
        "used_encoding": used_encoding,
        "matched_line_ranges": result_ranges,
    }


def write_json(output_path: Path, data: Dict[str, Any]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def empty_result(log_path: Path, keywords: List[str], used_encoding: str | None = None) -> Dict[str, Any]:
    return {
        "log_path": str(log_path),
        "keywords": keywords,
        "used_encoding": used_encoding,
        "matched_line_ranges": [],
    }


def main() -> int:
    try:
        args = parse_args()

        log_path = validate_absolute_path(args.log_path, "--log-path")
        output_path = validate_absolute_path(args.output, "--output")
        keywords = normalize_keywords(args.keywords, args.ignore_case)

        if args.merge_gap < 0:
            raise ValueError("--merge-gap must be >= 0.")
        if args.expand_up < 0:
            raise ValueError("--expand-up must be >= 0.")
        if args.expand_down < 0:
            raise ValueError("--expand-down must be >= 0.")
        if args.max_ranges <= 0:
            raise ValueError("--max-ranges must be a positive integer.")

        if not log_path.exists() or not log_path.is_file():
            write_json(output_path, empty_result(log_path, keywords))
            return 0

        hits, total_lines, used_encoding = collect_hits(
            log_path=log_path,
            keywords=keywords,
            ignore_case=args.ignore_case,
        )

        merged_ranges = merge_hits_into_ranges(
            hits=hits,
            merge_gap=args.merge_gap,
        )

        expanded_ranges = expand_ranges(
            merged_ranges=merged_ranges,
            total_lines=total_lines,
            expand_up=args.expand_up,
            expand_down=args.expand_down,
        )

        ranked_ranges = rank_ranges(expanded_ranges)
        limited_ranges = trim_ranges(ranked_ranges, args.max_ranges)

        result = build_result(
            log_path=log_path,
            keywords=keywords,
            used_encoding=used_encoding,
            ranked_ranges=limited_ranges,
        )

        write_json(output_path, result)
        return 0

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
