#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Skill helper: query issue-related frontend URLs, backend mappings,
backend API definitions, and matched third-party backend dependencies.

Default output mode is compact JSON for agent consumption.
Use --pretty for human-readable output.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ----------------------------
# JSON / output helpers
# ----------------------------

def emit_json(data: Dict[str, Any], pretty: bool = False) -> None:
    if pretty:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def success(data: Dict[str, Any], pretty: bool = False) -> int:
    emit_json({"ok": True, **data}, pretty=pretty)
    return 0


def fail(message: str, pretty: bool = False, **extra: Any) -> int:
    payload = {"ok": False, "error": message}
    payload.update(extra)
    emit_json(payload, pretty=pretty)
    return 1


def load_json(path: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def safe_get_results(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    results = data.get("results", [])
    return results if isinstance(results, list) else []


# ----------------------------
# normalization helpers
# ----------------------------

def normalize_text(s: Optional[str]) -> str:
    if not s:
        return ""
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def normalize_url(url: Optional[str]) -> str:
    if not url:
        return ""
    url = str(url).strip()
    url = re.sub(r"\?.*$", "", url)
    url = re.sub(r"/+", "/", url)
    if len(url) > 1 and url.endswith("/"):
        url = url[:-1]
    return url.lower()


def normalize_api_path(path: Optional[str]) -> str:
    path = normalize_url(path)
    if not path:
        return ""

    segments = path.split("/")
    out: List[str] = []

    for seg in segments:
        if not seg:
            continue

        if re.fullmatch(r"\d+", seg):
            out.append("{param}")
        elif re.fullmatch(r"[0-9a-f]{8,}", seg, re.IGNORECASE):
            out.append("{param}")
        elif seg.startswith("{") and seg.endswith("}"):
            out.append("{param}")
        elif seg.startswith(":"):
            out.append("{param}")
        elif seg.startswith("<") and seg.endswith(">"):
            out.append("{param}")
        else:
            out.append(seg)

    return "/" + "/".join(out)


def tokenize_keywords(raw: str) -> List[str]:
    if not raw:
        return []
    parts = re.split(r"[,\s]+", raw)
    return [p.strip().lower() for p in parts if p.strip()]


def parse_frontend_urls_arg(raw: str) -> List[str]:
    if not raw:
        return []
    return [x.strip() for x in raw.split(",") if x.strip()]


# ----------------------------
# compaction helpers
# ----------------------------

def compact_frontend_record(
    record: Dict[str, Any],
    match_score: Dict[str, int],
    matched_keywords: List[str],
) -> Dict[str, Any]:
    return {
        "url": record.get("url"),
        "normalized_url": record.get("normalized_url"),
        "http_method": record.get("http_method"),
        "function_name": record.get("function_name"),
        "file_path": record.get("file_path"),
        "line_number": record.get("line_number"),
        "repo": record.get("repo"),
        "is_template": record.get("is_template"),
        "matched_keywords": matched_keywords,
        "match_score": match_score,
    }


def compact_mapping_record(record: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "frontend_url": record.get("frontend_url"),
        "gateway_path": record.get("gateway_path"),
        "backend_repo": record.get("backend_repo"),
        "backend_http_method": record.get("backend_http_method"),
        "backend_path": record.get("backend_path"),
        "backend_class": record.get("backend_class"),
        "backend_method": record.get("backend_method"),
        "backend_file": record.get("backend_file"),
        "frontend_match_type": record.get("frontend_match_type"),
        "frontend_confidence": record.get("frontend_confidence"),
        "gateway_match_type": record.get("gateway_match_type"),
        "gateway_confidence": record.get("gateway_confidence"),
    }


def normalize_service_impl_paths(value: Any) -> List[str]:
    if not value:
        return []

    if isinstance(value, list):
        return [str(x) for x in value if x]

    return [str(value)]


def compact_implementation_record(impl: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(impl, dict):
        return {
            "definition_file_path": None,
            "controller_file_path": None,
            "delegate_impl_file_path": None,
            "service_impl_file_paths": [],
        }

    return {
        "definition_file_path": impl.get("definition_file_path"),
        "controller_file_path": impl.get("controller_file_path"),
        "delegate_impl_file_path": impl.get("delegate_impl_file_path"),
        "service_impl_file_paths": normalize_service_impl_paths(
            impl.get("service_impl_file_paths")
            or impl.get("service_impl_file_path")
        ),
    }


def compact_backend_api_record(record: Dict[str, Any]) -> Dict[str, Any]:
    implementations = record.get("implementations", [])
    if not isinstance(implementations, list):
        implementations = []

    line_numbers = record.get("line_numbers", [])
    if not isinstance(line_numbers, list):
        line_numbers = []

    parameters = record.get("parameters", [])
    if not isinstance(parameters, list):
        parameters = []

    return {
        "method": record.get("method"),
        "full_path": record.get("full_path"),
        "repo": record.get("repo"),
        "class_name": record.get("class_name"),
        "method_name": record.get("method_name"),
        "implementations": [
            compact_implementation_record(impl)
            for impl in implementations
            if isinstance(impl, dict)
        ],
        "line_numbers": line_numbers,
        "parameters": parameters,
        "deprecated": record.get("deprecated"),
    }


def compact_backend_match(match: Any) -> Any:
    if not isinstance(match, dict):
        return match

    matched_api = match.get("matched_backend_api")

    if isinstance(matched_api, dict):
        compacted_api = compact_backend_api_record(matched_api)
    else:
        compacted_api = matched_api

    return {
        "match_type": match.get("match_type"),
        "score": match.get("score"),
        "match_details": match.get("match_details"),
        "matched_backend_api": compacted_api,
    }


def compact_third_party_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compact matched third-party dependency record.

    Expected matched.json schema:

    results
      -> matched_implementations
        -> matched_files
          -> methods_with_third_party_calls
            -> third_party_call_snippets
              -> third_party_path
              -> backend_api_match
    """

    out = {
        "repo": record.get("repo"),
        "api_interface": record.get("api_interface"),
        "source_api_method": record.get("source_api_method"),
        "source_api_path": record.get("source_api_path"),
        "class_name": record.get("class_name"),
        "method_name": record.get("method_name"),
        "matched_implementations": [],
    }

    impl_groups = record.get("matched_implementations", [])
    if not isinstance(impl_groups, list):
        impl_groups = []

    for impl_group in impl_groups[:5]:
        if not isinstance(impl_group, dict):
            continue

        implementation = impl_group.get("implementation", {})
        matched_files = impl_group.get("matched_files", [])

        if not isinstance(matched_files, list):
            matched_files = []

        compact_group = {
            "implementation": compact_implementation_record(
                implementation if isinstance(implementation, dict) else {}
            ),
            "matched_files": [],
        }

        for matched_file in matched_files[:5]:
            if not isinstance(matched_file, dict):
                continue

            compact_file = {
                "scanned_file_path": matched_file.get("scanned_file_path"),
                "scanned_file_type": matched_file.get("scanned_file_type"),
                "methods_with_third_party_calls": [],
            }

            methods = matched_file.get("methods_with_third_party_calls", [])
            if not isinstance(methods, list):
                methods = []

            for method in methods[:5]:
                if not isinstance(method, dict):
                    continue

                compact_method = {
                    "method_name": method.get("method_name"),
                    "start_line": method.get("start_line"),
                    "method_source": method.get("method_source"),
                    "third_party_call_snippets": [],
                }

                snippets = method.get("third_party_call_snippets", [])
                if not isinstance(snippets, list):
                    snippets = []

                for snippet in snippets[:10]:
                    if not isinstance(snippet, dict):
                        continue

                    compact_snippet = {
                        "line_number": snippet.get("line_number"),
                        "pattern_type": snippet.get("pattern_type"),
                        "code": snippet.get("code"),
                        "third_party_path": snippet.get("third_party_path"),
                        "third_party_method": snippet.get("third_party_method"),
                        "backend_api_match": compact_backend_match(
                            snippet.get("backend_api_match")
                        ),
                    }

                    compact_method["third_party_call_snippets"].append(
                        compact_snippet
                    )

                compact_file["methods_with_third_party_calls"].append(
                    compact_method
                )

            compact_group["matched_files"].append(compact_file)

        out["matched_implementations"].append(compact_group)

    return out


# ----------------------------
# frontend search
# ----------------------------

def score_frontend_record(
    record: Dict[str, Any],
    keywords: List[str],
) -> Tuple[Tuple[int, int, int, int], List[str]]:
    """
    Stronger ranking for frontend candidates.

    Priority:
    1. keyword coverage in function_name + normalized_url
    2. total keyword coverage across all searchable fields
    3. function_name coverage
    4. normalized_url coverage
    """
    function_name = normalize_text(record.get("function_name"))
    normalized_url = normalize_text(record.get("normalized_url"))
    url = normalize_text(record.get("url"))
    file_path = normalize_text(record.get("file_path"))

    matched_keywords: List[str] = []
    fn_hits = 0
    norm_url_hits = 0
    total_hits = 0

    for kw in keywords:
        hit = False

        if kw and kw in function_name:
            fn_hits += 1
            hit = True

        if kw and kw in normalized_url:
            norm_url_hits += 1
            hit = True

        if not hit and kw and (kw in url or kw in file_path):
            hit = True

        if hit:
            matched_keywords.append(kw)
            total_hits += 1

    matched_keywords = sorted(set(matched_keywords))

    primary_coverage = fn_hits + norm_url_hits
    score = (
        primary_coverage,
        total_hits,
        fn_hits,
        norm_url_hits,
    )
    return score, matched_keywords


def find_frontend(
    frontend_json: str,
    keywords: str,
    limit: int = 5,
) -> Dict[str, Any]:
    data = load_json(frontend_json)
    records = safe_get_results(data)
    kws = tokenize_keywords(keywords)

    scored = []

    for rec in records:
        score_tuple, matched = score_frontend_record(rec, kws)

        if score_tuple[1] > 0:
            scored.append(
                (
                    score_tuple,
                    rec.get("normalized_url") or rec.get("url") or "",
                    rec,
                    matched,
                )
            )

    scored.sort(
        key=lambda x: (
            -x[0][0],
            -x[0][1],
            -x[0][2],
            -x[0][3],
            x[1],
        )
    )

    items = []

    for score_tuple, _, rec, matched in scored[:limit]:
        items.append(
            compact_frontend_record(
                rec,
                {
                    "primary_coverage": score_tuple[0],
                    "total_coverage": score_tuple[1],
                    "function_name_hits": score_tuple[2],
                    "normalized_url_hits": score_tuple[3],
                },
                matched,
            )
        )

    return {
        "query_type": "find-frontend",
        "keywords": kws,
        "count": len(items),
        "results": items,
    }


# ----------------------------
# backend api lookup
# ----------------------------

def find_backend_api_file(
    backend_api_dir: str,
    backend_repo: str,
) -> Optional[str]:
    p = Path(backend_api_dir)

    if not p.exists():
        return None

    candidates = [
        p / f"{backend_repo}_apis.json",
        p / f"backend-{backend_repo}_apis.json",
        p / f"{backend_repo}-apis.json",
    ]

    for c in candidates:
        if c.exists():
            return str(c)

    repo_lower = backend_repo.lower()

    for m in p.glob("*.json"):
        name = m.name.lower()

        if repo_lower in name and "api" in name:
            return str(m)

    return None


def lookup_backend_api(
    backend_api_dir: str,
    backend_repo: str,
    backend_http_method: str,
    backend_path: str,
    limit: int = 10,
) -> Dict[str, Any]:
    api_file = find_backend_api_file(
        backend_api_dir,
        backend_repo,
    )

    if not api_file:
        return {
            "query_type": "lookup-backend-api",
            "backend_repo": backend_repo,
            "backend_http_method": backend_http_method,
            "backend_path": backend_path,
            "backend_api_file": None,
            "match_mode": "none",
            "count": 0,
            "results": [],
        }

    data = load_json(api_file)
    records = safe_get_results(data)

    target_method = str(backend_http_method or "").strip().upper()
    target_exact = normalize_url(backend_path)
    target_norm = normalize_api_path(backend_path)

    exact_matches = []
    norm_matches = []

    for rec in records:
        rec_method = str(rec.get("method") or "").strip().upper()
        rec_exact = normalize_url(rec.get("full_path"))
        rec_norm = normalize_api_path(rec.get("full_path"))

        if rec_method != target_method:
            continue

        if rec_exact == target_exact:
            exact_matches.append(rec)
        elif rec_norm == target_norm:
            norm_matches.append(rec)

    chosen = exact_matches if exact_matches else norm_matches

    match_mode = (
        "exact"
        if exact_matches
        else ("normalized" if norm_matches else "none")
    )

    return {
        "query_type": "lookup-backend-api",
        "backend_repo": backend_repo,
        "backend_http_method": backend_http_method,
        "backend_path": backend_path,
        "backend_api_file": api_file,
        "match_mode": match_mode,
        "count": min(len(chosen), limit),
        "total_count": len(chosen),
        "results": [
            compact_backend_api_record(r)
            for r in chosen[:limit]
        ],
    }


# ----------------------------
# frontend -> backend mapping
# ----------------------------

def map_frontend(
    mapping_json: str,
    frontend_url: str,
    limit: int = 20,
    backend_api_dir: Optional[str] = None,
) -> Dict[str, Any]:
    data = load_json(mapping_json)
    records = safe_get_results(data)
    target = normalize_url(frontend_url)

    exact = []
    normalized = []

    for rec in records:
        rec_url = normalize_url(rec.get("frontend_url"))

        if not rec_url:
            continue

        if rec_url == target:
            exact.append(rec)
        elif target and (target in rec_url or rec_url in target):
            normalized.append(rec)

    chosen = exact if exact else normalized

    items = [
        compact_mapping_record(r)
        for r in chosen[:limit]
    ]

    if backend_api_dir:
        enriched = []

        for item in items:
            repo = item.get("backend_repo")
            method = item.get("backend_http_method")
            path = item.get("backend_path")

            merged = dict(item)

            if repo and method and path:
                merged["backend_api_lookup"] = lookup_backend_api(
                    backend_api_dir=backend_api_dir,
                    backend_repo=repo,
                    backend_http_method=method,
                    backend_path=path,
                    limit=5,
                )

            enriched.append(merged)

        items = enriched

    return {
        "query_type": "map-frontend",
        "frontend_url": frontend_url,
        "match_mode": "exact" if exact else ("normalized" if normalized else "none"),
        "count": len(items),
        "results": items,
    }


def repos_from_frontend(
    mapping_json: str,
    frontend_urls: List[str],
    backend_api_dir: Optional[str] = None,
) -> Dict[str, Any]:
    data = load_json(mapping_json)
    records = safe_get_results(data)
    targets = {
        normalize_url(u)
        for u in frontend_urls
        if u.strip()
    }

    matched = []
    repo_to_items: Dict[str, List[Dict[str, Any]]] = {}

    for rec in records:
        rec_url = normalize_url(rec.get("frontend_url"))

        if rec_url in targets:
            matched.append(rec)

            repo = rec.get("backend_repo")

            if repo:
                item = compact_mapping_record(rec)

                if (
                    backend_api_dir
                    and item.get("backend_http_method")
                    and item.get("backend_path")
                ):
                    item["backend_api_lookup"] = lookup_backend_api(
                        backend_api_dir=backend_api_dir,
                        backend_repo=repo,
                        backend_http_method=item["backend_http_method"],
                        backend_path=item["backend_path"],
                        limit=5,
                    )

                repo_to_items.setdefault(repo, []).append(item)

    summary = []

    for repo, items in sorted(
        repo_to_items.items(),
        key=lambda x: x[0],
    ):
        summary.append(
            {
                "backend_repo": repo,
                "mapping_count": len(items),
                "sample_mappings": items[:5],
            }
        )

    return {
        "query_type": "repos-from-frontend",
        "frontend_urls": frontend_urls,
        "matched_mapping_count": len(matched),
        "repo_count": len(summary),
        "repos": summary,
    }


# ----------------------------
# matched third-party lookup
# ----------------------------

def find_third_party_file(
    third_party_dir: str,
    backend_repo: str,
) -> Optional[str]:
    """
    Only read matched third-party dependency files.

    Expected filename examples:
      third_party_calls_backend-portal_matched.json
      third_party_backend-portal_matched.json
    """

    p = Path(third_party_dir)

    if not p.exists():
        return None

    candidates = [
        p / f"third_party_calls_{backend_repo}_matched.json",
        p / f"third_party_{backend_repo}_matched.json",
    ]

    for c in candidates:
        if c.exists():
            return str(c)

    repo_lower = backend_repo.lower()

    matched_candidates = []

    for m in p.glob("*.json"):
        name = m.name.lower()

        if (
            repo_lower in name
            and "third_party" in name
            and "matched" in name
        ):
            matched_candidates.append(m)

    if matched_candidates:
        return str(sorted(matched_candidates)[0])

    return None


def record_has_backend_match(record: Dict[str, Any]) -> bool:
    impl_groups = record.get("matched_implementations", [])

    if not isinstance(impl_groups, list):
        return False

    for impl_group in impl_groups:
        if not isinstance(impl_group, dict):
            continue

        matched_files = impl_group.get("matched_files", [])

        if not isinstance(matched_files, list):
            continue

        for matched_file in matched_files:
            if not isinstance(matched_file, dict):
                continue

            methods = matched_file.get("methods_with_third_party_calls", [])

            if not isinstance(methods, list):
                continue

            for method in methods:
                if not isinstance(method, dict):
                    continue

                snippets = method.get("third_party_call_snippets", [])

                if not isinstance(snippets, list):
                    continue

                for snippet in snippets:
                    if not isinstance(snippet, dict):
                        continue

                    if snippet.get("backend_api_match"):
                        return True

    return False


def read_third_party(
    third_party_json: str,
    only_positive: bool = True,
    limit: int = 20,
) -> Dict[str, Any]:
    """
    Read matched third-party backend dependency file.

    This function intentionally targets matched.json only.
    """

    data = load_json(third_party_json)
    records = safe_get_results(data)

    filtered = []

    for rec in records:
        if not isinstance(rec, dict):
            continue

        if only_positive and not record_has_backend_match(rec):
            continue

        filtered.append(
            compact_third_party_record(rec)
        )

    return {
        "query_type": "third-party",
        "schema": "matched_third_party_backend_dependencies",
        "repo": data.get("repo"),
        "source_third_party_calls_json": data.get("source_third_party_calls_json"),
        "source_backend_api_jsons": data.get("source_backend_api_jsons"),
        "backend_api_count": data.get("backend_api_count"),
        "input_api_item_count": data.get("input_api_item_count"),
        "matched_api_item_count": data.get("matched_api_item_count"),
        "matched_file_count": data.get("matched_file_count"),
        "matched_method_count": data.get("matched_method_count"),
        "matched_snippet_count": data.get("matched_snippet_count"),
        "count": min(len(filtered), limit),
        "total_count": len(filtered),
        "results": filtered[:limit],
    }


# ----------------------------
# end-to-end issue context
# ----------------------------

def issue_context(
    frontend_json: str,
    mapping_json: str,
    third_party_dir: str,
    keywords: str,
    backend_api_dir: Optional[str] = None,
    frontend_limit: int = 5,
    mapping_limit: int = 20,
    third_party_limit: int = 10,
) -> Dict[str, Any]:
    frontend_result = find_frontend(
        frontend_json,
        keywords,
        limit=frontend_limit,
    )

    frontend_urls = [
        x["url"]
        for x in frontend_result["results"]
        if x.get("url")
    ]

    mapping_results = []
    repos: Dict[str, Dict[str, Any]] = {}

    for url in frontend_urls:
        mapped = map_frontend(
            mapping_json=mapping_json,
            frontend_url=url,
            limit=mapping_limit,
            backend_api_dir=backend_api_dir,
        )

        mapping_results.append(mapped)

        for item in mapped["results"]:
            repo = item.get("backend_repo")

            if not repo:
                continue

            repos.setdefault(
                repo,
                {
                    "backend_repo": repo,
                    "mappings": [],
                },
            )

            repos[repo]["mappings"].append(item)

    third_party_results = []

    for repo in sorted(repos.keys()):
        third_file = find_third_party_file(
            third_party_dir,
            repo,
        )

        if third_file:
            tp = read_third_party(
                third_file,
                only_positive=True,
                limit=third_party_limit,
            )

            third_party_results.append(tp)

            repos[repo]["third_party_file"] = third_file
            repos[repo]["has_third_party_info"] = True
        else:
            repos[repo]["third_party_file"] = None
            repos[repo]["has_third_party_info"] = False

    repo_summaries = []

    for repo, info in sorted(
        repos.items(),
        key=lambda x: x[0],
    ):
        repo_summaries.append(
            {
                "backend_repo": repo,
                "mapping_count": len(info["mappings"]),
                "sample_mappings": info["mappings"][:5],
                "third_party_file": info["third_party_file"],
                "has_third_party_info": info["has_third_party_info"],
            }
        )

    return {
        "query_type": "issue-context",
        "keywords": tokenize_keywords(keywords),
        "frontend_candidates": frontend_result["results"],
        "frontend_mapping_results": mapping_results,
        "relevant_repos": repo_summaries,
        "third_party_results": third_party_results,
    }


# ----------------------------
# cli
# ----------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Skill helper for issue-related frontend URLs, backend mappings, "
            "backend APIs, and matched third-party backend dependencies."
        )
    )

    parser.add_argument(
        "--pretty",
        action="store_true",
        help="pretty-print JSON output",
    )

    parser.add_argument(
        "--compact",
        action="store_true",
        help="emit compact JSON output (default)",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    p1 = subparsers.add_parser("find-frontend")
    p1.add_argument("--frontend-json", required=True)
    p1.add_argument("--keywords", required=True)
    p1.add_argument("--limit", type=int, default=5)

    p2 = subparsers.add_parser("map-frontend")
    p2.add_argument("--mapping-json", required=True)
    p2.add_argument("--frontend-url", required=True)
    p2.add_argument("--limit", type=int, default=20)
    p2.add_argument("--backend-api-dir")

    p3 = subparsers.add_parser("repos-from-frontend")
    p3.add_argument("--mapping-json", required=True)
    p3.add_argument(
        "--frontend-urls",
        required=True,
        help="comma-separated frontend URLs",
    )
    p3.add_argument("--backend-api-dir")

    p4 = subparsers.add_parser("third-party")
    p4.add_argument("--third-party-json", required=True)
    p4.add_argument("--limit", type=int, default=20)
    p4.add_argument("--include-negative", action="store_true")

    p5 = subparsers.add_parser("lookup-backend-api")
    p5.add_argument("--backend-api-dir", required=True)
    p5.add_argument("--backend-repo", required=True)
    p5.add_argument("--backend-http-method", required=True)
    p5.add_argument("--backend-path", required=True)
    p5.add_argument("--limit", type=int, default=10)

    p6 = subparsers.add_parser("issue-context")
    p6.add_argument("--frontend-json", required=True)
    p6.add_argument("--mapping-json", required=True)
    p6.add_argument("--third-party-dir", required=True)
    p6.add_argument("--keywords", required=True)
    p6.add_argument("--backend-api-dir")
    p6.add_argument("--frontend-limit", type=int, default=5)
    p6.add_argument("--mapping-limit", type=int, default=20)
    p6.add_argument("--third-party-limit", type=int, default=10)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    pretty = bool(args.pretty)
    _compact = bool(args.compact)

    try:
        if args.command == "find-frontend":
            return success(
                find_frontend(
                    args.frontend_json,
                    args.keywords,
                    args.limit,
                ),
                pretty=pretty,
            )

        if args.command == "map-frontend":
            return success(
                map_frontend(
                    mapping_json=args.mapping_json,
                    frontend_url=args.frontend_url,
                    limit=args.limit,
                    backend_api_dir=args.backend_api_dir,
                ),
                pretty=pretty,
            )

        if args.command == "repos-from-frontend":
            return success(
                repos_from_frontend(
                    mapping_json=args.mapping_json,
                    frontend_urls=parse_frontend_urls_arg(
                        args.frontend_urls
                    ),
                    backend_api_dir=args.backend_api_dir,
                ),
                pretty=pretty,
            )

        if args.command == "third-party":
            return success(
                read_third_party(
                    args.third_party_json,
                    only_positive=not args.include_negative,
                    limit=args.limit,
                ),
                pretty=pretty,
            )

        if args.command == "lookup-backend-api":
            return success(
                lookup_backend_api(
                    backend_api_dir=args.backend_api_dir,
                    backend_repo=args.backend_repo,
                    backend_http_method=args.backend_http_method,
                    backend_path=args.backend_path,
                    limit=args.limit,
                ),
                pretty=pretty,
            )

        if args.command == "issue-context":
            return success(
                issue_context(
                    frontend_json=args.frontend_json,
                    mapping_json=args.mapping_json,
                    third_party_dir=args.third_party_dir,
                    keywords=args.keywords,
                    backend_api_dir=args.backend_api_dir,
                    frontend_limit=args.frontend_limit,
                    mapping_limit=args.mapping_limit,
                    third_party_limit=args.third_party_limit,
                ),
                pretty=pretty,
            )

        return fail(
            "Unsupported command",
            pretty=pretty,
            command=args.command,
        )

    except Exception as e:
        return fail(
            str(e),
            pretty=pretty,
            command=getattr(args, "command", None),
        )


if __name__ == "__main__":
    sys.exit(main())
