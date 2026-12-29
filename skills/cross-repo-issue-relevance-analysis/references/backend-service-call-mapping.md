# Backend Service-Call Mapping

Use this strategy when the issue has no reliable frontend entry and must be scoped through backend clues and cross-repo service calls.

## Inputs

Required:

* `{{root_dir}}/group-codebase-structure.md`
* `{{root_dir}}/crossrepo-links.json`
* `{{issue_analysis_path}}`

Do not use frontend mapping files in this strategy.

## Tool

MUST query cross-repo links with:

```bash
python "{{SKILL_ROOT}}/scripts/query_backend_context.py" \
  --links-json "{{root_dir}}/crossrepo-links.json" \
  --keywords "<backend keywords>" \
  --pretty
```

The script output is the only source for backend cross-repo call edges.

Do not manually scan `crossrepo-links.json` unless the script fails.

## Step 1: Extract Backend Keywords

Read `{{issue_analysis_path}}`.

Extract 2 to 5 concrete backend keywords.

Prefer:

1. API path
2. HTTP method
3. repository name
4. class / controller / client name
5. method name
6. stack trace class or method
7. business object or operation

Avoid generic words such as:

* error
* exception
* failed
* bug
* issue
* request
* response
* api
* service

## Step 2: Query Cross-Repo Links

Run the helper script with the selected keywords:

```bash
python "{{SKILL_ROOT}}/scripts/query_backend_context.py" \
  --links-json "{{root_dir}}/crossrepo-links.json" \
  --keywords "<backend keywords>" \
  --pretty
```

Save or keep the script output as the backend link query result.

The backend link query result MUST contain `matched_links`.

If the result is too broad, retry once with stricter keywords:

* prefer exact API path
* add HTTP method if available
* replace business words with class or method names
* remove generic terms

Do not retry more than 2 times.

After the final script query, use the returned `matched_links` as the only input for backend call-edge analysis.

Do not proceed to Step 3 without script output unless the script failed.

## Step 3: Build Backend Link Evidence Matrix

Use the `matched_links` returned by `query_backend_context.py`.

Do not write the final result directly from the raw script output.

For each matched link, build an evidence matrix row with:

* `edge`: `<source_repo>#<source_method> -> <target_repo>#<target_method>`
* `api`: `<http_method> <url_pattern>` when available
* `matched_keywords`: keywords reported by the script
* `matched_fields`: fields that match issue clues, such as API path, HTTP method, repo, class, method, file path, stack trace, or business term
* `match_type`: `exact`, `partial`, or `semantic`
* `confidence`: confidence from `crossrepo-links.json`
* `issue_alignment`: why this edge aligns or does not align with the issue-analysis evidence
* `source_side_meaning`: what the source side appears to own in this call
* `target_side_meaning`: what the target side appears to own in this call
* `evidence_strength`: `strong`, `medium`, `weak`, or `irrelevant`
* `keep_or_drop_reason`

Evidence strength rules:

* `strong`: exact API path, exact `http_method + url_pattern`, exact stack trace class/method, exact repo name, exact class/method name, or high-confidence edge with direct issue alignment.
* `medium`: related repo, file, class, method, or path evidence, but not enough to prove direct issue alignment.
* `weak`: only vague business keyword, partial text match, or low-confidence edge.
* `irrelevant`: matched by keyword but not useful after inspection.

Discard `irrelevant` links.

Keep `weak` links only when no stronger evidence exists.

Prefer evidence strength over script score or result order.

## Step 4: Build Candidate Backend Paths

Group kept evidence matrix rows into candidate backend paths.

Group by:

* same `http_method + url_pattern`
* same `url_pattern`
* same `target_repo`
* same `source_repo`
* same source or target method
* same stack trace class or method
* same business operation

For each candidate path, record:

* `path_id`
* matched edges
* involved repositories
* strongest evidence
* weak points or uncertainty
* whether the path is direct, upstream, downstream, or alternative
* whether it should be kept for later phases

Do not force a single path if multiple paths remain plausible.

Do not collapse unrelated matched links into one path.

## Step 5: Enrich Candidate Paths with Repository Structure

Read `{{root_dir}}/group-codebase-structure.md`.

For each repository in each candidate path, extract only the role, responsibility, or relationship stated in the document.

Do not invent fixed role categories such as core service, gateway, adapter, or shared library unless the document states or clearly implies them.

If the document does not clearly describe the repository role, write `unknown`.

For each candidate path, add:

* documented repository responsibility
* documented cross-repo relationship, if available
* whether the repository appears closer to the issue behavior
* whether the repository is caller-side, callee-side, shared/common, routing/wrapper, or unknown according to available evidence

Use the document’s wording as much as possible.

## Step 6: Compare Candidate Paths

Before deciding repository priority, compare all candidate paths.

For each path, evaluate:

* directness: does it directly match issue API/log/stack/method evidence?
* specificity: does it match precise identifiers or only business words?
* confidence: are the matched edges high confidence?
* repository responsibility: does the documented responsibility align with the issue behavior?
* patchability: can the bug-fix agent inspect and modify the repository?
* uncertainty: what evidence is missing?

Rank candidate paths as:

* `primary_candidate`
* `secondary_candidate`
* `tentative_candidate`
* `discarded`

Do not discard a path only because it appears lower in the script output.

Do not select a primary path unless it has stronger evidence than alternatives.

## Step 7: Decide Repository Priority

Output:

* `Primary Repo`
* `Secondary Repos`
* `Deferred Repos`
* `Candidate Paths`
* `Recommended Exploration Order`

Rules:

* Prefer the repository with the strongest direct issue evidence.
* Prefer target repo when target-side evidence matches API implementation, response construction, validation, persistence, or issue behavior.
* Prefer source repo when source-side evidence matches request construction, parameter transformation, orchestration, retry, aggregation, or exception handling.
* Prefer repositories in `primary_candidate` paths over `secondary_candidate` or `tentative_candidate` paths.
* If multiple paths remain plausible, set `Primary Repo` to `inconclusive`.
* If only weak evidence exists, set `Primary Repo` to `inconclusive`.
* Keep candidate paths in the output so later phases can continue from the evidence.


## Step 8: Return Strategy Result to Main Skill

Return enough information for the main skill to write:

1. `Selected Scoping Strategy`
2. `Issue-Relevant Entry Evidence`
3. `Frontend-to-Backend URI Mappings`
4. `Cross-Repository Backend Dependencies`
5. `Relevant Repositories`
6. `Exploration Priority for Next Phases`

## Failure Handling

If `crossrepo-links.json` is missing:

* do not fall back to frontend mapping
* state that backend service-call mapping cannot be completed
* state that the only supported backend call graph source is missing
* produce a limited blocked result using only `group-codebase-structure.md` and issue-analysis clues

If the script fails:

* record the command that failed
* record the failure output
* do not manually scan `crossrepo-links.json` unless necessary
* if manual scan is used, state that it was fallback behavior

If the script output does not contain `matched_links`:

* record the unexpected output shape
* do not fabricate call edges
* set `Primary Repo` to `inconclusive`

If the script returns no matched links:

* list the keywords used
* state that no backend call edge matched the issue clues
* list any repositories directly mentioned by issue-analysis or `group-codebase-structure.md`
* set `Primary Repo` to `inconclusive`

If only weak links are kept:

* mark the evidence limitation clearly
* set `Primary Repo` to `inconclusive`
* keep weak candidate paths only as tentative paths

## Rules

Do NOT:
* manually scan `crossrepo-links.json` unless the helper script fails
* write the final result directly from raw script output
* invent backend calls
* invent repository roles
* infer root causes
* propose patch ideas
* plan reproduction

Prefer:

* exact API paths
* exact HTTP methods
* exact repository names
* exact source and target files
* exact class and method names
* high-confidence backend call edges
* repository roles documented in `group-codebase-structure.md`
* evidence strength over script ranking
