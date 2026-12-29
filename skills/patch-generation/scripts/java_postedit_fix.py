from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
from typing import List, Tuple


def _strip_comments_and_literals(code: str) -> str:
    """
    Neutralize:
      - line comments //
      - block comments /* ... */
      - string literals "..."
      - char literals '...'
    Keeps newlines; replaces content with spaces so line structure remains aligned.
    """
    i = 0
    n = len(code)
    out: List[str] = []
    state = "NORMAL"  # NORMAL, LINE_COMMENT, BLOCK_COMMENT, STRING, CHAR

    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""

        if state == "NORMAL":
            if ch == "/" and nxt == "/":
                out.append("  "); i += 2; state = "LINE_COMMENT"; continue
            if ch == "/" and nxt == "*":
                out.append("  "); i += 2; state = "BLOCK_COMMENT"; continue
            if ch == '"':
                out.append(" "); i += 1; state = "STRING"; continue
            if ch == "'":
                out.append(" "); i += 1; state = "CHAR"; continue
            out.append(ch); i += 1; continue

        if state == "LINE_COMMENT":
            if ch == "\n":
                out.append("\n"); i += 1; state = "NORMAL"
            else:
                out.append(" "); i += 1
            continue

        if state == "BLOCK_COMMENT":
            if ch == "*" and nxt == "/":
                out.append("  "); i += 2; state = "NORMAL"
            else:
                out.append("\n" if ch == "\n" else " "); i += 1
            continue

        if state == "STRING":
            if ch == "\\" and i + 1 < n:
                out.append("  "); i += 2; continue
            if ch == '"':
                out.append(" "); i += 1; state = "NORMAL"
            else:
                out.append("\n" if ch == "\n" else " "); i += 1
            continue

        if state == "CHAR":
            if ch == "\\" and i + 1 < n:
                out.append("  "); i += 2; continue
            if ch == "'":
                out.append(" "); i += 1; state = "NORMAL"
            else:
                out.append("\n" if ch == "\n" else " "); i += 1
            continue

    return "".join(out)


def _brace_fix_plan(code: str) -> Tuple[List[int], int, str]:
    """
    Returns:
      - stray_close_lines: 0-based line indices to delete when line is only '}' and stack==0
      - missing_closes: number of '}' to append at EOF
      - reason: non-empty if cannot safely fix (e.g., extra '}' inside a non-trivial line)
    """
    stripped = _strip_comments_and_literals(code)
    lines = stripped.splitlines(keepends=True)

    stack = 0
    stray_close_lines: List[int] = []

    for idx, line in enumerate(lines):
        only_close = (line.strip() == "}")
        for ch in line:
            if ch == "{":
                stack += 1
            elif ch == "}":
                if stack == 0:
                    # extra close: only safe auto-fix if the entire line is just "}"
                    if only_close:
                        stray_close_lines.append(idx)
                    else:
                        return [], 0, f"extra '}}' inside non-trivial line at line {idx + 1}"
                else:
                    stack -= 1

    missing = stack
    return stray_close_lines, missing, ""


def fix_braces(original: str) -> Tuple[str, bool, str]:
    stray_lines, missing, reason = _brace_fix_plan(original)
    if reason:
        return original, False, reason

    changed = False
    lines = original.splitlines(keepends=True)

    # delete stray lines bottom-up
    for idx in sorted(set(stray_lines), reverse=True):
        del lines[idx]
        changed = True

    fixed = "".join(lines)

    if missing > 0:
        changed = True
        if not fixed.endswith("\n"):
            fixed += "\n"
        fixed += "\n// [java_postedit_fix] appended missing closing braces\n"
        fixed += ("}" * missing) + "\n"

    return fixed, changed, ""


def find_skill_root() -> str:
    # scripts/.. is skill root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(script_dir, ".."))


def find_google_java_format_jar(skill_root: str) -> str | None:
    candidates = glob.glob(os.path.join(skill_root + "/scripts", "google-java-format-*-all-deps.jar"))
    return candidates[0] if candidates else None


def format_with_google_java_format(java_file: str) -> Tuple[bool, str]:
    """
    JDK 17 + google-java-format 1.17.0 runner.
    - Uses the jar in skill root.
    - Adds required --add-exports for jdk.compiler internals.
    - Returns (ok, message). Formatting failure does NOT raise to caller.
    """
    skill_root = find_skill_root()
    jar = find_google_java_format_jar(skill_root)
    if not jar:
        return False, "google-java-format-*-all-deps.jar not found in skill root"

    # Allow overriding the java executable path if needed (optional)
    java_bin = os.environ.get("JAVA_BIN", "java")

    cmd = [
        java_bin,
        # Required for JDK 16+ (module encapsulation)
        "--add-exports=jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED",
        "--add-exports=jdk.compiler/com.sun.tools.javac.file=ALL-UNNAMED",
        "--add-exports=jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED",
        "--add-exports=jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED",
        "--add-exports=jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED",
        "-jar",
        jar,
        "-i",
        java_file,
    ]

    try:
        p = subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        # google-java-format prints little on success; keep message concise
        return True, f"formatted({os.path.basename(jar)})"
    except subprocess.CalledProcessError as e:
        msg = (e.stderr or e.stdout or str(e)).strip()
        return False, f"format failed: {msg}"
    except FileNotFoundError as e:
        # java not found, etc.
        return False, f"format failed: {e}"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", dest="java_file", required=True, help="Single Java file path (must end with .java)")
    ap.add_argument("--inplace", action="store_true", help="Modify file in place")
    ap.add_argument("--format", action="store_true", help="Run google-java-format after brace fixes (best-effort)")
    ap.add_argument("--no-backup", action="store_true", help="Do not write .bak backup")
    args = ap.parse_args()

    java_file = os.path.abspath(args.java_file)

    if not java_file.lower().endswith(".java"):
        print(f"[ERROR] --file must end with .java: {java_file}", file=sys.stderr)
        return 2

    if not os.path.isfile(java_file):
        print(f"[ERROR] File not found: {java_file}", file=sys.stderr)
        return 2

    with open(java_file, "r", encoding="utf-8", errors="replace") as f:
        original = f.read()

    fixed, changed, reason = fix_braces(original)
    if reason:
        print(f"[SKIP] {java_file}: cannot safely fix braces: {reason}")
        return 2

    if not args.inplace:
        if changed:
            print(f"[DRYRUN] {java_file}: would apply brace fixes")
        else:
            print(f"[OK] {java_file}: braces already consistent")
        return 0

    if changed:
        if not args.no_backup:
            bak = java_file + ".bak"
            if not os.path.exists(bak):
                with open(bak, "w", encoding="utf-8") as bf:
                    bf.write(original)

        with open(java_file, "w", encoding="utf-8", errors="replace") as wf:
            wf.write(fixed)
        print(f"[FIXED] {java_file}: brace fixes applied")
    else:
        print(f"[OK] {java_file}: no brace changes")

    if args.format:
        ok, msg = format_with_google_java_format(java_file)
        if ok:
            print(f"[FORMAT] {java_file}: {msg}")
        else:
            print(f"[FORMAT-SKIP] {java_file}: {msg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
