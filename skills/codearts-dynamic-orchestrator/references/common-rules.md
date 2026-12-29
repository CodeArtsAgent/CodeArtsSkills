# Common Rules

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
