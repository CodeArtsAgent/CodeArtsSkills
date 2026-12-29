#!/usr/bin/env python3
"""
Query frontend-to-backend URI mappings from multiple *urimapping*.json files.

Input:
  --root-dir   Root directory containing one or more xxx-urimapping.json files.
  --keywords   2-to-5 concise issue keywords.

Semantics:
  uri        = frontend-facing path
  targetUri = backend path
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


LOW_VALUE_TOKENS = {
    "api",
    "v1",
    "v2",
    "v3",
    "v4",
    "http",
    "https",
    "json",
    "rest",
    "openapi",
    "internal",
    "external",
    "service",
    "services",
    "page",
    "pages",
    "query",
    "list",
    "get",
    "post",
    "put",
    "delete",
    "update",
    "add",
    "set",
    "create",
    "remove",
    "batch",
    "request",
    "response",
    "error",
    "exception",
    "failed",
    "fail",
    "issue",
    "problem",
}


HTTP_METHODS = {
    "GET",
    "POST",
    "PUT",
    "DELETE",
    "PATCH",
    "HEAD",
    "OPTIONS",
}


@dataclass
class FrontendBackendMapping:
    confidence: str
    score: int
    sourceFile: str
    migrationVersion: str
    action: str

    method: str
    frontendPath: str
    backendPath: str
    targetService: str
    targetProtocol: str
    endpointId: str
    mode: str

    backendPathKeywords: list[str]
    matchedFields: list[str]


def read_json(path: Path) -> Any:
    """
    Read JSON using utf-8-sig first to tolerate BOM.
    """
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {path}: {exc}") from exc


def normalize_path(value: str) -> str:
    if not value:
        return ""

    value = value.strip()
    value = re.sub(r"https?://[^/]+", "", value)
    value = re.sub(r"[?#].*$", "", value)
    value = re.sub(r"/{2,}", "/", value)

    if value and not value.startswith("/"):
        value = "/" + value

    return value.rstrip("/") or "/"


def normalize_text(value: str) -> str:
    value = value.lower()
    value = re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
    value = re.sub(r"[^a-z0-9/_\-.]+", " ", value)
    return value.lower()


def split_keywords(value: str) -> list[str]:
    """
    Split user-provided issue keywords.

    Supports:
      "host delete"
      "host,delete"
      "DELETE /v1/host"
    """
    if not value:
        return []

    parts = re.split(r"[,\s]+", value.strip())
    result: list[str] = []

    for part in parts:
        item = part.strip()
        if not item:
            continue
        result.append(item)

    return list(dict.fromkeys(result))


def extract_methods(keywords: list[str]) -> set[str]:
    return {kw.upper() for kw in keywords if kw.upper() in HTTP_METHODS}


def keyword_variants(keyword: str) -> set[str]:
    """
    Generate lightweight variants for matching.

    Example:
      "host-info" -> {"host-info", "host/info", "host_info", "host info"}
    """
    kw = keyword.strip().lower()
    if not kw:
        return set()

    variants = {kw}

    if "/" in kw:
        variants.add(kw.strip("/"))

    variants.add(kw.replace("-", " "))
    variants.add(kw.replace("_", " "))
    variants.add(kw.replace("/", " "))
    variants.add(kw.replace("-", "/"))
    variants.add(kw.replace("_", "/"))

    return {v for v in variants if v}


def path_tokens(value: str) -> list[str]:
    """
    Extract stable tokens from backend path for crossrepo-links query hints.
    """
    value = normalize_path(value).lower()
    raw = re.split(r"[^a-z0-9]+", value)

    tokens: list[str] = []
    for tok in raw:
        if not tok:
            continue
        if tok in LOW_VALUE_TOKENS:
            continue
        if tok.isdigit():
            continue
        if len(tok) <= 1:
            continue
        tokens.append(tok)

    return list(dict.fromkeys(tokens))


def find_uri_mapping_files(root_dir: Path) -> list[Path]:
    """
    Find likely URI mapping files.

    The naming in real projects may be inconsistent, so use a permissive matcher.
    """
    if root_dir.is_file():
        return [root_dir]

    candidates: list[Path] = []

    for path in root_dir.rglob("*.json"):
        name = path.name.lower()
        if "urimapping" in name or "uri-mapping" in name or "uri_mapping" in name:
            candidates.append(path)

    return sorted(candidates)


def iter_mapping_records(path: Path) -> Iterable[tuple[str, str, dict[str, Any]]]:
    """
    Yield mapping records from:

      migrations[*].up.ADD_OR_UPDATE
      migrations[*].up.ADD
      migrations[*].up.UPDATE
    """
    data = read_json(path)

    if not isinstance(data, dict):
        return

    migrations = data.get("migrations", [])
    if not isinstance(migrations, list):
        return

    for migration in migrations:
        if not isinstance(migration, dict):
            continue

        version = str(migration.get("version", ""))
        up = migration.get("up", {})

        if not isinstance(up, dict):
            continue

        for action in ("ADD_OR_UPDATE", "ADD", "UPDATE"):
            records = up.get(action, [])
            if not isinstance(records, list):
                continue

            for record in records:
                if isinstance(record, dict):
                    yield version, action, record


def score_mapping(record: dict[str, Any], keywords: list[str], methods: set[str]) -> tuple[int, list[str]]:
    """
    Score one URI mapping record.

    Scoring intent:
      - targetUri/backendPath hit is strongest.
      - uri/frontendPath hit is also valuable because it maps frontend path to backend path.
      - targetService and endpointId are auxiliary.
      - HTTP method only strengthens confidence.
    """
    method = str(record.get("method", "")).upper()
    frontend_path = normalize_path(str(record.get("uri", "")))
    backend_path = normalize_path(str(record.get("targetUri", "")))
    target_service = str(record.get("targetService", ""))
    endpoint_id = str(record.get("endpointId", ""))

    if not frontend_path and not backend_path:
        return 0, []

    searchable = {
        "backendPath": normalize_text(backend_path),
        "frontendPath": normalize_text(frontend_path),
        "targetService": normalize_text(target_service),
        "endpointId": normalize_text(endpoint_id),
        "method": method.lower(),
    }

    score = 0
    matched: list[str] = []

    if methods:
        if method in methods:
            score += 20
            matched.append(f"method:{method}")
        else:
            # Method mismatch is not always fatal because issue keywords may be incomplete,
            # but it should not score positively.
            pass

    for kw in keywords:
        kw_upper = kw.upper()
        if kw_upper in HTTP_METHODS:
            continue

        variants = keyword_variants(kw)

        for variant in variants:
            normalized_variant = normalize_text(variant).strip()
            if not normalized_variant:
                continue

            if normalized_variant in searchable["backendPath"]:
                score += 50
                matched.append(f"backendPath:{kw}")
                break

        for variant in variants:
            normalized_variant = normalize_text(variant).strip()
            if not normalized_variant:
                continue

            if normalized_variant in searchable["frontendPath"]:
                score += 35
                matched.append(f"frontendPath:{kw}")
                break

        for variant in variants:
            normalized_variant = normalize_text(variant).strip()
            if not normalized_variant:
                continue

            if normalized_variant in searchable["targetService"]:
                score += 15
                matched.append(f"targetService:{kw}")
                break

        for variant in variants:
            normalized_variant = normalize_text(variant).strip()
            if not normalized_variant:
                continue

            if normalized_variant in searchable["endpointId"]:
                score += 10
                matched.append(f"endpointId:{kw}")
                break

    matched = list(dict.fromkeys(matched))

    # Require at least one real semantic hit.
    has_path_hit = any(
        item.startswith("backendPath:") or item.startswith("frontendPath:")
        for item in matched
    )
    has_aux_hit = any(
        item.startswith("targetService:") or item.startswith("endpointId:")
        for item in matched
    )

    if not has_path_hit and not has_aux_hit:
        return 0, []

    # Prefer records that actually map to backend path.
    if backend_path:
        score += 10

    # Prefer records with both frontend and backend paths.
    if frontend_path and backend_path:
        score += 10

    return score, matched


def confidence(score: int, matched: list[str]) -> str:
    backend_hits = [m for m in matched if m.startswith("backendPath:")]
    frontend_hits = [m for m in matched if m.startswith("frontendPath:")]

    if backend_hits and score >= 70:
        return "high"

    if backend_hits and frontend_hits:
        return "high"

    if score >= 60:
        return "high"

    if score >= 35:
        return "medium"

    return "low"


def build_mapping_result(
    *,
    source_file: Path,
    version: str,
    action: str,
    record: dict[str, Any],
    score: int,
    matched: list[str],
) -> FrontendBackendMapping:
    backend_path = normalize_path(str(record.get("targetUri", "")))

    return FrontendBackendMapping(
        confidence=confidence(score, matched),
        score=score,
        sourceFile=str(source_file),
        migrationVersion=version,
        action=action,
        method=str(record.get("method", "")).upper(),
        frontendPath=normalize_path(str(record.get("uri", ""))),
        backendPath=backend_path,
        targetService=str(record.get("targetService", "")),
        targetProtocol=str(record.get("targetProtocol", "")),
        endpointId=str(record.get("endpointId", "")),
        mode=str(record.get("mode", "")),
        backendPathKeywords=path_tokens(backend_path),
        matchedFields=matched,
    )


def build_crossrepo_hints(results: list[FrontendBackendMapping], original_keywords: list[str]) -> list[dict[str, Any]]:
    hints: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    for result in results:
        key = (result.method, result.backendPath, result.targetService)
        if key in seen:
            continue
        seen.add(key)

        hint_keywords: list[str] = []

        if result.backendPath:
            hint_keywords.append(result.backendPath)

        hint_keywords.extend(result.backendPathKeywords)

        if result.method:
            hint_keywords.append(result.method)

        if result.targetService:
            hint_keywords.append(result.targetService)

        # Keep original issue keywords as fallback context, but backendPath remains primary.
        for kw in original_keywords:
            if kw.upper() in HTTP_METHODS:
                continue
            if kw.lower() in LOW_VALUE_TOKENS:
                continue
            hint_keywords.append(kw)

        hints.append(
            {
                "method": result.method,
                "backendPath": result.backendPath,
                "targetService": result.targetService,
                "keywords": list(dict.fromkeys(hint_keywords)),
            }
        )

    return hints


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query frontend-to-backend URI mappings from multiple *urimapping*.json files."
    )
    parser.add_argument(
        "--root-dir",
        required=True,
        help="Root directory containing xxx-urimapping.json files.",
    )
    parser.add_argument(
        "--keywords",
        required=True,
        help="2-to-5 concise issue keywords, e.g. 'host delete' or 'DELETE /v1/host'.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output.",
    )

    args = parser.parse_args()

    root_dir = Path(args.root_dir).resolve()
    if not root_dir.exists():
        print(
            json.dumps(
                {"error": f"root-dir does not exist: {root_dir}"},
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2

    keywords = split_keywords(args.keywords)
    if not keywords:
        print(
            json.dumps(
                {"error": "--keywords must contain at least one keyword"},
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2

    methods = extract_methods(keywords)
    files = find_uri_mapping_files(root_dir)

    results: list[FrontendBackendMapping] = []
    errors: list[str] = []

    for file in files:
        try:
            for version, action, record in iter_mapping_records(file):
                score, matched = score_mapping(record, keywords, methods)
                if score <= 0:
                    continue

                mapping = build_mapping_result(
                    source_file=file,
                    version=version,
                    action=action,
                    record=record,
                    score=score,
                    matched=matched,
                )

                if mapping.confidence == "low":
                    continue

                results.append(mapping)

        except Exception as exc:
            errors.append(f"{file}: {exc}")

    results.sort(
        key=lambda item: (
            0 if item.confidence == "high" else 1,
            -item.score,
            item.backendPath,
            item.frontendPath,
            item.sourceFile,
        )
    )

    # Deduplicate while preserving best-ranked results.
    deduped: list[FrontendBackendMapping] = []
    seen_keys: set[tuple[str, str, str, str]] = set()

    for result in results:
        key = (
            result.method,
            result.frontendPath,
            result.backendPath,
            result.targetService,
        )
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduped.append(result)

    # Keep output precise.
    deduped = deduped[:5]

    output = {
        "query": {
            "rootDir": str(root_dir),
            "keywords": keywords,
            "recognizedMethods": sorted(methods),
        },
        "semantics": {
            "uri": "frontendPath",
            "targetUri": "backendPath",
        },
        "filesScanned": len(files),
        "resultCount": len(deduped),
        "frontendBackendMappings": [asdict(item) for item in deduped],
        "crossrepoQueryHints": build_crossrepo_hints(deduped, keywords),
        "errors": errors,
    }

    print(json.dumps(output, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
