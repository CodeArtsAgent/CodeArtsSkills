# Replace and Remove Operation Rules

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

### agent sync (must be checked when replacing/removing a skill)

When replacing or removing a skill, besides changing the step's skill_ref and the downstream gates, also sync-check the agent-related content:

1. **Check whether the step has an `agent` field**:
   - Yes -> continue with the checks below
   - No -> skip (e.g. requirement-dev has no agent field)

2. **Sync the agents section of workflow.yaml**:
   - Replace skill: in the agents section's skills list, replace the old skill name with the new skill name
   - Remove phase: if the removed phase's skill is not used by any other phase, remove it from the agents section's skills list

3. **Sync the agent definition file (the file agent_ref points to)**:
   - Read `agent_ref: ./agents/xxx.md`
   - Find the skills list in the file and make the same additions/removals
   - Keep it consistent with the agents section of workflow.yaml

**Example**: Swap bug-fix's code-check skill for code-reviewer
- step: `skill_ref: codearts-flow-code-check` -> `skill_ref: code-reviewer`
- agents section skills list: `- codearts-flow-code-check` -> `- code-reviewer`
- The skills list in the agents/bug-fix.md file: replace in sync
