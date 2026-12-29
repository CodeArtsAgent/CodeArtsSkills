#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


# -----------------------------
# Phase 3: jacococli -> XML
# -----------------------------

def resolve_module_root(codebase_root: Path, module_root_arg: Optional[str]) -> Path:
    """
    Resolve module root:
      - if module_root_arg is absent: use codebase_root
      - if absolute: use as-is
      - if relative: resolve against codebase_root
    """
    if not module_root_arg:
        return codebase_root.resolve()

    raw = Path(module_root_arg)
    module_root = raw if raw.is_absolute() else (codebase_root / raw)
    module_root = module_root.resolve()

    if not module_root.exists():
        raise SystemExit(f"module_root does not exist: {module_root}")
    if not module_root.is_dir():
        raise SystemExit(f"module_root is not a directory: {module_root}")

    return module_root


def scan_class_and_source_roots(module_root: Path) -> tuple[list[str], list[str]]:
    """
    Strict module-local scan for JaCoCo report inputs.

    Only collect standard class/source roots under the specified module root.
    This avoids multi-module collisions caused by scanning the entire repository.
    """
    class_roots: list[str] = []
    source_roots: list[str] = []

    for p in [
        module_root / "target" / "classes",
        module_root / "target" / "test-classes",
        module_root / "build" / "classes" / "java" / "main",
        module_root / "build" / "classes" / "java" / "test",
        module_root / "build" / "classes",
        module_root / "out" / "production",
        module_root / "out" / "test",
    ]:
        if p.exists() and p.is_dir():
            class_roots.append(str(p))

    for p in [
        module_root / "src" / "main" / "java",
        module_root / "src" / "test" / "java",
    ]:
        if p.exists() and p.is_dir():
            source_roots.append(str(p))

    return class_roots, source_roots


def generate_jacoco_report_xml(
    codebase_root: Path,
    skill_root: Path,
    issue_name: str,
    module_root: Path,
) -> Path:
    """
    MUST write:
      {codebase_root}/.bugfix/{issue_name}/localization/jacoco_report.xml

    IMPORTANT:
      report inputs are restricted to the specified module_root only.
    """
    issue_dir = codebase_root / ".bugfix" / issue_name / "localization"
    exec_path = issue_dir / "jacoco.exec"
    report_xml = issue_dir / "jacoco_report.xml"

    jacococli_jar = skill_root / "jacoco" / "lib" / "jacococli.jar"

    if not exec_path.exists() or exec_path.stat().st_size == 0:
        raise SystemExit(f"JaCoCo exec file not found or empty: {exec_path}")
    if not jacococli_jar.exists():
        raise SystemExit(f"jacococli.jar not found: {jacococli_jar}")

    issue_dir.mkdir(parents=True, exist_ok=True)

    class_roots, source_roots = scan_class_and_source_roots(module_root)
    if not class_roots:
        raise SystemExit(
            f"No class roots found under module_root for jacococli --classfiles: {module_root}"
        )
    if not source_roots:
        raise SystemExit(
            f"No source roots found under module_root for jacococli --sourcefiles: {module_root}"
        )

    cmd: list[str] = ["java", "-jar", str(jacococli_jar), "report", str(exec_path)]
    for c in class_roots:
        cmd += ["--classfiles", c]
    for s in source_roots:
        cmd += ["--sourcefiles", s]
    cmd += ["--xml", str(report_xml)]

    print(f"[jacoco] module_root={module_root}")
    print(f"[jacoco] class_roots={class_roots}")
    print(f"[jacoco] source_roots={source_roots}")
    print(f"[jacoco] cmd={' '.join(cmd)}")

    p = subprocess.run(cmd, cwd=str(codebase_root), capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(
            "jacococli failed\n"
            f"module_root: {module_root}\n"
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


CLASS_DECL_RE = re.compile(r"\b(?:class|interface|enum|record)\s+([A-Za-z_]\w*)\b")

METHOD_HEADER_RE_TEMPLATE = r"""
^\s*
(?:@\w+(?:\([^)]*\))?\s*)*
(?:public|protected|private|static|final|native|synchronized|abstract|default|strictfp|\s)+?
\s*
(?:[\w\<\>\[\]\.,\?\s]+?\s+)?   # return type, optional for constructors
{method_name}\s*
\(
"""

METHOD_HEADER_RE_FLAGS = re.MULTILINE | re.VERBOSE


def build_java_file_index(search_root: Path) -> dict[str, list[Path]]:
    """
    Build simple class name -> Java source files index once.

    This avoids repeated recursive scans for every executed class.
    """
    skip_dirs = {
        "target",
        "build",
        "out",
        ".git",
        ".idea",
        ".gradle",
        "node_modules",
        ".bugfix",
    }

    index: dict[str, list[Path]] = {}

    for p in search_root.rglob("*.java"):
        if any(part in skip_dirs for part in p.parts):
            continue
        index.setdefault(p.stem, []).append(p)

    return index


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

    if method_name in ("<init>", "<clinit>"):
        method_names = [p.stem]
    else:
        method_names = [method_name]

    for candidate_method_name in method_names:
        mh_re = re.compile(
            METHOD_HEADER_RE_TEMPLATE.format(method_name=re.escape(candidate_method_name)),
            METHOD_HEADER_RE_FLAGS,
        )
        m = mh_re.search(text)
        if not m:
            continue

        start_offset = m.start()
        start_line = text[:start_offset].count("\n") + 1

        brace_pos = text.find("{", m.end())
        if brace_pos == -1:
            continue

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


def enrich_trace_ckg_lite(
    trace_payload: dict[str, Any],
    search_root: Path,
    out_json: Path,
    print_body: bool,
    max_flow_steps: int,
) -> dict[str, Any]:
    """
    Enrich only within the bounded search_root.

    Performance safeguards:
      - Java source files are indexed once.
      - Enrichment stops after max_flow_steps.
      - Method bodies are omitted unless --print-body true is passed.
    """
    executed_classes = trace_payload.get("executed_classes", [])
    if not isinstance(executed_classes, list):
        raise SystemExit("Invalid trace: executed_classes must be a list")

    if max_flow_steps <= 0:
        raise SystemExit("--max-flow-steps must be greater than 0")

    print(f"[enrich] building Java file index under: {search_root}")
    java_file_index = build_java_file_index(search_root)
    print(f"[enrich] indexed simple class names: {len(java_file_index)}")

    execution_flow: list[dict[str, Any]] = []
    step_idx = 1
    enriched_count = 0
    skipped_no_source = 0
    skipped_no_method_span = 0

    class_decl_cache: dict[tuple[str, str], bool] = {}

    for cls_entry in executed_classes:
        if len(execution_flow) >= max_flow_steps:
            break

        fqcn = cls_entry.get("class") or ""
        simple = fqcn.split(".")[-1] if fqcn else ""

        # Handle inner classes like Outer$Inner.
        simple_file_name = simple.split("$")[0] if "$" in simple else simple

        methods = cls_entry.get("methods", [])
        if not isinstance(methods, list) or not simple_file_name:
            continue

        candidates = java_file_index.get(simple_file_name, [])
        if not candidates:
            skipped_no_source += 1
            continue

        filtered_candidates: list[Path] = []
        for p in candidates:
            cache_key = (str(p), simple_file_name)
            if cache_key not in class_decl_cache:
                class_decl_cache[cache_key] = file_contains_class_decl(p, simple_file_name)
            if class_decl_cache[cache_key]:
                filtered_candidates.append(p)

        if not filtered_candidates:
            skipped_no_source += 1
            continue

        for m in methods:
            if len(execution_flow) >= max_flow_steps:
                break

            mname = m.get("name")
            if not mname:
                continue

            best_span: Optional[MethodSpan] = None
            for f in filtered_candidates:
                span = find_method_span_in_file(f, mname, print_body=print_body)
                if span:
                    best_span = span
                    break

            if not best_span:
                skipped_no_method_span += 1
                continue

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

    payload_out: dict[str, Any] = {
        "search_root": str(search_root),
        "max_flow_steps": max_flow_steps,
        "truncated": len(execution_flow) >= max_flow_steps,
        "execution_flow": execution_flow,
        "stats": {
            "executed_classes": len(executed_classes),
            "indexed_simple_class_names": len(java_file_index),
            "enriched_methods": enriched_count,
            "flow_steps": len(execution_flow),
            "skipped_no_source": skipped_no_source,
            "skipped_no_method_span": skipped_no_method_span,
            "print_body": print_body,
        },
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload_out, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"OK: enriched trace written: {out_json}. "
        f"search_root={search_root}, "
        f"enriched_methods={enriched_count}, "
        f"flow_steps={len(execution_flow)}, "
        f"truncated={payload_out['truncated']}"
    )

    return payload_out


# -----------------------------
# Pipeline entry
# -----------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-name", required=True)
    ap.add_argument("--codebase-root", required=True)
    ap.add_argument(
        "--module-root",
        required=False,
        default=None,
        help=(
            "Optional module root. Can be absolute or relative to --codebase-root. "
            "JaCoCo report inputs and source enrichment will be restricted to this module only."
        ),
    )
    ap.add_argument(
        "--print-body",
        required=False,
        default="false",
        help="Whether to include method bodies in jacoco_trace_enriched.json. Default: false.",
    )
    ap.add_argument(
        "--max-flow-steps",
        required=False,
        type=int,
        default=300,
        help="Maximum enriched execution flow steps to output. Default: 300.",
    )

    args = ap.parse_args()

    codebase_root = Path(args.codebase_root).resolve()
    if not codebase_root.exists():
        raise SystemExit(f"codebase_root does not exist: {codebase_root}")
    if not codebase_root.is_dir():
        raise SystemExit(f"codebase_root is not a directory: {codebase_root}")

    skill_root = Path(__file__).resolve().parent.parent
    issue_name = args.issue_name
    print_body = str(args.print_body).lower() in ("1", "true", "yes", "y")

    module_root = resolve_module_root(codebase_root, args.module_root)

    issue_dir = codebase_root / ".bugfix" / issue_name / "localization"
    trace_json = issue_dir / "jacoco_trace.json"
    enriched_json = issue_dir / "jacoco_trace_enriched.json"

    report_xml = generate_jacoco_report_xml(
        codebase_root=codebase_root,
        skill_root=skill_root,
        issue_name=issue_name,
        module_root=module_root,
    )

    trace_payload = extract_dynamic_trace(
        report_xml=report_xml,
        out_json=trace_json,
    )

    enrich_trace_ckg_lite(
        trace_payload=trace_payload,
        search_root=module_root,
        out_json=enriched_json,
        print_body=print_body,
        max_flow_steps=args.max_flow_steps,
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
