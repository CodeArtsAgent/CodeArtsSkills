# Frontend-to-Backend URI Mapping Strategy

Use this strategy when the issue contains frontend-facing clues and repository relevance should be scoped by mapping frontend paths to backend paths.

This strategy starts from issue keywords, queries multiple `*-urimapping.json` files, identifies issue-relevant frontend-to-backend mappings, extracts backend `targetUri` values, and then uses those backend paths to query `crossrepo-links.json` for cross-repository backend dependencies.

## Strategy-Specific Required Inputs

The following files are expected under `root_dir`:

* one or more `*-urimapping.json`, `*_urimapping.json`, or `*urimapping*.json` files
* `crossrepo-links.json`
* `group-codebase-structure.md`

## URI Mapping Semantics

In each URI mapping record:

* `uri` means the frontend-facing path.
* `targetUri` means the backend path.
* `targetService` means the backend service that receives the mapped request.

The Agent MUST treat `targetUri` as the primary backend entry path for later `crossrepo-links.json` lookup.

## Required Tooling

MUST first use the helper script:

```bash
python "{{SKILL_ROOT}}/scripts/query_uri_context.py" \
  --root-dir "{{root_dir}}" \
  --keywords "<2-to-5 issue keywords>"
```

The Agent only provides `root_dir` and concise issue keywords.

Do not manually scan long `*-urimapping.json` files unless this script fails or returns no useful result.

The script is responsible for:

1. finding URI mapping JSON files under `root_dir`;
2. parsing records from `migrations[*].up.ADD_OR_UPDATE`, `ADD`, and `UPDATE`;
3. matching issue keywords against `uri`, `targetUri`, `targetService`, `endpointId`, and `method`;
4. returning precise frontend-to-backend mappings;
5. exposing `backendPath`, which is the normalized `targetUri`;

MUST query cross-repo links with:

```bash
python "{{SKILL_ROOT}}/scripts/query_backend_context.py" \
  --links-json "{{root_dir}}/crossrepo-links.json" \
  --keywords "<backend keywords>" \
  --pretty
```

The script output is the only source for backend cross-repo call edges.

Do not manually scan `crossrepo-links.json` unless the script fails.

## Step 1: Construct Issue Keywords

Read the issue-analysis result and extract only concrete clues that help identify the related interface, such as:

* business object names
* operation names
* module names
* explicit URL fragments
* HTTP methods
* service names when explicitly mentioned

Use 2 to 5 keywords only.

Prefer this priority order:

1. explicit URL path fragment
2. business object
3. operation
4. HTTP method
5. service name

Avoid broad or low-information keywords, such as:

* `error`
* `exception`
* `failed`
* `bug`
* `issue`
* `problem`
* `request`
* `response`
* `api`
* `page`
* `click`

Good examples:

* `host delete`
* `DELETE host`
* `tool batch get`
* `order submit`
* `invoice export`
* `/v1/host DELETE`

Bad examples:

* `host delete failed error`
* `request exception page`
* `api failed issue`

Also retain any explicit issue-analysis evidence that directly indicates repository relevance, such as a named repository, service, module, request stage, response stage, log source, or stacktrace target.

Do not infer missing evidence.

The retained issue-analysis evidence MUST be reused in Step 7 and MUST NOT be reduced to keywords only.

## Step 2: Query Frontend-to-Backend URI Mappings

Run:

```bash
python "{{SKILL_ROOT}}/scripts/query_uri_mapping_context.py" \
  --root-dir "{{root_dir}}" \
  --keywords "<2-to-5 issue keywords>"
```

Use compact output by default.

Use `--pretty` only when the result needs manual inspection.

The result contains:

* `frontendBackendMappings`
* `crossrepoQueryHints`

For each `frontendBackendMappings` item, extract at least:

* `frontendPath`
* `backendPath`
* `method`
* `targetService`
* `sourceFile`
* `confidence`
* `matchedFields`

Remember:

* `frontendPath` comes from `uri`.
* `backendPath` comes from `targetUri`.
* `backendPath` is the main input for cross-repository dependency lookup.

## Step 3: Validate URI Mapping Result

Keep only mappings that are clearly related to the issue.

Prefer mappings where:

* `confidence` is `high`;
* `backendPath` or `frontendPath` matches issue keywords;
* `method` matches the issue clue when available;
* `targetService` is consistent with the issue context;
* `matchedFields` show path-level evidence, not only service-name evidence.

If the script returns too many weak candidates, retry once with narrower keywords.

If the script returns no useful mapping, retry once with a different 2-to-5 keyword set.

Do not retry more than 2 times.

The goal is not recall maximization.
The goal is to recover a small, precise set of issue-relevant frontend-to-backend mappings.

## Step 4: Query Cross-Repository Backend Dependencies

For each retained URI mapping, use `backendPath` and `crossrepoQueryHints` to query `crossrepo-links.json`.

Prefer the existing helper script:

```bash
python "{{SKILL_ROOT}}/scripts/query_backend_context.py" \
  --links-json "{{root_dir}}/crossrepo-links.json" \
  --keywords "<backend keywords>" \
  --pretty
```

Keyword construction rules for this step:

1. Always include the `backendPath` or the most stable path fragment from `backendPath`.
2. Include the HTTP method when available.
3. Include `targetService` when available.
4. Include 1 or 2 stable business tokens extracted from `backendPath`.
5. Do not use generic words such as `error`, `exception`, `failed`, `request`, or `response`.

Example:

If URI mapping returns:

```json
{
  "frontendPath": "/xxx/host/delete",
  "backendPath": "/v1/host",
  "method": "DELETE",
  "targetService": "cps-hub"
}
```

Then query cross-repository links using keywords like:

```text
/v1/host DELETE cps-hub host
```

If Helper Script 2 returns useful backend cross-repository dependency evidence, proceed directly to summarization and repository priority inference.

Only if Helper Script 2 fails or returns no useful result, proceed to Step 5 repository-level grep fallback.

## Step 5: Fallback to Repository Grep Only After Backend Dependency Query Failure

Use repository-level grep ONLY when Helper Script 2 fails or returns no useful backend cross-repository dependency result.

Do NOT use grep when Helper Script 2 has already returned useful dependency evidence.

This fallback searches the actual backend source repositories, not `crossrepo-links.json`.

Use the full `backendPath` from Helper Script 1 first.

Example:

```bash
grep -RIn "/v1/host" "{{repo_dir}}"
```

If the full `backendPath` cannot be found, retry with stable fuzzy path fragments.

For example, if `backendPath` is:

```text
/v1/host/info
```

retry with:

```bash
grep -RIn "host/info" "{{repo_dir}}"
```
If that still returns no useful result, search stable path segments one by one:
```bash
grep -RIn "host" "{{repo_dir}}"
grep -RIn "info" "{{repo_dir}}"
```

Do not grep broad generic words such as:

* `api`
* `v1`
* `get`
* `post`
* `query`
* `request`
* `response`
* `error`
* `exception`
* `failed`

Only keep grep hits that point to likely backend routing, controller, client, API declaration, Feign/RPC client, RPC stub, SDK client, or service-call code.


## Step 6: Summarize Relevant Backend Calls

From the URI mapping result and cross-repository link result, extract:

* frontend path
* backend path
* backend target service
* source repository
* source file
* source method
* target repository
* target file
* target method
* HTTP method
* confidence
* evidence rule or match rule when available

Do not infer root causes here.

Do not generate reproduction steps here.

Do not propose patches here.

This strategy only scopes issue-relevant backend interfaces and cross-repository dependencies.

## Step 7: Infer Repository Exploration Priority

Use only:

* explicit evidence from the issue-analysis result;
* frontend-to-backend URI mappings;
* repository roles from `group-codebase-structure.md`;
* backend dependency edges returned by the helper script.

Do not inspect repository implementation code in this step.

Determine:

* `Primary Repo`
* `Secondary Repos`
* `Deferred Repos`
* `Recommended Exploration Order`
* `Priority Evidence`
* `Unresolved Boundary`

Priority rules:

1. Give highest priority to explicit repository, module, service, URL, log, or stack evidence from the issue-analysis result.
2. Use the issue behavior to identify where the observable deviation occurs:

   * before a backend request is sent;
   * in request construction or routing;
   * during backend processing;
   * after a backend response is received.
3. When the issue explicitly shows that no request was sent, the request was constructed incorrectly, or a successful response was handled incorrectly, a relevant frontend repository MAY be selected as `Primary Repo`.
4. When logs, stack traces, backend error responses, or explicit service clues point to backend processing, prefer the corresponding backend repository.
5. URI mappings establish the request boundary but do not, by themselves, establish defect ownership.
6. Backend dependency edges identify candidate backend repositories but do not, by themselves, prove that the deepest backend repository contains the defect.
7. When issue-analysis evidence and structural mapping evidence point to different repositories, retain both as candidates and rank the repository supported by the more direct issue evidence first.
8. When the available evidence establishes only the request path, but not which side contains the deviation, do not force a single definitive owner. Select the best-supported repository as the initial exploration target and record the remaining candidates under `Unresolved Boundary`.
9. Do not infer root cause, faulty code, or final defect ownership during repository scoping.


## Step 8: Return Strategy Result to Main Skill

Return enough information for the main skill to write:

1. `Selected Scoping Strategy`
2. `Issue-Relevant Entry Evidence`
3. `Frontend-to-Backend URI Mappings`
4. `Cross-Repository Backend Dependencies`
5. `Relevant Repositories`
6. `Exploration Priority for Next Phases`

The `Cross-Repository Backend Dependencies` section MUST be based on `backendPath`, not on frontend path alone.
