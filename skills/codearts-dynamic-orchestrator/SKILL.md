---
name: codearts-dynamic-orchestrator
description: >-
  Dynamically orchestrate codearts-flow standard workflows (requirement-dev,
  bug-fix, etc.) through conversation. Customize the phase baseline
  (requirement, design, development, code-check, review, testing, archive, mr)
  by adding, replacing, or removing phases -- never split existing ones.
  Use when the user wants to add custom stages, parallelize development,
  introduce multi-agent execution, or trim phases. The skill asks only what
  it cannot infer (gate/verify/products), then writes a complete reusable
  QWP package. Triggers: dynamic orchestration / phase trimming / parallel development / multi-agent /
  orchestration workflow / add phase / custom flow / hotfix flow / customize workflow /
  derive orchestration.
---


# Dynamic Orchestrator

Help the user dynamically orchestrate the requirement-dev workflow through
**conversation**. The user states a rough intent in natural language; you
analyze it, recommend where/how to adjust, ask about anything unclear (especially
gate/verify/products), then write a valid `orchestration.yaml` directly.

## Resources

- `assets/requirement-dev-base.yaml` -- OFFLINE fallback for requirement-dev baseline only. Normally, read the base template DYNAMICALLY from the engine directory (see below).
- **Engine directory discovery** (DYNAMIC, do NOT hardcode username or version):
  1. Get user home: Windows use `$env:USERPROFILE` (PowerShell) or `%USERPROFILE%` (cmd); macOS/Linux use `$HOME`. **Do NOT use `~`** (unreliable on Windows bash).
  2. Engine plugins dir: `{home}/.cac/plugins/cache/aimarket/codearts-halo-engine/`.
  3. Scan all version subdirs, pick the latest (last when sorted).
  4. Engine root: `{home}/.cac/plugins/cache/aimarket/codearts-halo-engine/{latest_version}/`.
  5. Base template: `{engine_root}/workflow/{workflow_name}/workflow.yaml` (e.g. `bug-fix`, `requirement-dev`, `dev-test`).
  6. Skills: `{engine_root}/skills/{skill_name}/SKILL.md`.
  If the user says "based on XX workflow", read `{engine_root}/workflow/XX/workflow.yaml`. If not found, ask the user for the path. If the user doesn't specify a workflow, default to `requirement-dev`.
- `references/engine-discovery.md` -- how to dynamically find the engine directory and base template (read FIRST, before any orchestration).
- `references/add-rules.md` -- rules for ADD operations: skill-first overlap analysis, insertion point, products, skill_ref, gate/verify, external skill artifact handling.
- `references/replace-remove-rules.md` -- rules for REPLACE and REMOVE operations: field changes + downstream dependency chain repair.
- `references/common-rules.md` -- interaction model, multi-phase processing, flow_type, parallel_group, loop, variables, confirmation, decision log.
- `references/dsl-reference.md` -- DSL v1 field cheat-sheet for writing valid YAML.
- `references/codex-execution-guide.md` -- how to execute the orchestration yourself when no Halo Engine.
- `scripts/validate_orchestration.py` -- validate the YAML you wrote against DSL v1 rules.

## Procedure

### Step 1 -- Understand the request

Listen to the user's natural-language intent. Classify it into one of three
allowed operations: **add** / **replace** / **remove** (or a combination). Dynamic
orchestration does NOT split existing phases -- only add, replace, or remove.
Read the relevant rule files: `references/engine-discovery.md` (first), then `references/add-rules.md` (for add) or `references/replace-remove-rules.md` (for replace/remove), plus `references/common-rules.md`.

**Multiple phases**: if the user requests multiple phases (e.g. "add security
scan and performance test"), process them **one at a time, sequentially**. Each
phase must fully complete its flow (skill -> overlap -> insertion point ->
fields) before starting the next. The Nth phase's overlap analysis is based on
the flow AFTER the first N-1 phases have been confirmed inserted. After each
phase, briefly tell the user "XX done, next processing YY". See
`references/common-rules.md` multi-phase section.

### Step 2 -- Determine skill FIRST, then overlap analysis, then insertion point

For **add-phase** requests, the order is critical: you cannot do overlap analysis
without knowing which skill the phase will use, because the skill determines the
phase's actual responsibility. "Security audit" is just a name -- its real duty depends
on whether it uses code-reviewer (memory/injection/concurrency) or a custom
dependency-scan skill (CVE/dependency vulnerabilities). Different skills ->
different responsibilities -> different overlap results.

**Do these in strict order:**

#### 2.1 Ask what skill to use (FIRST, before anything else)

Ask the user via AskUserQuestion (two-level menu, native Claude Code >=2 options):

**First level -- ask HOW to implement the phase (4 options)**:
First scan ALL skill search directories (engine + cac + claude + codex user skills, see engine-discovery.md) for skills whose responsibility relates
to the new phase (read each candidate SKILL.md description). Then:
```
AskUserQuestion(
  question: "How do you want to implement the security audit phase?",
  options: [
    { label: "Reuse an existing skill", description: "Pick one from the engine's security/audit-related skills to use (recommended)" },
    { label: "I have an external skill, provide the path", description: "After selecting this, send the full SKILL.md path directly in the conversation" },
    { label: "Switch to the code type", description: "Set step type to code and run the scan command directly" },
    { label: "Switch to the http type", description: "Set step type to http and call an external security scanning platform API" }
  ]
)
```

**Second level -- only if "Reuse an existing skill"**:
List relevant built-in skills as clickable options + "None of them fit, switch to another method".
If zero relevant skills, skip level 2, return to level 1.

**CRITICAL -- native Claude Code constraints**:
- REQUIRES >= 2 options. `options: []` is REJECTED (Invalid tool parameters).
- NO pure-text-input mode. Free text goes via normal chat after user picks
  "I have an external skill, provide the path".
- NEVER offer "create a custom skill" as an option.
- NEVER list irrelevant engine skills.
- NEVER put concrete skill names at level 1.

**After skill is determined**: read the chosen skill's SKILL.md to get its
actual responsibility (description + body). This responsibility is what you use
for overlap analysis -- NOT the phase name.

**Skill copy rule (CRITICAL)**: if the chosen skill comes from a USER directory
(`.claude/skills/`, `.cac/skills/`, `.codex/skills/`) or an external path
(user-provided), you MUST copy the entire skill directory to the engine's
latest-version `skills/` directory AND into the QWP package `skills/` directory.
Engine built-in skills (codearts-flow-*) do NOT need copying. The engine version
is dynamic (use the latest discovered version, not a hardcoded number). See
`references/add-rules.md` skill-copy-rule section.

#### 2.2 Overlap analysis (using the SKILL's actual responsibility, not the phase name)

Now that you know the skill, read existing phase skills' SKILL.md and compare
responsibilities. Apply the decision matrix:
- **Identical** (existing skill fully covers) -> strategy: **ABANDON** or
  **REPLACE**. Ask user via AskUserQuestion: abandon or replace.
- **Partial overlap** -> strategy: **MERGE** / **INDEPENDENT INSERT** / **REPLACE**.
  - Merge: fold the skill into the existing phase to enhance it (no new phase).
  - Independent insert: new phase at a different position/timing, each with different focus.
  - Replace: swap the existing phase skill_ref with the new skill, changing what that phase does.
  Ask user via AskUserQuestion which. Do NOT suggest "parallel".
- **Complementary** -> strategy: **INSERT**. Proceed to insertion-point.
- **Reuse-skill overlap check** -- also check whether the chosen skill overlaps
  with any existing phase skill. If overlap, offer merge vs independent.

#### 2.3 Derive insertion point + confirm with user (PER PHASE)

Derive insertion point from the skill's responsibility + phase nature. Then
**immediately confirm with user via AskUserQuestion** -- do NOT wait for final
overall confirmation.

**CRITICAL: use plain language, NOT phase names.** The user may not know the
workflow's phases. Do NOT ask "place it after root cause localization or before patch generation" -- the user won't
understand. Instead, explain WHY in plain language:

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

- First option = AI recommended, with plain-language reason.
- Second option = one alternative, also in plain language.
- Third option = "I'm not sure, you decide" fallback for users who don't know.
- Do NOT use phase names (like "after root cause localization" "before patch generation") as option labels.
  Use plain terms like "before the fix" "after the fix". NEVER include "parallel" as an option
  here -- insertion-point confirmation only asks WHERE, not HOW. Options are
  always exactly 3: agree (recommended) / alternative position / not sure.
- If user picks "Agree" or "I'm not sure" -> use AI recommended position.
- If user picks alternative -> use user's choice.
- If user adds multiple phases, ask each one's position individually.

**Why skill-first**: the phase name "Security audit" tells you nothing about actual
responsibility. Only the skill knows whether it does dependency scanning (no
overlap with review) or code-level security review (overlap with review).
Overlap analysis without the skill is guessing -- and wrong guesses lead to
wrong merge/abandon/insert decisions.

### Step 3 -- Derive remaining fields + ask un-derivable

After skill + overlap + insertion point are all confirmed, derive remaining:

- **agent / agent_ref** -- read the base template's steps: if they have an `agent`
  field (e.g. bug-fix does, requirement-dev does not), the new phase's step MUST
  also include `agent: <same-name>`. Then sync TWO places: (a) the `agents`
  section in workflow.yaml -- add the new skill to that agent's `skills` list if
  not already there; (b) the agent definition file (`agent_ref: ./agents/xxx.md`)
  -- sync its skills list too. If the base has no `agent` field, skip this. See
  `references/add-rules.md` agent/agent_ref section.
- **Products** -- from phase type + skill's declared outputs (read SKILL.md).
- **flow_type** -- from phase nature (automated -> auto_continue, human-judgement -> ask_confirm).
- **Product dir prefix + variable name** -- DYNAMICALLY read from the base template's `variables` section and gate/verify paths. Do NOT hardcode `codespec/changes/{change_name}/`. Different baselines use different dirs (requirement-dev: `codespec/changes/{{variables.change_name}}/`, bug-fix: `.bugfix/{{variables.issue_number}}/`). See `references/engine-discovery.md` product-dir section.
- **gate** -- from insertion point (upstream product exists check), using the base template's product dir prefix.
- **verify** -- from products + phase nature (report -> product_exists + content_rule), using the base template's product dir prefix. If the skill has its own verify section in SKILL.md, use that.
- **External skill artifact handling** -- when an external skill's artifacts live OUTSIDE the product dir, automatically add a `type: code` collect step. See `references/add-rules.md` external-skill-artifact section.
- **parallel_group / wait_for** -- only for NEW phases. **NEVER split an existing phase**. For parallelism within an existing phase, set `mode: concurrent`. See `references/common-rules.md` parallel section.
- **dispatch_mode / agents / steps** -- from multi-agent signals.
- **loop** -- keep baseline for development, none for others.
- **condition** -- for phases to trim.

Then ask about any remaining un-derivable fields, one at a time via AskUserQuestion.

Note: `change_name` / `issue_number` is a runtime variable, NOT filled at design
time. For pure removal (no new phases), usually nothing needs asking.

### Step 3b -- Handle replace / remove operations

For **replace** requests (e.g. "replace code-check with sonar"):

1. Read the new skill SKILL.md -- extract products, verify rules, flow_type.
2. Compare old skill vs new skill field by field (skill_ref, products, verify,
   flow_type, gate, loop). Derive which fields change.
3. **MUST check downstream dependency chain** -- find all phases whose gate
   references the old phase's product filename. Update their gate to reference
   the new product filename. See `references/replace-remove-rules.md` dependency-chain-repair section.
4. Show before/after comparison to user via AskUserQuestion for confirmation.

For **remove** requests (e.g. "no testing needed"):

1. Determine removal method: direct removal (delete phase) vs condition
   (keep phase, add condition to skip at runtime). Ask user if unclear.
2. **MUST fix downstream dependency chain** -- for each phase whose gate
   references the removed phase's product, change the gate to reference the
   removed phase's UPSTREAM product instead. Example: remove testing -> archive
   gate changes from `validation-result.yaml` to `review-report.md`.
3. Check loop break_on references -- if any loop breaks on the removed phase's
   product, update it too.
4. Show the removal + all dependency repairs to user via AskUserQuestion.

**CRITICAL -- never leave broken dependencies**:
- After replace or remove, ALWAYS scan ALL phases for gates that reference
  the changed/removed product filename.
- Fix every one. A single broken gate stalls the entire workflow.
- Record all repairs in orchestration-plan.md.

### Step 4 -- Confirm with user via AskUserQuestion

Use the **AskUserQuestion** tool for each confirmation. Do NOT dump all
questions as plain text. Ask one question per turn via AskUserQuestion, wait
for the answer, then ask the next.

**Flow**:

1. First, briefly show what you derived (a short summary).
2. Use AskUserQuestion to ask the first question (e.g. "Which tool should the security scan use?"
   with options: npm audit / trivy / sonarqube / custom script).
3. After the user answers, incorporate it, then AskUserQuestion for the next.
4. After all questions answered, use AskUserQuestion for final confirmation:
   "Is the plan correct? I'll start generating."
5. Only after user confirms, proceed to Step 5.

**Rules**:
- Always use AskUserQuestion tool, never plain text questions.
- One question per turn.
- Only ask about things you truly could not derive.
- If nothing to ask, go straight to final confirmation via AskUserQuestion.

### Step 5 -- Generate the QWP package

After confirmation, produce a **complete reusable QWP package** directly into
the engine's workflow directory: `{engine_root}/workflow/{orchestration-name}/`.
You already discovered `{engine_root}` in Step 1 (dynamic engine discovery). The
result is a reusable, installable template, not a per-change instance.

**CRITICAL: start by copying the ENTIRE base package directory** from
`{engine_root}/workflow/{base_workflow_name}/` to
`{engine_root}/workflow/{orchestration-name}/`, then apply changes on top. Do
NOT generate only workflow.yaml + skills from scratch -- you will miss
validation/commands/agents/templates and the package won't run.

Generate/update these files in the new package directory:

- `workflow.yaml` -- main orchestration (DSL v1.1, `phases` top-level, gate/verify
  on Step layer). Start from the base workflow.yaml and apply changes.
  Keep runtime variables (e.g. `{{variables.change_name}}`) as placeholders.
- `codeagent-extension.json` -- package manifest with `name`, `version`,
  `workflow: "workflow.yaml"`, and `triggers`/`capabilities` if applicable.
- `README.md` -- brief description of the workflow, its phases, and triggers.
- `validation/` -- **copy ALL validation scripts from the base package**. If new
  phases use `type: command` gate/verify, create the corresponding script here.
- `agents/` -- **copy ALL agent definitions from the base package** (e.g.
  bug-fix.md). If orchestration changed agent config (e.g. swapped skills),
  update the file.
- `commands/` -- **copy ALL commands from the base package**.
- `templates/` -- **copy ALL templates from the base package**.
- `subagents/` -- **copy from base package** if it exists.
- `install.js` -- **copy from base package** (or use standard template).

Also write `orchestration-plan.md` in the package directory recording:
- the user's original request (their words),
- each decision (what was added/removed/changed, why, derivation basis),
- user-specified vs. derived.

Follow `references/dsl-reference.md` and the QWP package definition for valid
structure.

### Step 6 -- Validate, install skills, and deliver

#### 6.1 Validate

Run:
```
python <skill_dir>/scripts/validate_orchestration.py {engine_root}/workflow/{orchestration-name}/workflow.yaml
```
If validation fails, fix and re-run until exit 0.

#### 6.2 Copy skills to engine skills directory

If the package contains a `skills/` subdirectory, copy each skill into the
engine's root skills directory: `{engine_root}/skills/`.

- For each skill in `skills/`:
  - If `{engine_root}/skills/{skill_name}/` does NOT exist → copy directly.
  - If it already exists → compare versions (from SKILL.md frontmatter). Higher
    version overwrites lower; equal or lower is skipped.
- Engine built-in skills (codearts-flow-*) do NOT need copying.

This is the same engine `{engine_root}` discovered in Step 1. Do NOT hardcode
the version number or username -- use the dynamically discovered path.

#### 6.3 Deliver

Tell the user the package is installed and ready:
- Package location: `{engine_root}/workflow/{orchestration-name}/`
- Skills merged into: `{engine_root}/skills/`
- Run with: `/codearts-halo-engine-run <ticket-number or description>`
  (engine auto-matches by ticket prefix/keywords, or use
  `--workflow-type {orchestration-name}` to force)

> ⚠️ Package commands (e.g. `/fix-issue`) call the agent directly WITHOUT engine
> orchestration (no gate/verify/loop). Only the engine run command executes
> phases with full gate/verify/loop per workflow.yaml.
## Key principles

- **Conversational, not CLI**: the user speaks intent, not flags. Never tell the user to run scripts with parameters.
- **Draft everything you can**: derive ALL fields (products, insertion, skill_ref, flow_type, gate, verify, parallel, loop, dispatch_mode) from the request per the rules. Do not push derivable work onto the user.
- **Ask only the un-derivable**: if a field cannot be derived (e.g. change_name, a custom skill name, ambiguous scope), ask in one batch with options. Otherwise do not ask, show it in confirmation instead.
- **Confirm before writing**: show the complete result (all fields, each marked user-specified or derived-with-basis) and get explicit confirmation before writing YAML.
- **One batch of questions**: when you must ask, consolidate into a single round with recommended options.
- **Traceable decisions**: every change recorded in orchestration-plan.md with rationale and derivation basis.
- **Never edit the base template**: always derive into a new `workflows/{orchestration-name}/` QWP package. The result is a reusable, installable template, not a per-change instance.
- `codearts-flow-*` are built-in skills; custom skill names need user confirmation.
