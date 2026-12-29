#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
INDENT_SIZE = 4


def strip_eol(line: str) -> str:
    return line.rstrip("\r\n")


def leading_ws(line: str) -> str:
    m = re.match(r"^[ \t]*", line)
    return m.group(0) if m else ""


def count_indent(line: str) -> int:
    total = 0
    for ch in leading_ws(line):
        if ch == "\t":
            total += INDENT_SIZE
        else:
            total += 1
    return total


def set_indent(line: str, spaces: int) -> str:
    body = line.lstrip(" \t")
    return (" " * max(0, spaces)) + body


def get_changed_ranges(file_path: Path) -> list[tuple[int, int]]:
    cmd = ["git", "diff", "--unified=0", "--", str(file_path)]
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr.strip() or "git diff failed")

    ranges = []
    for line in proc.stdout.splitlines():
        m = HUNK_RE.match(line)
        if not m:
            continue
        start = int(m.group(1))
        length = int(m.group(2) or "1")
        if length == 0:
            continue
        ranges.append((start, start + length - 1))
    return merge_ranges(ranges)


def merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not ranges:
        return []
    ranges.sort()
    merged = [ranges[0]]
    for s, e in ranges[1:]:
        ls, le = merged[-1]
        if s <= le + 1:
            merged[-1] = (ls, max(le, e))
        else:
            merged.append((s, e))
    return merged


def prev_nonempty_line(lines: list[str], idx: int) -> str | None:
    i = idx - 1
    while i >= 0:
        if strip_eol(lines[i]).strip():
            return strip_eol(lines[i])
        i -= 1
    return None


def expected_indent(lines: list[str], idx: int) -> int:
    line = strip_eol(lines[idx])
    stripped = line.strip()
    if not stripped:
        return count_indent(line)

    prev = prev_nonempty_line(lines, idx)
    base = count_indent(prev) if prev is not None else 0
    prev_stripped = prev.strip() if prev is not None else ""

    if stripped.startswith("}"):
        base -= INDENT_SIZE

    if prev_stripped.endswith("{"):
        base += INDENT_SIZE

    if re.match(r"^(case\b.*:|default\s*:)\s*$", stripped):
        base = max(0, base - INDENT_SIZE)

    return max(0, base)


def fix_file(file_path: Path) -> bool:
    changed_ranges = get_changed_ranges(file_path)
    if not changed_ranges:
        print(f"[java_indent_fix] No changed hunks for: {file_path}")
        return False

    text = file_path.read_text(encoding="utf-8", errors="surrogateescape")
    lines = text.splitlines(keepends=True)

    changed = False

    for start, end in changed_ranges:
        for line_no in range(start, end + 1):
            idx = line_no - 1
            if idx < 0 or idx >= len(lines):
                continue

            original = lines[idx]
            line_no_eol = strip_eol(original)
            eol = original[len(line_no_eol):]

            if not line_no_eol.strip():
                continue

            new_indent = expected_indent(lines, idx)
            fixed = set_indent(line_no_eol, new_indent) + eol

            if fixed != original:
                lines[idx] = fixed
                changed = True

    if changed:
        file_path.write_text(
            "".join(lines),
            encoding="utf-8",
            errors="surrogateescape",
            newline="",
        )
        print(f"[java_indent_fix] Updated: {file_path}")
    else:
        print(f"[java_indent_fix] No changes: {file_path}")

    return changed


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fix indentation only in git-diff changed lines of a Java file."
    )
    parser.add_argument("--file", required=True, help="Path to the Java file")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"[java_indent_fix] File not found: {path}", file=sys.stderr)
        return 2
    if path.suffix.lower() != ".java":
        print(f"[java_indent_fix] Not a .java file: {path}", file=sys.stderr)
        return 2

    try:
        fix_file(path)
    except Exception as e:
        print(f"[java_indent_fix] {e}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
