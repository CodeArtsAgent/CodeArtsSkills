#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Query cross-repo backend call records from crossrepo_links.json by keywords.

Usage:
  python query_backend_context.py \
    --links-json /path/to/crossrepo_links.json \
    --keywords "host,delete,/v1/host" \
    --limit 20

Optional:
  --pretty
"""

import argparse
import json
import re
from pathlib import Path


SEARCH_FIELDS = [
    "source_repo",
    "source_file",
    "source_chunk",
    "source_method",
    "target_repo",
    "target_file",
    "target_chunk",
    "target_method",
    "url_pattern",
    "http_method",
    "confidence",
    "evidence_rule",
    "match_rule",
]


def load_links(path: Path):
    with path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ("links", "data", "records", "items"):
            if isinstance(data.get(key), list):
                return data[key]

    raise ValueError("crossrepo_links.json must be a list or contain links/data/records/items list")


def split_keywords(text: str):
    return [x.strip() for x in re.split(r"[,，\s]+", text or "") if x.strip()]


def norm(value):
    return str(value or "").lower().strip()


def norm_path(value):
    text = norm(value)
    text = re.sub(r"/+", "/", text)
    return text.rstrip("/") if len(text) > 1 else text


def score_link(link, keywords):
    score = 0
    matched = []

    all_text = "\n".join(norm(link.get(f)) for f in SEARCH_FIELDS)

    for kw in keywords:
        k = norm(kw)
        kp = norm_path(kw)
        hit = 0

        # Strong API path match
        if kp and kp == norm_path(link.get("url_pattern")):
            hit = max(hit, 30)

        # Strong HTTP method match
        if k and k == norm(link.get("http_method")):
            hit = max(hit, 20)

        # Strong exact identifier match
        for f in [
            "source_repo",
            "target_repo",
            "source_chunk",
            "target_chunk",
            "source_method",
            "target_method",
        ]:
            if k and k == norm(link.get(f)):
                hit = max(hit, 25)

        # Medium contains match
        for f in ["source_file", "target_file", "url_pattern"]:
            if k and k in norm(link.get(f)):
                hit = max(hit, 10)

        # Weak full-text match
        if k and k in all_text:
            hit = max(hit, 5)

        if hit > 0:
            score += hit
            matched.append(kw)

    if norm(link.get("confidence")) == "high":
        score += 5
    elif norm(link.get("confidence")) == "low":
        score -= 3

    return score, matched


def compact_link(link, score, matched):
    fields = [
        "source_repo",
        "source_file",
        "source_chunk",
        "source_method",
        "target_repo",
        "target_file",
        "target_chunk",
        "target_method",
        "url_pattern",
        "http_method",
        "line_number",
        "confidence",
        "evidence_rule",
        "match_rule",
    ]

    result = {f: link.get(f) for f in fields if link.get(f) not in (None, "", [])}
    result["score"] = score
    result["matched_keywords"] = matched
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--links-json", required=True)
    parser.add_argument("--keywords", required=True)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()

    links = load_links(Path(args.links_json))
    keywords = split_keywords(args.keywords)

    results = []
    for link in links:
        if not isinstance(link, dict):
            continue

        score, matched = score_link(link, keywords)
        if score > 0:
            results.append(compact_link(link, score, matched))

    results.sort(key=lambda x: x["score"], reverse=True)
    results = results[: args.limit]

    output = {
        "keywords": keywords,
        "matched_count": len(results),
        "matched_links": results,
    }

    if args.pretty:
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
