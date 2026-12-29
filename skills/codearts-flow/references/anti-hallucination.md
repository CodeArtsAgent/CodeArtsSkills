---
version: 1.0.0
last_updated: 2026-06-25
scope: codearts-flow global
---

# Anti-Hallucination Rules (Anti-Hallucination Rules)

> This document defines the codearts-flow global anti-hallucination rules, referenced by RULE-6. Each stage skill appends a domain-specific anti-hallucination checklist at the end.

---

## 1. Artifact existence verification (prohibit "should exist")

| Iron rule | Description |
|------|------|
| AH-01 | Any artifact file must be verified to actually exist via the `Read` or `Glob` tool; do not assume |
| AH-02 | File existence ≠ correct file content; the file must be verified to be non-empty and the format must meet expectations |
| AH-03 | Multiple related artifacts (such as proposal.md + delta-spec.md) must be verified one by one; do not assume in bulk |
| AH-04 | Artifact paths must be derived from state.yaml or the codespec directory structure; do not hard-code guesses |

**Prohibited wording**: "the file should have been generated", "the artifacts are probably in", "it looks like it already exists"

---

## 2. Tool call result verification (prohibit "looks normal")

| Iron rule | Description |
|------|------|
| AH-05 | After an MCP/API tool call returns, the status field of the returned data must be checked; do not judge success solely by HTTP 200 |
| AH-06 | When the returned data is an empty array `[]` or an empty object `{}`, "no data" must be explicitly marked rather than skipped |
| AH-07 | For paginated queries, whether total_count is greater than the current page data amount must be checked to avoid omissions |
| AH-08 | When a tool call fails, the specific error information must be recorded; do not gloss over it with "tool exception" |

**Prohibited wording**: "the tool returned data", "the API looks normal", "the result should be fine"

---

## 3. State consistency verification (prohibit "state should have been updated")

| Iron rule | Description |
|------|------|
| AH-09 | After writing state.yaml, Read it back to verify that key fields have been correctly written |
| AH-10 | After currentPhase is updated, confirm that currentPhaseName is updated in sync |
| AH-11 | After the checkpoint section is written, verify that decision/tasks match expectations |
| AH-12 | Cross-file consistency: the change_name in state.yaml must be consistent with that in .codespec.yaml |

**Prohibited wording**: "the state should have been updated", "the fields are probably written", "the two files should be consistent"

---

## 4. Logical deduction verification (prohibit "based on experience")

| Iron rule | Description |
|------|------|
| AH-13 | workflow_type must be read from state.yaml; do not infer it from the ticket_no prefix |
| AH-14 | mcp_platform must be read from state.yaml; do not assume the platform used last time |
| AH-15 | Phase artifact dependencies must be read from the workflow template; do not assume based on experience |
| AH-16 | Parallel group decisions must be read from the workflow template parallel_group field; do not hard-code |

**Prohibited wording**: "based on experience it should be", "last time it was XX so this time it is too", "generally it is always"

---

## 5. Honesty of acceptance results (prohibit "basically passing")

| Iron rule | Description |
|------|------|
| AH-17 | Acceptance results are only three kinds: Pass / Warning / Fail; do not use vague descriptions such as "basically passing" or "roughly" |
| AH-18 | Fail must be accompanied by the specific failure reason and repair suggestions (revision_directives) |
| AH-19 | Warning must be accompanied by a specific risk description; do not vaguely say "there is some risk" |
| AH-20 | Skipping a verification step must state the reason for skipping; do not skip silently |

**Prohibited wording**: "basically passing", "roughly OK", "should be no problem", "broadly meets the requirements"

---

## 6. Phase advancement verification (prohibit "skipping phases on intuition")

| Iron rule | Description |
|------|------|
| AH-21 | The next phase must be obtained from `merged_phase_sequence` by incrementing `sequence_index`; do not skip on intuition |
| AH-22 | Do not assume a phase has been executed — every phase in merged_phase_sequence must have a corresponding record in history |
| AH-23 | Phases with skill_type=subagent must not be skipped or executed inline; Agent() must be used |
| AH-24 | When advancing phases, verify that the phase_id of the next phase is consistent with merged_phase_sequence; do not advance by number intuition |
| AH-25 | After any phase completes, you must return to the main skill Step 6 loop decision; do not advance directly from inside a phase to the next phase |
| AH-26 | A follow-up question inside a phase only means "this phase is complete"; it is not a main-flow advancement signal, and intermediate phases must not be skipped on that basis |

**Prohibited wording**: "after Phase 1 completes it is naturally Phase 2", "1.1 is not important and can be skipped", "the subagent phase is optional", "the user confirmed to continue so go directly to the next phase"

---

## Prohibited wording system

| Level | Wording examples | Replacement requirement |
|------|----------|----------|
| **P0 strictly forbidden** | "should", "probably", "roughly", "looks like" | Must state the facts after tool verification |
| **P1 forbidden** | "based on experience", "generally speaking", "usually" | Must read from the configuration file or state.yaml |
| **P2 avoid** | "should be no problem", "basically OK", "broadly consistent" | Must give an explicit Pass/Warning/Fail judgment |

---

## Domain-specific anti-hallucination checklist

Each stage skill appends 3-5 domain-specific anti-hallucination rules at the end, in the format:

```markdown
## Anti-hallucination checklist
- ❌ "XX should YY" → must ZZ
- ❌ "XX looks like YY" → must ZZ
```

Domain-specific rules are maintained by each skill; this file only defines the global rules.
