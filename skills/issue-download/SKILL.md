---
name: issue-download
description: Download and normalize issue content by issue number before issue analysis. Use this skill only when the user provides an issue number but does not provide an explicit issue description. Do NOT use this skill when the user input already contains a usable issue description.
---

# Issue Download

## Objective

This skill downloads the issue detail according to the given `issue_number`, preserves the raw MCP response, extracts effective issue information from the MCP response, detects whether the issue contains image references, and writes a normalized Markdown issue artifact for downstream issue analysis.

This skill is responsible only for:

- querying issue detail through `hcloud projectman ListIssuesV4/ShowIssueV4` (CodeArts Req);
- preserving the complete raw MCP response;
- extracting effective issue information from `data.title`, `data.root_causes`, and `data.description`;
- detecting image references in the issue content;
- asking the user to describe issue-relevant image information when image references exist;
- writing the required issue download artifacts.

This skill MUST NOT:

- perform issue analysis;
- determine whether the issue is ready for bug fixing;
- perform issue reproduction;
- perform root-cause localization;
- propose or apply any fix;
- infer image content from image tags, URLs, file names, or surrounding text;
- infer missing issue facts beyond the extracted MCP fields;
- generate additional intermediate artifacts.

## Inputs

Required inputs:

- `issue_number`
- `project_root_dir`

Required tool:

- `hcloud projectman ListIssuesV4`
- `hcloud projectman ShowIssueV4`

Conditional tool:

- `question`

## Outputs

This skill MUST write exactly two canonical issue artifacts:

1. Raw MCP response artifact:

`{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}_raw.json`

2. Normalized issue Markdown artifact:

`{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}.md`

No other intermediate files are allowed.

The raw JSON artifact preserves the complete MCP response for traceability.

The Markdown artifact is the normalized issue source for downstream issue analysis.

## Entry Gate

Before execution, the agent MUST verify that:

- `issue_number` is non-empty;
- `project_root_dir` is non-empty;
- `hcloud projectman ListIssuesV4` is available.
- `hcloud projectman ShowIssueV4` is available.

If any required condition is not satisfied, the agent MUST stop and output `BLOCKED`.

## Forbidden Actions

The agent MUST NOT:

- proceed without calling `hcloud projectman ListIssuesV4/ShowIssueV4` (CodeArts Req);
- fabricate issue detail if the MCP query fails;
- create JSON files other than `{{issue_number}}_raw.json`;
- create Markdown files other than `{{issue_number}}.md`;
- create separate image description files;
- discard or rewrite the raw MCP response before persisting it;
- perform downstream issue analysis;
- infer issue facts beyond `data.title`, `data.root_causes`, and `data.description`;
- infer image semantics from `<img>` tags, image URLs, image file names, or surrounding text;
- skip the user question when image references are detected;
- continue to downstream issue analysis if image references exist but the user has not provided image-related information.

## Procedure

### Step 1: Create Issue Artifact Directory

Ensure the following directory exists:

`{{project_root_dir}}/.bugfix/{{issue_number}}/`

If the directory cannot be created, stop and output `FAILED`.

### Step 2: Query Issue Detail

[COMMERCIAL-2026-10-26] The internal MCP tools (clouddevops-mcpserver / edevops-mcp-server / dts-mcp-server / requirement-mcp-server) are replaced by the CodeArts public cloud API via hcloud CLI:

* Query the work item by issue number: `hcloud projectman ListIssuesV4 --cli-profile=default --cli-region=<region> --project_id=<project_id>` (paginate and match the issue number; Bug-type items via tracker filtering).
* If the issue number corresponds to a known issue ID: `hcloud projectman ShowIssueV4 --cli-profile=default --cli-region=<region> --project_id=<project_id> --issue_id=<issue_id>`.

The query target MUST be exactly the issue identified by `issue_number`.

The expected MCP response from the selected tool has the following general structure:

```json
{
  "code": 200,
  "message": "Success",
  "data": {
    "number": "...",
    "title": "...",
    "root_causes": "...",
    "description": "..."
  }
}
````

If the MCP response:

* is missing;
* is not valid JSON;
* has `code != 200`;
* does not contain `data`;
* does not contain a recognizable issue detail object;

then the agent MUST stop and output `FAILED`.

### Step 3: Persist Raw MCP Response

After `hcloud projectman ListIssuesV4/ShowIssueV4` (CodeArts Req) returns successfully, the agent MUST immediately persist the complete original MCP response to:

`{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}_raw.json`

The raw JSON file MUST preserve the MCP response as returned, including:

* `code`;
* `message`;
* the complete `data` object;
* all nested fields;
* all original `description` content;
* all attachment, image, comment, conclusion, plan, domain, or metadata fields if returned.

The agent MUST NOT:

* summarize the MCP response before writing this file;
* remove fields from the MCP response;
* rewrite `data.description`;
* decode and overwrite the original `description`;
* store only selected fields.

If the raw JSON artifact cannot be created, the skill MUST stop and output `FAILED`.

### Step 4: Extract Effective Issue Information

The agent MUST extract effective issue information only from:

* `data.title`
* `data.root_causes`
* `data.description`

The agent MUST NOT infer missing issue information from other fields.

#### 4.1 Extract Title

Read `data.title`.

If missing or empty, use:

```text
N/A
```

#### 4.2 Extract Root Cause

Read `data.root_causes`.

If `data.root_causes` is null, missing, or empty, use:

```text
N/A
```

The agent MUST NOT infer root cause information from other fields.

#### 4.3 Extract Description

Read `data.description`.

The `description` field may be a JSON-encoded string whose decoded value is a list of structured description items.

Example:

```json
[
  {
    "attr_key": "...",
    "attr_name": "...",
    "title": "...",
    "value": "<p>...</p><h4>Symptom</h4><p>...</p><img src=\"...\">",
    "text_format": "RTF"
  }
]
```

The agent MUST process `data.description` as follows:

1. If `data.description` is a JSON-encoded string, decode it.
2. If the decoded value is a list, iterate over each item.
3. For each item, extract:

    * `attr_name`, if present;
    * `title`, if present;
    * `value`, if present.
4. For each `value`:

    * preserve meaningful text content;
    * convert HTML / RTF-like content into readable Markdown text;
    * preserve meaningful section titles if present.
5. Remove purely presentational HTML tags.
6. Preserve code snippets, logs, stack traces, error messages, paths, command lines, and configuration fragments as fenced code blocks when possible.
7. If `data.description` cannot be parsed as JSON:

    * preserve it as best-effort Markdown text;
    * do not discard the original text content.


The extracted and normalized description MUST be used only for the final Markdown artifact.

The agent MUST NOT overwrite or modify `{{issue_number}}_raw.json` during description extraction.

### Step 5: Detect Image References

The agent MUST detect whether the issue content contains image-related references.

Image detection MUST inspect at least:

* `data.description`;
* each parsed description item's `value`;
* attachments or files if returned by the MCP response;
* any nested fields that explicitly represent images, screenshots, attachments, or files.

The agent MUST treat the following as image evidence.

#### HTML Image Tags

Any HTML `<img>` tag, including:

```html
<img src="...">
<img data-src="...">
<img src="">
```

Even if `src` is empty, the existence of an `<img>` tag MUST be treated as image evidence.

#### Image File Extensions

Any URL, file name, attachment name, or source string ending with:

* `.png`
* `.jpg`
* `.jpeg`
* `.gif`
* `.bmp`
* `.webp`
* `.svg`

#### MIME Types

Any MIME type beginning with:

```text
image/
```

#### Image-related Field Names

Any returned field or nested field that explicitly indicates image content, including:

* `image`
* `images`
* `screenshot`
* `screenshots`
* `picture`
* `pictures`
* `attachment`
* `attachments`
* `file`
* `files`

The detection result MUST be reflected in the final Markdown artifact.

For each detected image reference, the agent SHOULD record:

* source field;
* evidence type;
* raw reference, if available.

Example:

```markdown
- Source: `data.description[0].value`
  - Type: `html_img_tag`
  - Reference: `<img src="">`
```

### Step 6: Ask User for Image-Related Issue Information

If image references are detected, the agent MUST invoke the `question` tool.

Normal assistant output does not satisfy this step.

The `question` tool MUST ask the user to choose one of the following valid responses, only provide two options:

1. `No effective issue-related information in the image(s)`
2. `Other: fill in the necessary issue-related information shown in the image(s)`



If the user chooses option 1:

* set `user_image_description` to `No effective issue-related information in the image(s).`;
* proceed to Step 7.

If the user chooses option 2:

* require the user to provide the necessary issue-related information shown in the image(s);
* use the provided text as `user_image_description`;
* proceed to Step 7.

The agent MUST wait for the `question` tool result before proceeding.

If the `question` tool is unavailable, fails, or returns no valid choice, return `BLOCKED`.


### Step 7: Write Normalized Markdown Artifact

Write the normalized Markdown artifact to:

`{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}.md`

The Markdown file MUST be derived from the persisted raw MCP response.

The Markdown artifact MUST follow this exact structure:

```markdown
# Issue {{issue_number}}

## Metadata

- Issue Number: {{issue_number}}
- Source: hcloud projectman ListIssuesV4/ShowIssueV4 (CodeArts Req)
- Download Status: SUCCESS
- Raw MCP Response: {{issue_number}}_raw.json
- Image References Detected: Yes | No

## Title

{{title}}

## Root Cause

{{root_causes}}

## Description

{{normalized_description}}

## Image Information

{{image_information}}

```

### Markdown Field Rules

#### Metadata

`Image References Detected` MUST be one of:

```text
Yes
```

or:

```text
No
```

#### Title

Use the extracted `data.title`.

If empty, write:

```text
N/A
```

#### Root Cause

Use the extracted `data.root_causes`.

If empty or null, write:

```text
N/A
```

#### Description

Use the normalized content extracted from `data.description`.

If empty, write:

```text
N/A
```

The description MUST be readable Markdown.

The agent SHOULD preserve original semantic sections when present.

#### Image Information

If no image references are detected, write:

```text
N/A
```

If image references are detected and the user chooses No effective issue-related information in the image(s), write:

```
Image references were detected, but the user confirmed that there is no effective issue-related information in the image(s).
```
If image references are detected and the user supplements issue-related image information, write the user's provided text directly.

The agent MUST NOT infer, summarize, or rewrite image content by itself.

### Step 8: Validate Output Artifacts

Before completion, the agent MUST verify that:

* `{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}_raw.json` exists;
* `{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}_raw.json` is valid JSON;
* the raw JSON file contains the complete MCP response;
* `{{project_root_dir}}/.bugfix/{{issue_number}}/{{issue_number}}.md` exists;
* the Markdown file is non-empty;
* no files other than `{{issue_number}}_raw.json` and `{{issue_number}}.md` were created by this skill.

If any validation condition fails, the skill MUST return `FAILED`.

## Blocked Conditions

Return `BLOCKED` if:

* `issue_number` is missing;
* `project_root_dir` is missing;
* `hcloud projectman ListIssuesV4` is unavailable;
* `hcloud projectman ShowIssueV4` is unavailable;
* image references are detected but the user does not provide the required image description.

## Failed Conditions

Return `FAILED` if:

* `queryIssuesDetail` fails;
* the MCP response is not valid JSON;
* the MCP response has `code != 200`;
* the returned `data` field is missing or empty;
* the raw JSON artifact cannot be created;
* the raw JSON artifact is malformed or incomplete;
* the Markdown artifact cannot be created;
* the Markdown artifact is missing required sections;
* files other than `{{issue_number}}_raw.json` and `{{issue_number}}.md` were created by this skill.

## Output Contract

At completion, output only a concise status summary.

For success without images:

```text
Issue download completed: {{issue_number}}_raw.json and {{issue_number}}.md have been generated, and no image description is required.
```

For success with images:

```text
Issue download completed: {{issue_number}}_raw.json and {{issue_number}}.md have been generated with user-provided image description.
```

For blocked:

```text
Issue download blocked: <specific missing condition>.
```

For failed:

```text
Issue download failed: <specific failure reason>.
```
