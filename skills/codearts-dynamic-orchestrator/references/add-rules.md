# Add-Phase Derivation Rules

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
| Essentially the same | The existing skill's responsibility already fully covers the new phase | **Abandon the addition** | Tell the user "XX phase already covers this responsibility". If the user insists, offer the **replace** option |
| Partial overlap | There is intersection but different emphasis | **Independent insert** / **Merge** / **Replace** | See the strategy option description templates below |
| Complementary, no overlap | Completely different responsibilities | **Insert** | Normally insert a new phase |

**Strategy option description templates (the AskUserQuestion options description must be short, one sentence, understandable at a glance)**:

- Independent insert: `Add a new phase that does its own thing alongside the existing phases`
- Merge: `Don't add a new phase; the existing phase runs one more skill`
- Replace: `The existing phase switches to the new skill, changing its responsibility`
- Abandon the addition: `The existing phase already covers this responsibility; do not add`
- Insert: `No overlap with existing phases; insert normally`

5. **The strategy must be clearly communicated to the user** — after drawing the conclusion, use AskUserQuestion to let the user confirm the strategy. **The option description must be short, one sentence, understandable at a glance; no long explanations**:

   - Abandon the addition (essentially the same):
     ```
     options: [
       { label: "Abandon the addition", description: "The existing phase already covers this responsibility; do not add" },
       { label: "Replace the existing phase", description: "The existing phase switches to the new skill, changing its responsibility" }
     ]
     ```
   - Partial overlap (give three options):
     ```
     options: [
       { label: "Independent insert", description: "Add a new phase that does its own thing alongside the existing phases" },
       { label: "Merge into the existing phase", description: "Don't add a new phase; the existing phase runs one more skill" },
       { label: "Replace the existing phase", description: "The existing phase switches to the new skill, changing its responsibility" }
     ]
     ```
   - Complementary, no overlap (confirm directly):
     ```
     options: [
       { label: "Confirm insert", description: "No overlap with existing phases; insert normally" }
     ]
     ```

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

### Insertion Point (AI-derived, simple confirmation)

The insertion point is derived by the AI based on the phase's nature. **The user may not know the workflow's specific phases, so do not ask the user with phase names; use plain language.**

**Derivation rules**:

| New phase nature | Derived position | Basis |
|-----------|---------|------|
| Security scan/static analysis | After development, parallel with code-check (if complementary) | Can only scan after code is produced |
| Security audit | After root cause localization, before development fix (bug-fix); or after development, before code-check (requirement-dev) | Only after the fix can we check whether the fix introduces new security risks |
| Performance test | After testing or parallel with testing | Test type |
| Architecture review | After design | Can only review after design is produced |
| Document generation | After development | Can only generate after code is done |
| Environment preparation | Before requirement | Prepare the environment first |
| Dependency check | Parallel with code-check | Quality check type |

If the user says "add it after XX", use that directly; otherwise derive from the table.

**Confirmation rules (key — use plain language, not phase names)**:

After deriving the position, confirm via AskUserQuestion. **The question should explain in plain language why it goes here; do not dump phase names for the user to choose a position.** Format:

```
AskUserQuestion(
  question: "I suggest adding the security audit phase 'before the fix', because identifying security risks before the fix lets the patch resolve them together. Agree?",
  options: [
    { label: "Agree", description: "Place it before the fix" },
    { label: "Place it after the fix", description: "Run the security audit after patch generation to check for risks the patch introduces" },
    { label: "I'm not sure, you decide", description: "AI automatically picks the best position based on the scenario" }
  ]
)
```

**Rules**:
- The first option is the AI recommendation, with the reason in plain language (e.g. "only after the fix can we check whether security risks are introduced").
- The second gives an alternative, also explained in plain language (e.g. "place it before the fix").
- The third is the "I'm not sure, you decide" fallback, so users who don't know have a way out.
- **Do not use phase names** (like "after root cause localization" "before patch generation") as option labels; the user may not understand them. Use plain language like "before the fix" "after the fix".
- **Strictly forbidden to include a "parallel" option in insertion-point confirmation**. Insertion-point confirmation only chooses "where", not "how to run". Parallelism is an execution method, not a position; mixing them confuses the user.
- The options are fixed at three: agree (recommended position) / alternative position / I'm not sure. Do not add a fourth.
- If the user picks "Agree" or "I'm not sure" -> use the AI recommended position.
- If the user picks the alternative -> use the user's choice.
- If the user adds multiple phases, confirm each phase's position separately.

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
3. **step type=agent and it does not match a built-in**: first scan all skill search directories (engine + cac + claude + codex, see the "Skill Search Directories" section of engine-discovery.md) for an existing skill. If there is one -> recommend and confirm; if not -> ask the user one by one (see below).

When step type=agent and no skill_ref can be matched**:

**Claude Code's AskUserQuestion hard constraint**: native Claude Code's AskUserQuestion requires options to have **at least 2 items** and does not support a pure-text-input popup (passing options: [] is rejected with Invalid tool parameters).
This skill asks with a **two-level menu**: the first round asks the implementation method, the second round (only when "reuse an existing skill" is chosen) lists candidate skills for the user to pick the specific one. One AskUserQuestion per round; wait for the user's answer before asking the next.

**Note**: The "AskUserQuestion pure-text input (without an options list)" written in codearts-flow-compose is the codearts engine's own runtime, which has its own AskUserQuestion implementation and is not the same as native Claude Code's AskUserQuestion. This skill runs under native Claude Code and must obey the native constraint (>=2 options).

**First-level menu: ask how to implement the security scan phase (option-style, 4 items)**

First scan all skill search directories (engine + cac + claude + codex, see the "Skill Search Directories" section of engine-discovery.md), find skills whose responsibility relates to "security/vulnerability/dependency check" (read each candidate SKILL.md's description to judge relevance), and note the candidate list for later (used in the second level).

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
- **The user picked a skill (reuse)**: verify the skill exists and reference its name as skill_ref. **If the skill comes from a user directory (`.claude/skills/`, `.cac/skills/`, `.codex/skills/`) rather than the engine directory, you must copy it into the engine skills directory** (see "Skill Copy Rule" below).
- **The user picked the code type**: then use AskUserQuestion (option-style) to ask for the specific command, with common commands as options (npm audit / trivy fs . / semgrep scan .), plus the fallback item "custom command, I'll send it in the conversation"; after the user picks the fallback, they send the command in the conversation.
- **The user picked the http type**: likewise ask for the API endpoint in option-style.
- **The user picked "I have an external skill"**: tell the user "Please send the full path of the SKILL.md directly in the chat below"; after Codex receives the path: verify the file exists -> read the frontmatter name field to confirm the responsibility -> reference it. **External skills must also be copied into the engine skills directory** (see "Skill Copy Rule" below). If the path does not exist, tell the user and ask again.
- **The user picked "None of them fit, switch to another method"**: return to the first level to re-pick.

**Skill copy rule (key)**:

When the skill referenced by the orchestration **comes from a user directory** (like `.claude/skills/`, `.cac/skills/`, `.codex/skills/`) or an **external path** (a custom path provided by the user), the engine may not find the skill at execution time. Therefore, **when generating the orchestration artifact, you must copy that skill into the engine skills directory**.

**Copy steps**:

1. **Determine the engine skills directory** — `{engine_root}/skills/` (engine root dynamically discovered, see engine-discovery.md). Note the version number is dynamic; copy into the latest version directory.
   - e.g.: `$env:USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/{latest-version}/skills/{skill-name}/`
2. **Copy the entire skill directory** — copy the source skill's entire directory (including SKILL.md and all subfiles/subdirectories) into the engine skills directory.
   - Source: e.g. `$env:USERPROFILE/.claude/skills/security-scan/`
   - Target: `$env:USERPROFILE/.cac/plugins/cache/aimarket/codearts-halo-engine/{latest-version}/skills/security-scan/`
3. **Also put a copy inside the QWP package** — at the same time, put a copy under the QWP package's `skills/` directory produced by the orchestration, ensuring the package is self-contained.
4. **Record the copy operation** — record in orchestration-plan.md: skill name, source path, where it was copied to, and why.

**When not to copy**:
- The skill is already in the engine directory (like the `codearts-flow-*` built-in skills) -> do not copy.
- The skill uses `type: code` or `type: http` (does not depend on skill files) -> do not copy.

**When you must copy**:
- The skill comes from `.claude/skills/`, `.cac/skills/`, `.codex/skills/` -> must copy.
- The skill comes from an external path provided by the user -> must copy.
- Copy target: under the engine latest-version directory's `skills/` + under the QWP package's `skills/`; put both copies.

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

### agent / agent_ref (derived, independent of skill_ref)

A step has two fields, `agent` and `skill_ref`. **They are independent and do not have to coexist**:

| Baseline | Fields in the step | Description |
|------|-------------|------|
| requirement-dev | Only `skill_ref` | No explicit agent; the engine schedules by default |
| bug-fix (most steps) | `agent` + `skill_ref` | The agent executes and calls the skill to do the specific work |
| bug-fix (code-check/review/mr) | Only `agent`, no `skill_ref` | The logic is written in the agent definition file and does not call an external skill |

**Derivation rules**:

1. **Read the baseline template's steps and see whether there is an `agent` field**:
   - Yes -> the new phase's step must also add `agent`, using the same agent name as in the baseline (like bug-fix)
   - No -> the new phase's step also does not add `agent`; only write `skill_ref`

2. **Whether `skill_ref` exists depends on how the new phase is implemented**:
   - Uses an external skill/engine built-in skill -> the step adds `skill_ref`
   - Logic is written directly in the agent definition file -> the step does not add `skill_ref`
   - Most new phases will have a `skill_ref` (because new logic is usually implemented via a skill, not by changing the agent definition)

3. **If `agent` is added**, you must sync-check the skills list in two places:

   **a. The agents section of workflow.yaml**:
   - Find that agent's definition and see whether its `skills` list contains the new phase's skill (if the step has skill_ref)
   - If not, add it (e.g. add `code-reviewer` to the bug-fix agent's skills list in the agents section)
   - If the step has no skill_ref, the agents section's skills list does not need changing

   **b. The agent definition file (the file agent_ref points to)**:
   - Read the file that `agent_ref: ./agents/bug-fix.md` points to
   - If the step has skill_ref, find the skills list in the file and add the new skill in sync
   - If the step has no skill_ref, no need to change the agent definition file

4. **Scenarios for adding a new agent** (rare):
   - If the new phase needs a brand-new agent (one the baseline doesn't have), add an agent definition in the agents section
   - Also create the `agent/{agent-name}.md` file
   - In the step write `agent: {new-agent-name}` |

**Derivation rules**:

1. **Read the baseline template's steps and see whether there is an `agent` field**:
   - Yes -> the new phase's step must also add `agent`, using the same agent name as in the baseline (like bug-fix)
   - No -> the new phase's step also does not add `agent`; only write `skill_ref`

2. **If `agent` is added**, you must sync-check the skills list in two places:

   **a. The agents section of workflow.yaml**:
   - Find that agent's definition and see whether its `skills` list contains the new phase's skill
   - If not, add it (e.g. add `code-reviewer` to the bug-fix agent's skills list in the agents section)

   **b. The agent definition file (the file agent_ref points to)**:
   - Read the file that `agent_ref: ./agents/bug-fix.md` points to
   - Find the skills list in the file (usually in the frontmatter or the body)
   - Add the new skill in sync, keeping it consistent with the agents section of workflow.yaml

3. **Scenarios for adding a new agent** (rare):
   - If the new phase needs a brand-new agent (one the baseline doesn't have), add an agent definition in the agents section
   - Also create the `agent/{agent-name}.md` file
   - In the step write `agent: {new-agent-name}`

**Example**: Add a security audit phase based on bug-fix, using the code-reviewer skill

The baseline bug-fix step (has agent + skill_ref):
```yaml
- id: generate_patch
  type: agent
  agent: bug-fix                    # <- the baseline has an agent field
  skill_ref: patch-generation
```

The baseline bug-fix step (has agent, no skill_ref):
```yaml
- id: run_code_check
  type: agent
  agent: bug-fix                    # <- has agent
  # no skill_ref; the logic is in agents/bug-fix.md
```

The new security audit step (uses the code-reviewer skill, so it has skill_ref):
```yaml
- id: security-audit-step
  type: agent
  agent: bug-fix                    # <- must add, using the same agent as the baseline
  skill_ref: code-reviewer          # <- uses a skill, so it has skill_ref
```

Sync-update the agents section:
```yaml
agents:
  - name: bug-fix
    agent_ref: ./agents/bug-fix.md
    skills:
      - codebase-structure
      - ... (original skills)
      - code-reviewer               # <- add the new skill
```

Sync-update the skills list in the agents/bug-fix.md file (if the file has a skills declaration).

**Strictly forbidden**:
- Do not write only skill_ref without agent (when the baseline has an agent). The engine may not know which agent to execute with.
- Do not forget to sync the skills list in the agents section and the agent definition file. Inconsistency between the two causes the agent to not know which skills it can use.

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
