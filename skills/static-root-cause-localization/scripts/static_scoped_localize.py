#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Iterable


EXCLUDE_DIR_NAMES = {
    ".git", ".idea", ".vscode", ".gradle", ".mvn", "node_modules",
    "target", "build", "out", ".bugfix", ".codemate", "__pycache__",
    ".pytest_cache", ".venv", "venv", ".tox", ".next", "dist", "coverage", ".codemate", ".opencode"
}

# Multi-language source + config/doc coverage
ALLOWED_EXTS = {
    # C / C++
    ".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx",
    # Java / Kotlin
    ".java", ".kt",
    # Python
    ".py",
    # JS / TS
    ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx",
    # Config / build / docs
    ".xml", ".properties", ".yml", ".yaml", ".json",
    ".gradle", ".kts", ".toml", ".ini", ".cfg",
    ".md", ".txt", ".log",
}

MAX_FILE_BYTES = 1_000_000  # 1MB cap

INFRA_PATH_HINTS = [
    "/test/", "\\test\\", "/tests/", "\\tests\\",
    "/example/", "\\example\\", "/examples/", "\\examples\\",
    "/sample/", "\\sample\\", "/samples/", "\\samples\\",
    "/mock/", "\\mock\\", "/mocks/", "\\mocks\\",
    "/fixture/", "\\fixture\\", "/fixtures/", "\\fixtures\\",
    "/benchmark/", "\\benchmark\\", "/benchmarks/", "\\benchmarks\\",
]

INFRA_NAME_HINTS = [
    "test", "tests", "logger", "assert", "junit", "mock", "mocks",
    "fixture", "fixtures", "benchmark", "benchmarks", "spec", "specs"
]

CALLERISH_NAME_HINTS = {
    "service", "controller", "handler", "endpoint", "api", "adapter",
    "wrapper", "facade", "bridge", "resolver", "manager", "orchestrator",
    "client", "consumer", "producer", "pipeline", "dispatcher"
}

CALLEEISH_NAME_HINTS = {
    "util", "utils", "core", "impl", "internal", "engine", "processor",
    "executor", "parser", "validator", "converter", "mapper"
}


def read_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, payload: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def relpath_str(root: Path, p: Path) -> str:
    try:
        return str(p.resolve().relative_to(root.resolve())).replace("\\", "/")
    except Exception:
        return str(p).replace("\\", "/")


def norm_rel(s: str) -> str:
    s = (s or "").strip().replace("\\", "/")
    while s.startswith("./"):
        s = s[2:]
    return s.strip("/")


def is_infra_path(rel: str) -> bool:
    low = rel.lower()
    if any(h in low for h in INFRA_PATH_HINTS):
        return True
    return any(f"/{hint}" in low or f"{hint}/" in low for hint in INFRA_NAME_HINTS)


def path_is_under(rel_path: str, rel_dir: str) -> bool:
    if not rel_dir:
        return False
    return rel_path == rel_dir or rel_path.startswith(rel_dir + "/")


def iter_files_scoped(
    codebase_root: Path,
    scoped_dirs_abs: list[Path],
    excluded_rel_dirs: list[str],
) -> Iterable[Path]:
    excluded_rel_dirs = sorted(set(norm_rel(x) for x in excluded_rel_dirs if norm_rel(x)))

    for base in scoped_dirs_abs:
        if not base.exists() or not base.is_dir():
            continue

        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIR_NAMES]

            r = Path(root)
            rel_root = norm_rel(relpath_str(codebase_root, r))
            if any(path_is_under(rel_root, ex) for ex in excluded_rel_dirs):
                dirs[:] = []
                continue

            for fn in files:
                p = r / fn
                if p.suffix.lower() not in ALLOWED_EXTS:
                    continue
                try:
                    if p.stat().st_size > MAX_FILE_BYTES:
                        continue
                except Exception:
                    continue

                relp = norm_rel(relpath_str(codebase_root, p))
                if any(path_is_under(relp, ex) for ex in excluded_rel_dirs):
                    continue

                yield p


def anchor_in_line(anchor: str, line: str) -> bool:
    # prefer boundary-ish match for identifier-like anchors, fallback to substring
    if not anchor:
        return False
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", anchor):
        return re.search(rf"(?<![A-Za-z0-9_]){re.escape(anchor)}(?![A-Za-z0-9_])", line) is not None
    return anchor in line


def classify_file_kind(ext: str) -> str:
    ext = ext.lower()
    if ext in {".md", ".txt", ".log"}:
        return "doc"
    if ext in {".xml", ".properties", ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".gradle", ".kts"}:
        return "config"
    if ext in {".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx"}:
        return "cpp"
    if ext in {".java", ".kt"}:
        return "jvm"
    if ext == ".py":
        return "python"
    if ext in {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"}:
        return "tsjs"
    return "other"


def is_comment_line(kind: str, line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if kind in {"cpp", "jvm", "tsjs"}:
        return s.startswith("//") or s.startswith("/*") or s.startswith("*")
    if kind == "python":
        return s.startswith("#")
    return False


def classify_match_type(file_path: Path, line: str, anchor: str) -> str:
    ext = file_path.suffix.lower()
    kind = classify_file_kind(ext)
    l = line.strip()

    if kind == "doc":
        return "doc"
    if kind == "config":
        return "config"
    if is_comment_line(kind, l):
        return "comment"

    # ---------- Java / Kotlin ----------
    if kind == "jvm":
        if re.search(rf"\b(class|interface|enum|record)\s+{re.escape(anchor)}\b", l):
            return "definition"
        if re.search(
            rf"\b(public|protected|private)\b.*\b{re.escape(anchor)}\s*\(",
            l
        ):
            return "definition"
        if re.search(rf"\b{re.escape(anchor)}\s*\(", l) or re.search(rf"\.{re.escape(anchor)}\s*\(", l):
            return "call"
        if re.search(rf"\bnew\s+{re.escape(anchor)}\s*\(", l):
            return "construction"
        if re.search(rf"\b(import|package)\b.*\b{re.escape(anchor)}\b", l):
            return "reference"
        return "reference"

    # ---------- Python ----------
    if kind == "python":
        if re.search(rf"^\s*class\s+{re.escape(anchor)}\b", l):
            return "definition"
        if re.search(rf"^\s*def\s+{re.escape(anchor)}\s*\(", l):
            return "definition"
        if re.search(rf"\b{re.escape(anchor)}\s*\(", l) or re.search(rf"\.{re.escape(anchor)}\s*\(", l):
            return "call"
        if re.search(rf"^\s*(from|import)\b.*\b{re.escape(anchor)}\b", l):
            return "reference"
        return "reference"

    # ---------- TypeScript / JavaScript ----------
    if kind == "tsjs":
        if re.search(rf"\b(class|interface|enum|type)\s+{re.escape(anchor)}\b", l):
            return "definition"
        if re.search(rf"\b(function|const|let|var)\s+{re.escape(anchor)}\b", l):
            return "definition"
        if re.search(rf"\b{re.escape(anchor)}\s*\(", l) or re.search(rf"\.{re.escape(anchor)}\s*\(", l):
            return "call"
        if re.search(rf"\b(import|export)\b.*\b{re.escape(anchor)}\b", l):
            return "reference"
        return "reference"

    # ---------- C / C++ ----------
    if kind == "cpp":
        if re.search(rf"\b(class|struct|enum)\s+{re.escape(anchor)}\b", l):
            return "definition"
        if re.search(rf"\b{re.escape(anchor)}\s*\(", l) or re.search(rf"->\s*{re.escape(anchor)}\s*\(", l):
            # could be function definition or call; use trailing brace/semicolon hints
            if re.search(r"\)\s*(const\s*)?(\{|;)?\s*$", l) and not re.search(r"[.=]", l):
                # not perfect, but usually function declaration/definition signature
                if not re.search(r"\.\s*" + re.escape(anchor) + r"\s*\(", l):
                    return "definition"
            return "call"
        if re.search(rf"#\s*include\s*[<\"].*{re.escape(anchor)}.*[>\"]", l):
            return "reference"
        return "reference"

    return "reference"


def file_context_hints(rel_path: str) -> dict[str, bool]:
    name = rel_path.lower()
    return {
        "infra": is_infra_path(rel_path),
        "callerish": any(tok in name for tok in CALLERISH_NAME_HINTS),
        "calleeish": any(tok in name for tok in CALLEEISH_NAME_HINTS),
    }


def score_match(
    match_type: str,
    infra: bool,
    root_cause_category: str,
    rel_path: str,
) -> int:
    # Default bias by category
    if root_cause_category == "A":
        base = {
            "definition": 6,
            "construction": 5,
            "call": 4,
            "reference": 3,
            "config": 2,
            "doc": 1,
            "comment": 0,
        }.get(match_type, 1)
    else:  # Category B
        base = {
            "call": 6,
            "reference": 5,
            "construction": 4,
            "definition": 4,
            "config": 2,
            "doc": 1,
            "comment": 0,
        }.get(match_type, 1)

    hints = file_context_hints(rel_path)

    if infra:
        base -= 5

    # Context-sensitive nudges
    if root_cause_category == "A":
        if hints["calleeish"]:
            base += 1
        if hints["callerish"] and match_type in {"call", "reference"}:
            base -= 1
    else:  # B
        if hints["callerish"]:
            base += 1
        if hints["calleeish"] and match_type == "definition":
            base -= 1

    return base


@dataclass
class Hit:
    anchor: str
    match_type: str
    score: int
    line_no: int
    snippet: str


def extract_snippet(lines: list[str], idx0: int, ctx: int = 2) -> str:
    start = max(0, idx0 - ctx)
    end = min(len(lines), idx0 + ctx + 1)
    return "\n".join(lines[start:end])


def find_anchor_hits_in_file(
    p: Path,
    anchors: list[str],
    max_matches_per_anchor: int,
    codebase_root: Path,
    root_cause_category: str,
) -> list[Hit]:
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []

    lines = text.splitlines()
    rel = norm_rel(relpath_str(codebase_root, p))
    infra = is_infra_path(rel)

    hits: list[Hit] = []
    for anchor in anchors:
        if not anchor:
            continue
        count = 0
        for i, line in enumerate(lines):
            if not anchor_in_line(anchor, line):
                continue

            mt = classify_match_type(p, line, anchor)
            sc = score_match(mt, infra, root_cause_category, rel)
            hits.append(
                Hit(
                    anchor=anchor,
                    match_type=mt,
                    score=sc,
                    line_no=i + 1,
                    snippet=extract_snippet(lines, i, ctx=2),
                )
            )
            count += 1
            if count >= max_matches_per_anchor:
                break
    return hits


def merge_hits_to_candidates(codebase_root: Path, file_hits: dict[Path, list[Hit]]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for fp, hits in file_hits.items():
        if not hits:
            continue

        rel = norm_rel(relpath_str(codebase_root, fp))
        total_score = sum(h.score for h in hits)
        distinct_anchors = sorted({h.anchor for h in hits})
        distinct_types = sorted({h.match_type for h in hits})
        line_min = min(h.line_no for h in hits)
        line_max = max(h.line_no for h in hits)

        hits_sorted = sorted(hits, key=lambda h: (-h.score, h.line_no, h.anchor))
        rep = hits_sorted[0]

        candidates.append(
            {
                "file": rel,
                "lines": f"L{line_min}-L{line_max}",
                "score": total_score,
                "distinct_anchors": distinct_anchors,
                "match_types": distinct_types,
                "representative": asdict(rep),
                "hit_count": len(hits),
                "distinct_anchor_count": len(distinct_anchors),
                "infra_penalized": is_infra_path(rel),
            }
        )
    return candidates


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-name", required=True)
    ap.add_argument("--codebase-root", required=True)
    ap.add_argument("--top-k", type=int, default=30)
    ap.add_argument("--max-matches-per-anchor", type=int, default=50)
    ap.add_argument(
        "--require-scoped-dirs",
        default="true",
        help="If true, fail when scoped_subdirectories is empty",
    )
    ap.add_argument(
        "--root-cause-category",
        required=True,
        choices=["A", "B"],
        help="A=Local Implementation Logic Defect, B=Context-Dependent Integration Defect",
    )
    args = ap.parse_args()

    require_scoped = str(args.require_scoped_dirs).lower() in ("1", "true", "yes", "y")
    codebase_root = Path(args.codebase_root).resolve()
    issue = args.issue_name
    root_cause_category = args.root_cause_category

    loc_dir = codebase_root / ".bugfix" / issue / "localization"
    anchors_path = loc_dir / "static_anchors.json"
    scope_path = loc_dir / "static_module_scope.json"
    out_path = loc_dir / "static_localization.json"

    if not anchors_path.exists():
        raise SystemExit(f"Missing anchors input: {anchors_path}")
    if not scope_path.exists():
        raise SystemExit(f"Missing module scope input: {scope_path}")

    anchors_payload = read_json(anchors_path)
    anchors = anchors_payload.get("static_anchors", [])
    if not isinstance(anchors, list):
        raise SystemExit("Invalid static_anchors.json: static_anchors must be a list")
    anchors = [str(a).strip() for a in anchors if str(a).strip()]
    anchor_status = anchors_payload.get("anchor_status") or ("present" if anchors else "absent")

    scope_payload = read_json(scope_path)
    selected_module = scope_payload.get("selected_module")
    scoped_subdirs = scope_payload.get("scoped_subdirectories", [])
    excluded_subdirs = scope_payload.get("excluded_subdirectories", [])
    selection_rationale = scope_payload.get("selection_rationale", [])

    if not isinstance(scoped_subdirs, list) or not isinstance(excluded_subdirs, list):
        raise SystemExit("Invalid static_module_scope.json: scoped_subdirectories/excluded_subdirectories must be lists")

    scoped_subdirs = [norm_rel(str(x)) for x in scoped_subdirs if norm_rel(str(x))]
    excluded_subdirs = [norm_rel(str(x)) for x in excluded_subdirs if norm_rel(str(x))]

    if require_scoped and not scoped_subdirs:
        raise SystemExit("scoped_subdirectories is empty (require-scoped-dirs=true). Refuse to scan broad directories.")

    scoped_dirs_abs: list[Path] = []
    missing_scoped: list[str] = []
    for sd in scoped_subdirs:
        p = (codebase_root / sd).resolve()
        if p.exists() and p.is_dir():
            scoped_dirs_abs.append(p)
        else:
            missing_scoped.append(sd)

    if require_scoped and not scoped_dirs_abs:
        raise SystemExit(
            "No valid scoped_subdirectories exist on disk. "
            f"missing={missing_scoped}"
        )

    file_hits: dict[Path, list[Hit]] = {}
    if anchors and scoped_dirs_abs:
        for fp in iter_files_scoped(codebase_root, scoped_dirs_abs, excluded_subdirs):
            hits = find_anchor_hits_in_file(
                fp,
                anchors,
                args.max_matches_per_anchor,
                codebase_root,
                root_cause_category,
            )
            if hits:
                file_hits[fp] = hits

    candidates = merge_hits_to_candidates(codebase_root, file_hits)

    # Deterministic ranking
    candidates.sort(
        key=lambda c: (
            -int(c["score"]),
            -int(c["distinct_anchor_count"]),
            1 if c["infra_penalized"] else 0,
            c["file"],
        )
    )

    top_k = candidates[: max(0, args.top_k)]

    payload: dict[str, Any] = {
        "selection_policy": "static-anchor-scoped-search",
        "input": {
            "issue_name": issue,
            "codebase_root": str(codebase_root),
            "anchors_path": str(anchors_path),
            "module_scope_path": str(scope_path),
            "root_cause_category": root_cause_category,
        },
        "anchors": {
            "static_anchors": anchors,
            "anchor_status": anchor_status,
        },
        "module_resolution": {
            "selected_module": selected_module,
            "scoped_subdirectories": scoped_subdirs,
            "excluded_subdirectories": excluded_subdirs,
            "selection_rationale": selection_rationale,
            "missing_scoped_subdirectories": missing_scoped,
        },
        "root_cause_category": root_cause_category,
        "search_results": {
            "top_k": args.top_k,
            "max_matches_per_anchor": args.max_matches_per_anchor,
            "candidate_count_total": len(candidates),
            "candidates": top_k,
        },
        "final_top_localization": {
            "top_files": [],
            "top_ranges": [],
        },
    }

    write_json(out_path, payload)
    print(
        f"OK: wrote {out_path} "
        f"category={root_cause_category} "
        f"candidates_total={len(candidates)} top_k={len(top_k)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
