#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


# -----------------------------
# Phase 3: jacococli -> XML
# -----------------------------

EXCLUDE_DIR_NAMES = {
    ".git", ".idea", ".vscode", ".codemate", ".bugfix", "node_modules", ".gradle", ".mvn"
}


def scan_class_and_source_roots(codebase_root: Path) -> tuple[list[str], list[str]]:
    """
    Heuristic scan for JaCoCo report:
      - class roots: common Maven/Gradle class output dirs
      - source roots: common Java source dirs
    Avoid scanning .bugfix/.git and other irrelevant dirs.
    """
    class_roots: set[str] = set()
    source_roots: set[str] = set()

    # Common source roots (repo root)
    for p in [
        codebase_root / "src" / "main" / "java",
        codebase_root / "src" / "test" / "java",
    ]:
        if p.exists():
            source_roots.add(str(p))

    # Common class output roots (repo root)
    for pattern in [
        "target/classes",
        "target/test-classes",
        "build/classes/java/main",
        "build/classes/java/test",
        "build/classes",
        "out/production",
        "out/test",
    ]:
        p = codebase_root / pattern
        if p.exists():
            class_roots.add(str(p))

    # Multi-module fallback (bounded)
    if not class_roots or not source_roots:
        for root, dirs, _files in os.walk(codebase_root):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIR_NAMES]
            r = Path(root)

            for rel in [
                Path("target/classes"),
                Path("target/test-classes"),
                Path("build/classes/java/main"),
                Path("build/classes/java/test"),
            ]:
                p = r / rel
                if p.exists():
                    class_roots.add(str(p))

            for rel in [
                Path("src/main/java"),
                Path("src/test/java"),
            ]:
                p = r / rel
                if p.exists():
                    source_roots.add(str(p))

            if len(class_roots) >= 40 and len(source_roots) >= 40:
                break

    return sorted(class_roots), sorted(source_roots)


def generate_jacoco_report_xml(codebase_root: Path, skill_root: Path, issue_name: str) -> Path:
    """
    MUST write:
      {codebase_root}/.bugfix/{issue_name}/localization/jacoco_report.xml
    """
    issue_dir = codebase_root / ".bugfix" / issue_name / "localization"
    exec_path = issue_dir / "jacoco.exec"
    report_xml = issue_dir / "jacoco_report.xml"

    jacococli_jar = (
        skill_root
        / "jacoco"
        / "lib"
        / "jacococli.jar"
    )

    if not exec_path.exists() or exec_path.stat().st_size == 0:
        raise SystemExit(f"JaCoCo exec file not found or empty: {exec_path}")
    if not jacococli_jar.exists():
        raise SystemExit(f"jacococli.jar not found: {jacococli_jar}")

    issue_dir.mkdir(parents=True, exist_ok=True)

    class_roots, source_roots = scan_class_and_source_roots(codebase_root)
    if not class_roots:
        raise SystemExit("No class roots found for jacococli --classfiles")
    if not source_roots:
        raise SystemExit("No source roots found for jacococli --sourcefiles")

    cmd: list[str] = ["java", "-jar", str(jacococli_jar), "report", str(exec_path)]
    for c in class_roots:
        cmd += ["--classfiles", c]
    for s in source_roots:
        cmd += ["--sourcefiles", s]
    cmd += ["--xml", str(report_xml)]

    p = subprocess.run(cmd, cwd=str(codebase_root), capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(
            "jacococli failed\n"
            f"cmd: {' '.join(cmd)}\n"
            f"stdout:\n{p.stdout}\n"
            f"stderr:\n{p.stderr}\n"
        )

    if not report_xml.exists() or report_xml.stat().st_size == 0:
        raise SystemExit(f"XML report was not generated or empty: {report_xml}")

    return report_xml


# -----------------------------
# Phase 4: XML -> trace.json
# -----------------------------

def collect_counters(elem: ET.Element) -> dict[str, tuple[int, int]]:
    counters: dict[str, tuple[int, int]] = {}
    for c in elem.findall("counter"):
        ctype = (c.get("type") or "").lower()
        missed = int(c.get("missed") or "0")
        covered = int(c.get("covered") or "0")
        counters[ctype] = (missed, covered)
    return counters


def is_executed(counters: dict[str, tuple[int, int]]) -> bool:
    return any(covered > 0 for (_, covered) in counters.values())


def counters_to_json(counters: dict[str, tuple[int, int]]) -> dict[str, dict[str, int]]:
    return {k: {"missed": v[0], "covered": v[1]} for k, v in counters.items()}


def extract_dynamic_trace(
    report_xml: Path,
    out_json: Path,
    package_prefix: Optional[str] = None,
) -> dict[str, Any]:
    if not report_xml.exists():
        raise SystemExit(f"Report XML not found: {report_xml}")

    tree = ET.parse(report_xml)
    root = tree.getroot()

    executed_classes: list[dict[str, Any]] = []

    for pkg in root.findall(".//package"):
        pkg_name_xml = pkg.get("name", "")
        pkg_name_dot = pkg_name_xml.replace("/", ".") if pkg_name_xml else ""

        for cls in pkg.findall("class"):
            cls_name_xml = cls.get("name", "")
            if "/" in cls_name_xml:
                fqcn = cls_name_xml.replace("/", ".")
            elif pkg_name_dot:
                fqcn = f"{pkg_name_dot}.{cls_name_xml}"
            else:
                fqcn = cls_name_xml

            if package_prefix and not fqcn.startswith(package_prefix):
                continue

            class_counters = collect_counters(cls)
            if not is_executed(class_counters):
                continue

            methods: list[dict[str, Any]] = []
            for m in cls.findall("method"):
                m_name = m.get("name") or "<unknown>"
                m_line = m.get("line")
                m_counters = collect_counters(m)
                if not is_executed(m_counters):
                    continue
                methods.append(
                    {
                        "name": m_name,
                        "line": int(m_line) if (m_line and m_line.isdigit()) else None,
                        "counters": counters_to_json(m_counters),
                    }
                )

            executed_classes.append(
                {
                    "class": fqcn,
                    "counters": counters_to_json(class_counters),
                    "methods": methods,
                }
            )

    payload = {
        "report_xml": str(report_xml),
        "package_prefix": package_prefix,
        "executed_classes": executed_classes,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


# -----------------------------
# Phase 5: trace.json -> enriched.json (CKG-lite)
# -----------------------------

@dataclass
class MethodSpan:
    source_file: str
    start_line: int
    end_line: int
    body: Optional[str]


CLASS_DECL_RE = re.compile(r"\bclass\s+([A-Za-z_]\w*)\b")
METHOD_HEADER_RE_TEMPLATE = r"""
^\s*
(?:public|protected|private|static|final|native|synchronized|abstract|default|\s)+?
\s*
(?:[\w\<\>\[\]\.,\s]+?\s+)?   # return type (optional for constructors)
{method_name}\s*
\(
"""
METHOD_HEADER_RE_FLAGS = re.MULTILINE | re.VERBOSE


def find_java_files_by_simple_class(codebase_root: Path, simple_name: str) -> list[Path]:
    return list(codebase_root.rglob(f"{simple_name}.java"))


def file_contains_class_decl(p: Path, simple_name: str) -> bool:
    try:
        txt = p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return False
    for m in CLASS_DECL_RE.finditer(txt):
        if m.group(1) == simple_name:
            return True
    return False


def find_method_span_in_file(p: Path, method_name: str, print_body: bool) -> Optional[MethodSpan]:
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return None
    text = "\n".join(lines)

    mh_re = re.compile(
        METHOD_HEADER_RE_TEMPLATE.format(method_name=re.escape(method_name)),
        METHOD_HEADER_RE_FLAGS,
    )
    m = mh_re.search(text)
    if not m:
        return None

    start_offset = m.start()
    start_line = text[:start_offset].count("\n") + 1

    brace_pos = text.find("{", m.end())
    if brace_pos == -1:
        return None

    brace_line = text[:brace_pos].count("\n") + 1

    depth = 0
    i = brace_pos
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end_offset = i
                end_line = text[:end_offset].count("\n") + 1
                body = None
                if print_body:
                    body = "\n".join(lines[brace_line - 1 : end_line])
                return MethodSpan(
                    source_file=str(p),
                    start_line=start_line,
                    end_line=end_line,
                    body=body,
                )
        i += 1

    return None


def apply_flow_filter(
    execution_flow: list[dict[str, Any]],
    *,
    contains: Optional[str],
    prefix: Optional[str],
    regex: Optional[str],
) -> list[dict[str, Any]]:
    """
    Optional filtering for execution_flow, to keep the script reusable across projects.

    - contains: keep if substring in class_fqcn
    - prefix:   keep if class_fqcn startswith prefix
    - regex:    keep if regex.search(class_fqcn)
    """
    if contains:
        return [x for x in execution_flow if contains in (x.get("class_fqcn") or "")]
    if prefix:
        return [x for x in execution_flow if (x.get("class_fqcn") or "").startswith(prefix)]
    if regex:
        r = re.compile(regex)
        return [x for x in execution_flow if r.search(x.get("class_fqcn") or "")]
    return execution_flow


def enrich_trace_ckg_lite(
    trace_payload: dict[str, Any],
    codebase_root: Path,
    out_json: Path,
    print_body: bool,
    *,
    flow_contains: Optional[str] = None,
    flow_prefix: Optional[str] = None,
    flow_regex: Optional[str] = None,
) -> dict[str, Any]:
    executed_classes = trace_payload.get("executed_classes", [])
    if not isinstance(executed_classes, list):
        raise SystemExit("Invalid trace: executed_classes must be a list")

    execution_flow: list[dict[str, Any]] = []
    step_idx = 1
    enriched_count = 0

    for cls_entry in executed_classes:
        fqcn = cls_entry.get("class") or ""
        simple = fqcn.split(".")[-1] if fqcn else ""

        methods = cls_entry.get("methods", [])
        if not isinstance(methods, list) or not simple:
            continue

        candidates = find_java_files_by_simple_class(codebase_root, simple)
        candidates = [p for p in candidates if file_contains_class_decl(p, simple)]

        # NOTE: if multiple candidates, current heuristic picks first file that matches method header.
        for m in methods:
            mname = m.get("name")
            if not mname:
                continue

            best_span: Optional[MethodSpan] = None
            for f in candidates:
                span = find_method_span_in_file(f, mname, print_body=print_body)
                if span:
                    best_span = span
                    break

            if not best_span:
                # leave un-enriched; do not fabricate
                continue

            # enrich method entry in-place
            m["source_file"] = best_span.source_file
            m["start_line"] = best_span.start_line
            m["end_line"] = best_span.end_line
            if print_body and best_span.body is not None:
                m["body"] = best_span.body

            enriched_count += 1

            flow_step: dict[str, Any] = {
                "step_index": step_idx,
                "class_fqcn": fqcn,
                "class_simple_name": simple,
                "method_name": mname,
                "source_file": best_span.source_file,
                "start_line": best_span.start_line,
                "end_line": best_span.end_line,
            }
            if print_body and best_span.body is not None:
                flow_step["body"] = best_span.body

            execution_flow.append(flow_step)
            step_idx += 1

    execution_flow = apply_flow_filter(
        execution_flow,
        contains=flow_contains,
        prefix=flow_prefix,
        regex=flow_regex,
    )

    payload_out: dict[str, Any] = {"execution_flow": execution_flow}

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload_out, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"OK: enriched trace written: {out_json}. "
        f"enriched_methods={enriched_count}, flow_steps={len(execution_flow)}"
    )
    return payload_out


# -----------------------------
# Pipeline entry
# -----------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-name", required=True)
    ap.add_argument("--codebase-root", required=True)
    ap.add_argument("--package-prefix", required=False, default=None)
    ap.add_argument("--print-body", required=False, default="true")

    # NEW: optional execution_flow filter
    g = ap.add_mutually_exclusive_group()
    g.add_argument(
        "--flow-class-fqcn-contains",
        default=None,
        help="Keep only flow steps whose class_fqcn contains this substring",
    )
    g.add_argument(
        "--flow-class-fqcn-prefix",
        default=None,
        help="Keep only flow steps whose class_fqcn startswith this prefix",
    )
    g.add_argument(
        "--flow-class-fqcn-regex",
        default=None,
        help="Keep only flow steps whose class_fqcn matches this regex",
    )

    args = ap.parse_args()

    codebase_root = Path(args.codebase_root).resolve()
    skill_root = Path(__file__).resolve().parent.parent
    issue_name = args.issue_name
    package_prefix = args.package_prefix
    print_body = str(args.print_body).lower() in ("1", "true", "yes", "y")

    issue_dir = codebase_root / ".bugfix" / issue_name / "localization"
    report_xml = issue_dir / "jacoco_report.xml"
    trace_json = issue_dir / "jacoco_trace.json"
    enriched_json = issue_dir / "jacoco_trace_enriched.json"

    report_xml = generate_jacoco_report_xml(codebase_root=codebase_root, skill_root=skill_root, issue_name=issue_name)

    trace_payload = extract_dynamic_trace(
        report_xml=report_xml,
        out_json=trace_json,
        package_prefix=package_prefix,
    )

    enrich_trace_ckg_lite(
        trace_payload=trace_payload,
        codebase_root=codebase_root,
        out_json=enriched_json,
        print_body=print_body,
        flow_contains=args.flow_class_fqcn_contains,
        flow_prefix=args.flow_class_fqcn_prefix,
        flow_regex=args.flow_class_fqcn_regex,
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
