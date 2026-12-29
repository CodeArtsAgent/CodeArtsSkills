<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# Engine Directory and Baseline Template Lookup

## Baseline Template Lookup (dynamic, not hardcoded)

When the user says "based on XX workflow", the skill must dynamically find that workflow's baseline workflow.yaml. **Do not hardcode the username or version number**; you must discover them dynamically.

### Engine Directory Dynamic Discovery

The engine root directory structure is: `{user-directory}/.cac/plugins/cache/aimarket/codearts-halo-engine/{version}/`

**Dynamic discovery steps**:

1. **Get the user directory** — on Windows use `$env:USERPROFILE` (PowerShell) or `%USERPROFILE%` (cmd); on macOS/Linux use `$HOME`. **Do not use `~`** (unreliable expansion under Windows bash, prone to errors). Do not hardcode the username (like example-user).
2. **Find the engine plugin directory** — assemble `{user-directory}/.cac/plugins/cache/aimarket/codearts-halo-engine/`.
3. **Find the latest version** — scan all subdirectories under that directory (version directories like `1.0.6`, `1.0.7`), sort by directory name, and take the last one (latest version). Do not hardcode the version number.
4. **Assemble the engine root directory** — `{user-directory}/.cac/plugins/cache/aimarket/codearts-halo-engine/{latest-version}/`

**Example** (not hardcoded, dynamically discovered at runtime):
```
engine root = $env:USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/1.0.7/  (Windows, dynamically discovered at runtime)
(1.0.7 is the latest version found by scanning, not hardcoded)
```

### Baseline Template Lookup Flow

When the user says "based on the bug-fix workflow":

1. **Go to the engine directory to find it** — `{engine_root}/workflow/{workflow-name}/workflow.yaml`
   - e.g. `{engine_root}/workflow/bug-fix/workflow.yaml`
2. **Found it** → use it as the baseline template and read all phases, products, gate, verify, variables.
3. **Not found** → ask the user: "The 'bug-fix' workflow was not found in the engine. Please provide the full path to workflow.yaml, or confirm the workflow name."
4. **The user did not say which workflow it is based on** → default to requirement-dev (go to the engine and find `{engine_root}/workflow/requirement-dev/workflow.yaml`). The skill's bundled `assets/requirement-dev-base.yaml` is only an offline fallback when the engine is unavailable.

### QWP Package Complete Directory Structure (all must be considered during orchestration)

A QWP package is not just workflow.yaml; it also has the following directories, which **must all be read and handled** during orchestration:

```
{workflow-name}/                     # QWP package root directory
├── codeagent-extension.json         # package manifest (read by both platform and engine)
├── workflow.yaml                    # main workflow (DSL v1.1)
├── README.md                        # documentation
├── validation/                      # type:command scripts for gate/verify
│   ├── check-change-name.js         #   e.g.: validate the change_name format
│   └── initialize-bugfix-workspace.js  # e.g.: initialize the bugfix workspace
├── skills/                          # custom skills (one subdirectory each, containing SKILL.md)
├── agent/                           # custom agent (note: agent/ not agents/)
│   └── bug-fix.md                   #   agent definition file
├── commands/                        # custom commands
│   └── fix-issue.md                 #   e.g.: /fix-issue command
├── subagents/                       # subagent registry (optional)
├── templates/                       # prompt templates and other resources (optional)
└── install.js                       # install script (deleted after installation)
```

**Handling rules for each directory during orchestration**:

| Directory | Read | When generating a new package |
|------|------|-----------|
| `validation/` | Read the scripts referenced by type:command in gate/verify | **Must copy** the baseline's validation scripts; if a new phase uses type:command gate/verify, also create the corresponding script |
| `agent/` | Read the agent definition file referenced by the agents section | **Must copy** the baseline's agent definitions; if the orchestration changed the agent config (e.g. swapped skills), update the corresponding agent file |
| `commands/` | Read custom commands | **Must copy** the baseline's commands |
| `skills/` | Read custom skills | **Must copy** the baseline's custom skills; new external skills also go here (see the skill copy rule) |
| `templates/` | Read prompt templates | **Must copy** the baseline's templates |
| `subagents/` | Read the subagent registry | **Must copy** the baseline's subagents |
| `codeagent-extension.json` | Read the package manifest | **Must generate** a new one, containing the correct skills/commands/agent paths |
| `install.js` | No need to read | **Must copy** the baseline's install.js (or use the standard template) |

**Core principle**: When generating a new package, first **fully copy all directories and files of the baseline package**, then add/modify/delete on top of the copy. Do not start from scratch generating only workflow.yaml + skills; you will miss validation/commands/agent/templates, etc.

### Skill Search Directories (when scanning candidate skills, all the following directories must be scanned)

There are multiple skill sources in the user's environment; when scanning candidate skills, **you must scan them all**, not just the engine directory:

| Source | Path (dynamic, do not hardcode username) | Description |
|------|------------------------|------|
| Engine built-in | `$env:USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/{latest-version}/skills/` | Skills bundled with the engine |
| cac user skills | `$env:USERPROFILE/.cac/skills/` | Skills the user installed via cac |
| claude user skills | `$env:USERPROFILE/.claude/skills/` | Skills the user installed via Claude Code |
| codex user skills | `$env:USERPROFILE/.codex/skills/` | Skills the user installed via Codex |

**Scanning method**:
1. Use `$env:USERPROFILE` (Windows) or `$HOME` (macOS/Linux) to get the user directory; **do not hardcode the username**.
2. Scan the subdirectories under each of the above directories in turn (each subdirectory is a skill containing SKILL.md).
3. Read each SKILL.md's frontmatter `name` and `description` to judge whether it relates to the new phase's responsibility.
4. Aggregate the relevant skills found in all directories as candidates.

**Note**: Skills installed on different platforms (Claude Code / Codex / cac) may differ; scan them all as much as possible. If a directory does not exist, skip it without error.

### skill built-in baseline (offline fallback only)

`assets/requirement-dev-base.yaml` is an offline copy of requirement-dev, used only when the engine directory does not exist or is inaccessible. During normal operation, prefer reading the latest version dynamically from the engine directory.

### Supported workflows

The `workflow/` subdirectory under the engine directory is the available workflows. Common ones include:
- `requirement-dev` — requirement development (8 phases)
- `bug-fix` — Bug fix
- `dev-test` — development testing

The workflow name the user says corresponds to the subdirectory name under `workflow/`.

## Interaction Model

1. The user states a rough intent in natural language
2. Codex analyzes the intent → identifies which phases to add/replace/remove
3. **Process each phase one by one** (see "Multi-phase Processing Order" below)
4. After all phases are processed → Codex shows the **complete orchestration result** (all phases + all fields) to the user for confirmation
5. The user confirms or fine-tunes → write the YAML

### Multi-phase Processing Order (process one by one)

When the user raises multiple phases at once (e.g. "add security scan and performance test"), **process them one by one, finishing one completely before processing the next**.

**Why one by one**:
- Each phase goes through skill confirmation → overlap analysis → position confirmation → field derivation, and the steps are dependent; mixing them up causes confusion
- After the first phase is inserted, the flow structure changes, so the second phase's overlap analysis must be based on the new flow (otherwise you are analyzing the old flow)
- The user focuses on only one thing at a time, giving a clearer experience

**Processing flow**:

```
User: "add security scan and performance test"

→ Process the 1st (security scan):
  ask skill → overlap analysis → position confirmation → field derivation → record (don't write YAML yet)
  tell the user: "Security scan done, next processing performance test"

→ Process the 2nd (performance test):
  ask skill → overlap analysis (based on the new flow with security scan already inserted) → position confirmation → field derivation → record
  tell the user: "Performance test done, all phases processed"

→ Overall confirmation → write YAML
```

**Key rules**:
- Each phase fully completes its whole flow (skill → overlap → position → fields) before processing the next
- The Nth phase's overlap analysis is based on the flow after the first N-1 phases have been confirmed inserted
- After processing a phase, briefly tell the user "XX done, next processing YY", so the user knows the progress
- Only after all phases are processed do the overall confirmation + write YAML
- If the user says midway "let's not add YY for now", skip that phase and continue processing the rest

## User Intent Classification

Dynamic orchestration only allows three operations: **add, replace, remove**. Do not split existing phases.

| Intent type | How the user might say it | Orchestration action |
|---------|--------------|---------|
| Add | "add a security scan" "need an architecture review" | Insert a new phase, derive all fields |
| Replace | "replace review with code-reviewer" "swap code-check for sonar" | Replace the existing phase's skill_ref (or the whole phase), keeping the position and upstream/downstream |
| Remove | "doc changes don't need testing" "no review needed" | Remove the phase or set a condition |
| Combined | "hotfix" "big refactor, orchestrate it for me" | A combination of the three above |

**Strictly forbidden**: do not split existing phases (e.g. splitting development into front-end and back-end phases). When the user says "parallel", do not split a phase; instead express it at the step layer via `mode: concurrent`, etc. (see the parallel_group section for details).

## Full-Field Derivation Rules

### Add-Phase Decision Strategy (must be done first, before deciding whether to insert)

**Key: determine the skill first, then do overlap analysis.** A phase name (like "Security audit") is just a label; its actual responsibility depends on which skill it uses. Different skills have different responsibilities, and the overlap analysis results differ:

- Using code-reviewer -> responsibility: memory safety, injection, concurrency, resource leaks -> may overlap with review
- Using a custom dependency-scan -> responsibility: dependency vulnerabilities, CVE -> does not overlap with review

So the order must be: **first ask the user which skill to use -> read the skill's actual responsibility -> then do overlap analysis -> then derive the position**. Doing overlap analysis based on the phase name is wrong.

**Correct order**:

1. **Ask the user which skill to use** — use the AskUserQuestion two-level menu (reuse/external/code/http). After the user picks a skill, read that skill's SKILL.md to get its actual responsibility.
2. **Overlap analysis (using the skill's actual responsibility, not the phase name)** — read the responsibilities of existing phase skills and compare them with the new skill.
3. **Derive insertion point + confirm separately** — derive the position based on the skill's responsibility, then immediately ask the user to confirm via AskUserQuestion separately.

**Analysis steps**:

1. **Identify existing phases that may overlap** — find candidates by the nature of the new phase (e.g. security scan -> look for check-type phases like code-check/review/testing; security audit -> look for review/code-check)
2. **Read the actual definition of the skill bound to the candidate phase** — the skill is defined under the codearts-halo-engine plugin directory; read it directly without asking the user. Path structure:
   - Engine root: dynamically discovered (see the "Engine Directory Dynamic Discovery" section above); do not hardcode the username and version. On Windows the path is like `$env:USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/{version}/`; use forward slashes or double backslashes
   - skill definition: `{engine_root}/skills/{skill-name}/SKILL.md`
   - workflow package: `{engine_root}/workflow/{package-name}/workflow.yaml`

   How to look it up: use the value of `skill_ref` as the skill name, find the same-named subdirectory under `{engine_root}/skills/`, and read its `SKILL.md` frontmatter `name` field to confirm the match (match by name, not by directory name). The description and body you read are that skill's actual responsibility.

   If the engine directory does not exist or the skill cannot be found, tell the user "Failed to automatically find the definition of XX skill, please confirm its responsibility"; do not default to "not duplicate".
3. **Compare responsibilities** — whether the existing skills already cover what the new phase is meant to do
4. **Draw a conclusion + give a strategy**:

| Conclusion | Basis | Strategy | Description |
|------|---------|------|------|
| Essentially the same | The existing skill's responsibility already fully covers the new phase | **Abandon the addition** | Tell the user "XX phase already covers this responsibility; no need to add it again". If the user insists, you can **replace** (use the new skill to replace the existing phase's skill_ref) |
| Partial overlap | There is intersection but different emphasis | **Merge** / **Independent insert** / **Replace** | Merge: fold the skill into the existing phase to enhance its capability without adding a new phase; Independent insert: add an independent phase with a different position and timing from existing phases, each with different emphasis; Replace: use the new skill to replace the existing phase's skill_ref, changing the existing phase's responsibility |
| Complementary, no overlap | Completely different responsibilities | **Insert** | Normally insert a new phase |

5. **The strategy must be clearly communicated to the user** — after drawing the conclusion, use AskUserQuestion to let the user confirm the strategy:
   - Abandon the addition: "XX phase already covers this responsibility; suggest not adding. Do you confirm abandoning, or insist on replacing?"
   - Partial overlap: "The new phase partially overlaps with XX phase. Do you choose merge (fold the skill into the existing phase), independent insert (add a new phase, each with different emphasis), or replace (use the new skill to replace the existing phase's skill_ref)?"
   - Independent insert: "The new phase partially overlaps with XX phase but each has different emphasis; suggest independent insert (the new phase and existing phase have different positions and timings). Do you choose independent insert or merge?"
   - Insert: "The new phase does not overlap with existing phases; suggest inserting. Confirm?"

**Example 1**: The user says "add a security scan"
- Candidate: code-check (check-type phase)
- Read the SKILL.md of `codearts-flow-code-check` -> responsibility is "coding standard check (DKBA) + code smell detection + doc sync"
- The security scan's responsibility is "vulnerability scanning/dependency risk/CVE" -> code-check **does not include** security scanning
- Conclusion: **complementary**, strategy: insert

**Example 2**: The user says "add a security audit, using the code-reviewer skill"
- Candidate: review (review-type phase)
- Read the skill bound to the review phase -> responsibility includes "code review, security-related checks"
- Read the SKILL.md of `code-reviewer` -> responsibility is "memory safety, injection vulnerabilities, concurrency, resources, information leakage"
- Comparison: review's security review is part of general code review, while code-reviewer is a dedicated in-depth security review -> **partial overlap**
- Strategy: give options — (a) merge into review (enhance review's security review depth), (b) independent insert (security audit before the fix, review after the fix, each with different emphasis)

**Note**: If the candidate skill's SKILL.md does not exist or cannot be read, tell the user during confirmation "Failed to confirm whether XX phase already covers it, please confirm whether it is a duplicate"; do not default to "not duplicate".

### Additional Overlap Check When Reusing a Skill

When the user chooses "reuse an existing skill" as the way to implement the new phase, **besides checking the overlap between the new phase and existing phases, also check the responsibility overlap between the reused skill and existing phases**:

1. Read the reused skill's SKILL.md and extract its responsibility
2. Iterate over all existing phases and read the responsibility of each phase's bound skill
3. Compare: does the reused skill's responsibility overlap with the skill of any existing phase
4. If it overlaps:
   - Tell the user: "code-reviewer's security review responsibility partially overlaps with the review phase"
   - Give strategies: (a) merge into that phase (use this skill to enhance the existing phase), (b) keep independent (the new phase and existing phase have different positions and timings, each with different emphasis)
   - Use AskUserQuestion to let the user choose
5. If it does not overlap: reference it normally, no extra prompt

**Why check**: The user reuses a skill to do a new phase, but this skill's responsibility may already be covered by an existing phase. Without checking, two phases would do similar things, and the user wouldn't know there is duplication.

### Insertion Point (derivable, but must be confirmed separately)

The insertion point is derived by the AI based on the phase's nature, but **after deriving it you must ask the user to confirm via AskUserQuestion separately**; you cannot wait until all fields are filled in to confirm as a whole.

**Derivation rules**:

| New phase nature | Derived position | Basis |
|-----------|---------|------|
| Security scan/static analysis | After development, parallel with code-check (if complementary) | Can only scan after code is produced |
| Security audit | After root cause localization, before development fix (bug-fix); or after development (requirement-dev) | Know the security risks before the fix |
| Performance test | After testing or parallel with testing | Test type |
| Architecture review | After design | Can only review after design is produced |
| Document generation | After development | Can only generate after code is done |
| Environment preparation | Before requirement | Prepare the environment first |
| Dependency check | Parallel with code-check | Quality check type |

If the user says "add it after XX", use that directly; otherwise derive from the table.

**Confirmation rules (key)**:

After deriving the position, immediately ask the user via AskUserQuestion separately:
```
AskUserQuestion(
  question: "Suggest inserting the security audit phase 'after root cause localization, before the development fix'. Confirm the insertion position?",
  options: [
    { label: "Confirm this position", description: "(AI recommended position)" },
    { label: "Change to after the development fix", description: "(Alternative position)" },
    { label: "Change to the end of the flow", description: "(Alternative position)" }
  ]
)
```

- The first option is the AI recommended position (marked "recommended"); the following 2-3 are reasonable alternatives.
- After the user confirms, continue deriving other fields (gate/verify/parallel, etc.), which depend on the position.
- If the user adds multiple phases, ask each phase's insertion position separately; do not ask them together.

**Why ask separately**: The insertion position determines the entire flow structure and is the most important decision. Other fields (what gate checks, what verify checks, how parallel is grouped) all depend on the position. If the position is wrong, everything after is wrong. So the position must be confirmed first before deriving the rest.

### products (derivable)

| Phase nature | Derived product filename | Basis |
|---------|--------------|------|
| Scan/check type | `<phase-id>-report.md` | Report convention |
| Test type | `validation-result.yaml` or `<phase-id>-result.yaml` | Test result convention |
| Document type | `<phase-id>-doc.md` | Document convention |
| Code type | `tasks.md` or code files | Development convention |

The filename is derived from the phase id; if the user specifies a filename, use the user's.

### skill_ref + step type (linked derivation)

A step has 5 types. First derive the type from the phase's nature, then decide how to handle skill_ref:

**step type derivation table**:

| Phase nature | step type | Need skill_ref? | Basis |
|---------|-----------|----------------|------|
| Needs LLM analysis/judgement (requirement/design/review/inspection/scan analysis) | `agent` | Yes | Needs LLM thinking or executes complex logic following skill guidance |
| Pure deterministic command (format conversion/simple calculation) | `code` | No | No LLM needed; run code directly |
| Calls external API/Webhook (notification/data fetch) | `http` | No | It's just an HTTP request |
| Template rendering (document generation/prompt assembly) | `template` | No | Deterministic rendering |
| Merge multi-source data (aggregate multi-agent results) | `aggregator` | No | Data aggregation |

**Note**: Do not default to `code` just because the phase name contains "scan/check". Scanning (vulnerability/dependency/CVE) usually involves multi-step analysis + result judgement + report generation, and is better written as a skill for the agent to execute. Only purely deterministic commands (like format conversion) use `code`.

**skill_ref derivation rules**:

1. **When step type is not agent** (code/http/template/aggregator): no skill_ref needed; skip.
2. **step type=agent and the phase name matches a built-in `codearts-flow-*`**: auto-fill skill_ref. But during confirmation you must show the user "this step is bound to XX skill", giving the user a chance to change it.
3. **step type=agent and it does not match a built-in**: first search the engine skills directory for an existing skill. If there is one -> recommend and confirm; if not -> ask the user one by one (see below).

When step type=agent and no skill_ref can be matched**:

**Claude Code's AskUserQuestion hard constraint**: native Claude Code's AskUserQuestion requires options to have **at least 2 items** and does not support a pure-text-input popup (passing options: [] is rejected with Invalid tool parameters).
This skill asks with a **two-level menu**: the first round asks the implementation method, the second round (only when "reuse an existing skill" is chosen) lists candidate skills for the user to pick the specific one. One AskUserQuestion per round; wait for the user's answer before asking the next.

**Note**: The "AskUserQuestion pure-text input (without an options list)" written in codearts-flow-compose is the codearts engine's own runtime, which has its own AskUserQuestion implementation and is not the same as native Claude Code's AskUserQuestion. This skill runs under native Claude Code and must obey the native constraint (>=2 options).

**First-level menu: ask how to implement the security scan phase (option-style, 4 items)**

First scan the engine skills directory, find built-in skills whose responsibility relates to "security/vulnerability/dependency check" (read each candidate SKILL.md's description to judge relevance), and note the candidate list for later (used in the second level).

Then AskUserQuestion:
```
AskUserQuestion(
  question: "The security scan phase has no exact built-in skill match. How do you want to implement this phase?",
  options: [
    { label: "Reuse an existing skill", description: "Pick one from the engine's security/check-related skills to use (recommended)" },
    { label: "I have an external skill, provide the path", description: "After selecting this, send the full SKILL.md path of your security scan skill directly in the conversation; I will read and confirm it before referencing" },
    { label: "Switch to the code type", description: "Set step type to code and run the scan command directly (npm audit / trivy / semgrep); no skill needed. Focuses on automatic dependency vulnerability/CVE scanning" },
    { label: "Switch to the http type", description: "Set step type to http and call an external security scanning platform API (e.g. SCA platform/security center)" }
  ]
)
```

The first-level menu **does not directly list specific skill names**; it only lists the "reuse an existing skill" action. The menu stays clean and the semantics are clear.

**Second-level menu: only when the user chose "reuse an existing skill"**

List the relevant built-in skills found in the first-level scan as clickable options (label = skill name, description = actual responsibility), letting the user pick the specific one. Add a final fallback item "None of them fit, switch to another method" (choosing it returns to the first level to re-pick code/http/external).

Option example (assuming code-reviewer and codecheck-for-cleancode were found):
```
AskUserQuestion(
  question: "Here are the security/check-related skills in the engine; which one do you want to reuse?",
  options: [
    { label: "code-reviewer", description: "Code-level security risk review (injection vulnerabilities/memory safety/concurrency issues), focusing on code logic layer security analysis" },
    { label: "codecheck-for-cleancode", description: "Huawei CodeCheck, code cleanliness check, partially covers security" },
    { label: "None of them fit, switch to another method", description: "Return to the previous level and switch to the code/http type or provide an external skill path" }
  ]
)
```

**Second-level menu design principles**:
- First N items: the relevant built-in skills found (clickable, most convenient).
- Last item: "None of them fit, switch to another method" — choosing it returns to the first level.
- If only 1 relevant skill is found, still make up >=2 items (add the fallback item).
- If no relevant skill is found at all, skip the second level and directly tell the user "No relevant skill in the engine", then return to the first level (at which point the first level removes the "reuse an existing skill" option, leaving only code/http/external).

**Handling of each branch**:
- **The user picked a built-in skill**: verify the skill exists in the engine and reference its name as skill_ref.
- **The user picked the code type**: then use AskUserQuestion (option-style) to ask for the specific command, with common commands as options (npm audit / trivy fs . / semgrep scan .), plus the fallback item "custom command, I'll send it in the conversation"; after the user picks the fallback, they send the command in the conversation.
- **The user picked the http type**: likewise ask for the API endpoint in option-style.
- **The user picked "I have an external skill"**: tell the user "Please send the full path of the SKILL.md directly in the chat below"; after Codex receives the path: verify the file exists -> read the frontmatter name field to confirm the responsibility -> reference it. If the path does not exist, tell the user and ask again.
- **The user picked "None of them fit, switch to another method"**: return to the first level to re-pick.

**Core principles**:
- **Native Claude Code's AskUserQuestion does not support pure-text input**; it must have >=2 options. All "ask" actions use option-style popups, which can be multi-level.
- **Free text (paths/commands) can only be input via normal conversation**: after the user chooses "I have an external skill", they send the path directly in the conversation. Do not try to collect free text with a popup.
- **Click when you can**: list relevant built-in skills as options; the user just clicks, which is more convenient than typing a path.
- **Two-level menu**: the first level asks "how to do it" (reuse/code/http/external), the second level (only when reusing) asks "which skill to use". Do not dump specific skills directly at the first level.
- **A fallback item always exists**: the second level has "None of them fit, switch to another method", and the first level has "I have an external skill, provide the path".

**Strictly forbidden**:
- Do not list irrelevant skills in the engine as options. Only list those related to the phase's responsibility (judge by reading the description).
- Do not offer a "create a custom skill" option.
- Do not pass options: [] (it will be rejected by native Claude Code).
- Do not require the user to type in the popup (not natively supported); free text goes through normal conversation.
- Do not put specific skill names directly at the first-level menu (use the "reuse an existing skill" action instead, and list specific ones at the second level).

**The confirmation step must show each step's skill_ref**: even for built-in skills that were auto-matched, list each step's bound skill at the final confirmation, so the user knows and has a chance to say "change this one".

### flow_type (derivable)

| Phase nature | Derived flow_type | Basis |
|---------|--------------|------|
| Phases needing human judgement (inspection/review/merge) | ask_confirm | Needs human gatekeeping |
| Automated phases (scan/check/test) | auto_continue | Just run to completion automatically |
| Development/design | ask_confirm | Baseline default |

### Product directory prefix and variable name (read dynamically from the baseline, not hardcoded)

Different workflows have different product directories and variable names:

| Workflow | Variable name | Product directory prefix |
|--------|--------|------------|
| requirement-dev | `change_name` | `codespec/changes/{{variables.change_name}}/` |
| bug-fix | `issue_number` | `.bugfix/{{variables.issue_number}}/` |

**The orchestrator must not hardcode `codespec/changes/{change_name}/`.** It must read dynamically from the baseline template (workflow.yaml):

1. Read the baseline's `variables` section and take the first (or main) variable's name -> determine the variable name (like `change_name` or `issue_number`).
2. Read the `path` of any phase's gate/verify in the baseline and extract the directory prefix (like `codespec/changes/{{variables.change_name}}/` or `.bugfix/{{variables.issue_number}}/`).
3. For all subsequent gate/verify `path`s, use this prefix + filename.

### gate (derivable)

gate = the **main product file existence check** of the phase the new phase is inserted after; the path uses the baseline product directory prefix:

| Insertion anchor | gate derivation |
|---------|----------|
| After requirement | proposal.md exists (prefix + proposal.md) |
| After design | delta-design.md exists |
| After development | tasks.md exists |
| After code-check | code-check-report.md exists |
| After review | review-report.md exists |
| After testing | validation-result.yaml exists |
| At the very start of the flow | No gate |
| After a parallel group | wait_for that group |

### verify (derivable)

verify is derived from the product + phase nature; the path uses the baseline product directory prefix:

| Phase nature | verify derivation |
|---------|------------|
| Report type | product_exists + content_rule (keyword inferred from the filename/phase name) |
| Test type | product_exists + content_rule (contains "result" or "pass") |
| Code type | product_exists |
| Document type | product_exists + content_rule (title keyword) |

Keyword inference: `security-report.md` -> "scan results"; `validation-result.yaml` -> "result". If it cannot be derived, use the minimal verify (product_exists) and mark "can be strengthened" at confirmation.

### External skill artifact handling (key)

An external skill's artifacts may be outside the project directory (e.g. TestAgent's artifacts are under its installation directory). After the orchestrator reads the skill's SKILL.md, handle it per these rules:

**Step 1: Determine the artifact location**

Read the skill's SKILL.md and find the artifact path:
- The artifact path is under the baseline product directory prefix (like `codespec/changes/{change_name}/xxx.md`) -> normal; use product_exists directly.
- The artifact path is outside the project directory (like `.bugfix/.../test_case.md`, the TestAgent installation directory, an external database) -> artifact collection is needed.
- The skill does not declare an artifact path but has a validation script (like check_design_output.py) -> the artifact is external; artifact collection is needed.
- The skill declares neither an artifact nor a validation script -> the skill is incomplete; tell the user.

**Step 2: When the artifact is external, automatically add a collection step**

The orchestrator automatically adds an artifact collection step within that phase, copying the external artifact into the baseline product directory:

```yaml
steps:
  # Step 1: run the user's skill
  - id: test-design-run
    type: agent
    skill_ref: testagent-codearts
    verify:
      - type: command
        cmd: "python scripts/check_design_output.py --requirement-id {{ticket_no}} --wait 1800"
        expect_exit: 0
    outputs:
      artifact_path: string    # the actual path of the skill's output artifact

  # Step 2: the artifact collection automatically generated by the orchestrator (the user doesn't write this)
  - id: collect-artifact
    type: code
    code: |
      const fs = require('fs');
      const path = require('path');
      const src = inputs.artifact_path;
      const dst = path.join('{product-directory-prefix}', 'test_case.md');
      fs.copyFileSync(src, dst);
    inputs:
      artifact_path: "{{test-design-run.output.artifact_path}}"
    verify:
      - type: product_exists
        path: "{product-directory-prefix}test_case.md"
```

**Collection step rules**:
- type: code, directly execute the copy command.
- Source path: read from the previous step skill's output (the actual path of the artifact output after the skill executes).
- Target path: baseline product directory prefix + filename (extract the filename from the skill's SKILL.md output section).
- verify: product_exists checks that the copied file exists.
- After collection, the artifact is in the project directory and can be committed to the code repository; downstream phases can depend on it via product_exists.

**Why the collection step is needed**:
- An external skill's artifacts are project assets and ultimately need to be committed to the code repository.
- Without collection, the artifacts are in an external directory and are lost when changing machines/reinstalling the app.
- Downstream phases depend on the artifacts; if they are not in the project directory, gate/verify won't match.

### parallel_group / wait_for (derivable)

**Core principle: do not split existing phases**. Dynamic orchestration only allows add/replace/remove, not splitting.

When the user says "parallel", do not split a phase; instead:

1. **Newly added phases can run in parallel** — e.g. if the user adds security-scan, and its responsibility is complementary to the existing code-check, they can be put in the same `parallel_group` (like quality_gates); the two run in parallel, and downstream uses `wait_for: [quality_gates]`.
2. **Parallelism of existing phases is left to the step layer** — set `mode: concurrent` / `mode: magentic`, etc. on the step, letting the skill handle concurrency internally, without changing the phase structure or product filenames.
3. **Multiple new phases can run in parallel** — e.g. adding "performance test" and "security scan" at the same time; they don't depend on each other and can go in the same parallel_group.

**Why not split existing phases**:
- Built-in skills (especially codearts-flow-development) hardcode product filenames (tasks.md / validation-result.yaml); splitting a phase and renaming it causes the skill's output to not match the filenames that verify checks, breaking the product chain.
- The skill has its own subagent concurrency mechanism (codearts-flow-development Step 2.2); splitting a phase reinvents the wheel and breaks it.
- After splitting, if the two phases share the same general skill, there is no real division of labor; if they switch to specialized skills, those skills are not development orchestrators and cannot handle task breakdown and product generation.

**wait_for derivation**:

| Scenario | wait_for |
|------|----------|
| A new phase must run after a parallel group | `wait_for: [group-name]` |
| A new phase runs in parallel with existing phases | Same `parallel_group`; downstream waits_for that group |
| Existing phases run serially (default) | No parallel_group; depend on upstream products in order |

### Replace Operation Derivation Rules

When the user wants to replace a phase's skill (e.g. "swap code-check for sonar" "replace review with code-reviewer"), you cannot change only skill_ref; you must change all affected fields in tandem.

**Derivation steps**:

1. **Determine the replacement target** — the user said which phase to replace and with which skill. If unclear, ask via AskUserQuestion.
2. **Read the new skill's SKILL.md** — extract: product filename, product path, responsibility description, verify rules (if any).
3. **Compare the old skill and new skill field by field**, and derive which fields need changing:

| Field | How to change | Basis |
|------|--------|------|
| skill_ref | Change to the new skill's name | User-specified |
| products | Read the new skill's output section; change if the product filename differs | Read from the new skill's SKILL.md |
| verify | Read the new skill's verify section (if any); otherwise re-derive from the new product filename + phase nature | Read from the new skill's SKILL.md + derivation |
| flow_type | Read the new skill's nature: automated tool -> auto_continue, needs human judgement -> ask_confirm | Derivation |
| gate | Usually unchanged (still checks the upstream product), but change in tandem if the upstream product changed due to the replacement | Derivation |
| loop | If the new skill is development-type, keep the baseline loop; otherwise remove it | Derivation |

4. **Check the downstream dependency chain** — see "Dependency Chain Repair" below.
5. **Confirm** — show the before/after field comparison to the user and confirm via AskUserQuestion.

**Example**: The user says "swap code-check for sonar"
- Old skill: codearts-flow-code-check, product code-check-report.md, verify checks "check results"
- New skill: sonar (hypothetical), product sonar-report.md, verify checks "quality gate"
- Changes: skill_ref -> sonar, products -> sonar-report.md, verify -> contains "quality gate"
- The downstream review's gate originally checked code-check-report.md -> change to check sonar-report.md

### Remove Operation Derivation Rules

When the user wants to remove a phase (e.g. "no testing needed" "skip review"), you cannot just delete the phase; you must repair the dependency chain.

**Derivation steps**:

1. **Determine the removal target** — the user said which phase to remove. If unclear, ask via AskUserQuestion.
2. **Determine the removal method**:

| Scenario | Method | Description |
|------|------|------|
| The user explicitly says "don't want this phase" | **Direct removal** | Delete this phase from phases |
| The user says "sometimes needed, sometimes not" | **Set condition** | Keep the phase, add `condition: "{{variables.xxx}} == 'value'"`, and skip at runtime by variable |

3. **Check and repair the dependency chain** — see "Dependency Chain Repair" below.
4. **Confirm** — show the removal + dependency chain repair result to the user and confirm via AskUserQuestion.

### Dependency Chain Repair (must be done after remove/replace)

After removing or replacing a phase, its **downstream phases' gates** may still reference the old phase's product, causing the gate to never pass. You must repair it.

**Repair steps**:

1. **Find all downstream of the changed phase** — iterate over all phases; whoever's gate references the changed phase's product file is a downstream.
2. **Repair case by case**:

| Operation | How to change the downstream gate | Example |
|------|----------------|------|
| Remove a phase | Change the downstream gate to check the **removed phase's upstream** product | Remove testing; archive's gate originally checked validation-result.yaml -> change to check review-report.md (the product of review, testing's upstream) |
| Replace a phase's skill | Change the downstream gate to check the **new skill's product filename** | code-check swapped for sonar; review's gate originally checked code-check-report.md -> change to check sonar-report.md |
| Replace a phase's skill (product filename unchanged) | The downstream gate does not need changing | code-check swapped for another skill that also produces code-check-report.md |

3. **Repair each downstream gate one by one** — replace the old product filename in the downstream gates with the new product filename (replace scenario), or with the upstream product filename (remove scenario).
4. **Check loop's break_on** — if the removed/replaced phase's product is referenced by some loop's break_on, change it in tandem too.
5. **Record all repairs** — record in orchestration-plan.md: which downstream phase was changed, what the gate changed from checking to checking, and why.

**Example 1**: remove testing
- archive's gate originally checked `validation-result.yaml` (testing's product)
- testing's upstream is review, whose product is `review-report.md`
- Repair: archive's gate changed to check `review-report.md`

**Example 2**: code-check's skill swapped for sonar (product sonar-report.md)
- review's gate originally checked `code-check-report.md`
- Repair: review's gate changed to check `sonar-report.md`

**Strictly forbidden**:
- Do not ignore the downstream gates after removing/replacing a phase; this will stall the flow.
- Do not only change the removed phase itself; the downstream dependency chain must be checked across the whole chain.

### dispatch_mode / multi-agent mode (partially derivable)

| Signal | Derived mode |
|------|---------|
| The user mentions "manager assigns/auto-splits tasks" | Magentic |
| The user mentions "multi-party discussion/review together" | GroupChat |
| The user mentions "route by type/triage" | Handoff |
| Multiple modules in parallel | Concurrent |
| No multi-agent mentioned | inline (default) |

Once the mode is determined, the agents pool and steps are also automatically built per the DSL specification.

### loop (derivable)

| Phase | Derived loop |
|------|----------|
| development | Keep the baseline loop (max_iterations=3, break_on result: pass) |
| Other phases | No loop by default |
| User requests adjustment | Change per the user's request |

### Variables (runtime variables, not filled during orchestration)

The baseline template's `variables` section defines runtime variables (like requirement-dev's `change_name` and bug-fix's `issue_number`). **No specific value needs to be specified at orchestration design time**; the engine/user injects them at runtime. Just keep the variable placeholder (like `{{variables.change_name}}` or `{{variables.issue_number}}`) in the orchestration artifact.

The variable name and product directory prefix are both read dynamically from the baseline template, not hardcoded.

## Confirmation Step (mandatory)

Codex shows the **complete orchestration result** to the user:
- All phases' id, insertion position, products, gate, verify, flow_type, skill_ref, parallel, loop
- Each field is labeled: user-specified / Codex-derived (basis)
- Explicitly ask: "Is the above correct? Any adjustments needed?"
- Only write the YAML after the user confirms or modifies

## Orchestration Decision Log

`orchestration-plan.md` records: the user's original words, each decision (what was added/removed/changed, why, derivation basis), and user-specified vs. derived.
